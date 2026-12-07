#!/usr/bin/env python3
"""Build a provenance-first per-level building visual audit from Supercell CSV and asset manifests."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone

from PIL import Image


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def parse_buildings(path: Path) -> dict[int, dict]:
    """Read Supercell's sparse CSV continuation rows using BuildingLevel only."""
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if len(rows) < 3:
        raise ValueError("logic/buildings.csv does not contain header, type row and data rows")

    headers = [value.strip() for value in rows[0]]
    if "GlobalID" not in headers or "Name" not in headers or "BuildingLevel" not in headers:
        raise ValueError("logic/buildings.csv must contain Name, GlobalID and BuildingLevel columns")

    records: dict[int, dict] = {}
    current: dict | None = None
    state: dict[str, str] = {}

    for row_number, raw_row in enumerate(rows[2:], start=3):
        values = {
            headers[index]: raw_row[index].strip()
            for index in range(min(len(headers), len(raw_row)))
            if headers[index] and raw_row[index].strip() not in {"", "-", "NULL", "null"}
        }

        new_id = values.get("GlobalID")
        new_name = values.get("Name")
        if new_id and new_name:
            try:
                data_id = int(new_id)
            except ValueError:
                current = None
                state = {}
                continue
            current = records.setdefault(
                data_id,
                {
                    "data_id": data_id,
                    "name": new_name,
                    "level_field": "BuildingLevel",
                    "source_file": "logic/buildings.csv",
                    "levels": {},
                },
            )
            current["name"] = new_name
            state = {}

        if current is None:
            continue

        state.update(values)
        level_text = state.get("BuildingLevel")
        if not level_text:
            continue
        try:
            level = int(level_text)
        except ValueError:
            continue

        level_record = {
            key: value
            for key, value in state.items()
            if key not in {"Name", "GlobalID"}
        }
        level_record.update(
            {
                "level": level,
                "level_field": "BuildingLevel",
                "source_row": row_number,
            }
        )
        current["levels"][level] = level_record

    for record in records.values():
        record["levels"] = [record["levels"][key] for key in sorted(record["levels"])]
        record["max_level_in_snapshot"] = max(
            (row["level"] for row in record["levels"]), default=None
        )
    return records


def read_downloaded(download_manifest: Path) -> dict[str, dict]:
    rows = read_csv(download_manifest)
    return {row["embedded_path"]: row for row in rows if row.get("embedded_path")}


def safe_file(root: Path, relative: str) -> Path:
    path = PurePosixPath(relative)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise ValueError(f"Unsafe output path: {relative}")
    return root.joinpath(*path.parts)


def is_valid_png(path: Path) -> tuple[bool, int | None, int | None]:
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            return image.format == "PNG", image.width, image.height
    except Exception:
        return False, None, None


def normalized(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fingerprint-json", required=True)
    parser.add_argument("--asset-index", required=True)
    parser.add_argument("--download-manifest", required=True)
    parser.add_argument("--buildings-csv", required=True)
    parser.add_argument("--particle-effects-csv", required=True)
    parser.add_argument("--exports-list", required=True)
    parser.add_argument("--scene-compat-report", required=True)
    parser.add_argument("--texture-decode-report", required=True)
    parser.add_argument("--raw-root", required=True)
    parser.add_argument("--renders-dir", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--entity-id", type=int, required=True)
    parser.add_argument("--sample-level", type=int, action="append", default=[])
    args = parser.parse_args()

    fingerprint = read_json(Path(args.fingerprint_json))
    index_rows = read_csv(Path(args.asset_index))
    downloaded = read_downloaded(Path(args.download_manifest))
    entities = parse_buildings(Path(args.buildings_csv))
    particle_rows = read_csv(Path(args.particle_effects_csv))
    particle_lookup: dict[str, list[dict]] = {}
    for particle in particle_rows:
        for field in ("Name", "Emitter"):
            value = particle.get(field, "").strip()
            if value:
                particle_lookup.setdefault(value.casefold(), []).append(particle)
    entity = entities.get(args.entity_id)
    if entity is None:
        raise RuntimeError(f"Building GlobalID {args.entity_id} not found in official logic/buildings.csv")

    fingerprint_sha = str(fingerprint.get("sha", "")).lower()
    if not re.fullmatch(r"[0-9a-f]{40}", fingerprint_sha):
        raise RuntimeError("fingerprint.json has no valid SHA field")
    if str(fingerprint.get("version", "")) == "":
        raise RuntimeError("fingerprint.json is missing game version")

    exports = {
        line.strip().split("  (id=", 1)[0]
        for line in Path(args.exports_list).read_text(encoding="utf-8").splitlines()
        if "  (id=" in line
    }
    scene_compatibility = read_json(Path(args.scene_compat_report))
    texture_decode_report = read_json(Path(args.texture_decode_report))

    raw_root = Path(args.raw_root)
    renders_dir = Path(args.renders_dir)
    index_by_path = {row["embedded_path"]: row for row in index_rows if row.get("embedded_path")}
    requested_levels = args.sample_level or [
        1,
        max(1, (entity["max_level_in_snapshot"] + 1) // 2),
        entity["max_level_in_snapshot"],
    ]
    requested_levels = sorted(set(requested_levels))

    selected = []
    for level in requested_levels:
        record = next((row for row in entity["levels"] if row["level"] == level), None)
        if record is None:
            selected.append(
                {
                    "level": level,
                    "level_field": "BuildingLevel",
                    "status": "NOT_AVAILABLE",
                    "reason": "No row for this BuildingLevel in the selected fingerprint snapshot.",
                }
            )
            continue

        scene_path = record.get("SWF", "")
        export_name = record.get("ExportName", "")
        source = index_by_path.get(scene_path)
        download = downloaded.get(scene_path)
        scene_file = safe_file(raw_root, scene_path) if scene_path else None
        scene_download_valid = bool(
            source
            and download
            and download.get("verified_sha1") == source.get("expected_sha1")
            and scene_file
            and scene_file.is_file()
        )
        render_record = next(
            (
                row for row in texture_decode_report.get("renders", [])
                if row.get("export_name") == export_name
            ),
            {},
        )
        base_export_resolved = render_record.get("base_export_resolved") is True
        rendered_path = renders_dir / f"{export_name}.png" if export_name else None
        png_valid, width, height = (
            is_valid_png(rendered_path)
            if rendered_path and rendered_path.is_file()
            else (False, None, None)
        )
        export_exists = bool(export_name and export_name in exports)

        tiny_render = bool(png_valid and (width < 40 or height < 40))
        effects = {
            key: value
            for key, value in record.items()
            if value and ("Effect" in key or "Animation" in key)
        }
        linked_particles = []
        for field_name, effect_name in effects.items():
            for particle in particle_lookup.get(effect_name.casefold(), []):
                linked_particles.append({
                    "building_field": field_name,
                    "referenced_name": effect_name,
                    "particle_name": particle.get("Name"),
                    "emitter": particle.get("Emitter"),
                    "global_id": particle.get("GlobalID"),
                    "match_type": "EXACT_NAME_OR_EMITTER",
                })
        linked_particles = list({
            (row["building_field"], row["particle_name"], row["emitter"], row["global_id"]): row
            for row in linked_particles
        }.values())
        selected.append(
            {
                "level": level,
                "level_field": "BuildingLevel",
                "source_row": record.get("source_row"),
                "visual_level": record.get("VisualLevel"),
                "export_name": export_name,
                "base_export_name": record.get("ExportNameBase"),
                "scene_path": scene_path,
                "scene_expected_sha1": source.get("expected_sha1") if source else None,
                "scene_download_sha1": download.get("verified_sha1") if download else None,
                "scene_download_verified": scene_download_valid,
                "scene_payload_sha256": download.get("payload_sha256") if download else None,
                "export_in_scene": export_exists,
                "render_image": (
                    str(rendered_path.relative_to(Path(args.output).parent))
                    if rendered_path and png_valid
                    else None
                ),
                "render_valid_png": png_valid,
                "render_width": width,
                "render_height": height,
                "render_dimension_check": "SUSPICIOUS_TINY_EXPORT" if tiny_render else ("VALID_DIMENSIONS" if png_valid else "NO_RENDER"),
                "base_export_resolved": base_export_resolved,
                "base_export_status": render_record.get("base_export_status", "UNRESOLVED_NOT_REPORTED"),
                "effect_and_animation_fields": effects,
                "exact_particle_effect_matches": linked_particles,
                "verification": {
                    "source_mapping": "VERIFIED" if scene_path and export_name and record.get("BuildingLevel") else "UNRESOLVED",
                    "download_integrity": "VERIFIED" if scene_download_valid else "UNRESOLVED",
                    "scene_export": "VERIFIED" if export_exists else "UNRESOLVED",
                    "base_export": "PARTIAL" if base_export_resolved else "UNRESOLVED",
                    "render_output": "UNRESOLVED" if (not png_valid or tiny_render or not base_export_resolved) else "PARTIAL",
                    "visual_comparison_to_live_client": "NOT_CHECKED",
                },
                "status": (
                    "PARTIAL"
                    if scene_download_valid and export_exists and png_valid and not tiny_render and base_export_resolved
                    else "UNRESOLVED"
                ),
            }
        )

    models = [
        row
        for row in index_rows
        if row.get("resource_type") == "3d_model"
        and any(
            token in normalized(row.get("embedded_path", ""))
            for token in (normalized(entity["name"]), str(args.entity_id))
        )
    ]

    # Effects are retained exactly as CSV references. No fire is inferred from
    # an effect's display name; a separate verified VFX link is required.
    effect_fields = sorted(
        {
            f"{key}={value}"
            for row in entity["levels"]
            for key, value in row.items()
            if value and ("Effect" in key or "Animation" in key)
        }
    )
    exact_particle_matches = [
        particle
        for row in selected
        for particle in row.get("exact_particle_effect_matches", [])
    ]
    fire_candidates = [
        {
            "building_field": particle["building_field"],
            "particle_name": particle["particle_name"],
            "emitter": particle["emitter"],
            "global_id": particle["global_id"],
        }
        for particle in exact_particle_matches
        if re.search(
            r"fire|flame|burn|smoke|spark|ember",
            " ".join(str(particle.get(key) or "") for key in ("particle_name", "emitter")),
            re.I,
        )
    ]

    # The snapshot contains the full indexed GLB inventory. An absent name match
    # is not proof no shared/indirect model is used, so unresolved is safer.
    model_status = "PARTIAL" if models else "UNRESOLVED"
    report = {
        "schema_version": 1,
        "source": "Supercell official Clash of Clans CDN fingerprint + official logic/buildings.csv",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "game_version": fingerprint["version"],
        "fingerprint_sha1": fingerprint_sha,
        "entity": {
            "id": entity["data_id"],
            "name": entity["name"],
            "level_field": "BuildingLevel",
            "max_level_in_snapshot": entity["max_level_in_snapshot"],
            "source_file": entity["source_file"],
            "levels_in_snapshot": len(entity["levels"]),
            "snapshot_level_rows": [
                {
                    "level": row["level"],
                    "source_row": row["source_row"],
                    "export_name": row.get("ExportName"),
                    "base_export_name": row.get("ExportNameBase"),
                    "scene_path": row.get("SWF"),
                }
                for row in entity["levels"]
            ],
        },
        "test_levels": selected,
        "visual_assets": {
            "scene_source": entity["levels"][0].get("SWF") if entity["levels"] else None,
            "scene_parser_compatibility": scene_compatibility,
            "sctx_decode_report": texture_decode_report,
            "downloaded_scene_path": (
                entity["levels"][0].get("SWF")
                if entity["levels"] and entity["levels"][0].get("SWF") in downloaded
                else None
            ),
            "glb_candidates": models,
            "three_d_model_status": model_status,
        },
        "effects": {
            "source_fields": effect_fields,
            "possible_fire_related_names_only": fire_candidates,
            "exact_particle_effect_matches": exact_particle_matches,
            "fire_effect_status": "PARTIAL" if fire_candidates else "UNRESOLVED",
            "note": "Only exact Name/Emitter references from official csv/particle_effects_3d.csv are linked; no visual fire effect is claimed until the corresponding scene/particle system is decoded.",
        },
        "quality_status": (
            "PARTIAL"
            if selected and all(row.get("status") in {"PARTIAL", "NOT_AVAILABLE"} for row in selected)
            else "UNRESOLVED"
        ),
        "limitations": [
            "Rendered PNG validity and export-name presence do not prove pixel-for-pixel identity with an installed game client.",
            "VisualLevel, when present, is recorded separately and is never substituted for BuildingLevel.",
            "No GLB is assigned to a building unless an explicit source mapping is found.",
            "A generic DestroyEffect name does not prove the building has a fire animation.",
            "Very small rendered exports are retained for evidence but marked UNRESOLVED as building artwork until their role is established.",
            "A missing ExportNameBase is not replaced by a similarly named export; the complete building image stays UNRESOLVED until the exact base asset is located."
        ],
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "entity_id": args.entity_id,
                "name": entity["name"],
                "levels": entity["max_level_in_snapshot"],
                "selected_levels": requested_levels,
                "rendered_levels": sum(1 for row in selected if row.get("render_valid_png")),
                "glb_candidates": len(models),
                "fire_related_references": len(fire_candidates),
                "status": report["quality_status"],
                "output": str(output),
            },
            ensure_ascii=False,
            indent=2,
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
