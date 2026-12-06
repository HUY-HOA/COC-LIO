#!/usr/bin/env python3
"""Cross-check selected CSV mechanics against published official Supercell balance values."""
from __future__ import annotations
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

JAN = "https://supercell.com/en/games/clashofclans/blog/news/balance-changes-4/"
MAY = "https://supercell.com/en/games/clashofclans/blog/news/state-of-gameplay-part-2/"

SPECS = [
    {
        "id": "SC-2026-01-MULTI-ARCHER-ATTACK-SPEED",
        "date": "2026-01-28", "source": JAN, "official_item": "Multi Archer Tower",
        "table": "logic/buildings.csv", "entity": "Multi Archer Tower", "field": "AttackSpeed",
        "old": "500", "new": "600", "levels": ["1", "2", "3", "4", "5"],
        "scope": "Building AttackSpeed field; all five extracted building levels are checked."
    },
    {
        "id": "SC-2026-01-REVENGE-STAGE4-ATTACK-SPEED",
        "date": "2026-01-28", "source": JAN, "official_item": "Revenge Tower",
        "table": "logic/special_abilities.csv", "entity": "DebrisTowerTier4", "field": "AttackSpeed",
        "old": "300", "new": "350", "levels": ["1", "2", "3"],
        "scope": "Stage 4 ability only. The article does not state the phase; do not apply 350 ms to every Revenge Tower phase."
    },
    {
        "id": "SC-2026-01-REVENGE-STAGE3-ACTIVATION",
        "date": "2026-01-28", "source": JAN, "official_item": "Revenge Tower — Stage 3 activation",
        "table": "logic/special_abilities.csv", "entity": "DebrisTowerTier3", "field": "ActiveAfterNumBuildingsDestroyed",
        "old": "20", "new": "25", "levels": ["1", "2", "3"],
        "scope": "Stage 3 activation threshold; official article says 25 destroyed buildings, previously 20."
    },
    {
        "id": "SC-2026-01-REVENGE-STAGE4-ACTIVATION",
        "date": "2026-01-28", "source": JAN, "official_item": "Revenge Tower — Stage 4 activation",
        "table": "logic/special_abilities.csv", "entity": "DebrisTowerTier4", "field": "ActiveAfterNumBuildingsDestroyed",
        "old": "40", "new": "50", "levels": ["1", "2", "3"],
        "scope": "Stage 4 activation threshold; official article says 50 destroyed buildings, previously 40."
    },
    {
        "id": "SC-2026-05-AIR-BOMBS-ATTACK-SPEED",
        "date": "2026-05-22", "source": MAY, "official_item": "Air Bombs",
        "table": "logic/special_abilities.csv", "entity": "AirBombsEffectAbility", "field": "AttackSpeed",
        "old": ["3800", "3600", "3400", "3200", "3000", "2800", "2600", "2400", "2200", "2000"],
        "new": ["3400", "3200", "3000", "2800", "2600", "2400", "2200", "2000", "1800", "1600"],
        "levels": [str(i) for i in range(1, 11)],
        "scope": "Effect module ability. Link: SDAirBombs -> AirBombsEffectModule -> AirBombsEffectAbility; distinct from Builder Base Air Bombs."
    },
    {
        "id": "SC-2026-05-ROASTER-ATTACK-SPEED",
        "date": "2026-05-22", "source": MAY, "official_item": "Roaster",
        "table": "logic/special_abilities.csv", "entity": "SeasonalDefenseRoaster", "field": "AttackSpeed",
        "old": "1800", "new": "1500", "levels": [str(i) for i in range(1, 11)],
        "scope": "Seasonal defense special ability assigned by SDRoaster; distinct from Builder Base BB Roaster."
    },
    {
        "id": "SC-2026-05-ROASTER-ATTACK-MODULE",
        "date": "2026-05-22", "source": MAY, "official_item": "Roaster — attack module ability",
        "table": "logic/special_abilities.csv", "entity": "RoasterAttackAbility", "field": "AttackSpeed",
        "old": "1800", "new": "1500", "levels": [str(i) for i in range(1, 11)],
        "scope": "Linked through RoasterAttackModule.SpecialAbility; a separate configured ability, not a Builder Base stat."
    }
]

def value_for(spec: dict, level: str, key: str) -> str:
    value = spec[key]
    if isinstance(value, list):
        return value[int(level) - 1]
    return str(value)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", required=True)
    parser.add_argument("--provenance", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    verified = {item["file"] for item in provenance.get("files", []) if item.get("sha1_verified") is True}
    record_index = {}
    with Path(args.records).open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            record = json.loads(line)
            fields = record.get("effective_fields") or {}
            level = str(fields.get("Level") or record.get("level") or "")
            key = (record.get("table"), record.get("entity"), level)
            record_index.setdefault(key, []).append(record)

    output_rows = []
    for spec in SPECS:
        found_levels = set()
        for level in spec["levels"]:
            key = (spec["table"], spec["entity"], level)
            matches = record_index.get(key, [])
            if not matches:
                output_rows.append({
                    "evidence_id": spec["id"], "official_date": spec["date"], "official_item": spec["official_item"],
                    "source_url": spec["source"], "table": spec["table"], "entity": spec["entity"], "level": level,
                    "field": spec["field"], "official_old_value": value_for(spec, level, "old"),
                    "official_new_value": value_for(spec, level, "new"), "extracted_value": "",
                    "comparison": "config_row_missing", "source_sha1_verified": spec["table"] in verified,
                    "scope_note": spec["scope"], "runtime_status": "not_proven_current_live_by_csv_alone"
                })
                continue
            for record in matches:
                extracted = str((record.get("effective_fields") or {}).get(spec["field"], ""))
                expected = value_for(spec, level, "new")
                comparison = "matches_official_new_value" if extracted == expected else "differs_from_official_new_value_review_required"
                found_levels.add(level)
                output_rows.append({
                    "evidence_id": spec["id"], "official_date": spec["date"], "official_item": spec["official_item"],
                    "source_url": spec["source"], "table": spec["table"], "entity": spec["entity"], "level": level,
                    "field": spec["field"], "official_old_value": value_for(spec, level, "old"),
                    "official_new_value": expected, "extracted_value": extracted, "comparison": comparison,
                    "source_sha1_verified": spec["table"] in verified, "scope_note": spec["scope"],
                    "runtime_status": "not_proven_current_live_by_csv_alone"
                })
        if not found_levels:
            raise RuntimeError(f"No source rows found for official evidence mapping: {spec['id']}")

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    columns = ["evidence_id", "official_date", "official_item", "source_url", "table", "entity", "level",
               "field", "official_old_value", "official_new_value", "extracted_value", "comparison",
               "source_sha1_verified", "scope_note", "runtime_status"]
    with (output / "official-balance-crosscheck.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(output_rows)

    counts = Counter(row["comparison"] for row in output_rows)
    summary_path = output / "data-quality-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    summary["official_balance_crosscheck_rows"] = len(output_rows)
    summary["official_balance_crosscheck_status_counts"] = dict(counts)
    summary["official_balance_crosscheck_evidence_sets"] = len(SPECS)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    report_path = output / "REPORT_DATA_CONFIDENCE.md"
    with report_path.open("a", encoding="utf-8") as report:
        report.write("\n## Official balance-note cross-check\n\n")
        report.write(f"- Evidence sets: {len(SPECS)}\n- Compared config rows: {len(output_rows)}\n")
        report.write(f"- Exact matches to announced new values: {counts.get('matches_official_new_value', 0)}\n")
        report.write(f"- Different values requiring review: {counts.get('differs_from_official_new_value_review_required', 0)}\n")
        report.write(f"- Missing mapped rows: {counts.get('config_row_missing', 0)}\n\n")
        report.write("See official-balance-crosscheck.csv for row-level source, level, old/new value, extracted value and scope notes. A match verifies correspondence with the cited announcement, not current live-game availability.\n")

    if any(not row["source_sha1_verified"] for row in output_rows):
        raise RuntimeError("An official evidence comparison is not backed by a SHA-1-verified source CSV.")
    if any(row["runtime_status"] != "not_proven_current_live_by_csv_alone" for row in output_rows):
        raise RuntimeError("Cross-check must not infer live runtime status.")
    print(f"Official balance cross-check: {len(SPECS)} evidence sets, {len(output_rows)} rows; {counts.get('matches_official_new_value', 0)} exact matches, {counts.get('differs_from_official_new_value_review_required', 0)} differences, {counts.get('config_row_missing', 0)} missing rows.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
