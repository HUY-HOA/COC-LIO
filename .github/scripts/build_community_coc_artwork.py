#!/usr/bin/env python3
"""Build COC-LIO's pinned community artwork manifest from source ID data and an asset index."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "docs/data/coc_id_catalog_2026-12-09.json"
ASSET_INDEX = ROOT / "artwork/community_coc_artwork/asset_index.json"
RUNTIME = ROOT / "app/src/main/assets/coc_artwork.json"
AUDIT = ROOT / "artwork/community_coc_artwork/manifest.json"

ALIASES = {
    "Manga Fury Queen": ["anime_fury_queen"], "Manga Fury King": ["anime_fury_king"],
    "Manga Fury Warden": ["anime_fury_warden"], "Manga Fury Champion": ["anime_fury_champion"],
    "Manga Fury Prince": ["anime_fury_prince"], "Manga Fury Duke": ["anime_fury_duke"],
    "Builder's Apprentice": ["builder_s_apprentice"], "BuilderApprentice": ["builder_s_apprentice"],
    "LabAssistant": ["lab_assistant"], "Lab Assistant": ["lab_assistant"],
    "Alchemist": ["alchemist"], "PetLassiDefault": ["lassi"], "PetYakDefault": ["mighty_yak"],
    "PetEowlDefault": ["electro_owl"], "PetUnicornDefault": ["unicorn"],
    "PetFrostyDefault": ["frosty"], "PetPoisonIguanaDefault": ["poison_lizard"],
    "PetPhoenixDefault": ["phoenix"], "PetDiggyDefault": ["diggy"],
    "PetFennecDefault": ["fennec"], "RageJellyDefault": ["angry_jelly"],
    "PetBatDefault": ["bat"], "PetBatBubbleDefault": ["bat_bubble"],
    "Champions' Champion": ["champions'_champion"],
    "Clash-A-Rama Champion": ["clash-a-rama_champion"],
    "P.E.K.K.A King": ["pekka_king"], "Hot Candle - HP": ["hot_candle"],
}
ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5}

def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def clean_name(value: str) -> str:
    return (str(value or "").lower().replace(" ", "_").replace(".", "")
            .replace("?", "").replace("\\q", "").replace("’", ""))

def image_record(path: str, level: int | None = None) -> dict:
    return {"level": level, "source_type": "clashking_assets", "source_path": path,
            "url": "https://assets.clashk.ing/" + path.removeprefix("assets/")}

def item_asset_paths(item: dict, paths: set[str]) -> list[str]:
    category, item_id = item.get("category"), str(item.get("id", ""))
    if category == "capital_house_parts":
        p = f"assets/capital_house_parts/{item_id}.webp"
        return [p] if p in paths else []
    if category == "emotes":
        p = f"assets/emotes/{item_id}/static.webp"
        return [p] if p in paths else []
    prefixes = []
    if category == "buildings":
        prefixes = ["assets/buildings/builder-base/" if item.get("village") == "builder" else "assets/buildings/home-village/"]
    elif category == "crafted_defense":
        prefixes = ["assets/buildings/seasonal-defense/"]
    elif category == "traps":
        prefixes = ["assets/traps/builder-base/" if item.get("village") == "builder" else "assets/traps/home-village/"]
    elif category in {"troops", "heroes", "pets", "guardians", "equipment", "spells", "helpers", "skins", "sceneries"}:
        prefixes = [f"assets/{category}/"]
    elif category == "decorations":
        prefixes = (["assets/decorations/builder-base/"] if item.get("village") == "builder" else
                    ["assets/decorations/home-village/"] if item.get("village") == "home" else
                    ["assets/decorations/home-village/", "assets/decorations/builder-base/"])
    elif category == "obstacles":
        prefixes = (["assets/obstacles/builder-base/"] if item.get("village") == "builder" else
                    ["assets/obstacles/home-village/"] if item.get("village") == "home" else
                    ["assets/obstacles/home-village/", "assets/obstacles/builder-base/"])
    else:
        return []
    names = {clean_name(item.get("name", ""))}
    names.update(clean_name(x) for x in item.get("aliases", []))
    names.update(clean_name(x) for x in ALIASES.get(item.get("name", ""), []))
    names.discard("")
    found = set()
    for prefix in prefixes:
        for name in names:
            if category in {"buildings", "crafted_defense", "traps"}:
                found.update(p for p in paths if p.startswith(prefix + name + "/")
                             and re.search(r"/level_(\d+)\.(?:webp|png)$", p, re.I))
            elif category in {"troops", "heroes", "pets", "guardians"}:
                for suffix in ("/icon.webp", "/portrait.webp", "/icon.png", "/portrait.png"):
                    p = prefix + name + suffix
                    if p in paths: found.add(p)
            elif category in {"skins", "sceneries"}:
                for suffix in ("/icon.webp", "/thumbnail.webp", "/icon.png", "/thumbnail.png"):
                    p = prefix + name + suffix
                    if p in paths: found.add(p)
                p = prefix + name + ".webp"
                if p in paths: found.add(p)
            elif category in {"equipment", "spells"}:
                for suffix in (".webp", ".png"):
                    p = prefix + name + suffix
                    if p in paths: found.add(p)
            elif category == "helpers":
                for suffix in (".webp", "/portrait.webp", "/icon.webp"):
                    p = prefix + name + suffix
                    if p in paths: found.add(p)
            elif category in {"decorations", "obstacles"}:
                for suffix in (".webp", ".png"):
                    p = prefix + name + suffix
                    if p in paths: found.add(p)
    def sort_key(path):
        m = re.search(r"/level_(\d+)\.(?:webp|png)$", path, re.I)
        return (0, int(m.group(1)), path) if m else (1, 0, path)
    return sorted(found, key=sort_key)

def reference_images(row: dict, paths: set[str]) -> list[dict]:
    images = []
    for category in row.get("categories", []):
        path = None
        if category in {"builder_leagues", "war_leagues", "capital_leagues", "league_tiers"}:
            folder = {"builder_leagues":"builder-base", "war_leagues":"cwl",
                      "capital_leagues":"capital-leagues", "league_tiers":"league-tier"}[category]
            slug = re.sub(r"_([iv]+)$",
                          lambda m: "_" + str(ROMAN.get(m.group(1).lower(), m.group(1))),
                          clean_name(row.get("name", "")))
            candidate = f"assets/leagues/{folder}/{slug}.png"
            if candidate in paths: path = candidate
        elif category in {"player_labels", "clan_labels"}:
            candidate = f"assets/{category}/{clean_name(row.get('name', ''))}.webp"
            if candidate in paths: path = candidate
        if path:
            image = image_record(path)
            image["reference_category"] = category
            images.append(image)
    return images

def build_manifest(root: Path = ROOT) -> dict:
    catalog_path = root / "docs/data/coc_id_catalog_2026-12-09.json"
    index = read_json(root / "artwork/community_coc_artwork/asset_index.json")
    catalog = read_json(catalog_path)
    paths = set(index.get("paths", []))
    revision = str(index.get("revision", ""))
    rows = [{"source": row, "paths": item_asset_paths(row, paths)} for row in catalog.get("items", [])]
    data_rows = [r for r in rows if r["source"].get("identifierType") == "dataId"]
    crafted_rows = [r for r in rows if r["source"].get("identifierType") == "craftedDefenseId"]
    variant_rows = [r for r in rows if r["source"].get("identifierType") == "variantId"]
    ids = [str(int(r["source"]["id"])) for r in data_rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate dataId found in user catalogue.")
    items = {}
    for row in data_rows:
        src, key = row["source"], str(int(row["source"]["id"]))
        images = []
        for p in row["paths"]:
            m = re.search(r"/level_(\d+)\.(?:webp|png)$", p, re.I)
            images.append(image_record(p, int(m.group(1)) if m else None))
        items[key] = {"id":key, "dataId":int(key), "name":src.get("name"),
                      "category":src.get("category"), "village":src.get("village"),
                      "villageExportGroup":src.get("villageExportGroup"),
                      "villageExportStatus":src.get("villageExportStatus"),
                      "evidence":src.get("evidence"), "aliases":src.get("aliases", []),
                      "images":images}
    crafted = []
    for row in crafted_rows:
        src = row["source"]
        images = []
        for p in row["paths"]:
            m = re.search(r"/level_(\d+)\.(?:webp|png)$", p, re.I)
            images.append(image_record(p, int(m.group(1)) if m else None))
        crafted.append({"id":str(src["id"]), "name":src.get("name"),
                        "category":src.get("category"), "owner":src.get("owner"),
                        "evidence":src.get("evidence"), "images":images})
    variants = [{"id":str(r["source"]["id"]), "name":r["source"].get("name"),
                 "category":r["source"].get("category"), "village":r["source"].get("village"),
                 "evidence":r["source"].get("evidence"),
                 "note":"variantId is a nested building-variant identifier, not an ordinary Village Export dataId; no asset was guessed."}
                for r in variant_rows]
    unmatched = []
    for row in rows:
        if row["paths"]: continue
        src = row["source"]
        unmatched.append({"id":str(src["id"]), "name":src.get("name"), "category":src.get("category"),
                          "village":src.get("village"), "identifierType":src.get("identifierType"),
                          "villageExportStatus":src.get("villageExportStatus"), "evidence":src.get("evidence"),
                          "sources":src.get("sources", []), "aliases":src.get("aliases", []), "notes":src.get("notes")})
    inventory = []
    for src in catalog.get("accountInventoryStaticIds", []):
        p = f"assets/{src.get('category')}/{clean_name(src.get('name', ''))}.webp"
        inventory.append({"id":str(src["id"]), "name":src.get("name"), "category":src.get("category"),
                          "identifierType":src.get("identifierType"), "evidence":src.get("evidence"),
                          "image":image_record(p) if p in paths else None})
    references = []
    for src in catalog.get("staticReferenceIds", []):
        references.append({"id":str(src["id"]), "name":src.get("name"),
                           "categories":src.get("categories", []), "identifierType":src.get("identifierType"),
                           "villageExportStatus":src.get("villageExportStatus"), "evidence":src.get("evidence"),
                           "images":reference_images(src, paths)})
    resources = {}
    for src in catalog.get("accountInventoryStaticIds", []):
        if src.get("category") != "resources": continue
        key = clean_name(src.get("name", ""))
        p = f"assets/resources/{key}.webp"
        if p in paths: resources[key] = "https://assets.clashk.ing/" + p.removeprefix("assets/")
    categories = {}
    for row in rows:
        counter = categories.setdefault(row["source"].get("category", "unknown"),
                                        {"total":0, "matched":0, "unmatched":0})
        counter["total"] += 1
        counter["matched" if row["paths"] else "unmatched"] += 1
    ref_categories = {}
    for row in references:
        for category in row["categories"]:
            counter = ref_categories.setdefault(category, {"records":0, "matched":0})
            counter["records"] += 1
            if any(x.get("reference_category") == category for x in row["images"]):
                counter["matched"] += 1
    sha_bytes = catalog_path.read_bytes()
    catalog_sha = hashlib.sha1(b"blob " + str(len(sha_bytes)).encode() + b"\0" + sha_bytes).hexdigest()
    return {
        "schema_version":3, "generated_at":"2026-12-09",
        "source_priority":["ClashKing community assets", "other community archives", "wiki image assets"],
        "source_repository":"https://github.com/ClashKingInc/ClashKingAssets",
        "source_repository_name":"ClashKingInc/ClashKingAssets",
        "source_repository_license":"GPL-3.0 for the repository; underlying Clash of Clans artwork remains owned by its respective rights holders",
        "source_revision":revision,
        "source_revision_url":f"https://github.com/ClashKingInc/ClashKingAssets/commit/{revision}",
        "source_cdn":"https://assets.clashk.ing/",
        "id_catalog":{"path":"docs/data/coc_id_catalog_2026-12-09.json",
                      "branch":"data/coc-id-catalog-2026-12-09", "blob_sha":catalog_sha,
                      "schema":catalog.get("schema"), "status":catalog.get("status"),
                      "generated_at":catalog.get("generatedAt")},
        "coverage":{
            "catalog_items":len(rows), "data_id_records":len(data_rows),
            "data_id_matched":sum(bool(r["paths"]) for r in data_rows),
            "crafted_defense_id_records":len(crafted_rows),
            "crafted_defense_id_matched":sum(bool(r["paths"]) for r in crafted_rows),
            "variant_id_records":len(variant_rows), "variant_id_matched":0,
            "total_records_with_community_images":sum(bool(r["paths"]) for r in rows),
            "unmatched_item_records":len(unmatched),
            "item_image_records":sum(len(r["paths"]) for r in rows),
            "category_counts":categories,
            "inventory_records":len(inventory), "inventory_matched":sum(bool(r["image"]) for r in inventory),
            "static_reference_records":len(references),
            "static_reference_unique_ids":len({r["id"] for r in references}),
            "static_reference_matched":sum(bool(r["images"]) for r in references),
            "static_reference_category_counts":ref_categories,
            "resource_image_count":len(resources)},
        "items":items, "crafted_defenses":crafted, "building_variants":variants,
        "unmatched_items":unmatched, "inventory":inventory, "static_references":references,
        "emote_sets":[{"id":str(r["id"]), "name":r.get("name"),
                       "identifierType":r.get("identifierType"), "evidence":r.get("evidence")}
                      for r in catalog.get("emoteSetIds", [])],
        "crafted_defense_modules":[{"id":str(r["id"]), "name":r.get("name"), "owner":r.get("owner"),
                                    "identifierType":r.get("identifierType"), "evidence":r.get("evidence"),
                                    "source":r.get("source")}
                                   for r in catalog.get("craftedDefenseModuleIds", [])],
        "resources":resources,
        "notes":[
            "No official Supercell image URL is used as a runtime fallback.",
            "Unmatched records remain explicit and do not receive a similar-looking substitute.",
            "dataId, inventoryStaticId, staticReferenceId, emoteSetGroupId, craftedDefenseId, craftedDefenseModuleId and variantId are distinct identifier namespaces.",
            "Path matching is deterministic against the pinned ClashKingAssets image tree; image pixels have not been manually verified one by one."
        ],
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rendered = json.dumps(build_manifest(), ensure_ascii=False, indent=2) + "\n"
    stale = []
    for path in (RUNTIME, AUDIT):
        if args.check:
            try: current = path.read_text(encoding="utf-8")
            except OSError: stale.append(path.relative_to(ROOT).as_posix()); continue
            if current != rendered: stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rendered, encoding="utf-8")
    if stale:
        print("Stale artwork manifest(s): " + ", ".join(stale))
        return 1
    coverage = build_manifest()["coverage"]
    print(("Artwork manifest is reproducible. " if args.check else "Artwork manifest generated. ")
          + f"{coverage['total_records_with_community_images']}/{coverage['catalog_items']} records mapped; "
          + f"{coverage['unmatched_item_records']} explicitly unmatched.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
