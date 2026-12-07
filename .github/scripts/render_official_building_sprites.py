#!/usr/bin/env python3
"""Decode official SCTX ASTC textures and compose building/base exports across scene files."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

import texture2ddecoder
import zstandard
from PIL import Image, ImageDraw, ImageFont
from sc5_parser.parser import SC5File
from sc5_parser.compositor import composite_parts

ASTC_BLOCKS = {
    186: (4, 4), 187: (5, 4), 188: (5, 5), 189: (6, 5), 190: (6, 6),
    192: (8, 5), 193: (8, 6), 194: (8, 8), 195: (10, 5), 196: (10, 6),
    197: (10, 8), 198: (10, 10), 199: (12, 10), 200: (12, 12),
    204: (4, 4), 205: (5, 4), 206: (5, 5), 207: (6, 5), 208: (6, 6),
    210: (8, 5), 211: (8, 6), 212: (8, 8), 213: (10, 5), 214: (10, 6),
    215: (10, 8), 216: (10, 10), 217: (12, 10), 218: (12, 12),
}
ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def decode_sctx(path: Path) -> tuple[Image.Image, dict]:
    raw = path.read_bytes()
    if len(raw) < 16:
        raise ValueError(f"{path.name}: truncated SCTX")
    streaming_length = struct.unpack_from("<I", raw, 0)[0]
    streaming_end = 4 + streaming_length
    if streaming_end + 4 > len(raw):
        raise ValueError(f"{path.name}: streaming header length exceeds file size")
    streaming = raw[4:streaming_end]
    if len(streaming) < 4:
        raise ValueError(f"{path.name}: missing streaming metadata")
    header_length = struct.unpack_from("<I", streaming, 0)[0]
    pixel_meta = 4 + header_length
    if pixel_meta + 16 > len(streaming):
        raise ValueError(f"{path.name}: truncated pixel metadata")
    pixel_type, width, height, _reserved, texture_data_length = struct.unpack_from(
        "<IHHII", streaming, pixel_meta
    )
    if width < 1 or height < 1 or texture_data_length < 1:
        raise ValueError(f"{path.name}: invalid texture metadata ({width}x{height}, {texture_data_length})")
    pos = streaming_end
    metadata_length = struct.unpack_from("<I", raw, pos)[0]
    pos += 4
    metadata_end = pos + metadata_length
    if metadata_end > len(raw):
        raise ValueError(f"{path.name}: texture metadata block exceeds file size")
    stored_payload = raw[metadata_end:]
    if not stored_payload:
        raise ValueError(f"{path.name}: empty texture payload")

    # Current SCTX stores the expected decoded byte length in its header.
    # Some atlases store raw ASTC blocks; others store one Zstandard frame.
    # Always preserve/hash the stored bytes and require exact decoded length.
    source_compression = "raw"
    if stored_payload.startswith(ZSTD_MAGIC):
        decoded_payload = zstandard.ZstdDecompressor().decompress(
            stored_payload,
            max_output_size=texture_data_length,
        )
        source_compression = "zstd"
    else:
        decoded_payload = stored_payload

    if len(decoded_payload) != texture_data_length:
        raise ValueError(
            f"{path.name}: decoded texture payload length mismatch "
            f"({len(decoded_payload)} != declared {texture_data_length})"
        )

    texture_data = stored_payload
    block = ASTC_BLOCKS.get(pixel_type)
    if block:
        bw, bh = block
        expected = math.ceil(width / bw) * math.ceil(height / bh) * 16
        if expected != texture_data_length or len(decoded_payload) != expected:
            raise ValueError(
                f"{path.name}: ASTC payload size mismatch for pixel type {pixel_type} "
                f"(blocks expect {expected}, header declares {texture_data_length}, decoded {len(decoded_payload)})"
            )
        pixels = texture2ddecoder.decode_astc(decoded_payload, width, height, bw, bh)
        if len(pixels) != width * height * 4:
            raise ValueError(f"{path.name}: ASTC decoder returned {len(pixels)} bytes")
        image = Image.frombytes("RGBA", (width, height), pixels, "raw", "BGRA")
        fmt = f"ASTC_RGBA8_{bw}x{bh}"
    elif pixel_type in (70, 305, 306, 325):
        expected = width * height * 4
        if expected != texture_data_length or len(decoded_payload) != expected:
            raise ValueError(f"{path.name}: BGRA8 payload size mismatch")
        image = Image.frombytes("RGBA", (width, height), decoded_payload, "raw", "BGRA")
        fmt = "BGRA8"
    elif pixel_type in (298, 319, 320):
        expected = width * height * 4
        if expected != texture_data_length or len(decoded_payload) != expected:
            raise ValueError(f"{path.name}: RGBA8 payload size mismatch")
        image = Image.frombytes("RGBA", (width, height), decoded_payload)
        fmt = "RGBA8"
    else:
        raise ValueError(f"{path.name}: unsupported Supercell SCTX pixel type {pixel_type}")

    return image, {
        "file": path.name,
        "file_sha256": sha256(raw),
        "pixel_type": pixel_type,
        "pixel_format": fmt,
        "width": width,
        "height": height,
        "texture_data_length": texture_data_length,
        "payload_sha256": sha256(texture_data),
        "decoded_payload_sha256": sha256(decoded_payload),
        "stored_payload_bytes": len(texture_data),
        "decoded_payload_bytes": len(decoded_payload),
        "source_compression": source_compression,
    }


def load_scene(path: Path) -> dict:
    raw = path.read_bytes()
    if raw[:2] != b"SC" or struct.unpack_from("<I", raw, 2)[0] != 5:
        raise ValueError(f"{path}: parser input must be the guarded SC v6 header-normalized SC5 view")
    scene = SC5File(path)
    return {
        "path": path,
        "scene": scene,
        "raw_sha256": sha256(raw),
        "textures": [None] * len(scene.textures),
        "required_texture_indices": set(),
        "texture_report": [],
    }


def collect_export_textures(ctx: dict, export_name: str) -> dict:
    scene = ctx["scene"]
    if export_name not in scene.exports:
        return {"found": False, "shape_indexes": []}
    shape_indexes = scene.find_shapes_for_export(export_name)
    if not shape_indexes:
        return {"found": True, "shape_indexes": [], "reason": "export_has_no_shapes"}
    for shape_index in shape_indexes:
        for command in scene.shapes[shape_index].get("commands", []):
            texture_index = int(command.get("texture_index", -1))
            if 0 <= texture_index < len(scene.textures):
                ctx["required_texture_indices"].add(texture_index)
    return {
        "found": True,
        "shape_indexes": shape_indexes,
        "shape_count": len(shape_indexes),
    }


def decode_scene_textures(ctx: dict, sctx_root: Path, decoded_cache: dict[str, tuple[Image.Image, dict]]) -> None:
    scene = ctx["scene"]
    for index in sorted(ctx["required_texture_indices"]):
        reference = scene.textures[index].get("external")
        if not reference:
            continue
        relative = Path(reference)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe external texture path: {reference}")
        texture_path = sctx_root / relative
        if not texture_path.is_file():
            raise FileNotFoundError(f"Missing required official texture: {texture_path}")
        cache_key = str(texture_path)
        if cache_key not in decoded_cache:
            decoded_cache[cache_key] = decode_sctx(texture_path)
        image, detail = decoded_cache[cache_key]
        ctx["textures"][index] = image
        ctx["texture_report"].append({
            **detail,
            "texture_index": index,
            "scene_reference": reference,
            "scene_file": ctx["path"].name,
        })
        print(
            f"DECODED {ctx['path'].name}:{reference}: {detail['pixel_format']} {detail['width']}x{detail['height']}",
            flush=True,
        )


def try_render_layer(ctx: dict, export_name: str) -> tuple[tuple[Image.Image, float, float] | None, dict]:
    scene = ctx["scene"]
    if export_name not in scene.exports:
        return None, {"scene": ctx["path"].name, "found": False}
    info = scene.find_shapes_for_export(export_name)
    if not info:
        return None, {"scene": ctx["path"].name, "found": True, "shape_count": 0}
    rendered = scene.extract_sprite_with_offset(export_name, ctx["textures"])
    return rendered, {
        "scene": ctx["path"].name,
        "scene_sha256": ctx["raw_sha256"],
        "found": True,
        "shape_count": len(info),
        "rendered": rendered is not None,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene", required=True, help="Main buildings.sc parser-compatible view.")
    ap.add_argument("--aux-scene", action="append", default=[], help="Additional parser-compatible scene searched for exact base exports; repeatable.")
    ap.add_argument("--sctx-dir", required=True)
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--export", action="append", required=True)
    ap.add_argument("--base-export", action="append", required=True)
    ap.add_argument("--frame-index", type=int, action="append", default=[],
                    help="Top-level animation frame index per export; -1 selects the final frame.")
    ap.add_argument("--frame-sweep-export", action="append", default=[],
                    help="Render all top-level frames for an export into a labelled contact sheet.")
    args = ap.parse_args()
    if len(args.export) != len(args.base_export):
        ap.error("--export and --base-export must have equal counts and matching order")
    if args.frame_index and len(args.frame_index) != len(args.export):
        ap.error("--frame-index must be supplied once for each --export")

    main_ctx = load_scene(Path(args.scene))
    aux_contexts = [load_scene(Path(p)) for p in args.aux_scene]
    # Search auxiliary base scenes first, then the main building scene. Only exact name matches are accepted.
    base_contexts = aux_contexts + [main_ctx]
    overlays: dict[str, dict] = {}
    base_candidates: dict[str, list[dict]] = {}
    frame_indices = args.frame_index or [0] * len(args.export)
    frame_info = {
        export_name: main_ctx["scene"].get_export_frame_info(export_name)
        for export_name in args.export
    }
    resolved_frames = {}
    for export_name, base_name, requested_frame in zip(args.export, args.base_export, frame_indices):
        info = frame_info.get(export_name)
        frame_count = int(info.get("frame_count", 0)) if info else 0
        if requested_frame == -1:
            if frame_count <= 0:
                raise RuntimeError(f"Cannot select final frame for non-animated export {export_name}")
            selected_frame = frame_count - 1
        else:
            selected_frame = requested_frame
        if frame_count and not (0 <= selected_frame < frame_count):
            raise RuntimeError(f"Frame {selected_frame} outside {export_name} frame_count={frame_count}")
        if not frame_count and selected_frame != 0:
            raise RuntimeError(f"Cannot select frame {selected_frame}; export {export_name} has no frame table")
        resolved_frames[export_name] = selected_frame
        overlay_info = collect_export_textures(main_ctx, export_name)
        if not overlay_info.get("found") or not overlay_info.get("shape_count"):
            raise RuntimeError(f"Required building overlay export missing or empty in buildings.sc: {export_name}")
        overlays[export_name] = overlay_info
        candidates = []
        for ctx in base_contexts:
            info = collect_export_textures(ctx, base_name)
            if info.get("found"):
                candidates.append({"ctx": ctx, "info": info})
        base_candidates[export_name] = candidates

    sctx_root = Path(args.sctx_dir)
    decoded_cache: dict[str, tuple[Image.Image, dict]] = {}
    for ctx in [main_ctx] + aux_contexts:
        decode_scene_textures(ctx, sctx_root, decoded_cache)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    render_report = []
    exported_shape_map = {}
    for export_name, base_name in zip(args.export, args.base_export):
        selected_frame = resolved_frames[export_name]
        overlay = main_ctx["scene"].extract_sprite_with_offset(
            export_name, main_ctx["textures"], frame_index=selected_frame
        )
        if overlay is None:
            raise RuntimeError(f"Required overlay rendered empty: {export_name}")
        overlay_image, overlay_x, overlay_y = overlay

        rendered_base = None
        chosen_base_info = None
        candidate_reports = []
        for candidate in base_candidates[export_name]:
            layer, details = try_render_layer(candidate["ctx"], base_name)
            candidate_reports.append(details)
            if layer is not None:
                rendered_base = layer
                chosen_base_info = details
                break

        layers = []
        if rendered_base is not None:
            base_image, base_x, base_y = rendered_base
            layers.append((base_image, base_x, base_y, 0))
        layers.append((overlay_image, overlay_x, overlay_y, 0))
        combined = composite_parts(layers)
        if combined is None:
            raise RuntimeError(f"Compositing failed for {export_name}")
        result, composition_x, composition_y = combined
        out = output_dir / f"{export_name}.png"
        result.save(out, format="PNG", optimize=True)

        with Image.open(out) as check:
            check.verify()
        with Image.open(out) as check:
            if check.format != "PNG" or check.width < 1 or check.height < 1:
                raise RuntimeError(f"Invalid rendered PNG: {export_name}")
            tiny = check.width < 40 or check.height < 40
            status = "PARTIAL" if rendered_base is not None and not tiny else "UNRESOLVED"
            render_report.append({
                "export_name": export_name,
                "base_export_name": base_name,
                "requested_frame_index": next(
                    requested for name, requested in zip(args.export, frame_indices)
                    if name == export_name
                ),
                "selected_frame_index": selected_frame,
                "frame_info": frame_info.get(export_name),
                "base_export_resolved": rendered_base is not None,
                "base_scene": chosen_base_info.get("scene") if chosen_base_info else None,
                "base_scene_sha256": chosen_base_info.get("scene_sha256") if chosen_base_info else None,
                "base_candidate_checks": candidate_reports,
                "composition_order": ([base_name] if rendered_base is not None else []) + [export_name],
                "composition_origin": {"x": composition_x, "y": composition_y},
                "image": out.name,
                "width": check.width,
                "height": check.height,
                "bytes": out.stat().st_size,
                "sha256": sha256(out.read_bytes()),
                "base_shape_count": chosen_base_info.get("shape_count", 0) if chosen_base_info else 0,
                "overlay_shape_count": overlays[export_name]["shape_count"],
                "dimension_check": "SUSPICIOUS_TINY_EXPORT" if tiny else "VALID_DIMENSIONS",
                "status": status,
                "verification_note": (
                    "Exact base export located in an official scene and composed at scene offsets. Visual comparison to live client is still pending."
                    if rendered_base is not None and not tiny
                    else "No renderable exact base export was found in the inspected official scenes, or output is suspiciously tiny; this is diagnostic evidence, not a verified full building image."
                ),
            })
        print(
            f"RENDERED {export_name} + {base_name}: {render_report[-1]['width']}x{render_report[-1]['height']} "
            f"[base scene={render_report[-1]['base_scene']}, status={status}]",
            flush=True,
        )

    # Diagnostic frame sweeps reveal the actual steady-state frame of animated
    # MovieClips. The contact sheets are evidence only; they do not automatically
    # replace the CSV's default ExportName image.
    frame_sweep_reports = []
    diagnostics_dir = output_dir / "diagnostics"
    diagnostics_dir.mkdir(parents=True, exist_ok=True)
    for export_name in args.frame_sweep_export:
        if export_name not in main_ctx["scene"].exports:
            raise RuntimeError(f"Frame-sweep export missing from main scene: {export_name}")
        info = main_ctx["scene"].get_export_frame_info(export_name)
        frame_count = int(info.get("frame_count", 0)) if info else 0
        if frame_count < 1:
            raise RuntimeError(f"Frame-sweep export has no animation frame table: {export_name}")
        base_name = next(
            (base for overlay, base in zip(args.export, args.base_export) if overlay == export_name),
            None,
        )
        if base_name is None:
            raise RuntimeError(f"Frame-sweep export has no paired official base: {export_name}")
        base_layer = None
        for candidate in base_candidates[export_name]:
            layer, _details = try_render_layer(candidate["ctx"], base_name)
            if layer is not None:
                base_layer = layer
                break
        if base_layer is None:
            raise RuntimeError(f"Exact base export could not be rendered for frame sweep: {base_name}")
        base_image, base_x, base_y = base_layer

        cell_w, cell_h = 128, 152
        columns = 8
        rows = math.ceil(frame_count / columns)
        sheet = Image.new("RGBA", (columns * cell_w, rows * cell_h), (28, 32, 40, 255))
        draw = ImageDraw.Draw(sheet)
        frame_rows = []
        for frame_idx in range(frame_count):
            layer = main_ctx["scene"].extract_sprite_with_offset(
                export_name, main_ctx["textures"], frame_index=frame_idx
            )
            if layer is None:
                frame_rows.append({
                    "frame_index": frame_idx,
                    "rendered": False,
                    "status": "EMPTY_FRAME",
                })
                continue
            overlay_image, overlay_x, overlay_y = layer
            combined = composite_parts([
                (base_image, base_x, base_y, 0),
                (overlay_image, overlay_x, overlay_y, 0),
            ])
            if combined is None:
                raise RuntimeError(f"Frame composition failed: {export_name} frame {frame_idx}")
            image, origin_x, origin_y = combined
            alpha_bbox = image.getchannel("A").getbbox()
            resized = image.copy()
            resized.thumbnail((cell_w - 12, cell_h - 32), Image.Resampling.LANCZOS)
            cell_x = (frame_idx % columns) * cell_w
            cell_y = (frame_idx // columns) * cell_h
            px = cell_x + (cell_w - resized.width) // 2
            py = cell_y + 4 + (cell_h - 32 - resized.height) // 2
            sheet.alpha_composite(resized, (px, py))
            draw.text((cell_x + 8, cell_y + cell_h - 22), f"Frame {frame_idx}", fill=(245, 245, 245, 255))
            frame_rows.append({
                "frame_index": frame_idx,
                "rendered": True,
                "width": image.width,
                "height": image.height,
                "alpha_bounds": list(alpha_bbox) if alpha_bbox else None,
                "bytes": len(image.tobytes()),
                "sha256": sha256(image.tobytes()),
            })
        contact_path = diagnostics_dir / f"{export_name}_frame_contact_sheet.png"
        sheet.save(contact_path, format="PNG", optimize=True)
        frame_sweep_reports.append({
            "export_name": export_name,
            "base_export_name": base_name,
            "frame_count": frame_count,
            "frame_labels": info.get("frame_labels", []) if info else [],
            "contact_sheet": str(contact_path.relative_to(output_dir)),
            "contact_sheet_sha256": sha256(contact_path.read_bytes()),
            "frames": frame_rows,
            "status": "PARTIAL",
            "note": "Contact sheet is a diagnostic sampling of official MovieClip frames; selection of the actual gameplay idle frame requires checking CSV animation state mapping.",
        })
        print(f"FRAME SWEEP {export_name}: {frame_count} frames -> {contact_path}", flush=True)

    all_reports = [row for ctx in [main_ctx] + aux_contexts for row in ctx["texture_report"]]
    report = {
        "schema_version": 2,
        "source_scene": main_ctx["path"].name,
        "source_scene_sha256": main_ctx["raw_sha256"],
        "auxiliary_scenes": [
            {"scene": ctx["path"].name, "scene_sha256": ctx["raw_sha256"]}
            for ctx in aux_contexts
        ],
        "scene_parser_version": "SC5 parser with guarded SC v6 header compatibility views",
        "exports": {
            export_name: {
                "overlay": overlays[export_name],
                "base_export_name": base_name,
                "base_candidate_scenes": [row["ctx"]["path"].name for row in base_candidates[export_name]],
            }
            for export_name, base_name in zip(args.export, args.base_export)
        },
        "textures_decoded": all_reports,
        "renders": render_report,
        "frame_sweeps": frame_sweep_reports,
        "status": "PARTIAL" if render_report else "UNRESOLVED",
        "limitations": [
            "BuildingLevel and export names are sourced from official logic/buildings.csv.",
            "Exact ExportNameBase lookup is performed only in the inspected official scene files; similar names are never substituted.",
            "A renderable base plus overlay is not proof of pixel-perfect equivalence with an installed client; visual comparison remains required.",
            "SCTX textures are decoded using their declared pixel format and exact payload byte length.",
        ],
    }
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"textures_decoded": len(all_reports), "renders": render_report}, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
