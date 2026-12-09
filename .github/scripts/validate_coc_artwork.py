#!/usr/bin/env python3
"""Validate COC-LIO's community artwork mapping and Android image hygiene."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "app/src/main/assets/coc_artwork.json"
AUDIT = ROOT / "artwork/community_coc_artwork/manifest.json"
CATALOG = ROOT / "artwork/community_coc_artwork/catalog.json"
KOTLIN = ROOT / "app/src/main/java/com/coc/lio/CocArtwork.kt"
ICONS = ROOT / "app/src/main/java/com/coc/lio/CocGameIcons.kt"
APP_RES = ROOT / "app/src/main/res"
HOST = "assets.clashk.ing"
EXPECTED_RESOURCES = {
    "gold", "elixir", "dark_elixir", "capital_gold", "builder_gold",
    "builder_elixir", "shiny_ore", "glowy_ore", "starry_ore",
}
errors: list[str] = []


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: {exc}")
        return {}


runtime = load(RUNTIME)
audit = load(AUDIT)
catalog = load(CATALOG)

if runtime != audit:
    errors.append("Runtime and audit artwork manifests differ.")
if runtime.get("schema_version") != 2:
    errors.append("Artwork manifest schema_version must be 2.")
if runtime.get("source_repository") != "https://github.com/ClashKingInc/ClashKingAssets":
    errors.append("Unexpected community artwork repository.")
if runtime.get("source_cdn") != "https://assets.clashk.ing/":
    errors.append("Unexpected community artwork CDN.")
if not re.fullmatch(r"[0-9a-f]{40}", str(runtime.get("source_revision", ""))):
    errors.append("Manifest is missing a valid upstream commit SHA.")

expected = {}
for item in catalog.get("items", []):
    try:
        key = str(int(item["dataId"]))
        if key in expected:
            errors.append(f"Duplicate catalogue dataId {key}.")
        expected[key] = item
    except (KeyError, TypeError, ValueError):
        errors.append(f"Invalid catalogue row: {item!r}")

items = runtime.get("items", {})
if not isinstance(items, dict):
    errors.append("Manifest items must be an object.")
    items = {}
if set(items) != set(expected):
    errors.append(
        f"Manifest ID set differs from catalogue: "
        f"mapped={len(set(items) & set(expected))}, "
        f"missing={len(set(expected) - set(items))}, "
        f"unexpected={len(set(items) - set(expected))}."
    )

image_count = 0
for data_id, expected_row in expected.items():
    row = items.get(data_id)
    if not isinstance(row, dict):
        errors.append(f"Missing artwork for dataId {data_id}.")
        continue
    for field in ("name", "category", "base"):
        if row.get(field) != expected_row.get(field):
            errors.append(f"dataId {data_id}: {field} does not match catalogue.")
    images = row.get("images", [])
    if not isinstance(images, list) or not images:
        errors.append(f"dataId {data_id}: no image mapping.")
        continue
    levels = []
    for index, image in enumerate(images):
        image_count += 1
        label = f"dataId {data_id} image[{index}]"
        if not isinstance(image, dict):
            errors.append(f"{label}: invalid image record.")
            continue
        if image.get("source_type") != "clashking_assets":
            errors.append(f"{label}: expected community asset source.")
        path = image.get("source_path", "")
        if not isinstance(path, str) or not path.startswith("assets/") or ".." in path:
            errors.append(f"{label}: invalid source path.")
        uri = urlparse(str(image.get("url", "")))
        if uri.scheme != "https" or uri.hostname != HOST:
            errors.append(f"{label}: URL must use HTTPS on {HOST}.")
        expected_path = path.removeprefix("assets/") if isinstance(path, str) else ""
        if uri.path.lstrip("/") != expected_path:
            errors.append(f"{label}: CDN URL does not match upstream source path.")
        level = image.get("level")
        if level is not None:
            if not isinstance(level, int) or level < 1:
                errors.append(f"{label}: invalid image level.")
            else:
                levels.append(level)
    if len(levels) != len(set(levels)):
        errors.append(f"dataId {data_id}: duplicate level mapping.")

resources = runtime.get("resources", {})
if not isinstance(resources, dict) or set(resources) != EXPECTED_RESOURCES:
    errors.append("Manifest must contain exactly nine resource icons.")
    resources = {}
for key, value in resources.items():
    uri = urlparse(str(value))
    if uri.scheme != "https" or uri.hostname != HOST:
        errors.append(f"Resource {key}: URL must use HTTPS on {HOST}.")

coverage = runtime.get("coverage", {})
if coverage.get("catalog_items") != len(expected):
    errors.append("Manifest catalogue count is inconsistent.")
if coverage.get("community_matched_items") != len(expected):
    errors.append("Not all catalogue items have community artwork.")
if coverage.get("official_only_items") != 0 or coverage.get("unmatched_items") != 0:
    errors.append("Unexpected official-only or unmatched catalogue records.")
if coverage.get("item_image_records") != image_count:
    errors.append("Manifest item-image count is inconsistent.")
if coverage.get("resource_icons") != len(EXPECTED_RESOURCES):
    errors.append("Manifest resource icon count is inconsistent.")

try:
    kotlin = KOTLIN.read_text(encoding="utf-8")
    icons = ICONS.read_text(encoding="utf-8")
except OSError as exc:
    errors.append(f"Cannot read artwork Kotlin files: {exc}")
    kotlin, icons = "", ""
if 'MANIFEST_FILE = "coc_artwork.json"' not in kotlin:
    errors.append("CocArtwork.kt is not loading coc_artwork.json.")
if 'ALLOWED_HOST = "assets.clashk.ing"' not in kotlin:
    errors.append("CocArtwork.kt is missing the community CDN allowlist.")
if "CocArtwork.resourceImageUrl" not in icons:
    errors.append("CocGameIcons.kt is not using the community resource mapping.")
for obsolete in ("coc_official_artwork.json", "media.ffycdn.net", "OfficialCocArtwork"):
    if obsolete in kotlin or obsolete in icons:
        errors.append(f"Legacy FanKit runtime reference remains in Kotlin: {obsolete}.")

image_exts = {".png", ".webp", ".jpg", ".jpeg", ".gif", ".avif", ".bmp"}
bundled_images = [
    p.relative_to(ROOT).as_posix()
    for p in APP_RES.rglob("*")
    if p.is_file() and p.suffix.lower() in image_exts
]
allowed = {"app/src/main/res/drawable-nodpi/ic_launcher_foreground.webp"}
unexpected = sorted(set(bundled_images) - allowed)
if unexpected:
    errors.append("Unexpected bundled game images remain: " + ", ".join(unexpected))

if errors:
    for error in errors:
        print("ERROR:", error, file=sys.stderr)
    raise SystemExit(1)

print(
    f"Community artwork validation passed: {len(expected)} catalogue IDs, "
    f"{image_count} image mappings, {len(EXPECTED_RESOURCES)} resources; "
    "only the app launcher image remains in Android resources."
)
