#!/usr/bin/env python3
"""Build a linked mechanics atlas from decoded, SHA-1-verified Supercell CSV assets."""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

TABLES = {
    "logic/buildings.csv": ["BuildingLevel"],
    "logic/characters.csv": ["VisualLevel"],
    "logic/heroes.csv": ["VisualLevel"],
    "logic/pets.csv": ["TroopLevel"],
    "logic/guardians.csv": ["Level"],
    "logic/special_abilities.csv": ["Level"],
    "logic/projectiles.csv": [],
    "logic/weapons.csv": ["Level"],
    "logic/traps.csv": ["Level"],
    "logic/spells.csv": ["Level"],
    "logic/character_items.csv": ["Level"],
    "logic/squads.csv": [],
    "logic/capital_squads.csv": [],
    "logic/seasonal_defense.csv": [],
    "logic/seasonal_defense_archetypes.csv": [],
    "logic/seasonal_defense_modules.csv": [],
    "logic/battle_modifiers.csv": [],
    "logic/expendable_combat_items.csv": [],
    "logic/capital_buildings.csv": ["BuildingLevel"],
    "logic/capital_characters.csv": ["TroopLevel"],
    "logic/capital_projectiles.csv": [],
    "logic/capital_traps.csv": ["Level"],
    "logic/capital_spells.csv": ["Level"],
}
GROUPS = {
    "attack_timing": re.compile(r"^(AttackSpeed|AltAttackSpeed|CoolDownOverride|AltCoolDownOverride|NewTargetAttackDelay|AlternatePickNewTargetDelay|TargetKilledCooldownTimer|ActivationCooldown|ReflectCooldownMS|PrepareSpeed)$", re.I),
    "burst_and_multi_hit": re.compile(r"(Burst|AttackCount|NumMultiTargets|MultiHitsTarget|TimeBetweenHits|HitDelay|HitTime|AmmoCount|NumberOfHits|HitCnt|NumSpawns|CapitalAttackCount|AbilityAttackCount)", re.I),
    "projectile_and_travel": re.compile(r"(Projectile|TravelTime|DamageDelay|StopToTargetTime|RetargetRadius|RetargetTimer|Bounce|Penetrating|Ballistic|Trajectory|DontTrackTarget|ReturningProjectile|ScaleDamageByDistance|PullTarget|MaxHit|TargetPosRandomRadius)", re.I),
    "movement_and_displacement": re.compile(r"(Speed|Movement|Move|Pushback|Shockwave|TurnSpeed|Jump|Leap|Tornado|RadialThrow|WallMovement|RecallSpeed)", re.I),
    "targeting_and_selection": re.compile(r"(Target|Prefered|Preferred|TargetGroups|Targeting|PickNew|MinAttackRange|AttackRange|Immunity|Immune|Proximity|AlertRadius|CanTarget|FixedTargeting)", re.I),
    "secondary_damage_and_modifiers": re.compile(r"(Damage|DPS|Hitpoints|HitPoints|Health|Shield|Heal|Reflect|ExecuteHealth|SpikeDamage|ExtraHealth|HPMultiplier)", re.I),
    "summoning_and_spawning": re.compile(r"(Summon|Spawn|SecondaryTroop|AbilitySummonTroop|DebrisSummon|DefenceTroop|DefensiveTroop|BunkerTroop|SpawnedChar|Graveyard|EvolveToCharacter|UnitsToSpawn)", re.I),
    "status_effects_and_durations": re.compile(r"(Stun|Freeze|Frost|Poison|Slowdown|SlowDown|DurationMS|FadeTimeMS|LifeTime|Lifetime|RegenerationTime|ActiveAfterTime|DeactivateAfterTime|Immune|Immunity|Untargetable|PreventsHealing|Invisibility)", re.I),
    "ability_activation_and_conditions": re.compile(r"(SpecialAbilities|SpecialAbilitiesLevel|ActiveAfter|DeactivateAfter|PreActivation|PreDeactivation|MaxActivations|DisableAttacking|DisableRetargeting|DontActivate|TriggerCooldown|ActivationCooldown)", re.I),
    "equipment_modifiers": re.compile(r"(AttackSpeedPercentage|HealOnActivation|BoostAttackSpeedPercentage|AttackSpeedBoost|SpeedBoost|DamageBoost|BoostDamage|RecallSpeedBoost)", re.I),
    "squad_and_guardian_composition": re.compile(r"(Characters|Counts|Distances|SpawnPatterns|SpawnDelays|FrontDirection|CharacterDatas|CharacterLevels|SpawnAmounts|ActivationRadius|LeapTimeMS|LeapDistance|PatrolRadius|Strength)", re.I),
    "weapons_and_module_rules": re.compile(r"(Weapon|WeaponLevel|SpecialAbility|Modules|TotalModuleLevelThresholds|Archetypes|StatType|UpgradeData)", re.I),
    "battle_modifiers": re.compile(r"(DamageMultiplier|HPMultiplier|BuildingClass|Guardians|EpicEquipmentMinusLevels|LegendaryEquipmentMinusLevels)", re.I),
}
HIDDEN = re.compile(
    r"^(AttackSpeed|AltAttackSpeed|CoolDownOverride|AltCoolDownOverride|NewTargetAttackDelay|"
    r"AlternatePickNewTargetDelay|TargetKilledCooldownTimer|PrepareSpeed|BurstCount|BurstDelay|"
    r"AltBurstCount|AltBurstDelay|AttackCount|NumMultiTargets|AltNumMultiTargets|MultiHitsTarget|"
    r"ChainAttack.*|ChainShootingDistance|ProjectileBounces|Projectile|AltProjectile|"
    r"ProjectileOnActivation.*|ReflectProjectile|TargetedProjectile|PreActivationProjectile|"
    r"Speed|FixedTravelTime|MaxTravelTime|DamageDelay|StopToTargetTime|RetargetRadius|RetargetTimer|"
    r"MaxBounceDistance|Penetrating.*|MovementOffset.*|Pushback.*|ShockwavePushStrength|TurnSpeed|"
    r"Summon.*|Spawn.*|SpawnedTroop|SecondaryTroop.*|AbilitySummonTroop|DebrisSummon.*|"
    r"Damage|AltDamage|Damage2.*|DieDamage.*|DamagePermil.*|DamageMultiplier.*|ExtraDamage.*|"
    r"Stun.*|Freeze.*|Frost.*|Poison.*|Slowdown.*|SlowDown.*|DurationMS|FadeTimeMS|"
    r"ActiveAfter.*|DeactivateAfter.*|PreActivation.*|PreDeactivation.*|MaxActivations|"
    r"DisableAttacking|DisableRetargeting|DontActivate.*|TriggerCooldown.*|ActivationCooldown|"
    r"Reflect.*|Regeneration.*|HealOnActivation|HealthRecoveryPercent|RegenTime|"
    r"Hitpoints|HealthOverride|PercentHealthIncrease|DPS|AltDPS|DPSLv\\d+|"
    r"AttackRange|AltAttackRange|MinAttackRange|TargetGroups.*|AirTargets|GroundTargets|"
    r"MultiTargets|AltAirTargets|AltGroundTargets|AltMultiTargets|TargetableByGroundAndAir|"
    r"AttackSpeedPercentage|BoostAttackSpeedPercentage|"
    r"ProjectileVariantBy.*|DefaultProjectileVariant|TargetingConeAngle|"
    r"RandomHitPosition|RandomizeTarget|PreferredMovementTarget|PreferedTarget.*|"
    r"TargetAlwaysValidDuringAttack|PickNewTargetAfterPushback|RetargetAfterHit|"
    r"AttackMultipleBuildings|TargetingImmunityTotems|CustomTargetHit.*|"
    r"TriggerRadius|SpawnDelay|TimeBetweenSpawnsMs|SpawnInitialDelayMs|HitDelayMS|"
    r"DeployTimeMS|ChargingTimeMS|HitTimeMS|TimeBetweenHitsMS|FreezeTimeMS|StunTimeMS|"
    r"SummonLifetimeLimit|SummonsInheritMaster|AttackRange|MinAttackRange|"
    r"Weapon|WeaponLevel|HitSpell|HitSpellLevel|Characters|Counts|Distances|SpawnPatterns|"
    r"SpawnDelays|FrontDirection|SquadSpecialAbilities|SquadSpecialAbilitiesLevel|"
    r"MemberSpecialAbilities|MemberSpecialAbilitiesLevel|SpecialAbility|Modules|"
    r"TotalModuleLevelThresholds|Archetypes|StatType|UpgradeData|CharacterDatas|"
    r"CharacterLevels|SpawnAmounts|ActivationRadius|LeapTimeMS|LeapDistance|PatrolRadius|Strength)$",
    re.I,
)

# Expanded selection for internal combat/mechanics configuration in the same
# gameplay tables. These are source-backed candidates, not proof that a field
# is hidden from every UI surface or active in every battle mode.
EXTENDED_MECHANICS = re.compile(
    r"(Attack|Damage|Dmg|DPS|Hitpoint|Health|HPMultiplier|Target|Projectile|"
    r"Bounce|Penetrat|Travel|Ballistic|Trajectory|Speed|Movement|Move|Pushback|"
    r"Knock|Summon|Spawn|Troop|Unit|Defend|Defence|Defense|Bunker|Ammo|Reload|"
    r"Burst|Chain|Stun|Freeze|Poison|Frost|Slow|Shield|Heal|Regenerat|Reflect|"
    r"Immune|Immunit|Invisib|Untargetable|Resist|Armor|Armour|Radius|Range|"
    r"AOE|AoE|Area|Cone|Splash|Falloff|Tornado|Jump|Leap|Charge|Teleport|"
    r"Recall|Eject|Trap|Trigger|Activat|Deactivat|CoolDown|Cooldown|Delay|"
    r"Duration|Lifetime|LifeTime|TimeBetween|NumberOfHits|HitCnt|NumSpawns|"
    r"Strength|Scale.*Damage|Return|TrackTarget|Aim|Retarget|DestroyWalls|"
    r"CanAttack|CanTarget|HitsGround|GroundTargets|AirTargets|MaxHit|PullTarget|"
    r"WallMovement|Squad|Spell|Weapon|Crit|Execute|Debris|DieDamage|ExtraPower|"
    r"Absorb|Barrier|CarryOver|ConsumeDebris|Defender|SelfDamage|Evolve|Alert|"
    r"Proximity|RadialThrow|RopePull|RopeShoot|TombStone|UseHealthToHeal|"
    r"WakeUpSpeed|AttackCenter|AttackMode|AvoidNoise|ClampNegativeGround|"
    r"DefaultProjectile|ProjectileVariant|CopySpawn|CapitalAttack|CapitalTrigger|"
    r"SecondaryTarget|Targetable|TriggerTick|ScaleByTH|Boost|NoAttack|"
    r"IsJumper|IsTornado|SeasonalDefense|BuildingClass|StrengthWeight|"
    r"SpikeDamage|InheritHealth|ShieldProjectile|Shockwave|Shrink|"
    r"MaxSearchRadius|MinTriggerHousing|SpecialAbility|Ability|"
    r"DefensiveTroop|Graveyard|ForgesSpells|ForgesMiniSpells)",
    re.I,
)
VISUAL_OR_NON_COMBAT = re.compile(
    r"(Effect|Animation|ExportName|Icon|Picture|Skin|Texture|Material|Mesh|"
    r"Camera|Sound|Music|Gfx|Preview|Visual|StatBars|ActionFrame|Frame|"
    r"Timeline|DepthBias|SWF|VisOverride|ClipName|DefenderZ|TurretExcludeAmmo)",
    re.I,
)
NON_COMBAT_EXACT = {
    "AmmoClipShowsAmmo", "SpellForgeLevel", "UnitProduction", "UnitsInCamp",
    "ProducesUnitsOfType", "UpgradesUnitType", "AltDefenderZ",
    "HideDefender", "HideImmunityVFX", "HideOnActivationClipName",
    "OverrideAOEIndicator", "AnimateTurret", "AnimateTurretExcludeAmmo",
    "DefaultSkin", "DisplaySkin", "AllowSkinOverride",
}

def is_mechanics_candidate(field: str) -> bool:
    if field in NON_COMBAT_EXACT or VISUAL_OR_NON_COMBAT.search(field):
        return False
    return bool(HIDDEN.match(field) or EXTENDED_MECHANICS.search(field))

DAMAGE_INDEX_FIELD = re.compile(
    r"(Damage|DPS|ExecuteHealth|HealthRecovery|SpikeDamage|"
    r"DamageReduction|DamageMultiplier)",
    re.I,
)

PROJECTILE_FIELDS = ("Projectile", "AltProjectile", "ProjectileOnActivation", "ReflectProjectile", "TargetedProjectile", "PreActivationProjectile")
ABILITY_PAIRS = (
    ("SpecialAbilities", "SpecialAbilitiesLevel"),
    ("MainAbilities", "MainAbilityLevels"),
    ("ExtraAbilities", "ExtraAbilityLevels"),
    ("SquadSpecialAbilities", "SquadSpecialAbilitiesLevel"),
    ("MemberSpecialAbilities", "MemberSpecialAbilitiesLevel"),
)
ABILITY_UNPAIRED = ("SpecialAbility",)
SUMMON_FIELDS = ("SummonTroop", "SecondaryTroop", "AbilitySummonTroop", "SpawnTroop", "TroopToSpawn", "SpawnedTroop", "Characters", "CharacterDatas", "DefenceTroopCharacter", "DefenceTroopCharacter2", "BunkerTroops", "SpawnedCharAir", "SpawnedCharGround", "EvolveToCharacter", "DefensiveTroop", "GraveyardAirUnit", "GraveyardGroundUnit")

def split_values(value: Any) -> list[str]:
    return [part.strip() for part in str(value or "").split(";") if part.strip()]

def number(value: Any):
    if value is None or value == "":
        return None
    try:
        if re.fullmatch(r"-?\d+", str(value)):
            return int(value)
        return float(value)
    except (TypeError, ValueError):
        return None

def group_for(field: str) -> str:
    for name, pattern in GROUPS.items():
        if pattern.search(field):
            return name
    return "other_hidden_candidate"

def read_table(root: Path, rel: str):
    path = root / rel
    if not path.is_file():
        return [], {}
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if len(rows) < 2:
        return [], {}
    headers = [value.strip() for value in rows[0]]
    type_row = rows[1]
    types = {name: (type_row[i].strip() if i < len(type_row) else "") for i, name in enumerate(headers) if name}
    id_cols = [name for name in ("GlobalID", "TID", "ID", "DataID") if name in headers]
    level_col = next((name for name in TABLES.get(rel, []) if name in headers), None)
    if level_col is None:
        level_col = next((name for name in ("BuildingLevel", "VisualLevel", "TroopLevel", "WeaponLevel", "Level") if name in headers), None)
    records, state, current_name, current_ids = [], {}, "", {}
    first_row, row_in_entity = None, 0
    for row_number, row in enumerate(rows[2:], start=3):
        explicit = {headers[i]: row[i].strip() for i in range(min(len(headers), len(row))) if headers[i] and row[i].strip()}
        if not explicit:
            continue
        incoming_name = explicit.get("Name", "")
        incoming_ids = {key: explicit[key] for key in id_cols if explicit.get(key)}
        identity_changed = bool(incoming_name and incoming_name != current_name)
        if not identity_changed and incoming_ids:
            identity_changed = any(key in current_ids and current_ids[key] != value for key, value in incoming_ids.items())
        if identity_changed or (not current_name and incoming_name):
            current_name = incoming_name or current_name
            current_ids, state = {}, {}
            first_row, row_in_entity = row_number, 0
        row_in_entity += 1
        current_ids.update(incoming_ids)
        state.update(explicit)
        name = state.get("Name") or current_name
        if not name:
            continue
        records.append({
            "table": rel, "name": name,
            "ids": {key: state[key] for key in id_cols if state.get(key)},
            "level_field": level_col, "level": state.get(level_col) if level_col else None,
            "source_row": row_number, "entity_first_row": first_row, "row_in_entity": row_in_entity,
            "raw": dict(state),
        })
    return records, types

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--decoded-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--fingerprint", required=True)
    parser.add_argument("--retrieved-at", default="")
    args = parser.parse_args()
    root, out = Path(args.decoded_dir), Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    tables, types_by_table, table_counts = {}, {}, {}
    for rel in TABLES:
        rows, types = read_table(root, rel)
        tables[rel], types_by_table[rel], table_counts[rel] = rows, types, len(rows)

    abilities = tables["logic/special_abilities.csv"]
    ability_lookup = {(row["name"], str(row["raw"].get("Level", "1"))): row for row in abilities}
    ability_by_name = defaultdict(list)
    for row in abilities:
        ability_by_name[row["name"]].append(row)
    projectiles = {row["name"]: row for row in tables["logic/projectiles.csv"]}
    projectiles.update({row["name"]: row for row in tables["logic/capital_projectiles.csv"]})
    characters = {row["name"]: row for row in tables["logic/characters.csv"]}
    characters.update({row["name"]: row for row in tables["logic/heroes.csv"]})
    characters.update({row["name"]: row for row in tables["logic/pets.csv"]})
    characters.update({row["name"]: row for row in tables["logic/capital_characters.csv"]})
    weapons = {row["name"]: row for row in tables["logic/weapons.csv"]}
    spells = {row["name"]: row for row in tables["logic/spells.csv"]}
    spells.update({row["name"]: row for row in tables["logic/capital_spells.csv"]})
    modules = {row["name"]: row for row in tables["logic/seasonal_defense_modules.csv"]}
    archetypes = {row["name"]: row for row in tables["logic/seasonal_defense_archetypes.csv"]}

    entities, flat, field_counts, category_counts = [], [], Counter(), Counter()
    unresolved, unresolved_examples = Counter(), defaultdict(list)
    for table, rows in tables.items():
        for record in rows:
            raw, mechanics = record["raw"], {}
            for field, value in raw.items():
                if field in {"Name", "GlobalID", "TID", "InfoTID", "BuildingLevel", "VisualLevel", "TroopLevel", "Level", "WeaponLevel"}:
                    continue
                if is_mechanics_candidate(field) and value not in (None, ""):
                    mechanics[field] = value
                    field_counts[(table, field)] += 1
                    category_counts[group_for(field)] += 1
            if not mechanics:
                continue
            links = {"projectiles": [], "special_abilities": [], "summoned_units": []}

            for field in PROJECTILE_FIELDS:
                for name in split_values(raw.get(field)):
                    target = projectiles.get(name)
                    link = {"field": field, "name": name, "resolved": bool(target)}
                    if target:
                        tr = target["raw"]
                        link["table"], link["source_row"] = target["table"], target["source_row"]
                        link["data"] = {key: tr[key] for key in ("Speed", "FixedTravelTime", "MaxTravelTime", "DamageDelay", "StopToTargetTime", "RetargetRadius", "RetargetTimer", "ProjectileBounces", "MaxBounceDistance", "PenetratingHitBoxWidth") if tr.get(key) not in (None, "")}
                    else:
                        unresolved["projectile"] += 1
                        unresolved_examples["projectile"].append({"table": table, "entity": record["name"], "field": field, "name": name})
                    links["projectiles"].append(link)

            ability_pairs = []
            for names_field, levels_field in ABILITY_PAIRS:
                names, levels = split_values(raw.get(names_field)), split_values(raw.get(levels_field))
                for index, name in enumerate(names):
                    ability_pairs.append((names_field, name, levels[index] if index < len(levels) else "1"))
            for field in ABILITY_UNPAIRED:
                for name in split_values(raw.get(field)):
                    ability_pairs.append((field, name, "1"))
            for source_field, name, requested_level in ability_pairs:
                target = ability_lookup.get((name, requested_level))
                level_mapping, level_match = ("exact", True) if target else ("unresolved", False)
                choices = ability_by_name.get(name, [])
                if not target and choices:
                    same = next((item for item in choices if str(item["raw"].get("Level", "1")) == requested_level), None)
                    if same:
                        target, level_mapping, level_match = same, "matched_by_fallback_search", True
                    else:
                        wanted = number(requested_level) or 1
                        lower = [item for item in choices if (number(item["raw"].get("Level", "1")) or 1) <= wanted]
                        target = lower[-1] if lower else choices[0]
                        level_mapping, level_match = ("highest_available_level_at_or_below_requested" if lower else "lowest_available_level_fallback"), False
                link = {"source_field": source_field, "name": name, "requested_level": requested_level, "resolved": bool(target), "level_match": level_match, "level_mapping": level_mapping}
                if target:
                    tr = target["raw"]
                    link["resolved_level"], link["table"], link["source_row"] = tr.get("Level"), target["table"], target["source_row"]
                    link["data"] = {key: tr[key] for key in tr if is_mechanics_candidate(key) and key not in {"SpecialAbilities", "SpecialAbilitiesLevel"} and tr[key] != ""}
                    speed = number(tr.get("AttackSpeed"))
                    if speed and speed > 0:
                        link["derived"] = {"attack_interval_seconds_assuming_ms": round(speed / 1000, 4), "attacks_per_second_assuming_ms": round(1000 / speed, 4)}
                    linked_projectiles = []
                    for pfield in PROJECTILE_FIELDS:
                        for pname in split_values(tr.get(pfield)):
                            pt = projectiles.get(pname)
                            p_link = {"name": pname, "resolved": bool(pt)}
                            if pt:
                                p_link["data"] = {key: pt["raw"][key] for key in ("Speed", "FixedTravelTime", "MaxTravelTime", "DamageDelay", "StopToTargetTime", "RetargetRadius", "RetargetTimer", "ProjectileBounces", "MaxBounceDistance") if pt["raw"].get(key) not in (None, "")}
                            else:
                                unresolved["projectile"] += 1
                            linked_projectiles.append(p_link)
                    if linked_projectiles:
                        link["projectiles"] = linked_projectiles
                else:
                    unresolved["special_ability"] += 1
                    unresolved_examples["special_ability"].append({"table": table, "entity": record["name"], "field": source_field, "name": name, "level": requested_level})
                links["special_abilities"].append(link)

            for field in SUMMON_FIELDS:
                for name in split_values(raw.get(field)):
                    target = characters.get(name)
                    link = {"field": field, "name": name, "resolved": bool(target)}
                    if target:
                        tr = target["raw"]
                        link["table"] = target["table"]
                        link["data"] = {key: tr[key] for key in ("GlobalID", "VisualLevel", "TroopLevel", "Hitpoints", "DPS", "Speed", "AttackSpeed", "SummonTroopCount", "SummonCooldown") if tr.get(key) not in (None, "")}
                    else:
                        unresolved["summoned_unit"] += 1
                        unresolved_examples["summoned_unit"].append({"table": table, "entity": record["name"], "field": field, "name": name})
                    links["summoned_units"].append(link)

            if raw.get("Weapon"):
                target = weapons.get(raw["Weapon"])
                links["weapon"] = {"name": raw["Weapon"], "level": raw.get("WeaponLevel"), "resolved": bool(target)}
                if target:
                    tr = target["raw"]
                    links["weapon"]["data"] = {key: tr[key] for key in ("AttackSpeed", "CoolDownOverride", "DPS", "Damage", "Projectile", "BurstCount", "BurstDelay") if tr.get(key) not in (None, "")}
                else:
                    unresolved["weapon"] += 1

            spell_links = []
            for field in ("HitSpell", "AOESpell", "AOESpellAlternate", "ChainSpell", "PoisonOnHitSpell", "RageOnHitSpell", "AuraSpell", "RetributionSpell", "SpellOnNearbyDamage", "CastSpell", "SelfSpell", "Spell", "HitSpellOverride", "DieDamageSpell", "HeroDeathAbilitySpell"):
                for name in split_values(raw.get(field)):
                    target = spells.get(name)
                    link = {"field": field, "name": name, "resolved": bool(target)}
                    if target:
                        tr = target["raw"]
                        link["data"] = {key: tr[key] for key in ("Damage", "DamageRadius", "Damage2", "Damage2Radius", "DPS", "TimeBetweenHitsMS", "FreezeTimeMS", "StunTimeMS", "SummonTroop", "SpeedBoost", "DamageBoostPercent", "ShieldProtectionPercent") if tr.get(key) not in (None, "")}
                    else:
                        unresolved["spell"] += 1
                        unresolved_examples["spell"].append({"table": table, "entity": record["name"], "field": field, "name": name})
                    spell_links.append(link)
            if spell_links:
                links["spells"] = spell_links

            if raw.get("Modules"):
                links["modules"] = []
                for name in split_values(raw["Modules"]):
                    target = modules.get(name)
                    link = {"name": name, "resolved": bool(target)}
                    if target:
                        tr = target["raw"]
                        link["data"] = {key: tr[key] for key in ("SpecialAbility", "StatType", "NextLevelShownStatTypes", "BuildTimeD", "BuildTimeH", "BuildTimeM", "BuildTimeS", "BuildResource", "BuildCost", "TownHallLevel") if tr.get(key) not in (None, "")}
                    else:
                        unresolved["seasonal_module"] += 1
                    links["modules"].append(link)
            if raw.get("Archetypes"):
                links["archetypes"] = []
                for name in split_values(raw["Archetypes"]):
                    target = archetypes.get(name)
                    link = {"name": name, "resolved": bool(target)}
                    if target:
                        tr = target["raw"]
                        link["data"] = {key: tr[key] for key in ("SpecialAbility", "Modules", "TotalModuleLevelThresholds") if tr.get(key) not in (None, "")}
                    else:
                        unresolved["seasonal_archetype"] += 1
                    links["archetypes"].append(link)

            speed, alt_speed = number(raw.get("AttackSpeed")), number(raw.get("AltAttackSpeed"))
            derived = {}
            if speed and speed > 0:
                derived["attack_interval_seconds_assuming_ms"] = round(speed / 1000, 4)
                derived["attacks_per_second_assuming_ms"] = round(1000 / speed, 4)
            if alt_speed and alt_speed > 0:
                derived["alt_attack_interval_seconds_assuming_ms"] = round(alt_speed / 1000, 4)
                derived["alt_attacks_per_second_assuming_ms"] = round(1000 / alt_speed, 4)
            dps, burst_count, burst_delay = number(raw.get("DPS")), number(raw.get("BurstCount")), number(raw.get("BurstDelay"))
            cooldown, damage, attack_count = number(raw.get("CoolDownOverride")), number(raw.get("Damage")), number(raw.get("AttackCount"))
            if dps is not None and speed and speed > 0 and damage is None and (burst_count is None or burst_count <= 1) and (burst_delay is None or burst_delay <= 0) and (cooldown is None or cooldown <= 0) and (attack_count is None or attack_count <= 1):
                derived["damage_per_hit_estimate_assuming_attack_speed_ms"] = round(dps * speed / 1000, 4)
                derived["damage_per_hit_estimate_formula"] = "DPS × AttackSpeed / 1000; simple single-hit cycle only"

            identity = {"table": table, "name": record["name"], "ids": record["ids"], "level_field": record["level_field"], "level": record["level"], "source_row": record["source_row"], "entity_first_row": record["entity_first_row"]}
            entities.append({**identity, "mechanics": mechanics, "links": links, "derived": derived})
            for field, value in mechanics.items():
                flat.append({"table": table, "name": record["name"], "global_id": record["ids"].get("GlobalID", ""), "tid": record["ids"].get("TID", ""), "level_field": record["level_field"] or "", "level": record["level"] or "", "field": field, "raw_value": value, "declared_type": types_by_table[table].get(field, ""), "category": group_for(field), "source_row": record["source_row"]})

    metadata = [{"table": table, "field": field, "declared_type": types_by_table[table].get(field, ""), "effective_record_count": count, "category": group_for(field)} for (table, field), count in sorted(field_counts.items())]
    atlas = {
        "source": "Supercell official Clash of Clans game asset CDN",
        "fingerprint": args.fingerprint, "retrieved_at": args.retrieved_at or None,
        "method": "Official CDN CSV download; parent extractor verifies each SHA-1 against the official fingerprint manifest; blank continuation cells are inherited within each entity.",
        "interpretation_policy": {
            "raw_fields": "Values are copied as raw strings from Supercell CSVs.",
            "attack_speed": "AttackSpeed and AltAttackSpeed are preserved; seconds conversion is an explicitly labeled derived value assuming the game's millisecond convention.",
            "projectile_speed": "Projectile Speed is preserved as an internal raw value; no physical unit is assumed.",
            "visibility": "Fields are source-backed internal mechanics candidates only; this does not prove a field is hidden from every UI surface, active in live gameplay, or used in every mode. Cosmetic-only fields are excluded from this atlas.",
            "damage_per_hit": "Estimated only for simple single-hit cycles with no explicit Damage, burst, cooldown override or multi-hit count."
        },
        "field_selection": {"policy": "Existing curated mechanics fields plus an expanded keyword-based candidate set across the 23 gameplay logic tables; known cosmetic/UI and progression-only fields are excluded.", "candidate_field_count_is_table_field_pairs": True, "unit_policy": "Raw CSV strings are preserved. No unit is inferred unless explicitly labeled as a derived assumption."},
        "source_tables": table_counts, "candidate_field_count": len(metadata), "mechanics_record_count": len(entities),
        "field_metadata": metadata, "unresolved_reference_counts": dict(unresolved),
        "unresolved_reference_examples": dict(unresolved_examples), "entities": entities
    }
    (out / "mechanics-atlas.json").write_text(json.dumps(atlas, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "mechanics-fields.json").write_text(json.dumps(flat, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out / "mechanics-fields.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        columns = ["table", "name", "global_id", "tid", "level_field", "level", "field", "raw_value", "declared_type", "category", "source_row"]
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(flat)

    attack_rows, projectile_rows, damage_rows = [], [], []
    for entity in entities:
        mechanics = entity["mechanics"]
        for field, mode in (("AttackSpeed", "normal"), ("AltAttackSpeed", "alternate")):
            value = mechanics.get(field)
            if value in (None, ""):
                continue
            raw_number = number(value)
            attack_rows.append({
                "table": entity["table"], "name": entity["name"],
                "global_id": entity["ids"].get("GlobalID", ""), "tid": entity["ids"].get("TID", ""),
                "level_field": entity["level_field"] or "", "level": entity["level"] or "",
                "mode": mode, "field": field, "raw_value": value,
                "interval_seconds_assuming_ms": round(raw_number / 1000.0, 4) if raw_number and raw_number > 0 else "",
                "attacks_per_second_assuming_ms": round(1000.0 / raw_number, 4) if raw_number and raw_number > 0 else "",
                "unit_status": "assumed_ms; confirm field semantics per mechanic",
                "source_row": entity["source_row"],
            })
        if entity["table"].endswith("projectiles.csv") and "Speed" in mechanics:
            projectile_rows.append({
                "table": entity["table"], "name": entity["name"], "raw_speed": mechanics.get("Speed", ""),
                "fixed_travel_time": mechanics.get("FixedTravelTime", ""),
                "max_travel_time": mechanics.get("MaxTravelTime", ""),
                "damage_delay": mechanics.get("DamageDelay", ""),
                "stop_to_target_time": mechanics.get("StopToTargetTime", ""),
                "retarget_radius": mechanics.get("RetargetRadius", ""),
                "retarget_timer": mechanics.get("RetargetTimer", ""),
                "unit_status": "internal game value; unit not assumed",
                "source_row": entity["source_row"],
            })
        for field, value in mechanics.items():
            if DAMAGE_INDEX_FIELD.search(field):
                damage_rows.append({
                    "table": entity["table"], "name": entity["name"],
                    "global_id": entity["ids"].get("GlobalID", ""), "level_field": entity["level_field"] or "",
                    "level": entity["level"] or "", "field": field, "raw_value": value,
                    "category": group_for(field), "attack_speed": mechanics.get("AttackSpeed", ""), "dps_context": mechanics.get("DPS", ""),
                    "source_row": entity["source_row"],
                })

    def write_index(filename, rows, columns):
        with (out / filename).open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)

    write_index("attack-speed-index.csv", attack_rows, ["table", "name", "global_id", "tid", "level_field", "level", "mode", "field", "raw_value", "interval_seconds_assuming_ms", "attacks_per_second_assuming_ms", "unit_status", "source_row"])
    write_index("projectile-speed-index.csv", projectile_rows, ["table", "name", "raw_speed", "fixed_travel_time", "max_travel_time", "damage_delay", "stop_to_target_time", "retarget_radius", "retarget_timer", "unit_status", "source_row"])
    write_index("damage-mechanics-index.csv", damage_rows, ["table", "name", "global_id", "level_field", "level", "field", "raw_value", "category", "attack_speed", "dps_context", "source_row"])

    report = [
        "# COC-LIO — Normalized official Supercell mechanics atlas", "",
        f"Fingerprint: {args.fingerprint}", f"Source tables with data: {sum(v > 0 for v in table_counts.values())}",
        f"Entity-level mechanics records: {len(entities)}", f"Unique table/field pairs: {len(metadata)}",
        f"Flat field values: {len(flat)}", "", "## Records by table", "",
        "| Table | Records |", "|---|---:|",
    ]
    report += [f"| {key} | {value} |" for key, value in table_counts.items()]
    report += ["", "## Mechanics by category", "", "| Category | Field-value records |", "|---|---:|"]
    report += [f"| {key} | {value} |" for key, value in sorted(category_counts.items())]
    report += ["", "## Unresolved references", ""]
    report += [f"- {key}: {value}" for key, value in unresolved.items()] or ["- None detected in linked reference classes."]
    report += ["", "## Interpretation", "", "The atlas contains source-backed internal mechanics candidates from official CSV tables, not proof that every field is hidden from the player, active in live battles, or applicable in every mode. Raw values and original source rows are retained; unknown units are not converted.", "", "## Output files", "", "mechanics-atlas.json; mechanics-fields.json/csv; attack-speed-index.csv; projectile-speed-index.csv; expanded damage-mechanics-index.csv."]
    (out / "REPORT_MECHANICS.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Atlas: {len(entities)} entity-level records; {len(metadata)} table/field pairs; {len(flat)} field values; unresolved={dict(unresolved)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
