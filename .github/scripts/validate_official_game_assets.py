#!/usr/bin/env python3
"""Validate that Clash of Clans artwork comes only from verified Supercell sources."""
from __future__ import annotations

import hashlib
import json

from PIL import Image
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app/src/main/java/com/coc/lio"
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def validate_normalized_image(path: Path, label: str) -> None:
    try:
        with Image.open(path) as image:
            if image.size != (384, 384):
                fail(f"{label} is not normalized to 384x384: {path.name} ({image.size})")
            if image.format != "WEBP" or image.mode != "RGBA":
                fail(f"{label} must be transparent WebP: {path.name}")
    except Exception as error:
        fail(f"Cannot decode normalized artwork {path.name}: {error}")


OFFICIAL_SUPERCELL_HOSTS = {
    "sc-clashofclans.zendesk.com",
    "support.supercell.com",
    "clashofclans.inbox.supercell.com",
}


def validate_official_image_source(source_url: str, source_type: str, label: str) -> None:
    parsed = urlparse(source_url)
    if parsed.scheme != "https":
        fail(f"{label} source must use HTTPS: {source_url}")
    elif source_type == "official_fankit":
        if parsed.hostname != "media.ffycdn.net" or not parsed.path.startswith("/eu/supercell/"):
            fail(f"{label} does not use the official FanKit CDN: {source_url}")
    elif source_type in {"official_supercell_support", "official_supercell_blog"}:
        if parsed.hostname not in OFFICIAL_SUPERCELL_HOSTS:
            fail(f"{label} does not use an approved official Supercell host: {source_url}")
    else:
        fail(f"{label} has an unknown official source type: {source_type}")


def validate_game_fingerprint(manifest: dict) -> None:
    fingerprint_path = ROOT / "fingerprint.json"
    packaged_fingerprint = ROOT / "app/src/main/assets/fingerprint.json"
    if packaged_fingerprint.exists():
        fail("fingerprint.json is an audit input and must not be packaged into the APK.")
    try:
        fingerprint = json.loads(fingerprint_path.read_text(encoding="utf-8"))
        rows = fingerprint.get("files", [])
        expected = manifest.get("game_fingerprint", {})
        actual = {
            "version": fingerprint.get("version"),
            "sha1": fingerprint.get("sha"),
            "file_count": len(rows),
            "image_directory_file_count": sum(
                1 for row in rows if str(row.get("file", "")).startswith("image/")
            ),
            "image_sctx_file_count": sum(
                1 for row in rows
                if str(row.get("file", "")).startswith("image/")
                and str(row.get("file", "")).lower().endswith(".sctx")
            ),
            "image_png_file_count": sum(
                1 for row in rows
                if str(row.get("file", "")).startswith("image/")
                and str(row.get("file", "")).lower().endswith(".png")
            ),
        }
        if not rows or actual != expected:
            fail("The official artwork manifest does not match the supplied fingerprint.json inventory.")
    except (OSError, json.JSONDecodeError, TypeError) as error:
        fail(f"Could not verify supplied fingerprint.json: {error}")


# Third-party catalogue artwork loaders and placeholder renderers must remain absent.
for obsolete in (
    APP / "data/CocAssets.kt",
    APP / "AnimatedCocVillageIcon.kt",
    APP / "data/CocAssetCache.kt",
):
    if obsolete.exists():
        fail(f"Obsolete vector/third-party artwork fallback has returned: {obsolete.name}")

official_artwork_file = APP / "OfficialCocArtwork.kt"
if not official_artwork_file.is_file():
    fail("Missing OfficialCocArtwork.kt.")
else:
    artwork_source = official_artwork_file.read_text(encoding="utf-8")
    for forbidden in ("AsyncImage(", "AnimatedCocVillageIcon(", "fallbackIconRes", "coil.compose"):
        if forbidden in artwork_source:
            fail(f"OfficialCocArtwork.kt must not contain vector or remote image fallback: {forbidden}")
    for required in ("coc_official_fankit_", "ContentScale.Fit", "getIdentifier("):
        if required not in artwork_source:
            fail(f"Official artwork runtime resolver is missing: {required}")

main_activity = (APP / "MainActivity.kt").read_text(encoding="utf-8")
for forbidden in ("CocAssets.placeholderIconName", "fallbackIconRes", "AnimatedCocVillageIcon"):
    if forbidden in main_activity:
        fail(f"MainActivity.kt still refers to a game-art vector fallback: {forbidden}")
if "CocCatalogArtwork(" not in main_activity:
    fail("MainActivity.kt must display the official catalogue artwork.")

resource_icons = (APP / "CocGameIcons.kt").read_text(encoding="utf-8")
for forbidden in ("R.drawable.coc_resource_", "R.drawable.ic_coc_resource"):
    if forbidden in resource_icons:
        fail(f"CocGameIcons.kt must not substitute custom/vector resource art: {forbidden}")
if "coc_official_fankit_resource_" not in resource_icons:
    fail("Resource icons must resolve official Supercell FanKit artwork.")

resource_animation = APP / "CocResourceAnimation.kt"
if not resource_animation.is_file():
    fail("Missing resource icon compatibility wrapper.")
else:
    animation_source = resource_animation.read_text(encoding="utf-8")
    if "Canvas(" in animation_source or "drawCircle(" in animation_source:
        fail("Resource icon rendering must not draw vector substitutes around the official image.")

# All required building artwork now comes from the official FanKit sync.
# Avoid network downloads and redundant Support copies during Gradle builds.
build_gradle = ROOT / "app/build.gradle.kts"
if not build_gradle.is_file():
    fail("Missing Gradle build configuration.")
else:
    build_source = build_gradle.read_text(encoding="utf-8")
    for obsolete in (
        "downloadOfficialCocArtwork",
        "sc-clashofclans.zendesk.com/hc/article_attachments/",
        "support.supercell.com/images/",
        "generated/officialCoc/res",
    ):
        if obsolete in build_source:
            fail(f"Redundant build-time Support artwork code must be removed: {obsolete}")

drawable_dir = ROOT / "app/src/main/res/drawable-nodpi"
for obsolete in drawable_dir.glob("coc_resource_*.webp"):
    fail(f"Legacy resource artwork is unused and must be removed: {obsolete.name}")

keep_file = ROOT / "app/src/main/res/raw/keep.xml"
if not keep_file.is_file() or "@drawable/coc_official_*" not in keep_file.read_text(encoding="utf-8"):
    fail("Release resource shrinker must keep all packaged official artwork drawables.")

# Validate the full FanKit package when the asset-sync workflow has completed.
manifest_file = ROOT / "artwork/official_coc_artwork/manifest.json"
packaged_manifest_file = ROOT / "app/src/main/assets/official_coc_artwork/manifest.json"
if packaged_manifest_file.exists():
    fail("Artwork audit manifest must stay outside app assets and must not be packaged into the APK.")
if manifest_file.is_file():
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        if manifest.get("document_id") != 338:
            fail("FanKit manifest does not identify the official Clash of Clans FanKit document.")
        if manifest.get("source_url") != "https://fankit.supercell.com/d/vkEdmkUCngKw/game-assets":
            fail("FanKit manifest source URL is not the official Supercell FanKit.")
        if manifest.get("image_width_parameter") != 1024:
            fail("FanKit source images must use the 1024px official CDN rendition.")
        if manifest.get("normalized_canvas_px") != 384 or manifest.get("normalized_content_px") != 336:
            fail("FanKit artwork must use the shared 384px square canvas and 336px content bounds.")
        if manifest.get("normalized_format") != "lossy-webp-q88" or manifest.get("webp_quality") != 88:
            fail("FanKit artwork must use optimized quality-88 WebP with alpha preserved.")
        validate_game_fingerprint(manifest)
        items = manifest.get("items", [])
        if manifest.get("catalog_item_count", 0) < 1 or manifest.get("catalog_items_matched", 0) < 1:
            fail("Official artwork manifest has no verified catalogue matches.")
        if manifest.get("unique_drawable_files", 0) > manifest.get("total_downloaded_images", 0):
            fail("Unique drawable file count exceeds the number of logical images.")
        fallback_count = sum(
            1 for item in manifest.get("items", [])
            for image in item.get("images", [])
            if image.get("source_type") in {"official_supercell_support", "official_supercell_blog"}
        )
        if fallback_count != manifest.get("official_supercell_fallback_images", 0):
            fail("Official Support/News fallback count does not match the manifest.")
        for item in items:
            for image in item.get("images", []):
                source_url = image.get("source_url", "")
                validate_official_image_source(source_url, image.get("source_type", ""), "Catalogue image")
                file_path = drawable_dir / image.get("file", "")
                if not file_path.is_file():
                    fail(f"Missing stored FanKit image: {file_path.name}")
                elif hashlib.sha256(file_path.read_bytes()).hexdigest() != image.get("sha256"):
                    fail(f"FanKit image checksum mismatch: {file_path.name}")
                else:
                    validate_normalized_image(file_path, "FanKit image")
                alias_to = image.get("alias_to")
                if alias_to and manifest.get("drawable_aliases", {}).get(image.get("resource_name")) != alias_to:
                    fail(f"Missing deduplicated drawable alias for {image.get('resource_name')}.")
        resources = manifest.get("resources", {})
        if resources.get("gold", {}).get("title") != "Icon_HV_Resource_Gold_1":
            fail("Gold must use the standard official Icon_HV_Resource_Gold_1 icon.")
        if resources.get("capital_gold", {}).get("title") != "Icon_CC_Resource_Capital_Gold_big":
            fail("Capital Gold must use the official big icon variant.")
        for key in ("gold", "elixir", "dark_elixir", "capital_gold", "builder_gold", "builder_elixir", "shiny_ore", "glowy_ore", "starry_ore"):
            record = resources.get(key)
            if not record:
                fail(f"Official FanKit resource image missing: {key}")
                continue
            source_url = record.get("source_url", "")
            parsed = urlparse(source_url)
            if parsed.scheme != "https" or parsed.hostname != "media.ffycdn.net" or not parsed.path.startswith("/eu/supercell/"):
                fail(f"Resource image has a non-Supercell CDN source: {key}")
            file_path = drawable_dir / record.get("file", "")
            if not file_path.is_file():
                fail(f"Missing stored official resource drawable: {record.get('file')}")
            elif hashlib.sha256(file_path.read_bytes()).hexdigest() != record.get("sha256"):
                fail(f"Resource image checksum mismatch: {record.get('file')}")
            else:
                validate_normalized_image(file_path, "Resource image")
            alias_to = record.get("alias_to")
            if alias_to and manifest.get("drawable_aliases", {}).get(record.get("resource_name")) != alias_to:
                fail(f"Missing deduplicated resource alias for {record.get('resource_name')}.")
    except (OSError, json.JSONDecodeError) as error:
        fail(f"Could not read official FanKit image manifest: {error}")
else:
    print("Official artwork package not synced yet; waiting for the Supercell FanKit and Support sync.")

# Every deduplicated drawable name must still resolve to the exact canonical image.
manifest_aliases = {}
if manifest_file.is_file():
    try:
        manifest_aliases = json.loads(manifest_file.read_text(encoding="utf-8")).get("drawable_aliases", {})
    except (OSError, json.JSONDecodeError):
        manifest_aliases = {}
alias_xml_path = ROOT / "app/src/main/res/values/official_coc_artwork_aliases.xml"
if manifest_aliases:
    if not alias_xml_path.is_file():
        fail("Missing official artwork drawable alias XML.")
    else:
        alias_xml = alias_xml_path.read_text(encoding="utf-8")
        for alias, target in manifest_aliases.items():
            expected = f'<item type="drawable" name="{alias}">@drawable/{target}</item>'
            if expected not in alias_xml:
                fail(f"Missing official artwork drawable alias: {alias} -> {target}")

# Third-party relative image paths are not permitted in the game-data catalogue.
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
        fail(f"Could not verify catalogue image metadata in {catalog_file.name}: {error}")

for forbidden in ("CocAssetCache", "CocAssetPrefetchWorker", "ImageRequest", "AsyncImage"):
    if forbidden in main_activity:
        fail(f"MainActivity.kt must not load remote game artwork: {forbidden}")

features = (APP / "AppFeatures.kt").read_text(encoding="utf-8")
for forbidden in ("CocAssets.imageUrl", "downloadWidgetIcon", "WidgetIconPreloadWorker", "coc-widget-icons", "AsyncImage"):
    if forbidden in features:
        fail(f"AppFeatures.kt must not download/cache game artwork: {forbidden}")

lookup = (APP / "CocApiLookupScreen.kt").read_text(encoding="utf-8")
for guard in (
    'uri.scheme.equals("https", ignoreCase = true)',
    'uri.host.equals("api-assets.clashofclans.com", ignoreCase = true)',
    '"/badges/"',
    '"/leagues/"',
    '"/labels/"',
):
    if guard not in lookup:
        fail(f"Official Clash of Clans API image allowlist is missing guard: {guard}")

if ERRORS:
    for error in ERRORS:
        print("ERROR:", error)
    raise SystemExit(1)

print("Official Supercell artwork checks passed: exact FanKit assets are checksum-verified; game-art vector fallbacks and third-party artwork paths are blocked.")
