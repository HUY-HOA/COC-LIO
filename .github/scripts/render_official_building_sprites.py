#!/usr/bin/env python3
"""Decode current Supercell SCTX ASTC payloads and render exact named sprites from an SC scene."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

import texture2ddecoder
import zstandard
from PIL import Image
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
    streaming_start = 4
    streaming_end = streaming_start + streaming_length
    if streaming_end + 4 > len(raw):
        raise ValueError(f"{path.name}: streaming header length exceeds file size")

    streaming = raw[streaming_start:streaming_end]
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
    pos = metadata_end

    texture_data = raw[pos:pos + texture_data_length]
    if len(texture_data) != texture_data_length:
        raise ValueError(
            f"{path.name}: texture payload truncated ({len(texture_data)} != {texture_data_length})"
        )

    decoded_payload = texture_data
    source_compression = "raw"
    block = ASTC_BLOCKS.get(pixel_type)
    if block:
        block_w, block_h = block
        expected = math.ceil(width / block_w) * math.ceil(height / block_h) * 16
        if len(decoded_payload) != expected:
            if decoded_payload.startswith(ZSTD_MAGIC):
                decoded_payload = zstandard.ZstdDecompressor().decompress(
                    decoded_payload, max_output_size=expected
                )
                source_compression = "zstd"
            if len(decoded_payload) != expected:
                raise ValueError(
                    f"{path.name}: ASTC payload size mismatch for pixel type {pixel_type}: "
                    f"expected {expected}, got {len(decoded_payload)}"
                )
        pixels = texture2ddecoder.decode_astc(
            decoded_payload, width, height, block_w, block_h
        )
        if len(pixels) != width * height * 4:
            raise ValueError(f"{path.name}: ASTC decoder returned {len(pixels)} bytes")
        image = Image.frombytes("RGBA", (width, height), pixels, "raw", "BGRA")
        fmt = f"ASTC_RGBA8_{block_w}x{block_h}"
    elif pixel_type in (70, 305, 306, 325):
        expected = width * height * 4
        if len(decoded_payload) != expected:
            if decoded_payload.startswith(ZSTD_MAGIC):
                decoded_payload = zstandard.ZstdDecompressor().decompress(
                    decoded_payload, max_output_size=expected
                )
                source_compression = "zstd"
        if len(decoded_payload) != expected:
            raise ValueError(f"{path.name}: BGRA8 payload size mismatch")
        image = Image.frombytes("RGBA", (width, height), decoded_payload, "raw", "BGRA")
        fmt = "BGRA8"
    elif pixel_type in (298, 319, 320):
        expected = width * height * 4
        if len(decoded_payload) != expected:
            if decoded_payload.startswith(ZSTD_MAGIC):
                decoded_payload = zstandard.ZstdDecompressor().decompress(
                    decoded_payload, max_output_size=expected
                )
                source_compression = "zstd"
        if len(decoded_payload) != expected:
            raise ValueError(f"{path.name}: RGBA8 payload size mismatch")
        image = Image.frombytes("RGBA", (width, height), decoded_payload)
        fmt = "RGBA8"
    else:
        raise ValueError(f"{path.name}: unsupported Supercell SCTX pixel type {pixel_type}")

    details = {
        "file": path.name,
        "file_sha256": sha256(raw),
        "pixel_type": pixel_type,
        "pixel_format": fmt,
        "width": width,
        "height": height,
        "texture_data_length": texture_data_length,
        "payload_sha256": sha256(texture_data),
        "decoded_payload_bytes": len(decoded_payload),
        "source_compression": source_compression,
    }
    return image, details


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene", required=True)
    ap.add_argument("--sctx-dir", required=True)
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--export", action="append", required=True,
                    help="Building overlay ExportName from logic/buildings.csv; repeatable")
    ap.add_argument("--base-export", action="append", required=True,
                    help="Matching ExportNameBase from the same BuildingLevel row; repeatable in the same order")
    args = ap.parse_args()
    if len(args.export) != len(args.base_export):
        ap.error("--export and --base-export must have equal counts and matching order")

    scene = Path(args.scene)
    scene_bytes = scene.read_bytes()
    if scene_bytes[:2] != b"SC" or struct.unpack_from("<I", scene_bytes, 2)[0] != 5:
        raise ValueError("Parser input must be the guarded SC v6 header-normalized SC5 view.")
    sc = SC5File(scene)

    exports = {}
    required_texture_indices: set[int] = set()
    layers_by_building = {}
    for export_name, base_export_name in zip(args.export, args.base_export):
        base_available = base_export_name in sc.exports
        for layer_name in (base_export_name, export_name):
            if layer_name not in sc.exports:
                if layer_name == base_export_name:
                    exports[layer_name] = {
                        "shape_indexes": [],
                        "shape_count": 0,
                        "available": False,
                        "status": "UNRESOLVED",
                    }
                    continue
                raise RuntimeError(f"Required overlay export missing from verified scene: {layer_name}")
            shape_indexes = sc.find_shapes_for_export(layer_name)
            if not shape_indexes:
                if layer_name == base_export_name:
                    base_available = False
                    exports[layer_name] = {
                        "shape_indexes": [],
                        "shape_count": 0,
                        "available": True,
                        "status": "UNRESOLVED",
                    }
                    continue
                raise RuntimeError(f"Export has no visible shapes: {layer_name}")
            exports[layer_name] = {
                "shape_indexes": shape_indexes,
                "shape_count": len(shape_indexes),
                "available": True,
                "status": "PARTIAL",
            }
            for shape_index in shape_indexes:
                for command in sc.shapes[shape_index].get("commands", []):
                    texture_index = int(command.get("texture_index", -1))
                    if 0 <= texture_index < len(sc.textures):
                        required_texture_indices.add(texture_index)
        layers_by_building[export_name] = {
            "overlay": export_name,
            "base": base_export_name,
            "base_available_in_scene": base_available,
        }

    texture_images: list[Image.Image | None] = [None] * len(sc.textures)
    texture_report = []
    sctx_root = Path(args.sctx_dir)
    for index in sorted(required_texture_indices):
        reference = sc.textures[index].get("external")
        if not reference:
            continue
        relative = Path(reference)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe external texture path: {reference}")
        texture_path = sctx_root / relative
        if not texture_path.is_file():
            raise FileNotFoundError(f"Missing required official texture for texture index {index}: {texture_path}")
        image, detail = decode_sctx(texture_path)
        texture_images[index] = image
        detail["texture_index"] = index
        detail["scene_reference"] = reference
        texture_report.append(detail)
        print(
            f"DECODED {reference}: {detail['pixel_format']} {detail['width']}x{detail['height']}",
            flush=True,
        )

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    render_report = []
    for export_name, base_export_name in zip(args.export, args.base_export):
        out = output_dir / f"{export_name}.png"
        layers = []
        base_available = base_export_name in sc.exports and bool(exports[base_export_name].get("shape_count"))
        if base_available:
            layer = sc.extract_sprite_with_offset(base_export_name, texture_images)
            if layer is None:
                base_available = False
        else:
            layer = None
        if layer is not None:
            layer_image, x_offset, y_offset = layer
            layers.append((layer_image, x_offset, y_offset, 0))

        overlay_layer = sc.extract_sprite_with_offset(export_name, texture_images)
        if overlay_layer is None:
            raise RuntimeError(
                f"Renderer returned no image for required overlay {export_name}"
            )
        overlay_image, overlay_x, overlay_y = overlay_layer
        layers.append((overlay_image, overlay_x, overlay_y, 0))
        combined = composite_parts(layers)
        if combined is None:
            raise RuntimeError(f"Base + overlay composition returned no image for {export_name}")
        result, composition_x, composition_y = combined
        result.save(out, format="PNG", optimize=True)
        with Image.open(out) as check:
            check.verify()
        with Image.open(out) as check:
            if check.format != "PNG" or check.width < 1 or check.height < 1:
                raise RuntimeError(f"Invalid rendered PNG for {export_name}")
            render_report.append(
                {
                    "export_name": export_name,
                    "base_export_name": base_export_name,
                    "base_export_resolved": base_available,
                    "base_export_status": "VERIFIED_IN_SCENE" if base_available else "UNRESOLVED_NOT_FOUND_IN_SCENE",
                    "composition_order": ([base_export_name] if base_available else []) + [export_name],
                    "composition_origin": {"x": composition_x, "y": composition_y},
                    "image": out.name,
                    "width": check.width,
                    "height": check.height,
                    "bytes": out.stat().st_size,
                    "sha256": sha256(out.read_bytes()),
                    "base_shape_count": exports[base_export_name]["shape_count"],
                    "overlay_shape_count": exports[export_name]["shape_count"],
                    "status": "PARTIAL" if base_available else "UNRESOLVED",
                    "verification_note": (
                        "Base and overlay are composed at scene-provided offsets; source SHA-1 is verified, but pixel-accurate comparison to the live client is not yet done."
                        if base_available
                        else "Base ExportNameBase is absent from this scene; the overlay-only image is diagnostic evidence, not a complete building image."
                    ),
                }
            )
        print(
            f"RENDERED {export_name} + {base_export_name}: {render_report[-1]['width']}x{render_report[-1]['height']}",
            flush=True,
        )

    report = {
        "schema_version": 1,
        "source_scene": scene.name,
        "source_scene_sha256": sha256(scene_bytes),
        "scene_parser_version": "SC5 parser with guarded v6 header compatibility view",
        "exports": exports,
        "textures_decoded": texture_report,
        "renders": render_report,
        "status": "PARTIAL" if render_report else "UNRESOLVED",
        "limitations": [
            "BuildingLevel and ExportName are sourced separately from official logic/buildings.csv.",
            "PNG decoding success does not prove pixel-perfect equivalence with a live game client.",
            "The .sctx payloads in this sample are raw ASTC blocks; they are not Zstandard frames.",
        ],
    }
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"textures_decoded": len(texture_report), "renders": render_report}, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
