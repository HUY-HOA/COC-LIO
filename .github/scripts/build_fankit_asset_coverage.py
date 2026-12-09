#!/usr/bin/env python3
"""Build an exact-name coverage report from the public Supercell COC FanKit."""

from __future__ import annotations

import concurrent.futures
import json
import math
import re
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "app/src/main/assets/coc_upgrade"
OUT = ROOT / "artwork-fankit-coverage.json"
BASE_URL = "https://fankit.supercell.com"
DOCUMENT_ID = 338
LIMIT = 100
HEADERS = {
    "User-Agent": "Mozilla/5.0 COC-LIO official Supercell FanKit asset audit",
    "Accept": "application/json",
}


def get_json(path: str, attempts: int = 9) -> dict:
    error = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(BASE_URL + path, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=45) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            error = exc
            time.sleep(min(2 ** attempt, 20))
    raise RuntimeError(f"Cannot read {path}: {error}")


def norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def catalog_items() -> list[dict]:
    manifest_path = ROOT / "app/src/main/assets/coc_artwork.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    category_aliases = {
        "skins": "skin",
        "sceneries": "scenery",
        "decorations": "decoration",
        "obstacles": "obstacle",
        "buildings": "building",
        "building_variant": "building-variant",
    }
    items = []
    for row in manifest.get("unmatched_items", []):
        identifier_type = row.get("identifierType", "")
        item_id = str(row.get("id", ""))
        items.append({
            "id": item_id,
            "identifierType": identifier_type,
            "dataId": int(item_id) if identifier_type == "dataId" and item_id.isdigit() else None,
            "name": row.get("name", ""),
            "category": category_aliases.get(row.get("category", ""), row.get("category", "")),
            "source_category": row.get("category", ""),
            "base": "builder" if row.get("village") == "builder" else "home",
            "village": row.get("village"),
            "villageExportStatus": row.get("villageExportStatus"),
            "evidence": row.get("evidence"),
        })
    return sorted(items, key=lambda item: (item["identifierType"], item["id"]))


def get_assets() -> tuple[list[dict], int]:
    document = get_json(f"/api/document/{DOCUMENT_ID}?language=en").get("data", {})
    if document.get("title") != "Game assets" or document.get("heading") != "Clash of Clans Fankit":
        raise RuntimeError("Document 338 is not the official Clash of Clans FanKit.")

    first = get_json(f"/api/assets/search/{DOCUMENT_ID}?limit={LIMIT}&page=1&order=NEWEST")
    total = int(first.get("total", 0))
    if total < 1 or total > 20000:
        raise RuntimeError(f"Unexpected FanKit asset total: {total}")
    page_count = math.ceil(total / LIMIT)
    pages = {1: first}

    def get_page(number: int):
        return number, get_json(
            f"/api/assets/search/{DOCUMENT_ID}?limit={LIMIT}&page={number}&order=NEWEST"
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(get_page, page) for page in range(2, page_count + 1)]
        for future in concurrent.futures.as_completed(futures):
            number, payload = future.result()
            pages[number] = payload
            if number % 10 == 0:
                print(f"FanKit pages: {number}/{page_count}", flush=True)

    dedup: dict[int, dict] = {}
    for page in range(1, page_count + 1):
        for asset in pages[page].get("data", []):
            if asset.get("is_image") and asset.get("id") and asset.get("generic_url"):
                dedup[int(asset["id"])] = asset
    return list(dedup.values()), total


ALIASES = {
    "buildershut": ["builderhut"],
    "bobshut": ["bobhut"],
    "botosshack": ["botohut"],
    "ottosoutpost": ["ottooutpost"],
    "battlecopternal": ["altarbattlecopter"],
    "battlemachinealtar": ["altarbattlemachine"],
    "pekka": ["powerpekka"],
    "lassi": ["lassi"],
    "healingspell": ["heal"],
    "freezespell": ["freeze"],
    "lightningspell": ["lightning"],
    "giant gauntlet": ["giantgauntlet"],
    "rocket spear": ["rocketspear"],
    "electro fangs": ["electrofangs"],
    "dark crown": ["darkcrown"],
    "stick horse": ["stickfirehorse"],
    "meteor staff": ["meteoritesceptre"],
    "fire heart": ["fireheart"],
    "rocket backpack": ["rocketbackpack"],
    "flame blower": ["flameblower"],
    "portal pendant": ["portalpendant"],
    "angry jelly": ["angryjelly"],
    "greedy raven": ["greedyraven"],
    "dragonduke": ["dragond​​uke"],
    "minion prince": ["minionprince"],
    # FanKit filenames use the official in-game item aliases below.
    "stickhorse": ["stickfirehorse"],
    "meteorstaff": ["meteoritesceptre"],
    "heroictorch": ["olympictorch"],
    "hogriderpuppet": ["hogriderdoll"],
    "henchmenpuppet": ["henchmanpuppet"],
    "buildersapprentice": ["builderapprentice"],
    "barchsquad": ["barch"],
    "pekkatitansquad": ["pekkatitan"],
    "dragonsquad": ["dragons"],
    "alexaqueen": ["bliss"],
    "undertakerwarden": ["undertaker", "americanbadassundertaker"],
    "kaneduke": ["kane"],
    "usoprince": ["jeyuso"],
    "kingrhodes": ["kingcody", "codyrhodes"],

}


def name_variants(name: str) -> set[str]:
    normalized = norm(name)
    values = {normalized}
    values.update(norm(value) for value in ALIASES.get(normalized, []))
    if normalized.endswith("spell"):
        values.add(normalized[:-5])
    return {value for value in values if value}


def is_clean_asset(title: str) -> bool:
    low = title.casefold()
    excluded = (
        "withshadow", "groundshadow", "withmotionblur", "motionblur",
        "portrait_bg", "background", "splash", "render_sheet",
        "sprite_sheet", "marketing", "animation", "victory",
        "friendly_interaction", "combat_motion", "_grass", "grasspng",
    )
    return not any(token in low for token in excluded)


SPECIAL_BUILDINGS = {
    1000047: ("B.O.T.O_hut",),
    1000064: ("Building_HV_B.O.B_Hut",),
    1000071: ("hero_hall_lvl_",),
    1000086: ("Building_HV_RevengeTower_lvl",),
    1000089: ("firespitter_lvl", "FireSpitter_lvl"),
    1000105: ("guardian_shrine_lvl",),
    1000106: ("squad_barracks_lvl",),
    1000107: ("Spiky_Tower_lvl",),
    1000108: ("Firecracker_Tower_lvl",),
    1000079: ("Building_HV_Multi_Gear_Tower", "Building_HV_MultiGear_Tower"),
    1000039: ("Building_BB_Clock_Tower_",),
    1000053: ("Building_BB_Altar_Battle_Machine",),
    1000080: ("Building_BB_Altar_Battle_Copter",),
}


def parse_building_level(title: str) -> set[int]:
    match = re.search(r"_(?:level[_ ]*|lvl[_ ]*)(\d+)(?:\s*&\s*(\d+))?", title, re.I)
    if not match:
        return set()
    first = int(match.group(1))
    second = int(match.group(2)) if match.group(2) else None
    return {first, second} if second is not None else {first}


def strip_level(title: str) -> str:
    value = re.sub(r"_(?:level|lvl)[_ ]*\d+.*$", "", title, flags=re.I)
    value = re.sub(r"[_ ]+\d+$", "", value)
    value = re.sub(r"[_ ]+(?:fast|range)$", "", value, flags=re.I)
    return value.strip(" _")


def choose_best_per_level(candidates: list[dict]) -> list[tuple[int | None, dict]]:
    levels: dict[int, list[dict]] = {}
    no_level = []
    for asset in candidates:
        parsed = parse_building_level(asset.get("title") or "")
        if parsed:
            for level in parsed:
                levels.setdefault(level, []).append(asset)
        else:
            no_level.append(asset)

    def score(asset: dict) -> tuple:
        width = int(asset.get("width") or 0)
        height = int(asset.get("height") or 0)
        title = (asset.get("title") or "").casefold()
        icon_bonus = 1 if title.startswith("icon_") else 0
        no_shadow_bonus = 1 if "noshadow" in title else 0
        square_penalty = -abs(width - height)
        return (icon_bonus, no_shadow_bonus, min(width, height), square_penalty, width * height)

    selected = [(level, max(rows, key=score)) for level, rows in sorted(levels.items())]
    if not selected and no_level:
        selected = [(None, max(no_level, key=score))]
    return selected


def building_candidates(item: dict, assets: list[dict]) -> list[dict]:
    base = "BB" if item["base"] == "builder" else "HV"
    wanted = name_variants(item["name"])
    matches = []
    prefix = f"Building_{base}_"
    for asset in assets:
        title = asset.get("title") or ""
        if not title.casefold().startswith(prefix.casefold()) or not is_clean_asset(title):
            continue
        stem = strip_level(title)[len(prefix):]
        stem = re.sub(r"[_ ]+(?:air|ground)$", "", stem, flags=re.I)
        if norm(stem) in wanted:
            matches.append(asset)

    if not matches:
        special_prefixes = SPECIAL_BUILDINGS.get(int(item.get("dataId") or -1), ())
        for asset in assets:
            title = asset.get("title") or ""
            if is_clean_asset(title) and any(title.casefold().startswith(p.casefold()) for p in special_prefixes):
                matches.append(asset)
    return matches


def exact_suffix_candidates(item: dict, assets: list[dict], prefixes: tuple[str, ...]) -> list[dict]:
    wanted = name_variants(item["name"])
    matches = []
    for asset in assets:
        title = asset.get("title") or ""
        if not is_clean_asset(title):
            continue
        for prefix in prefixes:
            if title.casefold().startswith(prefix.casefold()):
                suffix = title[len(prefix):].strip(" _")
                suffix = re.sub(r"^(?:AQ|BK|GW|RC|MP|DD|BQ)_", "", suffix, flags=re.I)
                suffix = re.sub(r"_(?:new|old|hd|4k)$", "", suffix, flags=re.I)
                suffix = re.sub(r"_\d+$", "", suffix)
                if norm(suffix) in wanted:
                    matches.append(asset)
                    break
    return matches


def contains_name_candidates(item: dict, assets: list[dict], prefixes: tuple[str, ...]) -> list[dict]:
    wanted = name_variants(item["name"])
    matches = []
    for asset in assets:
        title = asset.get("title") or ""
        if not is_clean_asset(title) or not title.casefold().startswith(tuple(p.casefold() for p in prefixes)):
            continue
        title_norm = norm(title)
        if any(len(value) >= 5 and value in title_norm for value in wanted):
            matches.append(asset)
    return matches


def candidates_for(item: dict, assets: list[dict]) -> tuple[list[dict], str]:
    category = item["category"].casefold()
    base = "BB" if item["base"] == "builder" else "HV"

    building_categories = {
        "army", "defense", "resource", "trap", "wall", "town-hall",
        "builder-hall", "research", "other",
    }
    if category == "trap":
        trap_prefixes = (
            f"Trap_{base}_",
            f"Icon_{base}_Trap_",
            "Trap_HV_",
            "Trap_BB_",
            "Icon_HV_Trap_",
            "Icon_BB_Trap_",
        )
        matches = exact_suffix_candidates(item, assets, trap_prefixes)
        if not matches:
            matches = contains_name_candidates(item, assets, ("Trap_", "Icon_HV_Trap_", "Icon_BB_Trap_"))
        if matches:
            return matches, "official_fankit_trap_exact_name"

    if category in building_categories:
        matches = building_candidates(item, assets)
        if matches:
            return matches, "official_fankit_building_exact_name_or_verified_alias"

    if category == "hero-equipment":
        matches = contains_name_candidates(
            item, assets, ("Hero_Equipment_", "Hero_Equipement_", "HeroGear_", "HG_")
        )
        if matches:
            return matches, "official_fankit_hero_equipment_name"

    if category == "hero":
        matches = exact_suffix_candidates(
            item, assets, (f"Icon_{base}_Hero_", "Icon_HV_Hero_", "Icon_BB_Hero_")
        )
        if not matches:
            matches = contains_name_candidates(
                item, assets, ("Hero_", "DragonDuke", "Icon_HV_Hero_", "Icon_BB_Hero_")
            )
        if matches:
            return matches, "official_fankit_hero_name"

    if category == "pet":
        matches = exact_suffix_candidates(
            item, assets, ("Icon_HV_Hero_Pets_", "Icon_HV_Pet_")
        )
        if not matches:
            matches = contains_name_candidates(
                item, assets, ("Hero_Pet_HV_", "pet_", "Icon_HV_Hero_Pets_")
            )
        if matches:
            return matches, "official_fankit_pet_name"

    if category == "spell":
        matches = exact_suffix_candidates(
            item, assets, ("Icon_HV_Spell_", "Icon_HV_Dark_Spell_")
        )
        if not matches:
            matches = contains_name_candidates(
                item, assets, ("Icon_HV_Spell_", "Icon_HV_Dark_Spell_", "icon_", "Heroic_Spell")
            )
        if matches:
            return matches, "official_fankit_spell_name"

    if category == "guardian":
        matches = contains_name_candidates(item, assets, ("Guardian_", "guardian_"))
        if matches:
            return matches, "official_fankit_guardian_name"

    if category == "troop":
        matches = exact_suffix_candidates(
            item, assets, (f"Icon_{base}_", "Icon_HV_", "Icon_BB_")
        )
        if not matches:
            matches = contains_name_candidates(
                item, assets,
                ("Icon_HV_", "Icon_BB_", "Troop_", "Druid_HV_", "RuinWitch", "MeteorGolem", "Thrower")
            )
        if matches:
            return matches, "official_fankit_troop_name"

    if category == "siege-machine":
        matches = contains_name_candidates(
            item, assets, ("Icon_HV_Siege_", "Siege_Machine_", "icon_troop_launcher", "Troop_Launcher_")
        )
        if matches:
            return matches, "official_fankit_siege_machine_name"

    if category == "squad":
        wanted = name_variants(item["name"])
        matches = []
        for asset in assets:
            title = asset.get("title") or ""
            title_norm = norm(strip_level(title))
            # Require the title to identify a Squad and end in the squad's own name.
            # This avoids accidentally borrowing a normal troop or a different squad icon.
            if is_clean_asset(title) and "squad" in title_norm and any(
                title_norm.endswith(value) for value in wanted
            ):
                matches.append(asset)
        if matches:
            return matches, "official_fankit_squad_exact_name_or_verified_alias"


    if category == "skin":
        skin_prefixes = (
            "Icon_HV_Hero_", "Icon_BB_Hero_", "Hero_Skin_",
            "HeroSkin_", "Skin_", "Icon_Skin_",
        )
        matches = exact_suffix_candidates(item, assets, skin_prefixes)
        if not matches:
            matches = contains_name_candidates(item, assets, skin_prefixes)
        if matches:
            return matches, "official_fankit_hero_skin_exact_name_or_alias"

    if category == "scenery":
        scenery_prefixes = (
            "Scenery_", "Scenery_HV_", "Scenery_Icon_", "Icon_Scenery_",
        )
        matches = exact_suffix_candidates(item, assets, scenery_prefixes)
        if not matches:
            matches = contains_name_candidates(item, assets, scenery_prefixes)
        if matches:
            return matches, "official_fankit_scenery_exact_name"

    if category in {"decoration", "obstacle"}:
        prefixes = (
            "Deco_", "Decoration_", "Obstacle_", "Icon_Deco_",
            "Icon_Obstacle_", "Building_Deco_",
        )
        matches = exact_suffix_candidates(item, assets, prefixes)
        if not matches:
            matches = contains_name_candidates(item, assets, prefixes)
        if matches:
            return matches, "official_fankit_decoration_or_obstacle_exact_name"

    if category == "building-variant":
        matches = exact_suffix_candidates(item, assets, ("Building_HV_", "Building_BB_", "Building_"))
        if matches:
            return matches, "official_fankit_building_variant_exact_name"

    if category == "other":
        if norm(item["name"]) == "craftingstation":
            matches = contains_name_candidates(
                item, assets, ("Building_HV_", "Crafting_Station_", "CraftingStation_")
            )
            if matches:
                return matches, "official_fankit_crafting_station_exact_name"

        matches = contains_name_candidates(
            item, assets, ("Builder_", "builder_", "Lab_Assistant_", "Prospector_", "prospector_")
        )
        if matches:
            return matches, "official_fankit_support_character_name"

    if category in building_categories:
        return [], "no_official_building_match"

    # A strict final suffix match catches items whose FanKit naming omits category prefixes.
    wanted = name_variants(item["name"])
    allowed = (
        "icon_", "hero_", "troop_", "siege_", "guardian_", "pet_",
        "hero_equipment_", "hero_equipement_", "herogear_", "hg_",
        "skin_", "scenery_", "deco_", "decoration_", "obstacle_",
    )
    matches = []
    for asset in assets:
        title = asset.get("title") or ""
        if not is_clean_asset(title) or not title.casefold().startswith(allowed):
            continue
        if any(len(value) >= 5 and value in norm(title) for value in wanted):
            matches.append(asset)
    if matches:
        return matches, "official_fankit_strict_name_fallback"
    return [], "unmatched"

def resource_icon_matches(assets: list[dict]) -> dict[str, dict]:
    specs = {
        "gold": ("Icon_HV_Resource_Gold_1", "Icon_HV_Resource_Gold_large"),
        "elixir": ("Icon_HV_Resource_Elixir_1", "Icon_HV_Resource_Elixir_2"),
        "dark_elixir": ("Icon_HV_Resource_Dark_Elixir_1", "Icon_HV_Resource_Dark_Elixir_2"),
        "capital_gold": ("Icon_CC_Resource_Capital_Gold_big", "Icon_CC_Resource_Capital_Gold_small"),
        "builder_gold": ("Icon_BB_Resource_Builder_Gold",),
        "builder_elixir": ("Icon_BB_Resource_Builder_Elixir",),
        "shiny_ore": ("Icon_HV_Resource_Shiny_Ore",),
        "glowy_ore": ("Icon_HV_Resource_Glowy_Ore",),
        "starry_ore": ("Icon_HV_Resource_Starry_Ore",),
    }
    by_title = {(asset.get("title") or "").casefold(): asset for asset in assets}
    result = {}
    for key, names in specs.items():
        match = next((by_title[name.casefold()] for name in names if name.casefold() in by_title), None)
        if match:
            result[key] = match
    return result


def main() -> None:
    assets, total = get_assets()
    items = catalog_items()
    output_items = []
    total_matches = 0
    total_selected_images = 0

    for item in items:
        candidates, match_type = candidates_for(item, assets)
        selected = choose_best_per_level(candidates) if candidates else []
        if selected:
            total_matches += 1
            total_selected_images += len(selected)
        output_items.append({
            **item,
            "match_type": match_type,
            "matched": bool(selected),
            "candidate_count": len(candidates),
            "images": [
                {
                    "level": level,
                    "asset_id": asset.get("id"),
                    "title": asset.get("title"),
                    "width": asset.get("width"),
                    "height": asset.get("height"),
                    "url": asset.get("generic_url"),
                    "source_type": "official_fankit_audit_only",
                }
                for level, asset in selected
            ],
        })

    result = {
        "source": "Supercell official Clash of Clans FanKit",
        "source_url": "https://fankit.supercell.com/d/vkEdmkUCngKw/game-assets",
        "audit_only": True,
        "runtime_use": False,
        "note": "This report only checks whether an unresolved community-catalogue record has a matching official FanKit asset. It does not download, add, or activate official imagery in COC-LIO runtime.",
        "document_id": DOCUMENT_ID,
        "total_reported_assets": total,
        "images_indexed": len(assets),
        "community_unmatched_count": len(items),
        "official_fankit_matched_count": total_matches,
        "coverage_percent": round(total_matches * 100 / max(1, len(items)), 2),
        "selected_official_image_references": total_selected_images,
        "items": output_items,
        "still_unmatched": [
            {
                "id": item["id"],
                "identifierType": item["identifierType"],
                "name": item["name"],
                "category": item["source_category"],
                "village": item["village"],
                "villageExportStatus": item["villageExportStatus"],
            }
            for item in output_items if not item["matched"]
        ],
        "official_matches_do_not_imply_permission": True,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Official FanKit audit only: indexed {len(assets)} images from {total} records.")
    print(f"Community unmatched records checked: {len(items)}.")
    print(f"Official FanKit name matches: {total_matches} ({result['coverage_percent']}%).")
    print("This script does not add official images to the runtime.")
    for item in output_items:
        if item["matched"]:
            print("OFFICIAL_AUDIT_MATCH", item["id"], item["name"], item["match_type"])
    for item in result["still_unmatched"]:
        print("NO_OFFICIAL_AUDIT_MATCH", item["id"], item["name"], item["category"])
    if not items:
        raise SystemExit("Community gap list is empty; no official audit required.")


if __name__ == "__main__":
    main()
