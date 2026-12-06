#!/usr/bin/env python3
"""Regression validation for the complete Supercell CSV catalog."""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog-dir", required=True)
    parser.add_argument("--provenance", required=True)
    args = parser.parse_args()
    root = Path(args.catalog_dir)
    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    atlas = json.loads((root / "all-table-schema.json").read_text(encoding="utf-8"))
    errors = []
    source_files = provenance.get("files", [])
    verified = [item for item in source_files if item.get("sha1_verified") is True]
    tables = atlas.get("tables", [])
    if len(source_files) < 100 or len(verified) != len(source_files):
        errors.append(f"Not all official CSVs are SHA-1 verified: {len(verified)}/{len(source_files)}")
    if len(tables) != len(source_files):
        errors.append(f"Catalog table count differs from provenance: {len(tables)}/{len(source_files)}")
    if any(not item.get("source_sha1_verified") for item in tables):
        errors.append("At least one table is missing official SHA-1 provenance")
    if atlas.get("fingerprint") != provenance.get("fingerprint"):
        errors.append("Catalog fingerprint differs from verified source provenance")
    if atlas.get("effective_record_count", 0) < 40000:
        errors.append(f"Full catalog row count unexpectedly small: {atlas.get('effective_record_count')}")
    if atlas.get("unique_field_definitions", 0) < 3000:
        errors.append(f"Table-scoped schema inventory unexpectedly small: {atlas.get('unique_field_definitions')}")
    if atlas.get("table_count_with_data", 0) < 100:
        errors.append(f"Too few CSV tables contain indexed data: {atlas.get('table_count_with_data')}")

    records_path = root / "all-config-records.jsonl"
    row_count = sum(1 for line in records_path.open(encoding="utf-8") if line.strip())
    if row_count != atlas.get("effective_record_count"):
        errors.append(f"JSONL row count mismatch: {row_count}/{atlas.get('effective_record_count')}")

    cache = {}
    for line in records_path.open(encoding="utf-8"):
        item = json.loads(line)
        cache.setdefault((item.get("table"), item.get("entity"), str(item.get("level") or "")), item)
    def record(table, entity, level=""):
        return cache.get((table, entity, str(level)))
    def value(table, entity, level, field):
        item = record(table, entity, level)
        return item.get("effective_fields", {}).get(field) if item else None

    expected = [
        ("logic/buildings.csv", "Archer Tower", "1", "AttackSpeed", "500"),
        ("logic/buildings.csv", "Archer Tower", "1", "Hitpoints", "380"),
        ("logic/buildings.csv", "Archer Tower", "1", "DPS", "11"),
        ("logic/buildings.csv", "Archer Tower", "1", "BuildCost", "1000"),
        ("logic/townhall_levels.csv", "1", "", "AttackCost", "5"),
        ("logic/upgrade_data.csv", "GuardianGeneral", "1", "UpgradeTimeDays", "7"),
        ("logic/upgrade_data.csv", "GuardianGeneral", "1", "UpgradeCost", "18000000"),
        ("logic/globals.csv", "SPEED_UP_DIAMOND_COST_1_MIN", "", "NumberValue", "1"),
    ]
    for table, entity, level, field, wanted in expected:
        actual = value(table, entity, level, field)
        if actual != wanted:
            errors.append(f"Bad/missing sample {table}:{entity}:{level}:{field}; expected {wanted}, got {actual}")

    def csv_has(filename, table, entity, field, wanted):
        path = root / filename
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            return any(row.get("table") == table and row.get("entity") == entity and row.get("field") == field and row.get("raw_value") == wanted for row in csv.DictReader(stream))
    for filename, table, entity, field, wanted in [
        ("economy-progression-index.csv", "logic/buildings.csv", "Archer Tower", "BuildCost", "1000"),
        ("economy-progression-index.csv", "logic/upgrade_data.csv", "GuardianGeneral", "UpgradeCost", "18000000"),
        ("combat-config-index.csv", "logic/buildings.csv", "Archer Tower", "DPS", "11"),
        ("combat-config-index.csv", "logic/buildings.csv", "Archer Tower", "Hitpoints", "380"),
    ]:
        if not csv_has(filename, table, entity, field, wanted):
            errors.append(f"Missing expected row from {filename}: {table}/{entity}/{field}={wanted}")

    if errors:
        for item in errors:
            print("ERROR:", item)
        raise SystemExit(1)
    print(f"Full catalog validation passed: {len(source_files)} official CSVs SHA-1 verified; "
          f"{row_count} effective row snapshots; {atlas['unique_field_definitions']} table-scoped fields; "
          "build cost/time, TH progression, global config, hitpoints and DPS samples verified.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
