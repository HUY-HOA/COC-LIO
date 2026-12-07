#!/usr/bin/env python3
"""Resolve and render the SWF movieclips referenced by official 3D particle emitters."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import tempfile
import time
import traceback
from pathlib import Path

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image, ImageDraw
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor, QImage
from sc_studio.document import Document
from sc_studio.rendering import Renderer, qt_image
from sc_studio.textures import texture_bytes


def read_manifest(path: Path) -> dict[str, dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {row["embedded_path"]: row for row in csv.DictReader(stream)}


def sha1(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verify_source(relative: str, raw_root: Path, downloads: dict[str, dict]) -> dict:
    row = downloads.get(relative)
    if row is None:
        return {"path": relative, "status": "NOT_IN_DOWNLOAD_MANIFEST"}
    saved = raw_root / row.get("saved_path", relative)
    if not saved.is_file():
        return {"path": relative, "status": "MISSING_LOCAL_FILE"}
    expected_sha1 = str(row.get("expected_sha1", "")).lower()
    verified_sha1 = str(row.get("verified_sha1", "")).lower()
    actual_sha256 = sha256(saved)
    expected_sha256 = str(row.get("payload_sha256", "")).lower()
    ok = bool(expected_sha1 and expected_sha1 == verified_sha1 and expected_sha256 == actual_sha256)
    return {
        "path": relative,
        "saved_path": row.get("saved_path", relative),
        "status": "VERIFIED" if ok else "HASH_OR_PROVENANCE_MISMATCH",
        "expected_remote_sha1": expected_sha1,
        "verified_remote_sha1": verified_sha1,
        "payload_sha256": actual_sha256,
        "expected_payload_sha256": expected_sha256,
        "bytes": saved.stat().st_size,
    }


def export_map(document: Document) -> dict[str, int]:
    result: dict[str, int] = {}
    for resource_id, names in document.names.items():
        for name in names:
            result[str(name)] = int(resource_id)
    return result


def resource_frames(document: Document, resource_id: int) -> int:
    kind, _raw = document.index[resource_id]
    if kind != "movieclips":
        return 1
    resource = document.resource(resource_id)
    return max(1, len(resource.get("frames", [])))


def sample_frames(total: int, limit: int = 24) -> list[int]:
    if total <= limit:
        return list(range(total))
    indices = {0, total - 1}
    for i in range(1, limit - 1):
        indices.add(round(i * (total - 1) / (limit - 1)))
    return sorted(indices)


def make_contact_sheet(images: list[Image.Image], destination: Path, title: str) -> dict:
    if not images:
        return {"status": "NO_FRAMES"}
    thumb_w, thumb_h = 240, 200
    columns = min(4, len(images))
    rows = math.ceil(len(images) / columns)
    header_h = 38
    canvas = Image.new("RGBA", (columns * thumb_w, rows * (thumb_h + header_h)), (24, 27, 33, 255))
    draw = ImageDraw.Draw(canvas)
    for index, image in enumerate(images):
        x = (index % columns) * thumb_w
        y = (index // columns) * (thumb_h + header_h)
        draw.text((x + 8, y + 8), f"Frame {index}", fill=(245, 245, 245, 255))
        preview = image.copy()
        preview.thumbnail((thumb_w - 16, thumb_h - 16), Image.Resampling.LANCZOS)
        px = x + (thumb_w - preview.width) // 2
        py = y + header_h + (thumb_h - preview.height) // 2
        canvas.alpha_composite(preview, (px, py))
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination, format="PNG", optimize=True)
    return {
        "status": "RENDERED",
        "path": str(destination),
        "width": canvas.width,
        "height": canvas.height,
        "bytes": destination.stat().st_size,
        "sha256": sha256(destination),
        "title": title,
    }


_SCTX_DECODER_MODULE = None


def load_official_sctx_decoder():
    """Load the already-audited strict SCTX decoder used by the Town Hall renderer."""
    global _SCTX_DECODER_MODULE
    if _SCTX_DECODER_MODULE is not None:
        return _SCTX_DECODER_MODULE
    decoder_path = Path(__file__).with_name("render_official_building_sc6_audit.py")
    spec = importlib.util.spec_from_file_location("coc_lio_official_sctx_decoder", decoder_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load official SCTX decoder at {decoder_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _SCTX_DECODER_MODULE = module
    return module


def decode_scene_sctx_textures(document: Document, renderer: Renderer) -> list[dict]:
    """Decode SCTX stream bytes embedded in SC scene texture descriptors into RGBA."""
    reports = []
    texture_sets = document.tables.get("Textures", {}).get("textures", [])
    decoder = load_official_sctx_decoder()
    for index, texture in enumerate(texture_sets):
        selected = texture.get("highres") or texture.get("lowres")
        if not selected:
            reports.append({"texture_index": index, "status": "NO_TEXTURE_DESCRIPTOR"})
            continue
        try:
            raw = texture_bytes(selected, document.path.parent if document.path else Path("."))
            if not raw.startswith(b"\x00") and b"SCTX" not in raw[:64]:
                raise ValueError(f"texture {index} does not contain an SCTX header")
            with tempfile.NamedTemporaryFile(prefix=f"coc-lio-sctx-{index}-", suffix=".sctx", delete=False) as temp:
                temp.write(raw)
                temp_path = Path(temp.name)
            try:
                image, decoded = decoder.decode_sctx(temp_path)
            finally:
                temp_path.unlink(missing_ok=True)

            # SC-Studio's renderer expects an uncompressed RGBA texture buffer.
            # Keep the original SC scene immutable on disk; hydrate only its in-memory descriptor.
            selected["data"] = image.tobytes()
            selected["width"] = image.width
            selected["height"] = image.height
            selected["pixel_type"] = 0
            selected["texture_format"] = 0
            selected["external_texture"] = None
            renderer.atlases[index] = qt_image(image)
            reports.append({
                "texture_index": index,
                "texture_name": texture.get("name"),
                "status": "DECODED_SCTX_TO_RGBA8",
                "source_bytes": len(raw),
                "source_sha256": hashlib.sha256(raw).hexdigest(),
                "decode": decoded,
                "renderer_input": "RGBA8",
            })
        except Exception as exc:
            reports.append({
                "texture_index": index,
                "texture_name": texture.get("name"),
                "status": "DECODE_FAILED",
                "error": f"{type(exc).__name__}: {exc}",
            })
    return reports


def install_safe_atlas_fallback(renderer: Renderer, document: Document):
    """Keep rendering geometry when a referenced SWF atlas has a short pixel buffer."""
    fallbacks = []
    original = renderer.atlas

    def safe_atlas(index: int):
        try:
            return original(index)
        except Exception as exc:
            textures = document.tables.get("Textures", {}).get("textures", [])
            texture = textures[index] if 0 <= index < len(textures) else {}
            source = texture.get("highres") or texture.get("lowres") or {}
            width = int(source.get("width", 1) or 1)
            height = int(source.get("height", 1) or 1)
            # A 1x1 neutral atlas preserves mesh/shape placement and UV sampling
            # without pretending the broken original texels were recovered.
            fallback = QImage(1, 1, QImage.Format.Format_RGBA8888)
            fallback.fill(QColor(255, 255, 255, 255))
            renderer.atlases[index] = fallback
            fallbacks.append({
                "texture_index": index,
                "texture_name": texture.get("name"),
                "declared_size": [width, height],
                "pixel_type": source.get("pixel_type"),
                "texture_format": source.get("texture_format"),
                "error": f"{type(exc).__name__}: {exc}",
                "fallback": "1x1 opaque white atlas; shape geometry retained, original texture omitted",
            })
            return fallback

    renderer.atlas = safe_atlas
    return fallbacks


def probe_scene_textures(document: Document) -> list[dict]:
    """Report raw atlas sizes to separate bad metadata from unsupported decoder paths."""
    probes = []
    bytes_per_pixel = {0: 4, 1: 4, 2: 2, 3: 2, 4: 2, 6: 2, 10: 1}
    for index, texture in enumerate(document.tables.get("Textures", {}).get("textures", [])):
        source = texture.get("highres") or texture.get("lowres") or {}
        try:
            raw = texture_bytes(source, document.path.parent if document.path else Path("."))
            width = int(source.get("width", 0) or 0)
            height = int(source.get("height", 0) or 0)
            pixel_type = source.get("pixel_type")
            expected = width * height * bytes_per_pixel.get(pixel_type, 0)
            ktx = raw.startswith(b"\xabKTX 11\xbb\r\n\x1a\n")
            probes.append({
                "texture_index": index,
                "texture_name": texture.get("name"),
                "width": width, "height": height,
                "pixel_type": pixel_type,
                "texture_format": source.get("texture_format"),
                "source_data_keys": sorted(str(key) for key in source.keys()),
                "raw_prefix_hex": raw[:48].hex(),
                "raw_bytes_after_zstd": len(raw),
                "expected_uncompressed_bytes_for_pixel_type": expected or None,
                "is_ktx": ktx,
                "raw_size_short_for_declared_pixel_type": bool(expected and not ktx and len(raw) < expected),
            })
        except Exception as exc:
            probes.append({
                "texture_index": index,
                "texture_name": texture.get("name"),
                "status": "PROBE_FAILED",
                "error": f"{type(exc).__name__}: {exc}",
            })
    return probes


def render_movieclip(document: Document, renderer: Renderer, resource_id: int, out_dir: Path, name: str, texture_fallbacks: list[dict]) -> dict:
    total_frames = resource_frames(document, resource_id)
    selected = sample_frames(total_frames)
    full_bounds = None
    for frame in selected:
        bounds = renderer.bounds(resource_id, frame)
        full_bounds = bounds if full_bounds is None else full_bounds.united(bounds)
    frames = []
    frame_records = []
    for frame in selected:
        qimage, _meta = renderer.render(resource_id, frame, bounds=full_bounds, scale=1.0)
        width, height = qimage.width(), qimage.height()
        if qimage.isNull() or width < 1 or height < 1:
            raise RuntimeError(f"renderer returned an empty QImage for {name} frame {frame} (size={width}x{height})")
        frame_path = out_dir / "frames" / f"{name}_frame_{frame:04d}.png"
        frame_path.parent.mkdir(parents=True, exist_ok=True)
        # Save through Qt directly. SC-Studio's pil_image helper can raise
        # "not enough image data" for some SC scene/movieclip QImages.
        if not qimage.save(str(frame_path), "PNG"):
            raise RuntimeError(
                f"QImage.save failed for {name} frame {frame} "
                f"(size={width}x{height}, bytes={qimage.sizeInBytes()}, stride={qimage.bytesPerLine()})"
            )
        with Image.open(frame_path) as opened:
            image = opened.convert("RGBA")
        if image.width != width or image.height != height:
            raise RuntimeError(f"saved movieclip frame dimensions changed for {name} frame {frame}")
        frames.append(image)
        frame_records.append({
            "frame": frame,
            "path": str(frame_path),
            "width": image.width,
            "height": image.height,
            "bytes": frame_path.stat().st_size,
            "sha256": sha256(frame_path),
        })
    first_frame = frame_records[0]
    sheet_path = out_dir / "contact_sheets" / f"{name}_frames.png"
    sheet = make_contact_sheet(frames, sheet_path, name)
    return {
        "status": "RENDERED_WITH_TEXTURE_FALLBACK" if texture_fallbacks else "RENDERED",
        "texture_fallbacks": list(texture_fallbacks),
        "resource_id": resource_id,
        "frame_count": total_frames,
        "sampled_frame_indices": selected,
        "coordinate_bounds": {
            "left": full_bounds.left(), "top": full_bounds.top(),
            "right": full_bounds.right(), "bottom": full_bounds.bottom(),
            "width": full_bounds.width(), "height": full_bounds.height(),
        },
        "first_frame": first_frame,
        "contact_sheet": sheet,
        "frames": frame_records,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", required=True)
    parser.add_argument("--download-manifest", required=True)
    parser.add_argument("--emitter-report", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    raw_root = Path(args.raw_root)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    downloads = read_manifest(Path(args.download_manifest))
    emitter_report = json.loads(Path(args.emitter_report).read_text(encoding="utf-8"))
    references = emitter_report.get("movieclip_swf_references", [])

    app = QApplication.instance() or QApplication([])
    scene_cache: dict[str, tuple[Document, dict[str, int], Renderer]] = {}
    source_records: dict[str, dict] = {}
    results = []

    for reference in references:
        swf = reference.get("swf", "")
        movieclip = reference.get("movieclip", "")
        row = {
            "emitter": reference.get("emitter"),
            "movieclip": movieclip,
            "swf": swf,
            "status": "FAILED",
        }
        if not swf or not movieclip:
            row["error"] = "movieclip or SWF scene path is empty"
            results.append(row)
            continue

        if swf not in source_records:
            source_records[swf] = verify_source(swf, raw_root, downloads)
        row["source_provenance"] = source_records[swf]
        if source_records[swf].get("status") != "VERIFIED":
            row["error"] = "SWF source provenance did not verify"
            results.append(row)
            continue

        source_path = raw_root / downloads[swf].get("saved_path", swf)
        try:
            if swf not in scene_cache:
                document = Document.load(source_path)
                renderer = Renderer(document)
                texture_probes = probe_scene_textures(document)
                texture_decodes = decode_scene_sctx_textures(document, renderer)
                fallbacks = install_safe_atlas_fallback(renderer, document)
                scene_cache[swf] = (document, export_map(document), renderer, texture_probes, texture_decodes, fallbacks)
            document, exports, renderer, texture_probes, texture_decodes, fallbacks = scene_cache[swf]
            row["scene_texture_probe"] = texture_probes
            row["scene_texture_decode"] = texture_decodes
            resource_id = exports.get(movieclip)
            if resource_id is None:
                row["status"] = "EXPORT_NOT_FOUND"
                row["available_export_count"] = len(exports)
                row["nearby_exports"] = [name for name in exports if movieclip.casefold() in name.casefold()][:30]
                results.append(row)
                continue
            row["render"] = render_movieclip(document, renderer, resource_id, out_dir, movieclip, fallbacks)
            row["status"] = "RENDERED_WITH_TEXTURE_FALLBACK" if fallbacks else "RENDERED"
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"
            row["exception_type"] = type(exc).__name__
            row["traceback"] = traceback.format_exc()
            if "render" not in row:
                row["render_diagnostics"] = {
                    "scene_loaded": swf in scene_cache,
                    "movieclip_export_found": movieclip in scene_cache[swf][1] if swf in scene_cache else False,
                    "source_path": str(source_path),
                    "source_bytes": source_path.stat().st_size if source_path.is_file() else None,
                }
        results.append(row)

    rendered = sum(x.get("status") in ("RENDERED", "RENDERED_WITH_TEXTURE_FALLBACK") for x in results)
    rendered_with_fallback = sum(x.get("status") == "RENDERED_WITH_TEXTURE_FALLBACK" for x in results)
    fully_rendered = rendered - rendered_with_fallback
    report = {
        "schema_version": 1,
        "source": "Supercell official Clash of Clans CDN",
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "game_data_version": "19.32.5",
        "fingerprint": "0f8af5ebc59dc7b88f884643c1fb8b57928113d6",
        "source_scenes": list(source_records.values()),
        "movieclips": results,
        "summary": {
            "referenced_movieclip_count": len(references),
            "rendered_movieclip_count": rendered,
            "rendered_without_fallback_count": fully_rendered,
            "rendered_with_texture_fallback_count": rendered_with_fallback,
            "source_scene_count": len(source_records),
            "source_scenes_verified": sum(x.get("status") == "VERIFIED" for x in source_records.values()),
        },
        "status": "RENDERED" if references and rendered == len(references) and not any(x.get("render", {}).get("texture_fallbacks") for x in results) else "PARTIAL",
        "limitations": [
            "This renders authored SWF movieclip assets as reference frames.",
            "It does not simulate emitter spawning, particle motion, collision, depth, or runtime attachment.",
            "Full in-game effect playback still requires the game emitter runtime and a live-client comparison.",
        ],
    }
    report_path = out_dir / "official-particle-movieclip-audit.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(report_path), "status": report["status"], "summary": report["summary"], "movieclips": results}, ensure_ascii=False, indent=2))
    # A not-yet-supported export is a valid audit outcome; source integrity and script execution matter here.
    return 0 if results and all(x.get("source_provenance", {}).get("status") == "VERIFIED" for x in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
