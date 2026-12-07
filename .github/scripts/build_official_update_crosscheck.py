#!/usr/bin/env python3
"""Cross-check Town Hall 19 / Clash of Titans config against Supercell's 16 Nov 2026 notes."""
from __future__ import annotations
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

SOURCE_URL = "https://supercell.com/en/games/clashofclans/blog/release-notes/the-clash-of-titans-update-is-rolling-out/"
SOURCE_DATE = "2026-11-16"

def load_records(path: Path):
    by_entity = defaultdict(list)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                by_entity[(row.get("table"), row.get("entity"))].append(row)
    for rows in by_entity.values():
        rows.sort(key=lambda row: row.get("source_row", 0))
    return by_entity

def at_level(rows, level):
    return next((row for row in rows if str(row.get("level") or "") == str(level)), None)

def at_ordinal(rows, ordinal):
    return next((row for row in rows if int(row.get("entity_row_ordinal") or 0) == ordinal), None)

def values(row):
    return (row or {}).get("effective_fields", {})

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", required=True)
    parser.add_argument("--provenance", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    verified = {item["file"] for item in provenance.get("files", []) if item.get("sha1_verified") is True}
    if len(verified) < 100 or provenance.get("failures"):
        raise RuntimeError("Requires a complete SHA-1-verified official snapshot.")

    index = load_records(Path(args.records))
    checks = []

    def add(table, entity, record, field, expected, topic, note, transform=None):
        raw = values(record).get(field, "")
        compared = str(raw)
        if transform:
            try:
                compared = str(transform(raw, record))
            except Exception:
                compared = ""
        status = "match" if compared == str(expected) else "mismatch"
        checks.append({
            "official_date": SOURCE_DATE, "source_url": SOURCE_URL, "official_topic": topic,
            "table": table, "entity": entity,
            "level_or_ordinal": str(record.get("level") or record.get("entity_row_ordinal") or "") if record else "",
            "field": field, "expected_from_official_note": str(expected), "raw_csv_value": str(raw),
            "compared_value": compared, "comparison": status, "source_sha1_verified": table in verified,
            "scope_note": note
        })
        return status == "match"

    def check_level(table, entity, level, field, expected, topic, note, transform=None):
        row = at_level(index.get((table, entity), []), level)
        return add(table, entity, row, field, expected, topic, note, transform)

    # Spiky Tower HP and reflected percentage. SpikeDamagePermilHp is a per-mille field.
    for level, hp, permil in (("1", "5959", "60"), ("2", "6363", "90")):
        check_level("logic/buildings.csv", "Spiky Tower", level, "Hitpoints", hp,
                    "Spiky Tower hitpoints", "Official note: level 1/2 HP is 5,959/6,363.")
        check_level("logic/buildings.csv", "Spiky Tower", level, "SpikeDamagePermilHp", permil,
                    "Spiky Tower reflected damage", "Raw 60/90 per-mille values correspond to 6%/9% max HP.")
        check_level("logic/buildings.csv", "Spiky Tower", level, "TownHallLevel", "19",
                    "Spiky Tower unlock", "Official note: unlocks at Town Hall 19.")
        ability = at_level(index.get(("logic/special_abilities.csv", "SpikyTowerBattleClip"), []), level)
        add("logic/special_abilities.csv", "SpikyTowerBattleClip", ability, "ActiveOnAttackBegin", "TRUE",
            "Spiky Tower linked battle ability", "Ability level is linked by SpecialAbilitiesLevel from the matching building level.")

    # Firecracker Tower. Rocket damage is a derived consistency check; spark damage is in the Hit Spell.
    for level, hp, dps, rocket_damage, spark_damage, projectile_name in (
        ("1", "6500", "270", "483", "365", "Firecracker Tower Projectile"),
        ("2", "6700", "280", "501", "385", "Firecracker Tower Projectile 2"),
    ):
        building = at_level(index.get(("logic/buildings.csv", "Firecracker Tower"), []), level)
        check_level("logic/buildings.csv", "Firecracker Tower", level, "Hitpoints", hp,
                    "Firecracker Tower HP", "Official note: level 1/2 HP is 6,500/6,700.")
        check_level("logic/buildings.csv", "Firecracker Tower", level, "DPS", dps,
                    "Firecracker Tower DPS", "Compare raw DPS to release-note combat output.")
        check_level("logic/buildings.csv", "Firecracker Tower", level, "AttackSpeed", "1792",
                    "Firecracker Tower attack interval", "1,792 raw is approximately 1.8 seconds only under the millisecond assumption.")
        add("logic/buildings.csv", "Firecracker Tower", building, "Projectile", projectile_name,
            "Firecracker Tower projectile reference", "Level-matched projectile must be referenced by the building.")
        if building:
            raw = values(building)
            estimate = str(math.floor(float(raw.get("DPS", 0)) * float(raw.get("AttackSpeed", 0)) / 1000.0))
            add("logic/buildings.csv", "Firecracker Tower", building, "DPS×AttackSpeed/1000 (derived floor)",
                rocket_damage, "Firecracker Tower rocket damage",
                "Derived consistency check, not a directly stored Damage field.",
                lambda _raw, _row, value=estimate: value)
        projectile = at_ordinal(index.get(("logic/projectiles.csv", projectile_name), []), 1)
        add("logic/projectiles.csv", projectile_name, projectile, "HitSpell", "Firecracker Tower Hit Spell",
            "Firecracker Tower hit spell reference", "Projectile points to the shared Hit Spell.")
        spell_level = values(projectile).get("HitSpellLevel", "") if projectile else ""
        spell = at_level(index.get(("logic/spells.csv", "Firecracker Tower Hit Spell"), []), spell_level) if spell_level else None
        add("logic/spells.csv", "Firecracker Tower Hit Spell", spell, "Damage", spark_damage,
            "Firecracker Tower spark spray damage", "Hit Spell damage matches the published 365/385 spark-spray value.")

    # Heroic Spell's published per-level values; keep raw radius and duration fields unconverted.
    heroic = [("34", "5", "2"), ("36", "6", "3"), ("38", "7", "3"), ("40", "8", "4")]
    for level, (shield, speed, secondary_speed) in enumerate(heroic, 1):
        for field, expected, topic, note in (
            ("ShieldProtectionPercent", shield, "Heroic Spell damage reduction", "Official level-specific percentage."),
            ("SpeedBoost", speed, "Heroic Spell movement boost", "Official main movement boost value."),
            ("SpeedBoost2", secondary_speed, "Heroic Spell secondary movement value", "Numerical comparison only; exact field semantics remain contextual."),
            ("ImmunityWalls", "TRUE", "Heroic Spell wall interaction", "Official note says affected ground troops can walk through Walls."),
            ("ImmunitySiegeMachines", "TRUE", "Heroic Spell Siege Machine restriction", "Official note says Siege Machines are not affected."),
            ("ImmunityTotems", "TRUE", "Heroic Spell Totem restriction", "Official note says Totems are not affected."),
        ):
            check_level("logic/spells.csv", "Heroic Spell", str(level), field, expected, topic, note)

    # Squad Barracks has 12 levels, one unlocked from each Town Hall 8–19.
    barracks = index.get(("logic/buildings.csv", "Squad Barracks"), [])
    for level in range(1, 13):
        check_level("logic/buildings.csv", "Squad Barracks", str(level), "TownHallLevel", str(level + 7),
                    "Squad Barracks TH unlock progression", "Official note: 12 levels, Town Hall 8 through 19.")
    checks.append({
        "official_date": SOURCE_DATE, "source_url": SOURCE_URL, "official_topic": "Squad Barracks level count",
        "table": "logic/buildings.csv", "entity": "Squad Barracks", "level_or_ordinal": "",
        "field": "indexed row count", "expected_from_official_note": "12", "raw_csv_value": str(len(barracks)),
        "compared_value": str(len(barracks)), "comparison": "match" if len(barracks) == 12 else "mismatch",
        "source_sha1_verified": "logic/buildings.csv" in verified, "scope_note": "Count of rows in the Squad Barracks entity block."
    })

    # The 12 squad compositions named in the official launch list.
    squad_specs = {
        "Barcher Squad": ("Barbarian;Archer", "15;15"),
        "Giant Wizard Squad": ("Giant;Wizard", "3;5"),
        "Wall Breaker Squad": ("Wall Breaker", "5"),
        "Minion Squad": ("Minion", "8"),
        "Balloon Squad": ("Balloon", "4"),
        "Golemwitch Squad": ("Golem;Witch", "1;4"),
        "Hog Rider Squad": ("Hog Rider", "12"),
        "Miner Squad": ("Miner", "10"),
        "Healer Squad": ("Healer;Balloon", "5;1"),
        "PEKKA Etitan Squad": ("PEKKA;Electro Titan", "1;1"),
        "Dragon Squad": ("Dragon;Dragon Rider", "2;2"),
        "Baby Dragon Squad": ("Baby Dragon", "3"),
    }
    for squad, (characters, counts) in squad_specs.items():
        row = at_ordinal(index.get(("logic/squads.csv", squad), []), 1)
        add("logic/squads.csv", squad, row, "Characters", characters,
            "Squad composition", "Internal CSV label mapped to the official player-facing Squad name.")
        add("logic/squads.csv", squad, row, "Counts", counts,
            "Squad composition", "Member counts align positionally with the Characters list.")

    # Squad ability values listed in the official article.
    ability_specs = [
        ("SquadInvisibilityAbility", "1", "DeactivateAfterTime", "3000", "Squad Stealthy Start", "Official note: 3 seconds."),
        ("SquadInvisibilityAbility", "2", "DeactivateAfterTime", "4000", "Squad Stealthy Start", "Official note: 4 seconds at the higher ability tier."),
        ("SquadTrapShieldAbility", "1", "TrapShieldProtectionPercent", "15", "Balloon Squad Trap Sense", "Official note: 15%."),
        ("SquadTrapShieldAbility", "2", "TrapShieldProtectionPercent", "20", "Balloon Squad Trap Sense", "Official note: 20% at the higher ability tier."),
        ("HogRiderSquadTrapShieldAbility", "1", "TrapShieldProtectionPercent", "30", "Hog Rider Squad Trap Sense", "Official note: 30%."),
        ("HogRiderSquadTrapShieldAbility", "2", "TrapShieldProtectionPercent", "40", "Hog Rider Squad Trap Sense", "Official note: 40% at the higher ability tier."),
        ("MinerSquadTrapShieldAbility", "1", "TrapShieldProtectionPercent", "30", "Miner Squad Trap Sense", "Official note: 30%."),
        ("MinerSquadTrapShieldAbility", "2", "TrapShieldProtectionPercent", "40", "Miner Squad Trap Sense", "Official note: 40% at the higher ability tier."),
        ("SquadDeployShieldAbility", "1", "DeactivateAfterTime", "2000", "Squad Shielded Start", "Official note: 2 seconds."),
        ("SquadDeployShieldAbility", "2", "DeactivateAfterTime", "3000", "Squad Shielded Start", "Official note: 3 seconds at the higher ability tier."),
        ("SquadSharedTargetAbility", "1", "SquadSharedTargeting", "TRUE", "P.E.K.K.A Titan Squad Focus Attack", "Official note: members share the same target."),
    ]
    for ability, level, field, expected, topic, note in ability_specs:
        check_level("logic/special_abilities.csv", ability, level, field, expected, topic, note)

    # Smasher: preserve VisualLevel separately from row order, since its visual
    # tier is capped at 5 while the official release describes progression to level 10.
    smasher = index.get(("logic/characters.csv", "Smasher"), [])
    for ordinal in range(6, 11):
        row = at_ordinal(smasher, ordinal)
        expected_hp = str(12000 + (ordinal - 1) * 1000)
        expected_dps = str(500 + (ordinal - 1) * 50)
        add("logic/characters.csv", "Smasher", row, "Hitpoints", expected_hp,
            "Smasher progression", "Entity row ordinal; VisualLevel is a separate visual tier, capped at 5.")
        add("logic/characters.csv", "Smasher", row, "DPS", expected_dps,
            "Smasher progression", "Official note: +1,000 HP and +50 DPS per additional level.")
    checks.append({
        "official_date": SOURCE_DATE, "source_url": SOURCE_URL, "official_topic": "Smasher max level",
        "table": "logic/characters.csv", "entity": "Smasher", "level_or_ordinal": "",
        "field": "entity row count", "expected_from_official_note": "10", "raw_csv_value": str(len(smasher)),
        "compared_value": str(len(smasher)), "comparison": "match" if len(smasher) == 10 else "mismatch",
        "source_sha1_verified": "logic/characters.csv" in verified,
        "scope_note": "Source-order rows are retained separately; they are not silently substituted for VisualLevel."
    })

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    columns = [
        "official_date", "source_url", "official_topic", "table", "entity", "level_or_ordinal",
        "field", "expected_from_official_note", "raw_csv_value", "compared_value", "comparison",
        "source_sha1_verified", "scope_note"
    ]
    with (output / "official-clash-of-titans-crosscheck.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(checks)

    counts = defaultdict(int)
    for row in checks:
        counts[row["comparison"]] += 1
    summary_path = output / "data-quality-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    summary["clash_of_titans_crosscheck_rows"] = len(checks)
    summary["clash_of_titans_crosscheck_counts"] = dict(counts)
    summary["clash_of_titans_release_date"] = SOURCE_DATE
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    report_path = output / "REPORT_DATA_CONFIDENCE.md"
    with report_path.open("a", encoding="utf-8") as report:
        report.write("\n## Clash of Titans / Town Hall 19 release-note cross-check\n\n")
        report.write(f"- Official source: {SOURCE_URL}\n- Compared rows: {len(checks)}\n")
        report.write(f"- Matches: {counts['match']}\n- Mismatches: {counts['mismatch']}\n")
        report.write("- See official-clash-of-titans-crosscheck.csv for the row-level comparisons.\n")
        report.write("- Smasher source-row ordinal is kept separately from VisualLevel; a match does not prove current live-game status.\n")
        report.write("- Firecracker Tower rocket damage is a derived DPS/interval consistency estimate, not a source Damage field.\n")

    if any(row["comparison"] != "match" for row in checks):
        bad = [row for row in checks if row["comparison"] != "match"]
        raise RuntimeError(f"Town Hall 19 cross-check failed: {len(bad)} of {len(checks)} rows; inspect official-clash-of-titans-crosscheck.csv.")
    if any(not row["source_sha1_verified"] for row in checks):
        raise RuntimeError("A Town Hall 19 comparison is not backed by a SHA-1-verified source CSV.")
    print(f"Clash of Titans audit passed: {len(checks)} rows; {counts['match']} matches; 0 mismatches.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
