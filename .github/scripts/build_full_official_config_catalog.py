#!/usr/bin/env python3
"""Index every CSV file in a SHA-1-verified official Supercell snapshot."""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter, defaultdict
from pathlib import Path

TYPE_NAMES = {"String", "int", "boolean", "bool", "float", "long", "double", "int64", "uint", "StringArray", "intArray", "boolArray", "CSV", "Raw"}
LEVEL_FIELDS = ("BuildingLevel", "VisualLevel", "TroopLevel", "UpgradeLevel", "WeaponLevel", "BuilderHallLevel", "TownHallLevel", "Level", "Tier", "Season")
ECONOMY_RE = re.compile(r"(BuildTime|UpgradeTime|BuildCost|UpgradeCost|Resource|Cost|CraftAmount|CraftTime|RequiredTownHall|TownHallLevel|BuilderHallLevel|Unlock|UpgradeLevel|BuildLevel|RequiredLevel|TimeDays|TimeHours|TimeMinutes|TimeSeconds)", re.I)
COMBAT_RE = re.compile(r"(AttackSpeed|AltAttackSpeed|DPS|Damage|Hitpoints|Health|AttackRange|MinAttackRange|Target|Projectile|Burst|Cooldown|CoolDown|Stun|Freeze|Poison|Heal|Regen|Movement|Pushback|Speed|Summon|Spawn|Bounce|Penetrat|AirTargets|GroundTargets|MultiTargets)", re.I)
VISUAL_RE = re.compile(r"(SWF|ExportName|Animation|Particle|Effect|Skin|Scenery|Camera|Model|Texture|Sound|Music|Icon|Visual|Asset|Material|Mesh|Rotation|Position|Scale)", re.I)

def detect_header(rows: list[list[str]]) -> tuple[int, int]:
    best = None
    for idx in range(min(4, max(0, len(rows) - 1))):
        header = [value.strip() for value in rows[idx]]
        following = [value.strip() for value in rows[idx + 1]]
        nonempty = [value for value in following if value]
        ratio = sum(value in TYPE_NAMES for value in nonempty) / max(1, len(nonempty))
        score = (100 if "Name" in header else 0) + ratio * 20 + (10 if ratio >= 0.5 else 0)
        if best is None or score > best[0]:
            best = (score, idx, idx + 1)
    if best is None:
        return 0, 1
    return best[1], best[2]

def category(field: str) -> str:
    if ECONOMY_RE.search(field):
        return "economy_and_upgrade"
    if COMBAT_RE.search(field):
        return "combat_and_mechanics"
    if VISUAL_RE.search(field):
        return "visual_and_presentation"
    if re.search(r"(Reward|Task|Achievement|Score|League|War|Clan|Alliance|Mission|Event|Pass|Challenge)", field, re.I):
        return "progression_rewards_and_rules"
    if re.search(r"(Time|Delay|Duration|Cooldown|CoolDown|Interval|Timer|Hours|Minutes|Seconds|Days)", field, re.I):
        return "time_and_scheduling"
    if re.search(r"(Target|Range|Radius|Weight|Class|Group|Type|Count|Amount|Limit|Max|Min|Percent|Percentage|Multiplier|Threshold|Level|Unlock|Requirement)", field, re.I):
        return "rules_and_conditions"
    return "other_configuration"

def parse_table(path: Path, relative: str):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if not rows:
        return None, []
    header_idx, type_idx = detect_header(rows)
    header_raw = [value.strip() for value in rows[header_idx]]
    type_row = rows[type_idx] if type_idx < len(rows) else []
    seen = Counter()
    headers = []
    for value in header_raw:
        if not value:
            headers.append("")
            continue
        seen[value] += 1
        headers.append(value if seen[value] == 1 else f"{value}__{seen[value]}")
    schema = []
    for index, name in enumerate(headers):
        if name:
            declared_type = type_row[index].strip() if index < len(type_row) else ""
            schema.append({"field": name, "type": declared_type, "category": category(name), "column_index": index})
    identity_field = "Name" if "Name" in headers else next((name for name in headers if name), "")
    data_rows = rows[type_idx + 1:]
    # Some CSV schemas contain several possible level columns, but only one is
    # populated in this table. Select the populated progression field rather
    # than the first column name (e.g. special_abilities has an empty
    # TroopLevel column before its populated Level column).
    level_candidates = []
    for priority, candidate in enumerate(LEVEL_FIELDS):
        if candidate in headers:
            column = headers.index(candidate)
            nonempty = sum(1 for data_row in data_rows if column < len(data_row) and data_row[column].strip())
            level_candidates.append((-nonempty, priority, candidate))
    level_field = min(level_candidates)[2] if level_candidates and min(level_candidates)[0] < 0 else ""
    preamble = []
    for row in rows[:header_idx]:
        preamble.extend(value.strip() for value in row if value.strip())
    section = " / ".join(preamble)
    records, state = [], {}
    current_identity, first_source_row, entity_starts, entity_row_ordinal = "", None, 0, 0
    for row_number, row in enumerate(data_rows, start=type_idx + 2):
        explicit = {}
        for index, name in enumerate(headers):
            if name and index < len(row):
                value = row[index].strip()
                if value:
                    explicit[name] = value
        if not explicit:
            continue
        identity_value = explicit.get(identity_field, "") if identity_field else ""
        if identity_value and identity_value != current_identity:
            current_identity, state, first_source_row = identity_value, {}, row_number
            entity_row_ordinal = 0
            entity_starts += 1
        elif not state:
            current_identity = identity_value or f"row_{row_number}"
            first_source_row = row_number
            entity_row_ordinal = 0
            entity_starts += 1
        entity_row_ordinal += 1
        state.update(explicit)
        entity = state.get(identity_field, current_identity) if identity_field else current_identity
        records.append({
            "table": relative, "section": section or None, "entity": entity,
            "identity_field": identity_field or None, "level_field": level_field or None,
            "level": state.get(level_field) if level_field else None,
            "source_row": row_number, "entity_first_row": first_source_row,
            "entity_row_ordinal": entity_row_ordinal,
            "explicit_fields": explicit, "effective_fields": dict(state),
        })
    info = {
        "table": relative, "section": section or None,
        "header_row": header_idx + 1, "type_row": type_idx + 1,
        "identity_field": identity_field or None, "level_field": level_field or None,
        "nonempty_data_rows": len(records), "entity_starts": entity_starts,
        "effective_records": len(records), "field_count": len(schema),
        "fields": schema,
    }
    return info, records

def write_csv(path: Path, rows: list[dict], columns: list[str]):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--decoded-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--provenance", required=True)
    args = parser.parse_args()
    root, output = Path(args.decoded_dir), Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    verified = {item["file"]: item for item in provenance.get("files", []) if item.get("sha1_verified") is True}

    tables, economy_rows, combat_rows = [], [], []
    record_count = 0
    category_fields = defaultdict(set)
    with (output / "all-config-records.jsonl").open("w", encoding="utf-8") as jsonl:
        for path in sorted(root.rglob("*.csv")):
            relative = path.relative_to(root).as_posix()
            info, records = parse_table(path, relative)
            if info is None:
                continue
            hash_info = verified.get(relative)
            info["source_sha1_verified"] = bool(hash_info)
            info["manifest_sha1"] = hash_info.get("manifest_sha1") if hash_info else None
            tables.append(info)
            for field in info["fields"]:
                category_fields[field["category"]].add(f"{relative}:{field['field']}")
            for record in records:
                jsonl.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
                record_count += 1
                identity = {"table": relative, "section": info["section"] or "", "entity": record["entity"], "level": record["level"] or "", "source_row": record["source_row"]}
                for field, value in record["effective_fields"].items():
                    if ECONOMY_RE.search(field):
                        economy_rows.append({**identity, "field": field, "raw_value": value})
                    if COMBAT_RE.search(field):
                        combat_rows.append({**identity, "field": field, "raw_value": value})

    table_count = len(tables)
    schema_fields = sum(len(item["fields"]) for item in tables)
    atlas = {
        "source": "Supercell official Clash of Clans game asset CDN",
        "fingerprint": provenance.get("fingerprint"),
        "method": "Every decoded CSV is indexed; the parent extractor verifies each file SHA-1 against the official fingerprint manifest. Empty continuation cells inherit the previous non-empty value in the current entity group.",
        "source_csv_count": table_count,
        "sha1_verified_source_csv_count": sum(1 for item in tables if item["source_sha1_verified"]),
        "effective_record_count": record_count,
        "table_count_with_data": sum(1 for item in tables if item["effective_records"]),
        "unique_field_definitions": schema_fields,
        "economy_progression_field_values": len(economy_rows),
        "combat_mechanics_field_values": len(combat_rows),
        "field_categories": {key: sorted(values) for key, values in category_fields.items()},
        "tables": tables,
        "output_files": ["all-config-records.jsonl", "economy-progression-index.csv", "combat-config-index.csv", "table-summary.csv", "REPORT_ALL_TABLES.md"],
    }
    (output / "all-table-schema.json").write_text(json.dumps(atlas, ensure_ascii=False, indent=2), encoding="utf-8")
    write_csv(output / "economy-progression-index.csv", economy_rows, ["table", "section", "entity", "level", "source_row", "field", "raw_value"])
    write_csv(output / "combat-config-index.csv", combat_rows, ["table", "section", "entity", "level", "source_row", "field", "raw_value"])
    summary = [{"table": item["table"], "section": item["section"] or "", "identity_field": item["identity_field"] or "", "level_field": item["level_field"] or "", "effective_records": item["effective_records"], "entity_starts": item["entity_starts"], "field_count": item["field_count"], "sha1_verified": item["source_sha1_verified"], "manifest_sha1": item["manifest_sha1"] or ""} for item in tables]
    write_csv(output / "table-summary.csv", summary, ["table", "section", "identity_field", "level_field", "effective_records", "entity_starts", "field_count", "sha1_verified", "manifest_sha1"])
    lines = [
        "# Complete official Supercell CSV catalog", "",
        f"- Fingerprint: {atlas['fingerprint']}",
        f"- CSV tables indexed: {table_count}",
        f"- CSV files SHA-1 verified: {atlas['sha1_verified_source_csv_count']}",
        f"- Tables with records: {atlas['table_count_with_data']}",
        f"- Effective row snapshots: {record_count}",
        f"- Table-scoped schema fields: {schema_fields}",
        f"- Economy/progression field values: {len(economy_rows)}",
        f"- Combat/mechanics field values: {len(combat_rows)}", "",
        "## Table coverage", "", "| Table | Effective records | Fields | SHA-1 |", "|---|---:|---:|---|",
    ]
    lines += [f"| {item['table']} | {item['effective_records']} | {item['field_count']} | {'OK' if item['source_sha1_verified'] else 'MISSING'} |" for item in tables]
    lines += ["", "## Field categories", ""]
    lines += [f"- {name}: {len(values)} table-scoped fields" for name, values in atlas["field_categories"].items()]
    lines += ["", "## Output files", "", "- all-config-records.jsonl: every row with explicit and inherited effective values.", "- economy-progression-index.csv: construction/upgrade costs, currencies, timers and requirements.", "- combat-config-index.csv: combat, health, DPS, targeting, projectile and effect configuration.", "- table-summary.csv: schema, row count and official SHA-1 provenance per CSV.", ""]
    (output / "REPORT_ALL_TABLES.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Full catalog: {table_count} CSV tables; {atlas['sha1_verified_source_csv_count']} SHA-1 verified; {record_count} effective row snapshots; {schema_fields} table-scoped fields; economy={len(economy_rows)} combat={len(combat_rows)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
