#!/usr/bin/env python3
"""Create cautious field-semantics and lifecycle-review indexes for official CoC CSV data."""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter
from pathlib import Path

OFFICIAL_SOURCES = [
    "https://supercell.com/en/games/clashofclans/blog/news/balance-changes-4/",
    "https://supercell.com/en/games/clashofclans/blog/news/state-of-gameplay-part-2/",
]
TEST_RE = re.compile(r"(?<![a-z0-9])(test|debug|dummy|placeholder|unused|deprecated|obsolete|temp)(?![a-z0-9])", re.I)
EVENT_RE = re.compile(r"(seasonal|season|event|challenge|gold.?pass|clan.?games|holiday|halloween|christmas|lunar|anniversary)", re.I)
MODE_RE = re.compile(r"(^|[/_. -])(capital|builder|war|cwl|legend|ranked|friendly|raid)([/_. -]|$)", re.I)
TIME_SUFFIXES = [
    (r"(?:TIME|DELAY|DURATION|COOLDOWN|INTERVAL|TIMER|TICK|HIT|TRAVEL|SPAWN).*?(?:MS|MSEC|MILLISECONDS)$", "milliseconds"),
    (r"(?:SECONDS|SECS|SEC)$", "seconds"), (r"(?:MINUTES|MINS|MIN)$", "minutes"),
    (r"(?:HOURS|HRS|HR)$", "hours"), (r"(?:DAYS|DAY)$", "days"),
    (r"^(?:BuildTime|UpgradeTime|TrainTime|ResearchTime)S$", "seconds"),
    (r"^(?:BuildTime|UpgradeTime|TrainTime|ResearchTime)M$", "minutes"),
    (r"^(?:BuildTime|UpgradeTime|TrainTime|ResearchTime)H$", "hours"),
    (r"^(?:BuildTime|UpgradeTime|TrainTime|ResearchTime)D$", "days"),
]

def semantics(table: str, name: str, declared_type: str) -> dict:
    n, low, filename = name.strip(), name.strip().lower(), Path(table).name.lower()
    row = dict(group="other_configuration", meaning="Not mapped; preserve the source field and raw value.",
               unit="unknown", evidence="not_established", confidence="low",
               display_rule="Show raw technical data only; do not convert or calculate from this field.", evidence_urls="")
    def setv(group, meaning, unit, evidence, confidence, rule, urls=""):
        return dict(group=group, meaning=meaning, unit=unit, evidence=evidence, confidence=confidence, display_rule=rule, evidence_urls=urls)
    if low in {"name", "tid", "id", "globalid", "dataid", "uid", "guid"} or low.endswith("globalid"):
        return setv("identifier", "Entity identifier or localization/reference key.", "not_applicable", "identifier_field", "high", "Display as an identifier, not a combat statistic.")
    if low in {"attackspeed", "altattackspeed"}:
        return setv("attack_timing", "Attack interval/speed parameter. Official Supercell notes publish matching values in milliseconds for selected defenses; validate each mechanic and mode separately.", "milliseconds_assumption_for_cross_checked_mechanics", "official_cross_check_not_universal_proof", "medium_for_cross_checked_mechanics_else_unconfirmed", "Keep raw value. Convert to seconds only in a separately labeled derived field for an entity/mode validated against official evidence.", ";".join(OFFICIAL_SOURCES))
    if low == "dps":
        return setv("combat_output", "Damage per second field by source name; check how the owning mechanic defines its output.", "damage_points_per_second_by_field_name", "field_name", "medium", "Do not infer per-hit damage without checking timing, burst, cooldown and multi-hit rules.")
    if low in {"hitpoints", "health", "hp", "maxhealth", "maxhitpoints"}:
        return setv("health", "Health/hitpoint pool.", "game_hitpoint_points", "field_name", "medium", "Display raw hitpoints; do not infer damage reduction or healing rules.")
    if "permil" in low:
        return setv("ratio_or_modifier", "Per-mille (per-thousand) modifier by field name; exact formula depends on the owning mechanic.", "per_mille_named", "field_name", "medium", "Preserve the raw integer and document the formula before displaying a percentage.")
    if "percent" in low or "percentage" in low or low.endswith("pct"):
        return setv("ratio_or_modifier", "Percentage-related parameter; multiplier, reduction, chance or percentage-point meaning is contextual.", "percent_named_contextual", "field_name", "medium", "Do not infer whether 100 means 100% or a 1.0 multiplier without checking the owning mechanic.")
    if any(x in low for x in ("radius", "range", "distance")):
        return setv("spatial_mechanics", "Range/radius/distance parameter; internal spatial unit is unknown.", "unknown_internal_distance_unit", "field_name_only", "low", "Keep raw value; do not convert to tiles without mechanic-specific validation.")
    if low.endswith("delay") or low.endswith("time") or any(x in low for x in ("cooldown", "interval", "timer")):
        return setv("time_and_cooldown", "Time/cooldown/delay parameter without an explicit unit in its field name.", "unknown", "not_established", "low", "Do not convert to seconds until a mechanic-specific source confirms the unit.")
    if low in {"count", "num", "amount", "numberof"} or low.startswith(("count", "num", "amount", "numberof")):
        return setv("count_or_capacity", "Count/quantity/capacity parameter.", "count", "field_name", "medium", "Check whether it is a per-target, burst, level or global cap.")
    if any(x in low for x in ("projectile", "spell", "weapon", "specialability", "summontroop", "module", "archetype", "guardian")) and not any(x in low for x in ("speed", "damage", "count", "time", "range", "radius")):
        return setv("ross_table_reference", "Likely reference to another configured game entity; resolve through its source table.", "not_applicable", "field_name_and_table_context", "medium", "Resolve the reference; do not show raw id as a player stat.")
    if declared_type.lower() in {"boolean", "bool"}:
        return setv("oolean_rule", "Boolean configuration flag.", "boolean", "declared_csv_type", "high", "Display true/false and retain raw value.")
    return base


def flags(record: dict) -> list[str]:
    table, section, entity = (str(record.get(x) or "") for x in ("table", "section", "entity"))
    context = " ".join((table, section, entity, " ".join((record.get("explicit_fields") or {}).keys())))
    out = []
    if TEST.search(context): out.append("test_debug_placeholder_or_deprecation_candidate")
    if EVENT.search(" ".join((table, section, entity))): out.append("event_or_seasonal_context_candidate")
    if MODE.search(table): out.append("game_mode_or_subgame_context")
    keys = {str(k).lower().replace("_", "") for k in (record.get("effective_fields") or {})}
    if keys.intersection({"starttime","endtime","startdate","enddate","validfrom","validto","season","seasonid","eventid","eventstart","eventend","availability"}): out.append("time_window_or_rotation_field_present")
    return out

def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns); w.writeheader(); w.writerows(rows)

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("catalog-dir", "mechanics-atlas", "provenance", "output-dir"): ap.add_argument("--" + arg, required=True)
    a = ap.parse_args(); catalog, out = Path(a.catalog_dir), Path(a.output_dir); out.mkdir(parents=True, exist_ok=True)
    prov = json.loads(Path(a.provenance).read_text(encoding="utf-8"))
    schema = json.loads((catalog/"all-table-schema.json").read_text(encoding="utf-8"))
    atlas = json.loads(Path(a.mechanics_atlas).read_text(encoding="utf-8"))
    fp = prov.get("fingerprint")
    if fp != schema.get("fingerprint") or fp != atlas.get("fingerprint"): raise RuntimeError("fingerprint mismatch")
    verified = {x["file"] for x in prov.get("files", []) if x.get("sha1_verified") is True}
    fields = []
    for t in schema.get("tables", []):
        for f in t.get("fields", []):
            s = classify(t.get("table", ""), f.get("field", ""), f.get("type", ""))
            fields.append({"table":t.get("table"),"field":f.get("field"),"declared_type":f.get("type",""),"schema_category":f.get("category","",),"source_sha1_verified":t.get("table") in verified,**s})
    lite, cnt = [], Counter(); checked = vrec = 0
    with (catalog/"all-config-records.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            r = json.loads(line); checked+=1; ok = r.get("table") in verified; vrec += int(ok); reasons = flags(r)
            if not reasons: continue
            cnt.update(reasons)
            lite.append({"table":r.get("table", ""),"entity":r.get("entity",""),"level_field":r.get("level_field",""),"level":r.get("level",""),"section":r.get("section",""),"source_row":r.get("source_row",""),"source_sha1_verified":ok,"asset_presence_status":"official_asset_hash_verified" if ok else "source_hash_unverified","runtime_status":"not_determined_from_csv_asset_presence_alone","review_flags":";".join(reasons),"review_note":"Review hint only; not proof of inactive/obsolete/test-only/unavailable"})
    write_csv(out/"field-semantics-index.csv",fields,["table","field","declared_type","schema_category","source_sha1_verified","group","meaning","unit","unit_evidence","confidence","display_rule","evidence_urls"])
    write_csv(out/"lifecycle-review-candidates.csv",lite,["table","entity","level_field","level","section","source_row","source_sha1_verified","asset_presence_status","runtime_status","review_flags","review_note"])
    sum = {"fingerprint":fp,"source_csv_count":len(prov.get("files",[])),"verified_csv_count":len(verified),"catalog_record_count":checked,"verified_record_count":vrec,"field_definition_count":len(fields),"field_groups":dict(Counter(x["group"] for x in fields)),"lifecycle_review_count":len(lite),"flag_counts":dict(cnt),"runtime_status_policy":"CSV asset presence does not prove current live-game status; no active/inactive label is inferred.","attack_speed_policy":"Milliseconds cross-checked for selected defenses only; other values remain raw pending validation","official_evidence":[{"url":SOURCES[0]},{"url":SOURCES[1]}]}
    (out/"data-quality-summary.json").write_text(json.dumps(sum,indent=2),encoding="utf-8")
    lines = ["# COC-LIO — Data confidence/currentness audit","",f"- Fingerprint: {}".format(fp),f"- SOURCE CSV hashes verified: {/}/{}".format(len(verified),sum.get("source_csv_count")),f"- Record snapshots: {}".format(checked),f"- Field definitions: {}".format(len(fields)),f"- Review candidates: {}".format(len(lite)),"","## Currentness limitation","","**Asset presence in CDN CSV does not prove active live-game or currently available status.**","","## Field semantics","","field-semantics-index.csv supplies meaning, confidence and unit evidence.","- AttackSpeed: milliseconds confirmed for selected defenses only; not universal.","- Speed and range: unknown internal units; no tiles/second is assumed.","- Damage: per-hit/per-tick/area/conditional meaning depends on the mechanic.","- Generic time/cooldown/delay fields are not converted without evidence.","","## Lifecycle review","","lifecycle-review-candidates.csv flags event/season, test/debug/deprecated, mode and time-window candidates only; not proof of obsolete data.","","## Official cross-checks","",f"- [28 Jan 2026][{SOURCES[0]}]: Multi Archer Tower 500 → 600 ms, Revenge Tower 300 → 350 ms.",&"- [22 May 2026][{SOURCES[1]}]: Air Bombs and Roaster attack speed values.","","## Confirming live status","","1. Capture current client fingerprint.","2. Verify the entity in current game UI, official release notes or live battle.","3. Compare the values with official change notes or in-game observation.","4. Store raw and derived values separately with evidence.","","## Outputs","","field-semantics-index.csv","lifecycle-review-candidates.csv","data-quality-summary.json","REPORT_DATA_CONFIDENCE.md"]
    (out/"REPORT_DATA_CONFIDENCE.md").write_text("\n".join(lines),", encoding="utf-8")
    if checked<40000 or len(fields)<3000 or vrec!=checked: raise RuntimeError("Incomplete or unverified CSV coverage")
    if not any(x.get("field")=="AttackSpeed" and "supercell.com" in x.get("evidence_urls","") for x in fields): raise RuntimeError("AttackSpeed official evidence missing")
    if any(x.get("runtime_status")!="not_determined_from_csv_asset_presence_alone" for x in lite): raise RuntimeError("Runtime status flags must remain unconfirmed")
    print(f"Audit passed: {len(verified)}/{sum.get('source_csv_count')} CSV hashes, {checked} records, {len(fields)} field/field definitions, {len(lite)} review candidates; no live status assumed.")
    return 0
if __name__ == "__main__": raise SystemExit(main())