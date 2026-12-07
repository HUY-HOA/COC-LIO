#!/usr/bin/env python3
"""Build a complete provenance-first skin/3D/animation reference from official Supercell CSVs."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


MEDIA_FIELDS = {
    "Geometry": "geometry",
    "Texture": "albedo",
    "NormalMap": "normal",
    "MaterialMap": "material",
    "EmissionMap": "emission",
    "Icon": "skin_icon",
}
ENTITY_TABLES = (
    ("heroes", "heroes.csv"),
    ("characters", "characters.csv"),
    ("pets", "pets.csv"),
    ("guardians", "guardians.csv"),
    ("capital_characters", "capital_characters.csv"),
)


def read_csv(path: Path) -> list[list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.reader(stream))


def read_sparse_records(path: Path, identity_field: str = "Name") -> list[dict]:
    rows = read_csv(path)
    if len(rows) < 3:
        raise ValueError(f"{path.name}: expected header, type row, and data rows")
    headers = [value.strip() for value in rows[0]]
    records: list[dict] = []
    current: dict | None = None
    for row_number, raw in enumerate(rows[2:], start=3):
        values = {
            headers[index]: raw[index].strip()
            for index in range(min(len(headers), len(raw)))
            if headers[index] and raw[index].strip() not in {"", "-", "NULL", "null"}
        }
        identity = values.get(identity_field)
        if identity:
            current = dict(values)
            current["_source_row"] = row_number
            records.append(current)
        elif current is not None:
            current.update(values)
    return records


def read_animation_groups(path: Path) -> dict[str, list[dict]]:
    rows = read_csv(path)
    groups: dict[str, list[dict]] = {}
    index = 0
    while index < len(rows):
        row = [value.strip() for value in rows[index]]
        nonempty = [value for value in row if value]
        if (
            row
            and len(nonempty) == 1
            and row[0]
            and index + 2 < len(rows)
            and "SCW" in [value.strip() for value in rows[index + 1]]
        ):
            group_name = row[0]
            headers = [value.strip() for value in rows[index + 1]]
            clips: list[dict] = []
            cursor = index + 3  # skip this group's column-type row
            while cursor < len(rows):
                raw = [value.strip() for value in rows[cursor]]
                row_values = [value for value in raw if value]
                # A new one-cell section heading starts the next group.
                if raw and len(row_values) == 1 and raw[0]:
                    break
                values = {
                    headers[column]: raw[column]
                    for column in range(min(len(headers), len(raw)))
                    if headers[column] and raw[column]
                }
                if values.get("SCW"):
                    values["_source_row"] = cursor + 1
                    clips.append(values)
                cursor += 1
            groups[group_name] = clips
            index = cursor
            continue
        index += 1
    return groups


def read_index(path: Path) -> dict[str, dict]:
    rows = read_csv(path)
    if len(rows) < 2:
        raise ValueError("asset-index.csv is empty")
    headers = [value.strip() for value in rows[0]]
    candidates: dict[str, list[dict]] = {}
    for row in rows[1:]:
        record = {
            headers[index]: row[index].strip() if index < len(row) else ""
            for index in range(len(headers))
        }
        key = record.get("embedded_path", "")
        if key:
            candidates.setdefault(key, []).append(record)
    # A single CDN fingerprint can contain a direct path and an attachment
    # wrapper that unpack to the same embedded path. Preserve the collision in
    # source data, but prefer the direct path as the canonical lookup record.
    result = {}
    for key, records in candidates.items():
        result[key] = sorted(
            records,
            key=lambda record: (
                record.get("remote_path") != key,
                str(record.get("remote_path", "")).endswith(".scattachment"),
                record.get("remote_path", ""),
            ),
        )[0]
    return result


def read_downloads(path: Path) -> dict[str, dict]:
    if not path.is_file():
        return {}
    rows = read_csv(path)
    if len(rows) < 2:
        return {}
    headers = [value.strip() for value in rows[0]]
    result = {}
    for row in rows[1:]:
        record = {
            headers[index]: row[index].strip() if index < len(row) else ""
            for index in range(len(headers))
        }
        key = record.get("embedded_path", "")
        if key:
            result[key] = record
    return result


def entity_indexes(config_dir: Path) -> dict[str, dict[str, list[dict]]]:
    result: dict[str, dict[str, list[dict]]] = {}
    for table, filename in ENTITY_TABLES:
        path = config_dir / "logic" / filename
        records = read_sparse_records(path)
        by_name: dict[str, list[dict]] = {}
        for record in records:
            name = record.get("Name", "").strip()
            if name:
                by_name.setdefault(name.casefold(), []).append(record)
        result[table] = by_name
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-dir", required=True)
    parser.add_argument("--asset-index", required=True)
    parser.add_argument("--download-manifest", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--expected-game-version", default="19.32.5")
    parser.add_argument("--fingerprint", required=True)
    args = parser.parse_args()

    config = Path(args.config_dir)
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    index = read_index(Path(args.asset_index))
    downloads = read_downloads(Path(args.download_manifest))
    skins = read_sparse_records(config / "logic" / "skins.csv")
    groups = read_animation_groups(config / "csv" / "animations.csv")
    entity_tables = entity_indexes(config)

    if not skins:
        raise RuntimeError("Official skins.csv returned no skin records.")

    media_path_count = Counter()
    animation_path_count = Counter()
    missing_paths: list[dict] = []
    asset_reference_rows: dict[str, dict] = {}

    def add_asset_reference(path: str, role: str, owner: dict) -> dict:
        index_record = index.get(path)
        download_record = downloads.get(path)
        sha_expected = (index_record or {}).get("expected_sha1", "").lower()
        sha_download_expected = (download_record or {}).get("expected_sha1", "").lower()
        sha_download_verified = (download_record or {}).get("verified_sha1", "").lower()
        downloaded_verified = bool(
            download_record
            and sha_expected
            and sha_expected == sha_download_expected == sha_download_verified
        )
        record = {
            "path": path,
            "role": role,
            "in_fingerprint": index_record is not None,
            "expected_sha1": sha_expected or None,
            "resource_type": (index_record or {}).get("resource_type") or None,
            "defer": (index_record or {}).get("defer") or None,
            "downloaded": download_record is not None,
            "download_sha1_verified": downloaded_verified,
            "payload_sha256": (download_record or {}).get("payload_sha256") or None,
            "saved_path": (download_record or {}).get("saved_path") or None,
        }
        if not index_record:
            missing_paths.append({"path": path, "role": role, "owner": owner})
        if path not in asset_reference_rows:
            asset_reference_rows[path] = {
                "path": path,
                "in_fingerprint": index_record is not None,
                "expected_sha1": sha_expected or None,
                "resource_type": (index_record or {}).get("resource_type") or None,
                "defer": (index_record or {}).get("defer") or None,
                "downloaded": download_record is not None,
                "download_sha1_verified": downloaded_verified,
                "payload_sha256": (download_record or {}).get("payload_sha256") or None,
                "saved_path": (download_record or {}).get("saved_path") or None,
                "roles": [],
            }
        if role not in asset_reference_rows[path]["roles"]:
            asset_reference_rows[path]["roles"].append(role)
        return record

    skin_entries = []
    missing_animation_groups = []
    for skin in skins:
        name = skin.get("Name", "").strip()
        skin_id = skin.get("GlobalID", "").strip()
        character = skin.get("Character", "").strip() or None
        owner = {"skin_name": name, "global_id": skin_id or None}

        media_refs = []
        for field, role in MEDIA_FIELDS.items():
            path = skin.get(field, "").strip()
            if path:
                reference = add_asset_reference(path, role, owner)
                media_refs.append({"source_field": field, **reference})
                media_path_count[role] += 1

        animation_groups = []
        for source_field in ("Animation", "AltAnimation"):
            group_name = skin.get(source_field, "").strip()
            if not group_name:
                continue
            clips = groups.get(group_name)
            if clips is None:
                missing_animation_groups.append({
                    "skin_name": name,
                    "global_id": skin_id or None,
                    "source_field": source_field,
                    "group": group_name,
                })
                clips = []
            clip_rows = []
            for clip in clips:
                path = clip.get("SCW", "").strip()
                if not path:
                    continue
                ref = add_asset_reference(path, "animation_clip", owner)
                animation_path_count["clip_records"] += 1
                clip_rows.append({
                    "name": clip.get("Name") or None,
                    "export_name": clip.get("ExportName") or None,
                    "scw_path": path,
                    "looping": clip.get("Looping") or None,
                    "action_frame": clip.get("ActionFrame") or None,
                    "in_fingerprint": ref["in_fingerprint"],
                    "expected_sha1": ref["expected_sha1"],
                    "downloaded": ref["downloaded"],
                    "download_sha1_verified": ref["download_sha1_verified"],
                })
            animation_groups.append({
                "source_field": source_field,
                "group": group_name,
                "clips": clip_rows,
            })

        entity_matches = []
        if character:
            for table, lookup in entity_tables.items():
                matches = lookup.get(character.casefold(), [])
                for match in matches:
                    entity_matches.append({
                        "table": table,
                        "name": match.get("Name"),
                        "global_id": match.get("GlobalID") or None,
                        "tid": match.get("TID") or None,
                        "source_row": match.get("_source_row"),
                    })

        skin_entries.append({
            "name": name,
            "global_id": skin_id or None,
            "character": character,
            "is_default_skin": skin.get("IsDefaultSkin", "").upper() == "TRUE",
            "release_month": skin.get("ReleaseMonth") or None,
            "tier": skin.get("Tier") or None,
            "geometry": skin.get("Geometry") or None,
            "texture": skin.get("Texture") or None,
            "normal_map": skin.get("NormalMap") or None,
            "material_map": skin.get("MaterialMap") or None,
            "emission_map": skin.get("EmissionMap") or None,
            "animation_group": skin.get("Animation") or None,
            "alt_animation_group": skin.get("AltAnimation") or None,
            "particle_effect_3d": skin.get("ParticleEffect3D") or None,
            "ability_effect_3d": skin.get("AbilityEffect3D") or None,
            "environment": skin.get("Environment") or None,
            "entity_matches": entity_matches,
            "asset_references": media_refs,
            "animation_groups": animation_groups,
        })

    default_expected = {
        "52000000": ("BarbarianKingDefault", "sc3d/barbking_default_geo.glb", "sc3d/barbking_default2_01.sctx", "BarbarianKingDefault2"),
        "52000002": ("ArcherQueenDefault", "sc3d/archerqueen_default_geo.glb", "sc3d/archerqueen_default_a.sctx", "ArcherQueenDefaultSkin"),
        "52000003": ("GrandWardenDefault", "sc3d/rig_gw_default_26_ig.glb", "sc3d/tex_gw_default_26_ig_d.sctx", "GrandWardenDefault26Skin"),
        "52000028": ("WarriorPrincessDefault", "sc3d/royalchampion_default_geo.glb", "sc3d/royalchampion_default_a.sctx", "WarriorPrincessDefaultSkin"),
        "52000140": ("BuilderApprentice", "sc3d/apprenticebuilder_default_geo.glb", "sc3d/apprenticebuilder_default_a.sctx", "ApprenticeBuilderSkin"),
        "52000250": ("MinionHeroDefault", "sc3d/princeminion_default_geo.glb", "sc3d/princeminion_default_a.sctx", "MinionDefaultSkin"),
        "52000342": ("DragonDukeDefault", "sc3d/dragonduke_default_geo.glb", "sc3d/dragonduke_default_a.sctx", "DragonDukeDefaultSkin"),
    }
    by_skin_id = {str(entry.get("global_id")): entry for entry in skin_entries if entry.get("global_id")}
    default_skin_assertions = []
    for skin_id, (expected_name, geometry, texture, animation) in default_expected.items():
        entry = by_skin_id.get(skin_id)
        refs = {reference["path"] for reference in entry.get("asset_references", [])} if entry else set()
        ok = bool(
            entry
            and entry["name"] == expected_name
            and entry["is_default_skin"]
            and geometry in refs
            and texture in refs
            and entry.get("animation_group") == animation
        )
        default_skin_assertions.append({
            "global_id": skin_id,
            "skin_name": expected_name,
            "geometry": geometry,
            "albedo": texture,
            "animation_group": animation,
            "verified": ok,
        })
        if not ok:
            raise RuntimeError(f"Official default skin mapping assertion failed for GlobalID {skin_id}.")

    three_d_path = config / "csv" / "3d.csv"
    three_d_rows = read_csv(three_d_path)
    three_d_headers = [value.strip() for value in three_d_rows[0]]
    projectile_visuals = []
    for raw in three_d_rows[2:]:
        values = {
            three_d_headers[index]: raw[index].strip()
            for index in range(min(len(three_d_headers), len(raw)))
            if three_d_headers[index] and raw[index].strip() not in {"", "-", "NULL", "null"}
        }
        if values.get("GlobalID") and (
            values.get("Geometry")
            or values.get("ParticleEffect3D")
            or "projectile" in values.get("Name", "").casefold()
            or "rocket" in values.get("Name", "").casefold()
        ):
            projectile_visuals.append({
                "global_id": values.get("GlobalID"),
                "name": values.get("Name"),
                "geometry": values.get("Geometry") or None,
                "texture": values.get("Texture") or None,
                "normal_map": values.get("NormalMap") or None,
                "material_map": values.get("MaterialMap") or None,
                "emission_map": values.get("EmissionMap") or None,
                "particle_effect_3d": values.get("ParticleEffect3D") or None,
            })

    all_refs = list(asset_reference_rows.values())
    all_refs.sort(key=lambda item: item["path"])
    skin_count = len(skin_entries)
    default_count = sum(entry["is_default_skin"] for entry in skin_entries)
    animation_group_count = sum(len(entry["animation_groups"]) for entry in skin_entries)
    animation_clip_count = animation_path_count["clip_records"]
    unique_animation_paths = {
        clip["scw_path"]
        for entry in skin_entries
        for group in entry["animation_groups"]
        for clip in group["clips"]
    }
    summary = {
        "source": "Supercell official Clash of Clans CDN",
        "game_data_version": args.expected_game_version,
        "fingerprint": args.fingerprint,
        "skin_count": skin_count,
        "default_skin_count": default_count,
        "skin_media_reference_count": sum(media_path_count.values()),
        "skin_media_reference_roles": dict(sorted(media_path_count.items())),
        "unique_skin_media_paths": len({
            reference["path"]
            for entry in skin_entries
            for reference in entry["asset_references"]
        }),
        "animation_group_reference_count": animation_group_count,
        "animation_clip_reference_count": animation_clip_count,
        "unique_animation_clip_paths": len(unique_animation_paths),
        "unique_asset_paths_referenced": len(all_refs),
        "all_skin_asset_paths_in_fingerprint": not missing_paths,
        "missing_skin_asset_path_count": len(missing_paths),
        "missing_animation_group_count": len(missing_animation_groups),
        "referenced_paths_downloaded": sum(item["downloaded"] for item in all_refs),
        "referenced_paths_downloaded_and_sha1_verified": sum(item["download_sha1_verified"] for item in all_refs),
        "downloaded_reference_coverage_percent": round(
            100 * sum(item["downloaded"] for item in all_refs) / len(all_refs), 2
        ) if all_refs else 0,
        "projectile_visual_config_record_count": len(projectile_visuals),
        "default_skin_mapping_assertions": default_skin_assertions,
    }
    manifest = {
        "schema_version": 1,
        "source": "Supercell official Clash of Clans CDN fingerprint and CSV",
        "game_data_version": args.expected_game_version,
        "fingerprint": args.fingerprint,
        "summary": summary,
        "skins": skin_entries,
        "asset_path_index": all_refs,
        "projectile_visuals": projectile_visuals,
        "missing_asset_paths": missing_paths,
        "missing_animation_groups": missing_animation_groups,
        "limitations": [
            "The manifest is an exact source-reference inventory; it does not mean every referenced file was downloaded.",
            "Only downloaded files with matching manifest SHA-1 are marked download_sha1_verified.",
            "Animation clip presence in SCW references does not prove runtime playback or in-game timing equivalence.",
            "A skin GlobalID identifies the skin record; it is not silently treated as a troop/building dataId.",
        ],
    }

    manifest_path = output / "official-skin-visual-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_path = output / "official-skin-visual-summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    csv_path = output / "official-skin-visual-asset-references.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "path", "in_fingerprint", "expected_sha1", "resource_type",
                "defer", "downloaded", "download_sha1_verified", "payload_sha256",
                "saved_path", "roles",
            ],
        )
        writer.writeheader()
        for item in all_refs:
            row = dict(item)
            row["roles"] = ";".join(item["roles"])
            writer.writerow(row)

    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    if missing_paths or missing_animation_groups or any(not row["verified"] for row in default_skin_assertions):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
