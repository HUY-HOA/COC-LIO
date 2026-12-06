#!/usr/bin/env python3
"""Build conservative field-semantics and lifecycle-review indexes from official CoC CSVs."""
from __future__ import annotations
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

SOURCES = [
    "https://supercell.com/en/games/clashofclans/blog/news/balance-changes-4/",
    "https://supercell.com/en/games/clashofclans/blog/news/state-of-gameplay-part-2/",
]
TEST_RE = re.compile(r"(?<![a-z0-9])(test|debug|dummy|placeholder|unused|deprecated|obsolete|temp)(?![a-z0-9])", re.I)
EVENT_RE = re.compile(r"seasonal|season|event|challenge|gold.?pass|clan.?games|holiday|halloween|christmas|lunar|anniversary", re.I)
MODE_RE = re.compile(r"(^|[/_. -])(capital|builder|war|cwl|legend|ranked|friendly|raid)([/_. -]|$)", re.I)

def entry(group, meaning, unit="unknown", evidence="not_established", confidence="low", rule="Preserve and show the raw value; do not convert."):
    return {
        "group": group, "meaning": meaning, "unit": unit,
        "unit_evidence": evidence, "confidence": confidence,
        "display_rule": rule, "evidence_urls": ""
    }

def classify(table: str, field: str, declared_type: str) -> dict:
    name = field.strip()
    low = name.lower()
    filename = Path(table).name.lower()

    if low in {"name", "tid", "id", "globalid", "dataid", "uid", "guid"} or low.endswith("globalid"):
        return entry("identifier", "Entity, localization or reference identifier.", "not_applicable", "field_name", "high", "Display as an identifier, not a combat statistic.")

    if low in {"attackspeed", "altattackspeed"}:
        item = entry(
            "attack_timing",
            "Attack interval/speed parameter. Official Supercell notes corroborate millisecond values for selected defenses only; validate each entity and mode separately.",
            "milliseconds_assumption_for_cross_checked_examples",
            "official_cross_check_not_universal_proof",
            "medium_for_examples_else_unconfirmed",
            "Keep raw value. Convert to seconds only as a separately labeled derived value for a mechanic cross-checked with official evidence."
        )
        item["evidence_urls"] = ";".join(SOURCES)
        return item

    if low == "dps":
        return entry("combat_output", "Damage per second by source field name; output rules depend on the owning mechanic.", "damage_points_per_second_by_field_name", "field_name", "medium", "Do not infer per-hit damage without checking timing, burst, cooldown and multi-hit rules.")

    if low in {"hitpoints", "health", "hp", "maxhealth", "maxhitpoints"}:
        return entry("health", "Health/hitpoint pool.", "game_hitpoint_points", "field_name", "medium", "Display raw hitpoints; do not infer resistance or healing rules.")

    if "permil" in low:
        return entry("modifier", "Per-thousand modifier by field name; exact formula is mechanic-specific.", "per_mille_named", "field_name", "medium", "Keep raw value and document the formula before displaying as a percentage.")

    if "percent" in low or "percentage" in low or low.endswith("pct"):
        return entry("modifier", "Percentage-related parameter; multiplier, reduction, chance or percentage-point meaning is contextual.", "percent_named_contextual", "field_name", "medium", "Do not infer whether 100 means 100% or a 1.0 multiplier.")

    if any(token in low for token in ("radius", "range", "distance")):
        return entry("spatial", "Range/radius/distance parameter; internal spatial unit is unknown.", "unknown_internal_distance_unit", "field_name_only", "low", "Keep raw; do not convert to tiles without mechanic-specific validation.")

    if re.search(r"(time|delay|duration|cooldown|interval|timer|tick|hit|travel|spawn).*(ms|msec|milliseconds)$", low):
        return entry("timing", "Time value with an explicit millisecond suffix.", "milliseconds", "explicit_field_suffix", "high", "Convert only using the suffix and retain the raw value.")

    if re.search(r"(time|delay|duration|cooldown|interval|timer).*(seconds|secs|sec)$", low):
        return entry("timing", "Time value with an explicit seconds suffix.", "seconds", "explicit_field_suffix", "high", "Convert only using the suffix and retain the raw value.")

    compact_units = {"s": "seconds", "m": "minutes", "h": "hours", "d": "days"}
    for prefix in ("buildtime", "upgradetime", "traintime", "researchtime"):
        suffix = low[len(prefix):] if low.startswith(prefix) else ""
        if suffix in compact_units:
            return entry("timing", "Time value with an explicit compact unit suffix.", compact_units[suffix], "explicit_field_suffix", "high", "Retain the raw value and display the explicit unit.")

    if low.endswith("time") or any(token in low for token in ("cooldown", "delay", "interval", "timer")):
        return entry("timing", "Time/cooldown/delay parameter without an explicit unit in the field name.", "unknown", "not_established", "low", "Do not convert to seconds until mechanic-specific evidence confirms the unit.")

    if low == "speed":
        if "projectile" in filename:
            group, meaning = "projectile_motion", "Projectile travel-speed parameter; internal unit is unknown."
        elif filename in {"characters.csv", "heroes.csv", "pets.csv", "guardians.csv", "capital_characters.csv"}:
            group, meaning = "movement", "Character movement-speed parameter; internal unit is unknown."
        else:
            group, meaning = "motion", "Speed parameter; exact meaning depends on table and mechanic."
        return entry(group, meaning, "unknown_internal_game_unit", "table_context_only", "low", "Show raw only; do not convert to tiles/second or physical units.")

    if low.endswith("speed"):
        return entry("motion", "Movement/speed-related value; exact meaning is table-specific.", "unknown_internal_game_unit", "field_name_only", "low", "Keep raw; do not apply a physical-unit conversion.")

    if low in {"damage", "altdamage"} or low.startswith(("damage2", "diedamage")):
        return entry("damage", "Damage parameter; per-hit, per-tick, area or conditional application depends on the owning mechanic.", "game_damage_value_context_dependent", "field_and_table_context", "medium_for_category_low_for_exact_application", "Keep raw and retain the owning entity/ability/projectile context.")

    if any(token in low for token in ("count", "num", "amount", "numberof")):
        return entry("count", "Count/quantity/capacity parameter.", "count", "field_name", "medium", "Check whether the value is per-target, per-burst, per-level or a global cap.")

    reference_tokens = ("projectile", "spell", "weapon", "specialability", "summontroop", "module", "archetype", "guardian")
    if any(token in low for token in reference_tokens) and not any(token in low for token in ("speed", "damage", "count", "time", "range", "radius")):
        return entry("cross_table_reference", "Likely reference to another configured game entity; resolve through its source table.", "not_applicable", "field_and_table_context", "medium", "Resolve the reference; do not display a raw ID as a player stat.")

    if declared_type.lower() in {"boolean", "bool"}:
        return entry("boolean_rule", "Boolean configuration flag.", "boolean", "declared_csv_type", "high", "Display true/false and retain the original source value.")

    return entry("other", "Unmapped configuration field; preserve the original field and raw value.")

def review_flags(record: dict) -> list[str]:
    table = str(record.get("table") or "")
    section = str(record.get("section") or "")
    entity = str(record.get("entity") or "")
    explicit = record.get("explicit_fields") or {}
    effective = record.get("effective_fields") or {}
    context = " ".join((table, section, entity, " ".join(explicit.keys())))
    result = []
    if TEST_RE.search(context):
        result.append("test_debug_placeholder_or_deprecation_candidate")
    if EVENT_RE.search(" ".join((table, section, entity))):
        result.append("event_or_seasonal_context_candidate")
    if MODE_RE.search(table):
        result.append("game_mode_or_subgame_context")
    keys = {str(key).lower().replace("_", "") for key in effective}
    time_keys = {"starttime", "endtime", "startdate", "enddate", "validfrom", "validto", "season", "seasonid", "eventid", "eventstart", "eventend", "availability"}
    if keys.intersection(time_keys):
        result.append("time_window_or_rotation_field_present")
    return result

def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog-dir", required=True)
    parser.add_argument("--mechanics-atlas", required=True)
    parser.add_argument("--provenance", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    catalog = Path(args.catalog_dir)
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    schema = json.loads((catalog / "all-table-schema.json").read_text(encoding="utf-8"))
    atlas = json.loads(Path(args.mechanics_atlas).read_text(encoding="utf-8"))
    fingerprint = provenance.get("fingerprint")
    if fingerprint != schema.get("fingerprint") or fingerprint != atlas.get("fingerprint"):
        raise RuntimeError("Fingerprint mismatch across provenance, catalog and mechanics atlas.")

    verified_files = {item["file"] for item in provenance.get("files", []) if item.get("sha1_verified") is True}
    fields = []
    for table_info in schema.get("tables", []):
        table_name = table_info.get("table", "")
        for field_info in table_info.get("fields", []):
            field_name = field_info.get("field", "")
            fields.append({
                "table": table_name,
                "field": field_name,
                "declared_type": field_info.get("type", ""),
                "schema_category": field_info.get("category", ""),
                "source_sha1_verified": table_name in verified_files,
                **classify(table_name, field_name, field_info.get("type", ""))
            })

    lifecycle = []
    flag_counts = Counter()
    records_checked = 0
    records_verified = 0
    records_path = catalog / "all-config-records.jsonl"
    with records_path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            record = json.loads(line)
            records_checked += 1
            source_ok = record.get("table") in verified_files
            records_verified += int(source_ok)
            reasons = review_flags(record)
            if not reasons:
                continue
            flag_counts.update(reasons)
            lifecycle.append({
                "table": record.get("table", ""),
                "entity": record.get("entity", ""),
                "level_field": record.get("level_field", ""),
                "level": record.get("level", ""),
                "section": record.get("section", ""),
                "source_row": record.get("source_row", ""),
                "source_sha1_verified": source_ok,
                "asset_presence_status": "official_asset_hash_verified" if source_ok else "source_hash_unverified",
                "runtime_status": "not_determined_from_csv_asset_presence_alone",
                "review_flags": ";".join(reasons),
                "review_note": "Review candidate only; flags do not prove inactive, obsolete, test-only or unavailable status."
            })

    write_csv(output / "field-semantics-index.csv", fields,
              ["table", "field", "declared_type", "schema_category", "source_sha1_verified", "group", "meaning", "unit", "unit_evidence", "confidence", "display_rule", "evidence_urls"])
    write_csv(output / "lifecycle-review-candidates.csv", lifecycle,
              ["table", "entity", "level_field", "level", "section", "source_row", "source_sha1_verified", "asset_presence_status", "runtime_status", "review_flags", "review_note"])

    summary = {
        "fingerprint": fingerprint,
        "source_csv_count": len(provenance.get("files", [])),
        "verified_csv_count": len(verified_files),
        "catalog_record_count": records_checked,
        "verified_record_count": records_verified,
        "field_definition_count": len(fields),
        "field_groups": dict(Counter(row["group"] for row in fields)),
        "lifecycle_review_count": len(lifecycle),
        "flag_counts": dict(flag_counts),
        "runtime_status_policy": "CSV asset presence does not prove current live-game status; no active/inactive label is inferred.",
        "attack_speed_policy": "Milliseconds are cross-checked for selected defenses only; other AttackSpeed/AltAttackSpeed values remain raw pending validation.",
        "official_evidence": [{"url": SOURCES[0]}, {"url": SOURCES[1]}]
    }
    (output / "data-quality-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    report_lines = [
        "# COC-LIO — Data confidence/currentness audit",
        "",
        f"- Fingerprint: {fingerprint}",
        f"- Official CSV hashes verified: {len(verified_files)}/{summary['source_csv_count']}",
        f"- Record snapshots checked: {records_checked:,}",
        f"- Records linked to verified files: {records_verified:,}",
        f"- Table/field definitions: {len(fields):,}",
        f"- Lifecycle review candidates: {len(lifecycle):,}",
        "",
        "## Currentness limitation",
        "",
        "**A row in an official CDN CSV does not prove that it is active in live battles or currently available to players.** This audit does not infer active/inactive/removed status from asset presence alone.",
        "",
        "## Field semantics",
        "",
        "field-semantics-index.csv supplies cautious meaning, confidence, unit evidence and a safe display rule for every table/field pair.",
        "- AttackSpeed: milliseconds are cross-checked for selected defenses only; this is not universal proof for every table, ability or mode.",
        "- Speed and spatial range: internal units remain unknown; no tiles/second or physical conversion is assumed.",
        "- Damage: per-hit, per-tick, area or conditional meaning depends on the owning mechanic.",
        "- Generic time/cooldown/delay values are not converted without an explicit unit suffix or independent evidence.",
        "",
        "## Lifecycle review",
        "",
        "lifecycle-review-candidates.csv flags event/season context, test/debug/deprecated markers, special game modes and time-window fields. These are review hints only, not proof of obsolescence.",
        "",
        "## Official Supercell cross-checks",
        f"- [Balance changes — 28 Jan 2026]({SOURCES[0]}): Multi Archer Tower 500 → 600 ms; Revenge Tower 300 → 350 ms.",
        f"- [State of Gameplay — 22 May 2026]({SOURCES[1]}): published Air Bombs and Roaster Attack Speed values.",
        "",
        "## Output files",
        "- field-semantics-index.csv",
        "- lifecycle-review-candidates.csv",
        "- data-quality-summary.json",
        "- REPORT_DATA_CONFIDENCE.md",
        ""
    ]
    (output / "REPORT_DATA_CONFIDENCE.md").write_text("\n".join(report_lines), encoding="utf-8")

    if records_checked < 40000 or len(fields) < 3000 or records_verified != records_checked:
        raise RuntimeError("Incomplete or unverified CSV coverage.")
    if not verified_files:
        raise RuntimeError("No SHA-1-verified official CSV files found.")
    if not any(row["field"] == "AttackSpeed" and "supercell.com" in row.get("evidence_urls", "") for row in fields):
        raise RuntimeError("Official AttackSpeed cross-check evidence is missing.")
    if any(row["runtime_status"] != "not_determined_from_csv_asset_presence_alone" for row in lifecycle):
        raise RuntimeError("Unexpected inferred live-game status.")
    print(f"Data confidence audit passed: {len(verified_files)}/{summary['source_csv_count']} verified CSVs; {records_checked} records; {len(fields)} field definitions; {len(lifecycle)} review candidates; no live status inferred.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
