#!/usr/bin/env python3
"""Regression checks for the linked, official Supercell mechanics atlas."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--atlas", required=True)
    parser.add_argument("--provenance", required=True)
    args = parser.parse_args()
    atlas = json.loads(Path(args.atlas).read_text(encoding="utf-8"))
    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    errors = []
    files = provenance.get("files", [])
    verified = [item for item in files if item.get("sha1_verified") is True]
    if len(files) < 100 or len(verified) != len(files):
        errors.append(f"Expected at least 100 CSVs and all SHA-1-verified, got {len(verified)}/{len(files)}")
    if provenance.get("failures"):
        errors.append(f"Provenance contains failed files: {len(provenance['failures'])}")
    if atlas.get("fingerprint") != provenance.get("fingerprint"):
        errors.append("Atlas and provenance fingerprints differ")
    entities = atlas.get("entities", [])
    def one(table, name, level=None):
        return next((item for item in entities if item.get("table") == table and item.get("name") == name and (level is None or str(item.get("level")) == str(level))), None)
    expected = [
        ("logic/buildings.csv", "Cannon", 1, "AttackSpeed", "800"),
        ("logic/buildings.csv", "Archer Tower", 1, "AttackSpeed", "500"),
        ("logic/buildings.csv", "Archer Tower", 1, "AltAttackSpeed", "250"),
        ("logic/buildings.csv", "Mortar", 1, "AttackSpeed", "5000"),
        ("logic/buildings.csv", "Air Defense", 1, "AttackSpeed", "1000"),
        ("logic/buildings.csv", "Wizard Tower", 1, "AttackSpeed", "1300"),
        ("logic/buildings.csv", "Hidden Tesla", 1, "AttackSpeed", "600"),
        ("logic/buildings.csv", "Multi Archer Tower", 1, "AttackSpeed", "600"),
        ("logic/characters.csv", "Archer", 1, "AttackSpeed", "1000"),
        ("logic/characters.csv", "Giant", 1, "AttackSpeed", "2000"),
    ]
    for table, name, level, field, value in expected:
        record = one(table, name, level)
        if not record:
            errors.append(f"Missing {table}:{name}:level={level}")
        elif record.get("mechanics", {}).get(field) != value:
            errors.append(f"{table}:{name}:level={level} expected {field}={value}")
    tower = one("logic/buildings.csv", "Archer Tower", 1)
    if tower and tower.get("derived", {}).get("attack_interval_seconds_assuming_ms") != 0.5:
        errors.append("Archer Tower interval conversion should be 0.5 seconds under ms assumption")
    if tower and tower.get("derived", {}).get("damage_per_hit_estimate_assuming_attack_speed_ms") != 5.5:
        errors.append("Archer Tower estimated hit damage should be 5.5")
    revenge = one("logic/buildings.csv", "Revenge Tower", 1)
    if not revenge:
        errors.append("Missing Revenge Tower level 1")
    else:
        abilities = {item.get("name"): item for item in revenge.get("links", {}).get("special_abilities", [])}
        for name, speed, damage, projectile_speed, bounces in (
            ("DebrisTowerTier3", "600", "225", "1800", "1"),
            ("DebrisTowerTier4", "350", "225", "2200", "2"),
        ):
            ability = abilities.get(name)
            if not ability or not ability.get("resolved"):
                errors.append(f"Revenge Tower missing linked ability {name}")
                continue
            if ability.get("data", {}).get("AttackSpeed") != speed:
                errors.append(f"{name} AttackSpeed mismatch")
            if ability.get("data", {}).get("Damage") != damage:
                errors.append(f"{name} Damage missing or mismatched")
            if ability.get("data", {}).get("ProjectileBounces") != bounces:
                errors.append(f"{name} ProjectileBounces mismatch")
            projectiles = ability.get("projectiles", [])
            if not projectiles or projectiles[0].get("data", {}).get("Speed") != projectile_speed:
                errors.append(f"{name} projectile speed mismatch")
    if atlas.get("unresolved_reference_counts"):
        errors.append(f"Unresolved references: {atlas['unresolved_reference_counts']}")
    normalized_dir = Path(args.atlas).parent
    def load_index(filename):
        path = normalized_dir / filename
        if not path.is_file():
            errors.append(f"Missing normalized index: {filename}")
            return []
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            import csv
            return list(csv.DictReader(stream))
    attack_index = load_index("attack-speed-index.csv")
    projectile_index = load_index("projectile-speed-index.csv")
    damage_index = load_index("damage-mechanics-index.csv")
    if len(attack_index) < 1000:
        errors.append(f"Attack speed index unexpectedly small: {len(attack_index)}")
    if len(projectile_index) < 100:
        errors.append(f"Projectile speed index unexpectedly small: {len(projectile_index)}")
    if len(damage_index) < 500:
        errors.append(f"Damage mechanics index unexpectedly small: {len(damage_index)}")
    def has_speed(name, table, level, raw_value, mode="normal"):
        return any(row.get("name") == name and row.get("table") == table and row.get("level") == str(level)
                   and row.get("raw_value") == str(raw_value) and row.get("mode") == mode for row in attack_index)
    for name, table, level, raw_value, mode in [
        ("Archer Tower", "logic/buildings.csv", 1, 500, "normal"),
        ("Archer Tower", "logic/buildings.csv", 1, 250, "alternate"),
        ("AirBombsEffectAbility", "logic/special_abilities.csv", 1, 3400, "normal"),
        ("RoasterAttackAbility", "logic/special_abilities.csv", 1, 1500, "normal"),
        ("DebrisTowerTier3", "logic/special_abilities.csv", 1, 600, "normal"),
        ("DebrisTowerTier4", "logic/special_abilities.csv", 1, 350, "normal"),
    ]:
        if not has_speed(name, table, level, raw_value, mode):
            errors.append(f"Attack-speed index missing {name} level {level} raw {raw_value} mode {mode}")
    if len(entities) < 7000:
        errors.append(f"Expected at least 7,000 entity records, got {len(entities)}")
    if atlas.get("candidate_field_count", 0) < 400:
        errors.append("Expected at least 400 table/field pairs")
    if errors:
        for error in errors:
            print("ERROR:", error)
        raise SystemExit(1)
    print(f"Validation passed: {len(verified)} official CSV hashes, {len(entities)} entity records, "
          f"{atlas['candidate_field_count']} table/field pairs; attack speeds, ability links and projectiles verified.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
