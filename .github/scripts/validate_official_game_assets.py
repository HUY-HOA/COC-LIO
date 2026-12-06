#!/usr/bin/env python3
"""Prevent accidental reintroduction of unverified third-party Clash artwork."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app/src/main/java/com/coc/lio"
ERRORS: list[str] = []

def fail(message: str) -> None:
    ERRORS.append(message)

assets_file = APP / "data/CocAssets.kt"
cache_file = APP / "data/CocAssetCache.kt"
if not assets_file.is_file():
    fail("Missing CocAssets.kt placeholder mapping.")
else:
    source = assets_file.read_text(encoding="utf-8")
    for forbidden in ("fun imageUrl(", "fun heroImageUrl(", "http://", "https://"):
        if forbidden in source:
            fail(f"CocAssets.kt must not contain remote artwork mappings: {forbidden}")

if cache_file.exists():
    fail("CocAssetCache.kt must stay deleted; game artwork cannot be downloaded from third-party mirrors.")

# Relative image paths from community data snapshots are not artwork assets.
catalog_dir = ROOT / "app/src/main/assets/coc_upgrade"
def find_image_metadata(node, location: str = "$") -> list[str]:
    found: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key.lower() in {"images", "imageurl", "iconurl"}:
                found.append(f"{location}.{key}")
            found.extend(find_image_metadata(value, f"{location}.{key}"))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            found.extend(find_image_metadata(value, f"{location}[{index}]"))
    return found

for catalog_file in sorted(catalog_dir.glob("part-*.json")):
    try:
        catalog_data = json.loads(catalog_file.read_text(encoding="utf-8"))
        for location in find_image_metadata(catalog_data):
            fail(f"{catalog_file.name} retains non-official image metadata at {location}")
    except (OSError, json.JSONDecodeError) as error:
        fail(f"Could not verify image metadata in {catalog_file.name}: {error}")

main_activity = (APP / "MainActivity.kt").read_text(encoding="utf-8")
for forbidden in ("CocAssetCache", "CocAssetPrefetchWorker", "ImageRequest", "AsyncImage"):
    if forbidden in main_activity:
        fail(f"MainActivity.kt must not load remote game artwork: {forbidden}")

features = (APP / "AppFeatures.kt").read_text(encoding="utf-8")
for forbidden in ("CocAssets.imageUrl", "downloadWidgetIcon", "WidgetIconPreloadWorker", "coc-widget-icons", "AsyncImage"):
    if forbidden in features:
        fail(f"AppFeatures.kt must not download/cache game artwork: {forbidden}")

lookup = (APP / "CocApiLookupScreen.kt").read_text(encoding="utf-8")
required_guards = (
    'uri.scheme.equals("https", ignoreCase = true)',
    'uri.host.equals("api-assets.clashofclans.com", ignoreCase = true)',
    '"/badges/"',
    '"/leagues/"',
    '"/labels/"',
)
for guard in required_guards:
    if guard not in lookup:
        fail(f"Official API image allowlist is missing guard: {guard}")

for name in ("CocResourceAnimation.kt", "AnimatedCocVillageIcon.kt"):
    if not (APP / name).is_file():
        fail(f"Missing local Kotlin animation source: {name}")

if ERRORS:
    for error in ERRORS:
        print("ERROR:", error)
    raise SystemExit(1)

print("Official artwork policy checks passed: no external game artwork loaders or catalogue image paths; API images are host/path allowlisted; local vector animations are present.")
