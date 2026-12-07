#!/usr/bin/env python3
"""Inventory all GLB paths and cross-reference official 3D catalogs and emitters."""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter
from pathlib import Path

STATE_TOKENS = (
    "idle", "walk", "attack", "cheer", "cooldown", "ready", "work", "sleep",
    "stunned", "celebrate", "ability", "death", "die", "hurt", "hit", "spawn",
    "despawn", "run", "fly", "jump", "cast", "spell", "victory", "defeat", "menu",
    "ui", "show", "train", "boost", "repair", "destroy", "dig", "pose", "taunt",
    "emote", "dance", "fall", "revive", "rest", "throw", "shoot", "greet", "gather",
    "mine", "build", "upgrade", "stun", "special", "charge", "defend", "guard",
)
PROJECTILE_TOKENS = ("projectile", "rocket", "spear", "arrow", "shell", "missile", "bullet", "bomb", "shard")

def read_rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def read_game_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if len(rows) < 2:
        return []
    headers = [h.strip() for h in rows[0]]
    return [
        {headers[i]: raw[i].strip() if i < len(raw) else "" for i in range(len(headers))}
        for raw in rows[2:] if raw and any(x.strip() for x in raw)
    ]

def classify(path: str):
    name = path.rsplit("/", 1)[-1].lower()
    if re.search(r"\.lod[a-z0-9]*\.glb$", name):
        return "lod_variant", "filename contains .lod* suffix"
    if name.startswith("rig_"):
        return "skeleton_rig", "filename starts with rig_"
    if name.startswith("anm_"):
        return "animation_clip", "filename starts with anm_"
    if any(token in name for token in PROJECTILE_TOKENS):
        return "projectile_or_weapon", "filename contains a projectile/weapon token"
    if re.search(r"(?:^|_)geo(?:_|\.|$)|_geometry(?:_|\.|$)", name):
        return "base_geometry", "filename contains geo/geometry marker"
    if any(token in name for token in STATE_TOKENS):
        return "animation_or_action_state", "filename contains an action/state token"
    return "other_3d_asset", "no recognized filename marker; requires semantic review"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--asset-index", required=True)
    p.add_argument("--3d-csv", dest="three_d_csv", required=True)
    p.add_argument("--environment-csv", required=True)
    p.add_argument("--particle-effects-csv", required=True)
    p.add_argument("--emitters-json", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--fingerprint", required=True)
    p.add_argument("--game-data-version", required=True)
    a = p.parse_args()

    index_rows = read_rows(Path(a.asset_index))
    index_by_path = {r.get("embedded_path", ""): r for r in index_rows}
    glb_rows = [r for r in index_rows if r.get("embedded_path", "").lower().endswith(".glb")]
    categories, assets = Counter(), []
    for row in sorted(glb_rows, key=lambda r: r.get("embedded_path", "")):
        path = row["embedded_path"]
        category, reason = classify(path)
        categories[category] += 1
        assets.append({
            "path": path, "sha1": row.get("expected_sha1"),
            "defer": str(row.get("defer", "")).lower() == "true",
            "category": category, "classification_basis": "filename_heuristic",
            "classification_reason": reason,
        })

    catalog = read_game_csv(Path(a.three_d_csv))
    environments = read_game_csv(Path(a.environment_csv))
    effects = read_game_csv(Path(a.particle_effects_csv))
    emitter_defs = json.loads(Path(a.emitters_json).read_text(encoding="utf-8"))
    if not isinstance(emitter_defs, dict):
        raise ValueError("particle emitter FlexBuffers JSON root must be a dictionary")

    catalog_items = []
    for row in catalog:
        geometry = row.get("Geometry", "")
        catalog_items.append({
            "name": row.get("Name"), "global_id": row.get("GlobalID"),
            "geometry": geometry, "geometry_in_fingerprint": geometry in index_by_path,
            "texture": row.get("Texture"), "normal_map": row.get("NormalMap"),
            "material_map": row.get("MaterialMap"), "emission_map": row.get("EmissionMap"),
            "opacity_map": row.get("OpacityMap"),
            "particle_effect_3d": row.get("ParticleEffect3D"),
            "environment": row.get("Environment"),
        })

    effect_names = {r.get("Name", "") for r in effects if r.get("Name")}
    effect_emitters = sorted({r.get("Emitter", "") for r in effects if r.get("Emitter")})
    effect_rows_by_emitter = {}
    for row in effects:
        emitter_name = row.get("Emitter", "")
        if emitter_name:
            effect_rows_by_emitter.setdefault(emitter_name, []).append(row)
    emitter_presence = [{"emitter": name, "present_in_flexbuffers_root": name in emitter_defs} for name in effect_emitters]
    emitter_catalog = []
    emitter_summary_rows = []
    for emitter_name in effect_emitters:
        definition = emitter_defs.get(emitter_name)
        definition = definition if isinstance(definition, dict) else None
        emitter_block = (definition or {}).get("emitter", {}) or {}
        render_block = (definition or {}).get("render", {}) or {}
        components = emitter_block.get("components", []) or []
        spawn_rate = next((x for x in components if x.get("__class") == "SpawnRate"), {})
        spawn_burst = next((x for x in components if x.get("__class") == "SpawnBurst"), {})
        movieclips = (definition or {}).get("movieclip", []) or []
        linked_effects = effect_rows_by_emitter.get(emitter_name, [])
        emitter_catalog.append({
            "emitter_name": emitter_name,
            "present_in_flexbuffers_root": definition is not None,
            "effect_rows": linked_effects,
            "definition": definition,
        })
        emitter_summary_rows.append({
            "emitter_name": emitter_name,
            "present_in_flexbuffers_root": definition is not None,
            "effect_row_count": len(linked_effects),
            "effect_names": json.dumps(sorted({x.get("Name", "") for x in linked_effects if x.get("Name")}), ensure_ascii=False),
            "global_ids": json.dumps(sorted({x.get("GlobalID", "") for x in linked_effects if x.get("GlobalID")}), ensure_ascii=False),
            "emitter_data_version": (definition or {}).get("emitterDataVersion"),
            "max_particle_count": emitter_block.get("maxParticleCount"),
            "lifetime": emitter_block.get("lifetime"),
            "gravity": json.dumps(emitter_block.get("gravity"), ensure_ascii=False),
            "follow_emitter": emitter_block.get("followEmitter"),
            "emitter_loop": emitter_block.get("emitterLoop"),
            "spawn_rate": spawn_rate.get("spawnRate"),
            "spawn_rate_duration": spawn_rate.get("duration"),
            "spawn_rate_infinite": spawn_rate.get("infinite"),
            "spawn_burst": json.dumps(spawn_burst, ensure_ascii=False),
            "component_classes": json.dumps([x.get("__class") for x in components], ensure_ascii=False),
            "movieclips": json.dumps(movieclips, ensure_ascii=False),
            "render": json.dumps(render_block, ensure_ascii=False),
        })

    env_assets = []
    for row in environments:
        for field in ("Diffuse", "Specular"):
            path = row.get(field, "")
            if path:
                env_assets.append({
                    "environment": row.get("Name"), "global_id": row.get("GlobalID"),
                    "slot": field, "path": path, "in_fingerprint": path in index_by_path,
                    "multiplier": row.get(field + "Multiplier"),
                })

    output_dir = Path(a.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "official-odin-glb-inventory.csv"
    fields = ["path", "sha1", "defer", "category", "classification_basis", "classification_reason"]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(assets)

    report = {
        "schema_version": 1, "source": "Supercell official Clash of Clans CDN snapshot",
        "game_data_version": a.game_data_version, "fingerprint_sha1": a.fingerprint,
        "classification_policy": "Filename heuristics for inventory only; not authoritative semantic labels.",
        "manifest": {
            "asset_record_count": len(index_rows), "glb_count": len(glb_rows),
            "glb_under_sc3d_count": sum(x["path"].startswith("sc3d/") for x in assets),
            "glb_deferred_count": sum(x["defer"] for x in assets),
            "glb_categories": dict(sorted(categories.items())),
        },
        "three_d_catalog": {"row_count": len(catalog_items), "rows": catalog_items},
        "three_d_environment_catalog": {
            "row_count": len(environments), "texture_reference_count": len(env_assets),
            "texture_references": env_assets,
            "all_references_in_fingerprint": all(x["in_fingerprint"] for x in env_assets),
        },
        "particle_effect_catalog": {
            "row_count": len(effects), "unique_effect_name_count": len(effect_names),
            "unique_emitter_name_count": len(effect_emitters),
            "emitter_definitions_root_key_count": len(emitter_defs),
            "emitters_present_in_flexbuffers": sum(x["present_in_flexbuffers_root"] for x in emitter_presence),
            "emitters_missing_from_flexbuffers": [x["emitter"] for x in emitter_presence if not x["present_in_flexbuffers_root"]],
        },
        "inventory_csv": str(csv_path), "assets": assets,
        "particle_emitter_presence": emitter_presence,
        "notes": [
            "GLB asset records and SHA-1 values come from the selected official fingerprint manifest.",
            "Filename categories are heuristic and require semantic review; they are not Supercell-authored labels.",
            "This inventory does not mean every GLB binary has been downloaded or converted.",
            "Only the separate sample audit records actual verified conversion and preview rendering.",
        ],
    }
    emitter_json_path = output_dir / "official-particle-emitter-catalog.json"
    emitter_json_path.write_text(json.dumps({
        "source": "Supercell official Clash of Clans CDN snapshot",
        "game_data_version": a.game_data_version,
        "fingerprint_sha1": a.fingerprint,
        "effect_row_count": len(effects),
        "unique_emitter_count": len(effect_emitters),
        "referenced_emitters_found": sum(x["present_in_flexbuffers_root"] for x in emitter_presence),
        "emitters": emitter_catalog,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    emitter_csv_path = output_dir / "official-particle-emitter-summary.csv"
    emitter_fields = list(emitter_summary_rows[0].keys()) if emitter_summary_rows else ["emitter_name"]
    with emitter_csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=emitter_fields)
        writer.writeheader()
        writer.writerows(emitter_summary_rows)

    report["particle_effect_catalog"]["emitter_catalog_json"] = str(emitter_json_path)
    report["particle_effect_catalog"]["emitter_summary_csv"] = str(emitter_csv_path)
    json_path = output_dir / "official-odin-glb-inventory.json"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "report": str(json_path), "csv": str(csv_path), "glb_count": len(glb_rows),
        "categories": dict(sorted(categories.items())), "three_d_catalog_rows": len(catalog_items),
        "env_rows": len(environments), "particle_effect_rows": len(effects),
        "unique_emitters": len(effect_emitters),
        "emitters_found": report["particle_effect_catalog"]["emitters_present_in_flexbuffers"],
        "emitter_defs": len(emitter_defs),
        "emitter_catalog_json": str(emitter_json_path),
        "emitter_summary_csv": str(emitter_csv_path),
    }, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
