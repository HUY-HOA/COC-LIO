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


def get_json(path: str, attempts: int = 5) -> dict:
    error = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(BASE_URL + path, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            error = exc
            time.sleep(min(2 ** attempt, 10))
    raise RuntimeError(f"Cannot read {path}: {error}")


def norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def catalog_items() -> list[dict]:
    items: dict[int, dict] = {}
    for path in sorted(DATA_DIR.glob("part-*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        def walk(node):
            if isinstance(node, list):
                for child in node:
                    walk(child)
            elif isinstance(node, dict):
                if isinstance(node.get("dataId"), int) and isinstance(node.get("name"), str) and node.get("category"):
                    items[node["dataId"]] = {
                        "dataId": node["dataId"],
                        "name": node["name"],
                        "category": node.get("category", ""),
                        "base": node.get("base", "home"),
                    }
                for child in node.values():
                    if isinstance(child, (list, dict)):
                        walk(child)
        walk(payload)
    return sorted(items.values(), key=lambda item: item["dataId"])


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
    "buildershut": ["buildershut", "builderhut"],
    "bobshut": ["bobshut", "bobshut"],
    "ottosoutpost": ["ottosoutpost", "ottooutpost"],
    "battlecopternal": ["battlecopternal", "altar_battle_copter"],
    "battlemachinealtar": ["battlemachinealtar", "altar_battle_machine"],
    "battlecopternal": ["battlecopternal", "altar_battle_copter"],
    "electrofirewizard": ["electrofirewizard", "electrofirewizard"],
    "pekka": ["pekka", "powerpekka"],
    "lassi": ["lassi", "l.a.s.s.i"],
    "heroicequipment": ["heroicequipment"],
}


def name_variants(name: str) -> set[str]:
    normalized = norm(name)
    values = {normalized}
    values.update(norm(value) for value in ALIASES.get(normalized, []))
    if normalized.endswith("spell"):
        values.add(normalized[:-5])
    if normalized.startswith("super"):
        values.add(normalized[5:])
    return {value for value in values if value}


def parse_building_level(title: str) -> set[int]:
    match = re.search(r"_level[_ ]*(\d+)(?:\s*&\s*(\d+))?", title, re.I)
    if not match:
        return set()
    first = int(match.group(1))
    second = int(match.group(2)) if match.group(2) else None
    return {first, second} if second is not None else {first}


def strip_level(title: str) -> str:
    return re.split(r"_level[_ ]*", title, maxsplit=1, flags=re.I)[0]


def is_clean_asset(title: str) -> bool:
    low = title.casefold()
    excluded = (
        "shadow", "withoutground", "groundshadow", "sleeping", "portrait_bg",
        "background", "splash", "render_sheet", "sprite_sheet", "old_", "_old",
        "marketing", "animation", "victory", "friendly_interaction", "combat_motion",
    )
    return not any(token in low for token in excluded)


def building_candidates(item: dict, assets: list[dict]) -> list[dict]:
    base = "BB" if item["base"] == "builder" else "HV"
    wanted = name_variants(item["name"])
    matches = []
    for asset in assets:
        title = asset.get("title") or ""
        prefix = f"Building_{base}_"
        if not title.casefold().startswith(prefix.casefold()) or not is_clean_asset(title):
            continue
        stem = strip_level(title)[len(prefix):]
        if norm(stem) in wanted:
            matches.append(asset)
    return matches


def exact_suffix_candidates(item: dict, assets: list[dict], prefixes: tuple[str, ...]) -> list[dict]:
    wanted = name_variants(item["name"])
    matches = []
    for asset in assets:
        title = asset.get("title") or ""
        for prefix in prefixes:
            if title.casefold().startswith(prefix.casefold()):
                suffix = title[len(prefix):]
                if norm(suffix) in wanted and is_clean_asset(title):
                    matches.append(asset)
                    break
    return matches


def candidates_for(item: dict, assets: list[dict]) -> tuple[list[dict], str]:
    category = item["category"].casefold()
    base = "BB" if item["base"] == "builder" else "HV"

    building_categories = {
        "army", "defense", "resource", "trap", "wall", "town-hall",
        "builder-hall", "research", "other",
    }
    if category in building_categories:
        matches = building_candidates(item, assets)
        if matches:
            return matches, "official_building_by_base_and_exact_name"

    if category == "hero-equipment":
        matches = exact_suffix_candidates(item, assets, ("Hero_Equipment_AQ_", "Hero_Equipment_BK_", "Hero_Equipment_GW_", "Hero_Equipment_RC_", "Hero_Equipment_MP_", "Hero_Equipment_"))
        if matches:
            return matches, "official_hero_equipment_exact_name"

    if category == "hero":
        matches = exact_suffix_candidates(item, assets, (f"Icon_{base}_Hero_", "Icon_HV_Hero_", "Icon_BB_Hero_"))
        if matches:
            return matches, "official_hero_icon_exact_name"

    if category == "pet":
        matches = exact_suffix_candidates(item, assets, ("Icon_HV_Hero_Pets_", "Icon_HV_Pet_"))
        if matches:
            return matches, "official_pet_icon_exact_name"

    if category == "spell":
        matches = exact_suffix_candidates(item, assets, ("Icon_HV_Spell_", "Icon_HV_Dark_Spell_"))
        if matches:
            return matches, "official_spell_icon_exact_name"

    if category == "guardian":
        matches = exact_suffix_candidates(item, assets, ("Guardian_", "guardian_"))
        if matches:
            return matches, "official_guardian_exact_name"

    if category == "troop":
        prefixes = (f"Icon_{base}_", "Icon_HV_", "Icon_BB_")
        matches = exact_suffix_candidates(item, assets, prefixes)
        if matches:
            # Reject broad unrelated suffixes such as Hero/Pet/Trophy icons.
            matches = [asset for asset in matches if not re.search(
                r"(?i)^(Hero_|Hero_Pets_|Spell_|Dark_Spell_|Resource_|CWL_|League_)",
                (asset.get("title") or "").split("_", 2)[-1]
            )]
            if matches:
                return matches, "official_troop_icon_exact_name"

    if category == "siege-machine":
        matches = exact_suffix_candidates(item, assets, (
            "Icon_HV_Siege_Machine_", "Icon_HV_Siege_", "Siege_Machine_"
        ))
        if matches:
            return matches, "official_siege_machine_exact_name"

    # Exact name match at the end of an official FanKit title is a last resort.
    wanted = name_variants(item["name"])
    matches = [
        asset for asset in assets
        if is_clean_asset(asset.get("title") or "")
        and norm((asset.get("title") or "").split("_")[-1]) in wanted
        and (asset.get("title") or "").casefold().startswith(("icon_", "hero_", "troop_", "siege_", "guardian_"))
    ]
    if matches:
        return matches, "official_asset_exact_name_suffix"
    return [], "unmatched"


def choose_best_per_level(candidates: list[dict]) -> list[dict]:
    levels: dict[int, list[dict]] = {}
    no_level = []
    for asset in candidates:
        title = asset.get("title") or ""
        parsed = parse_building_level(title)
        if parsed:
            for level in parsed:
                levels.setdefault(level, []).append(asset)
        else:
            no_level.append(asset)

    def score(asset: dict) -> tuple:
        width = int(asset.get("width") or 0)
        height = int(asset.get("height") or 0)
        title = asset.get("title") or ""
        # Prefer a square single-item export with the largest source dimensions.
        square_penalty = -abs(width - height)
        suffix_penalty = -1 if re.search(r"_\d+$", strip_level(title)) else 0
        return (min(width, height), square_penalty, suffix_penalty, width * height)

    selected = []
    for level in sorted(levels):
        selected.append((level, max(levels[level], key=score)))
    if not selected and no_level:
        selected = [(None, max(no_level, key=score))]
    return selected


def resource_icon_matches(assets: list[dict]) -> dict[str, dict]:
    specs = {
        "gold": ("Icon_HV_Resource_Gold_large",),
        "elixir": ("Icon_HV_Resource_Elixir_1", "Icon_HV_Resource_Elixir_2"),
        "dark_elixir": ("Icon_HV_Resource_Dark_Elixir_1", "Icon_HV_Resource_Dark_Elixir_2"),
        "capital_gold": ("Icon_CC_Resource_Capital_Gold_small", "Icon_CC_Resource_Capital_Gold_big"),
        "builder_gold": ("Icon_BB_Resource_Builder_Gold",),
        "builder_elixir": ("Icon_BB_Resource_Builder_Elixir",),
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
    total_level_images = 0
    for item in items:
        candidates, match_type = candidates_for(item, assets)
        selected = choose_best_per_level(candidates) if candidates else []
        if selected:
            total_matches += 1
            total_level_images += len(selected)
        output_items.append({
            **item,
            "match_type": match_type,
            "matched": bool(selected),
            "images": [
                {
                    "level": level,
                    "asset_id": asset.get("id"),
                    "title": asset.get("title"),
                    "width": asset.get("width"),
                    "height": asset.get("height"),
                    "url": asset.get("generic_url"),
                }
                for level, asset in selected
            ],
            "candidate_count": len(candidates),
        })

    resources = resource_icon_matches(assets)
    result = {
        "source": "Supercell official Clash of Clans FanKit",
        "source_url": "https://fankit.supercell.com/d/vkEdmkUCngKw/game-assets",
        "document_id": DOCUMENT_ID,
        "project_id": 160,
        "total_reported_assets": total,
        "images_indexed": len(assets),
        "catalog_item_count": len(items),
        "catalog_items_matched": total_matches,
        "coverage_percent": round(total_matches * 100 / max(1, len(items)), 2),
        "selected_building_or_catalog_images": total_level_images,
        "resources": {
            key: {
                "asset_id": asset.get("id"),
                "title": asset.get("title"),
                "width": asset.get("width"),
                "height": asset.get("height"),
                "url": asset.get("generic_url"),
            }
            for key, asset in resources.items()
        },
        "items": output_items,
        "unmatched": [
            {"dataId": item["dataId"], "name": item["name"], "category": item["category"], "base": item["base"]}
            for item in output_items if not item["matched"]
        ],
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"FanKit total: {total}; indexed images: {len(assets)}")
    print(f"Catalog: {len(items)}; matched: {total_matches}; coverage: {result['coverage_percent']}%")
    print(f"Images selected for catalog: {total_level_images}")
    print("Resource icons:", ", ".join(resources))
    print("Unmatched:", ", ".join(f"{item['dataId']}:{item['name']}" for item in result["unmatched"]))
    if total_matches == 0:
        raise SystemExit("No exact official asset matches found; refusing an empty result.")


if __name__ == "__main__":
    main()
