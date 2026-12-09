#!/usr/bin/env python3
"""Validate full community artwork coverage, provenance and Android image hygiene."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
from urllib.parse import urlparse
from build_community_coc_artwork import build_manifest

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "app/src/main/assets/coc_artwork.json"
AUDIT = ROOT / "artwork/community_coc_artwork/manifest.json"
ASSET_INDEX = ROOT / "artwork/community_coc_artwork/asset_index.json"
KOTLIN = ROOT / "app/src/main/java/com/coc/lio/CocArtwork.kt"
ICONS = ROOT / "app/src/main/java/com/coc/lio/CocGameIcons.kt"
MAIN = ROOT / "app/src/main/java/com/coc/lio/MainActivity.kt"
APP_RES = ROOT / "app/src/main/res"
HOST = "assets.clashk.ing"
errors = []

def load(path):
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: {exc}")
        return {}

runtime, audit, asset_index = load(RUNTIME), load(AUDIT), load(ASSET_INDEX)
expected = build_manifest()
if runtime != expected: errors.append("Runtime manifest is stale; run build_community_coc_artwork.py.")
if audit != expected: errors.append("Audit manifest differs from the generated manifest.")
if runtime != audit: errors.append("Runtime and audit manifests differ.")
if runtime.get("schema_version") != 3: errors.append("Manifest schema_version must be 3.")
revision = str(runtime.get("source_revision", ""))
if not re.fullmatch(r"[0-9a-f]{40}", revision): errors.append("Invalid pinned upstream revision.")
if asset_index.get("revision") != revision: errors.append("Asset index revision differs from manifest.")
paths = set(asset_index.get("paths", []))
if len(paths) != asset_index.get("image_file_count"): errors.append("Asset index image count is inconsistent.")

def check_image(image, label):
    if not isinstance(image, dict):
        errors.append(f"{label}: invalid image record.")
        return
    if image.get("source_type") != "clashking_assets": errors.append(f"{label}: not from the pinned community source.")
    path = image.get("source_path", "")
    if not isinstance(path, str) or not path.startswith("assets/") or ".." in path:
        errors.append(f"{label}: invalid source path.")
        return
    if path not in paths: errors.append(f"{label}: path absent from pinned upstream asset index: {path}")
    uri = urlparse(str(image.get("url", "")))
    if uri.scheme != "https" or uri.hostname != HOST: errors.append(f"{label}: CDN host must be {HOST}.")
    if uri.path.lstrip("/") != path.removeprefix("assets/"): errors.append(f"{label}: URL/path mismatch.")
    if uri.query or uri.fragment: errors.append(f"{label}: query/fragment not allowed.")
    level = image.get("level")
    if level is not None and (not isinstance(level, int) or level < 1): errors.append(f"{label}: invalid level.")

for key, row in runtime.get("items", {}).items():
    try:
        if str(row.get("id")) != key or row.get("dataId") != int(key): errors.append(f"dataId {key}: key mismatch.")
    except (TypeError, ValueError): errors.append(f"Invalid dataId key: {key}")
    seen = set()
    for i, image in enumerate(row.get("images", [])):
        check_image(image, f"dataId {key} image[{i}]")
        level = image.get("level")
        if level is not None:
            if level in seen: errors.append(f"dataId {key}: duplicate level {level}.")
            seen.add(level)
for group in ("crafted_defenses",):
    for i, row in enumerate(runtime.get(group, [])):
        for j, image in enumerate(row.get("images", [])): check_image(image, f"{group}[{i}][{j}]")
for i, row in enumerate(runtime.get("inventory", [])):
    if row.get("image") is not None: check_image(row["image"], f"inventory[{i}]")
for i, row in enumerate(runtime.get("static_references", [])):
    for j, image in enumerate(row.get("images", [])): check_image(image, f"static_references[{i}][{j}]")
for key, value in runtime.get("resources", {}).items():
    uri = urlparse(str(value))
    if uri.scheme != "https" or uri.hostname != HOST: errors.append(f"Resource {key}: invalid CDN host.")
    if uri.path.lstrip("/") != f"resources/{key}.webp": errors.append(f"Resource {key}: invalid path.")
    if f"assets/resources/{key}.webp" not in paths: errors.append(f"Resource {key}: file not in asset index.")

coverage = runtime.get("coverage", {})
required = {
    "catalog_items":1221, "data_id_records":1212, "data_id_matched":1083,
    "crafted_defense_id_records":6, "crafted_defense_id_matched":6,
    "variant_id_records":3, "variant_id_matched":0,
    "total_records_with_community_images":1089, "unmatched_item_records":132,
    "inventory_records":64, "inventory_matched":64,
    "static_reference_records":148, "static_reference_unique_ids":148,
    "static_reference_matched":148, "resource_image_count":17
}
for key, value in required.items():
    if coverage.get(key) != value: errors.append(f"Coverage {key}: expected {value}, got {coverage.get(key)}.")
if len(runtime.get("items", {})) != 1212: errors.append("Expected 1,212 dataId records.")
if len(runtime.get("crafted_defenses", [])) != 6: errors.append("Crafted-defense IDs must remain separate.")
if len(runtime.get("building_variants", [])) != 3: errors.append("Building variant IDs must remain separate.")
if len(runtime.get("unmatched_items", [])) != 132: errors.append("Expected 132 explicit unmatched records.")
if len(runtime.get("inventory", [])) != 64: errors.append("Expected 64 inventory IDs.")
if len(runtime.get("static_references", [])) != 148: errors.append("Expected 148 unique static references.")

try:
    kotlin = KOTLIN.read_text(encoding="utf-8")
    icons = ICONS.read_text(encoding="utf-8")
    main = MAIN.read_text(encoding="utf-8")
except OSError as exc:
    errors.append(f"Cannot read artwork Kotlin files: {exc}")
    kotlin, icons, main = "", "", ""
if 'MANIFEST_FILE = "coc_artwork.json"' not in kotlin: errors.append("CocArtwork.kt does not load the manifest.")
if 'ALLOWED_HOST = "assets.clashk.ing"' not in kotlin: errors.append("CDN allowlist missing.")
if "CocArtwork.resourceImageUrl" not in icons: errors.append("Resource icons do not use the community mapping.")
if "CocExtraCatalogArtwork" not in main or "LazyRow(" not in main: errors.append("Extra JSON objects are not rendered with mapped thumbnails.")
for old in ("coc_official_artwork.json", "media.ffycdn.net", "OfficialCocArtwork"):
    if old in kotlin or old in icons: errors.append(f"Legacy official artwork runtime reference remains: {old}")

image_exts = {".png", ".webp", ".jpg", ".jpeg", ".gif", ".avif", ".bmp"}
bundled = [p.relative_to(ROOT).as_posix() for p in APP_RES.rglob("*")
           if p.is_file() and p.suffix.lower() in image_exts]
allowed = {"app/src/main/res/drawable-nodpi/ic_launcher_foreground.webp"}
unexpected = sorted(set(bundled) - allowed)
if unexpected: errors.append("Unexpected bundled game images remain: " + ", ".join(unexpected))

if errors:
    for error in errors: print("ERROR:", error, file=sys.stderr)
    raise SystemExit(1)
print(f"Community artwork validation passed: {coverage['total_records_with_community_images']}/"
      f"{coverage['catalog_items']} primary records mapped; {coverage['item_image_records']} image paths; "
      f"{coverage['inventory_matched']}/{coverage['inventory_records']} inventory; "
      f"{coverage['static_reference_matched']}/{coverage['static_reference_records']} static references; "
      f"{coverage['resource_image_count']} resource icons. No official fallback; no game images bundled.")
