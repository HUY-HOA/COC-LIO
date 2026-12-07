#!/usr/bin/env python3
"""Render an official building sample with an SC v5/v6-aware reference reader.

SC-Studio is installed as a separate CI tool at a pinned commit. It is not
copied into the Android application or packaged into the APK.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import struct
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image, ImageDraw
from PyQt6.QtWidgets import QApplication
from sc_studio.document import Document
from sc_studio.rendering import Renderer, pil_image

SC_STUDIO_COMMIT = "be656dcd12ac88d1ca7986c8985dacb812bf9506"
SC_STUDIO_VERSION = "0.6.2"


def sha1(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_dict_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def parse_sparse_buildings(path: Path) -> dict[int, dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if len(rows) < 3:
        raise ValueError("logic/buildings.csv is incomplete")
    headers = [value.strip() for value in rows[0]]
    if not {"GlobalID", "Name", "BuildingLevel"}.issubset(headers):
        raise ValueError("logic/buildings.csv is missing required identity/level columns")

    records: dict[int, dict] = {}
    current = None
    state: dict[str, str] = {}
    for row_index, raw in enumerate(rows[2:], start=3):
        values = {
            headers[i]: raw[i].strip()
            for i in range(min(len(headers), len(raw)))
            if headers[i] and raw[i].strip() not in {"", "-", "NULL", "null"}
        }
        gid = values.get("GlobalID")
        name = values.get("Name")
        if gid and name:
            current = records.setdefault(
                int(gid),
                {
                    "data_id": int(gid),
                    "name": name,
                    "source_file": "logic/buildings.csv",
                    "levels": {},
                },
            )
            current["name"] = name
            state = {}
        if current is None:
            continue
        state.update(values)
        level = state.get("BuildingLevel")
        if not level:
            continue
        level_num = int(level)
        row = dict(state)
        row.update({"level": level_num, "level_field": "BuildingLevel", "source_row": row_index})
        current["levels"][level_num] = row

    for entry in records.values():
        entry["levels"] = [entry["levels"][k] for k in sorted(entry["levels"])]
        entry["max_level_in_snapshot"] = max((x["level"] for x in entry["levels"]), default=None)
    return records


def parse_animation_rows(path: Path) -> dict[str, list[dict]]:
    """animations.csv contains many independent tables with their own headers."""
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))

    result: dict[str, list[dict]] = {}
    group: str | None = None
    headers: list[str] | None = None
    type_row_pending = False

    for raw in rows:
        if not raw:
            continue
        row = [value.strip() for value in raw]
        nonempty = [value for value in row if value]

        # A one-cell row starts a new animation table, e.g. "TownHall19".
        if row[0] and len(nonempty) == 1:
            group = row[0]
            headers = None
            type_row_pending = False
            continue

        # Each group has a fresh header row and a following type row.
        if group and headers is None and "Name" in row and "ExportName" in row:
            headers = row
            type_row_pending = True
            continue

        if not group or headers is None:
            continue

        if type_row_pending:
            type_row_pending = False
            if any(value in {"String", "int", "boolean", "bool"} for value in row):
                continue

        values = {
            headers[i]: row[i]
            for i in range(min(len(headers), len(row)))
            if headers[i] and row[i] not in {"", "-", "NULL", "null"}
        }
        state = values.get("Name")
        export = values.get("ExportName")
        if state and export:
            result.setdefault(group, []).append(values)

    return result

def build_export_map(doc: Document) -> dict[str, int]:
    result = {}
    for resource_id, names in doc.names.items():
        for name in names:
            result[name] = int(resource_id)
    return result


def check_source_file(
    embedded_path: str,
    raw_root: Path,
    download_rows: dict[str, dict],
) -> dict:
    safe = PurePosixPath(embedded_path)
    if safe.is_absolute() or ".." in safe.parts:
        raise ValueError(f"Unsafe asset path {embedded_path}")
    row = download_rows.get(embedded_path)
    if row is None:
        raise RuntimeError(f"Source path not present in verified download manifest: {embedded_path}")

    saved_path = row.get("saved_path") or embedded_path
    saved_safe = PurePosixPath(saved_path)
    if saved_safe.is_absolute() or ".." in saved_safe.parts:
        raise ValueError(f"Unsafe saved asset path {saved_path}")
    local = raw_root.joinpath(*saved_safe.parts)
    if not local.is_file():
        raise FileNotFoundError(local)

    expected_remote_sha1 = str(row.get("expected_sha1") or "").lower()
    verified_remote_sha1 = str(row.get("verified_sha1") or "").lower()
    if not expected_remote_sha1 or expected_remote_sha1 != verified_remote_sha1:
        raise RuntimeError(f"Remote asset SHA-1 was not verified for {embedded_path}")

    actual_payload_sha256 = hashlib.sha256(local.read_bytes()).hexdigest()
    expected_payload_sha256 = str(row.get("payload_sha256") or "").lower()
    if not expected_payload_sha256 or actual_payload_sha256 != expected_payload_sha256:
        raise RuntimeError(
            f"Extracted payload SHA-256 mismatch for {embedded_path}: "
            f"expected {expected_payload_sha256}, got {actual_payload_sha256}"
        )

    wrapper_bytes = int(row.get("wrapper_header_bytes") or 0)
    local_payload_sha1 = sha1(local)
    if wrapper_bytes == 0 and local_payload_sha1 != expected_remote_sha1:
        raise RuntimeError(
            f"Unwrapped source SHA-1 mismatch for {embedded_path}: "
            f"expected {expected_remote_sha1}, got {local_payload_sha1}"
        )
    return {
        "embedded_path": embedded_path,
        "saved_path": saved_path,
        "local_path": str(local),
        "remote_sha1": expected_remote_sha1,
        "remote_sha1_verified_by_downloader": True,
        "wrapper_header_bytes_removed": wrapper_bytes,
        "saved_payload_sha1": local_payload_sha1,
        "saved_payload_sha256": actual_payload_sha256,
        "saved_payload_sha256_verified": True,
        "bytes": local.stat().st_size,
    }

def resource_frame_count(doc: Document, resource_id: int) -> int:
    kind, _raw = doc.index[resource_id]
    if kind != "movieclips":
        return 1
    return max(1, len(doc.resource(resource_id).get("frames", [])))


def require_export(export_map: dict[str, int], name: str, scene: str) -> int:
    if not name or name not in export_map:
        raise RuntimeError(f"Exact export {name!r} not found in {scene}")
    return export_map[name]


def union_bounds(renderer: Renderer, resource_id: int, frame_indices: list[int]):
    bounds = None
    for frame in frame_indices:
        current = renderer.bounds(resource_id, frame)
        bounds = current if bounds is None else bounds.united(current)
    return bounds


def render_composite(
    base_renderer: Renderer,
    base_id: int,
    overlay_renderer: Renderer,
    overlay_id: int,
    overlay_frame: int,
    scale: float,
) -> tuple[Image.Image, dict]:
    base_frame = 0
    bounds = base_renderer.bounds(base_id, base_frame).united(
        overlay_renderer.bounds(overlay_id, overlay_frame)
    )
    if bounds.isEmpty():
        raise RuntimeError(f"Empty combined bounds for overlay resource {overlay_id}")

    base_qimage, _ = base_renderer.render(base_id, base_frame, bounds=bounds, scale=scale)
    overlay_qimage, _ = overlay_renderer.render(
        overlay_id, overlay_frame, bounds=bounds, scale=scale
    )
    base_image = pil_image(base_qimage)
    overlay_image = pil_image(overlay_qimage)
    if base_image.size != overlay_image.size:
        raise RuntimeError(
            f"Reference render bounds mismatch: base={base_image.size}, overlay={overlay_image.size}"
        )
    combined = Image.alpha_composite(base_image, overlay_image)
    return combined, {
        "frame": overlay_frame,
        "game_bounds": {
            "left": bounds.left(),
            "top": bounds.top(),
            "right": bounds.right(),
            "bottom": bounds.bottom(),
            "width": bounds.width(),
            "height": bounds.height(),
        },
        "pixel_size": list(combined.size),
        "base_resource_id": base_id,
        "overlay_resource_id": overlay_id,
    }


def write_contact_sheet(images: list[Image.Image], path: Path, title: str) -> dict:
    if not images:
        raise ValueError(f"No frames available for contact sheet {title}")
    cell_w, cell_h, columns = 168, 190, 7
    rows = math.ceil(len(images) / columns)
    sheet = Image.new("RGBA", (columns * cell_w, rows * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    for index, im in enumerate(images):
        thumb = im.copy()
        thumb.thumbnail((cell_w - 16, cell_h - 34), Image.Resampling.LANCZOS)
        x, y = (index % columns) * cell_w, (index // columns) * cell_h
        sheet.alpha_composite(
            thumb,
            (x + (cell_w - thumb.width) // 2, y + 4 + (cell_h - 30 - thumb.height) // 2),
        )
        draw.text((x + 8, y + cell_h - 22), f"Frame {index}", fill=(245, 245, 245, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, format="PNG", optimize=True)
    return {
        "path": str(path),
        "sha256": sha256(path.read_bytes()),
        "width": sheet.width,
        "height": sheet.height,
        "frames": len(images),
    }


ASTC_BLOCKS = {
    186: (4, 4), 187: (5, 4), 188: (5, 5), 189: (6, 5), 190: (6, 6),
    192: (8, 5), 193: (8, 6), 194: (8, 8), 195: (10, 5), 196: (10, 6),
    197: (10, 8), 198: (10, 10), 199: (12, 10), 200: (12, 12),
    204: (4, 4), 205: (5, 4), 206: (5, 5), 207: (6, 5), 208: (6, 6),
    210: (8, 5), 211: (8, 6), 212: (8, 8), 213: (10, 5), 214: (10, 6),
    215: (10, 8), 216: (10, 10), 217: (12, 10), 218: (12, 12),
}
ZSTD_MAGIC = bytes.fromhex("28b52ffd")


def decode_sctx(path: Path) -> tuple[Image.Image, dict]:
    """Decode one official SCTX texture with strict header/payload validation."""
    import texture2ddecoder
    import zstandard

    raw = path.read_bytes()
    if len(raw) < 16:
        raise ValueError(f"{path.name}: truncated SCTX file")
    stream_header_length = struct.unpack_from("<I", raw, 0)[0]
    stream_end = 4 + stream_header_length
    if stream_end + 4 > len(raw):
        raise ValueError(f"{path.name}: invalid streaming header length")
    streaming = raw[4:stream_end]
    if len(streaming) < 4:
        raise ValueError(f"{path.name}: missing streaming data")
    inner_header_length = struct.unpack_from("<I", streaming, 0)[0]
    pixel_meta_offset = 4 + inner_header_length
    if pixel_meta_offset + 16 > len(streaming):
        raise ValueError(f"{path.name}: truncated pixel metadata")
    pixel_type, width, height, _reserved, declared_decoded_size = struct.unpack_from(
        "<IHHII", streaming, pixel_meta_offset
    )
    if width < 1 or height < 1 or declared_decoded_size < 1:
        raise ValueError(f"{path.name}: invalid pixel metadata {width}x{height}")

    metadata_size = struct.unpack_from("<I", raw, stream_end)[0]
    payload_offset = stream_end + 4 + metadata_size
    if payload_offset > len(raw):
        raise ValueError(f"{path.name}: metadata block exceeds file size")
    stored_payload = raw[payload_offset:]
    if not stored_payload:
        raise ValueError(f"{path.name}: empty texture payload")

    if stored_payload.startswith(ZSTD_MAGIC):
        decoded_payload = zstandard.ZstdDecompressor().decompress(
            stored_payload, max_output_size=declared_decoded_size
        )
        compression = "zstd"
    else:
        decoded_payload = stored_payload
        compression = "raw"
    if len(decoded_payload) != declared_decoded_size:
        raise ValueError(
            f"{path.name}: decoded payload {len(decoded_payload)} does not equal "
            f"header size {declared_decoded_size}"
        )

    block = ASTC_BLOCKS.get(pixel_type)
    if block:
        bw, bh = block
        expected = math.ceil(width / bw) * math.ceil(height / bh) * 16
        if expected != declared_decoded_size:
            raise ValueError(
                f"{path.name}: ASTC {bw}x{bh} block size mismatch, expected {expected}, "
                f"declared {declared_decoded_size}"
            )
        pixels = texture2ddecoder.decode_astc(decoded_payload, width, height, bw, bh)
        if len(pixels) != width * height * 4:
            raise ValueError(f"{path.name}: ASTC decoder returned an invalid RGBA buffer")
        image = Image.frombytes("RGBA", (width, height), pixels, "raw", "BGRA")
        pixel_format = f"ASTC_RGBA_{bw}x{bh}"
    elif pixel_type in (70, 305, 306, 325):
        expected = width * height * 4
        if expected != declared_decoded_size:
            raise ValueError(f"{path.name}: BGRA8 declared size mismatch")
        image = Image.frombytes("RGBA", (width, height), decoded_payload, "raw", "BGRA")
        pixel_format = "BGRA8"
    elif pixel_type in (298, 319, 320):
        expected = width * height * 4
        if expected != declared_decoded_size:
            raise ValueError(f"{path.name}: RGBA8 declared size mismatch")
        image = Image.frombytes("RGBA", (width, height), decoded_payload)
        pixel_format = "RGBA8"
    else:
        raise ValueError(f"{path.name}: unsupported SCTX pixel type {pixel_type}")

    return image, {
        "file": path.name,
        "saved_payload_sha1": hashlib.sha1(raw).hexdigest(),
        "saved_payload_sha256": sha256(raw),
        "stored_payload_sha256": sha256(stored_payload),
        "decoded_payload_sha256": sha256(decoded_payload),
        "pixel_type": pixel_type,
        "pixel_format": pixel_format,
        "width": width,
        "height": height,
        "stored_payload_bytes": len(stored_payload),
        "decoded_payload_bytes": len(decoded_payload),
        "compression": compression,
    }


def collect_used_textures(doc: Document, resource_ids: list[int]) -> set[int]:
    used: set[int] = set()
    visited: set[int] = set()

    def visit(resource_id: int) -> None:
        if resource_id in visited or resource_id not in doc.index:
            return
        visited.add(resource_id)
        kind, raw = doc.index[resource_id]
        if kind == "shapes":
            for command in raw.get("commands", []):
                index = int(command.get("texture_index", -1))
                if 0 <= index < len(doc.tables["Textures"].get("textures", [])):
                    used.add(index)
        elif kind == "movieclips":
            for child_id in raw.get("children_ids", []):
                visit(int(child_id))

    for resource_id in resource_ids:
        visit(resource_id)
    return used


def decode_scene_textures(
    doc: Document,
    scene_path: Path,
    scene_embedded_path: str,
    resource_ids: list[int],
    raw_root: Path,
    download_rows: dict[str, dict],
) -> list[dict]:
    """Verify and decode only SCTX atlases reachable from the sampled exports."""
    used_indices = sorted(collect_used_textures(doc, resource_ids))
    scene_parent = PurePosixPath(scene_embedded_path).parent
    reports = []
    texture_sets = doc.tables["Textures"].get("textures", [])
    for index in used_indices:
        texture_set = texture_sets[index]
        selected = texture_set.get("highres") or texture_set.get("lowres")
        if not selected:
            raise RuntimeError(f"Texture index {index} has no high/low resolution entry")
        external = selected.get("external_texture")
        if not external:
            # An embedded texture is already stored in the SC scene.
            continue
        rel = PurePosixPath(str(external).replace("\\", "/"))
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError(f"Unsafe external SCTX path: {external}")
        embedded_path = (scene_parent / rel).as_posix()
        source = check_source_file(embedded_path, raw_root, download_rows)
        texture_path = scene_path.parent.joinpath(*rel.parts)
        image, decoded = decode_sctx(texture_path)

        # SC-Studio's SC6 document reader resolves compressed matrices/frames;
        # its renderer consumes an RGBA pixel buffer. Replace the external
        # SCTX descriptor in memory only; original CDN files remain untouched.
        selected["data"] = image.tobytes()
        selected["width"] = image.width
        selected["height"] = image.height
        selected["pixel_type"] = 0
        selected["external_texture"] = None

        reports.append({
            "texture_index": index,
            "embedded_path": embedded_path,
            "source": source,
            "decode": decoded,
            "renderer_input": "RGBA8",
        })
    return reports

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fingerprint-json", required=True)
    ap.add_argument("--fingerprint-sha1", required=True)
    ap.add_argument("--expected-version", required=True)
    ap.add_argument("--asset-download-manifest", required=True)
    ap.add_argument("--raw-root", required=True)
    ap.add_argument("--buildings-csv", required=True)
    ap.add_argument("--animations-csv", required=True)
    ap.add_argument("--main-scene", required=True)
    ap.add_argument("--base-scene", required=True)
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--entity-id", type=int, default=1000001)
    ap.add_argument("--sample-level", type=int, action="append", default=[])
    ap.add_argument("--all-frames", action="store_true")
    args = ap.parse_args()

    fingerprint = read_json(Path(args.fingerprint_json))
    if str(fingerprint.get("sha", "")).lower() != args.fingerprint_sha1.lower():
        raise RuntimeError("Fingerprint SHA field does not match the requested fingerprint.")
    if str(fingerprint.get("version", "")) != args.expected_version:
        raise RuntimeError(
            f"Expected fingerprint version {args.expected_version}, got {fingerprint.get('version')}"
        )

    main_scene_path = Path(args.main_scene)
    base_scene_path = Path(args.base_scene)
    raw_root = Path(args.raw_root)
    # Resolve the source paths back to the relative fingerprint entries.
    main_rel = main_scene_path.resolve().relative_to(raw_root.resolve()).as_posix()
    base_rel = base_scene_path.resolve().relative_to(raw_root.resolve()).as_posix()

    download_rows = {
        row["embedded_path"]: row
        for row in read_dict_csv(Path(args.asset_download_manifest))
        if row.get("embedded_path")
    }
    main_source = check_source_file(main_rel, raw_root, download_rows)
    base_source = check_source_file(base_rel, raw_root, download_rows)

    qt_app = QApplication.instance() or QApplication([])
    main_doc = Document.load(main_scene_path)
    base_doc = Document.load(base_scene_path)
    if main_doc.version != 6 or base_doc.version != 6:
        raise RuntimeError(
            f"Expected native SC v6 scenes, got main={main_doc.version}, base={base_doc.version}"
        )

    main_exports = build_export_map(main_doc)
    base_exports = build_export_map(base_doc)
    main_renderer = Renderer(main_doc)
    base_renderer = Renderer(base_doc)
    entity = parse_sparse_buildings(Path(args.buildings_csv)).get(args.entity_id)
    if entity is None:
        raise RuntimeError(f"GlobalID {args.entity_id} not found in official buildings.csv")

    animations = parse_animation_rows(Path(args.animations_csv))
    selected_levels = sorted(set(args.sample_level or [1, 10, 19]))
    output_dir = Path(args.output_dir)
    renders_dir = output_dir / "renders"
    diagnostics_dir = output_dir / "diagnostics"
    renders_dir.mkdir(parents=True, exist_ok=True)
    diagnostics_dir.mkdir(parents=True, exist_ok=True)

    main_sample_ids = [
        require_export(main_exports, row.get("ExportName", ""), "sc/buildings.sc")
        for level in selected_levels
        for row in entity["levels"]
        if row["level"] == level
    ]
    main_sample_ids.extend(
        require_export(main_exports, animation["ExportName"], "sc/buildings.sc")
        for animation_rows in animations.values()
        for animation in animation_rows
        if animation.get("ExportName") == "town_hall_lvl19_default_closing"
    )
    base_sample_ids = [
        require_export(base_exports, row.get("ExportNameBase", ""), "sc/building_bases.sc")
        for level in selected_levels
        for row in entity["levels"]
        if row["level"] == level
    ]
    main_textures = decode_scene_textures(
        main_doc, main_scene_path, main_rel, main_sample_ids, raw_root, download_rows
    )
    base_textures = decode_scene_textures(
        base_doc, base_scene_path, base_rel, base_sample_ids, raw_root, download_rows
    )

    results = []
    for level in selected_levels:
        record = next((row for row in entity["levels"] if row["level"] == level), None)
        if record is None:
            results.append({
                "level": level,
                "level_field": "BuildingLevel",
                "status": "NOT_AVAILABLE",
                "reason": "This BuildingLevel is absent from the official CSV snapshot.",
            })
            continue

        export_name = record.get("ExportName", "")
        base_name = record.get("ExportNameBase", "")
        animation_name = record.get("Animation", "")
        selected_state = None
        stop_to_last = False

        # Use the exact official animation mapping when a group exists. The
        # Town Hall 19 battle-idle mapping is a gameplay state, not a visual guess.
        animation_group = animations.get(animation_name, [])
        if animation_group:
            idle = next((row for row in animation_group if row.get("Name", "").casefold() == "battleidle"), None)
            if idle and idle.get("ExportName"):
                export_name = idle["ExportName"]
                stop_to_last = idle.get("StopToLast", "").upper() == "TRUE"
                selected_state = {
                    "group": animation_name,
                    "state": idle.get("Name"),
                    "export_name": export_name,
                    "stop_to_last": stop_to_last,
                    "swf": idle.get("SWF"),
                }

        overlay_id = require_export(main_exports, export_name, "sc/buildings.sc")
        base_id = require_export(base_exports, base_name, "sc/building_bases.sc")
        overlay_frames = resource_frame_count(main_doc, overlay_id)
        base_frames = resource_frame_count(base_doc, base_id)
        chosen_frame = overlay_frames - 1 if stop_to_last else 0
        # One common coordinate rectangle ensures the base and building use
        # the same in-game origin and scale. Bounds are calculated with the
        # decoded SC6 matrices and resolved frame placements.
        full_bounds = base_renderer.bounds(base_id, 0)
        for frame_index in range(overlay_frames):
            full_bounds = full_bounds.united(
                main_renderer.bounds(overlay_id, frame_index)
            )
        base_qimage, _ = base_renderer.render(base_id, 0, bounds=full_bounds, scale=1.0)
        base_image = pil_image(base_qimage)
        all_frame_images = []
        for frame_index in (range(overlay_frames) if args.all_frames else [chosen_frame]):
            overlay_qimage, _ = main_renderer.render(
                overlay_id, frame_index, bounds=full_bounds, scale=1.0
            )
            overlay_image = pil_image(overlay_qimage)
            if overlay_image.size != base_image.size:
                raise RuntimeError("SC6 renderer returned mismatched image sizes for base and overlay.")
            all_frame_images.append(Image.alpha_composite(base_image, overlay_image))

        selected_image = all_frame_images[-1] if stop_to_last else all_frame_images[0]
        output_name = f"town_hall_level_{level}.png"
        output_path = renders_dir / output_name
        selected_image.save(output_path, format="PNG", optimize=True)

        contact = None
        if args.all_frames and overlay_frames > 1:
            contact = write_contact_sheet(
                all_frame_images,
                diagnostics_dir / f"town_hall_level_{level}_frames.png",
                f"Town Hall level {level}",
            )

        results.append({
            "entity_id": entity["data_id"],
            "name": entity["name"],
            "max_level_in_snapshot": entity["max_level_in_snapshot"],
            "level": level,
            "level_field": "BuildingLevel",
            "source_row": record.get("source_row"),
            "export_name_from_buildings_csv": record.get("ExportName"),
            "selected_export_name": export_name,
            "base_export_name": base_name,
            "animation_group": animation_name or None,
            "selected_animation_state": selected_state,
            "overlay_scene": main_rel,
            "base_scene": base_rel,
            "overlay_scene_sha1": main_source["remote_sha1"],
            "base_scene_sha1": base_source["remote_sha1"],
            "overlay_scene_payload_sha256": main_source["saved_payload_sha256"],
            "base_scene_payload_sha256": base_source["saved_payload_sha256"],
            "overlay_scene_wrapper_header_bytes_removed": main_source["wrapper_header_bytes_removed"],
            "base_scene_wrapper_header_bytes_removed": base_source["wrapper_header_bytes_removed"],
            "overlay_textures": main_textures,
            "base_textures": base_textures,
            "overlay_frame_count": overlay_frames,
            "base_frame_count": base_frames,
            "selected_frame": chosen_frame,
            "stop_to_last": stop_to_last,
            "render": {
                "path": str(output_path),
                "sha256": sha256(output_path.read_bytes()),
                "bytes": output_path.stat().st_size,
                "width": selected_image.width,
                "height": selected_image.height,
                "has_alpha": selected_image.mode == "RGBA",
            },
            "frame_contact_sheet": contact,
            "scene_coordinate_bounds": {
                "left": full_bounds.left(),
                "top": full_bounds.top(),
                "right": full_bounds.right(),
                "bottom": full_bounds.bottom(),
                "width": full_bounds.width(),
                "height": full_bounds.height(),
            },
            "verification": {
                "official_csv_mapping": "VERIFIED",
                "source_scene_sha1": "VERIFIED",
                "source_texture_sha1": "VERIFIED",
                "native_sc6_scene_parse": "VERIFIED",
                "sc6_compressed_matrix_decode": "VERIFIED_BY_RENDERER",
                "pixel_render": "VERIFIED",
                "comparison_to_live_game_capture": "NOT_CHECKED",
                "status": "PARTIAL",
            },
            "status": "PARTIAL",
            "note": (
                "Rendered with a native SC v6 reader and renderer using official scene, "
                "base scene, matrix banks, frame transforms and external SCTX textures. "
                "A live-client visual comparison is still required before VERIFIED."
            ),
        })

    report = {
        "schema_version": 1,
        "source": "Supercell official Clash of Clans CDN",
        "fingerprint": args.fingerprint_sha1,
        "game_data_version": fingerprint.get("version"),
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "entity": {
            "id": entity["data_id"],
            "name": entity["name"],
            "level_field": "BuildingLevel",
            "max_level_in_snapshot": entity["max_level_in_snapshot"],
        },
        "renderer": {
            "name": "SC-Studio",
            "version": SC_STUDIO_VERSION,
            "commit": SC_STUDIO_COMMIT,
            "license": "GPL-3.0-or-later",
            "usage": "Separate CI audit tool only; not bundled into COC-LIO APK.",
            "native_sc_versions": [5, 6],
        },
        "sample_levels": results,
        "status": "PARTIAL" if any(row.get("status") == "PARTIAL" for row in results) else "UNRESOLVED",
        "limitations": [
            "A successful native SC6 render verifies scene decoding and rendering, not pixel-perfect equivalence to a live game client.",
            "The game screenshot/camera comparison has not been supplied to this audit workflow.",
            "The tool is pinned for repeatability and is used only in GitHub Actions, not in the Android application.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "sc6-building-visual-audit.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "fingerprint": report["fingerprint"],
        "version": report["game_data_version"],
        "samples": [
            {
                "level": row.get("level"),
                "export": row.get("selected_export_name"),
                "frame": row.get("selected_frame"),
                "size": [row.get("render", {}).get("width"), row.get("render", {}).get("height")],
                "status": row.get("status"),
                "path": row.get("render", {}).get("path"),
            }
            for row in results
        ],
        "report": str(report_path),
    }, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
