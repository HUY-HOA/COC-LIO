#!/usr/bin/env python3
"""Verify that COC-LIO uses URL-only official Supercell artwork, not bundled images."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app/src/main/java/com/coc/lio"
APP_ASSETS = ROOT / "app/src/main/assets"
DRAWABLE_DIR = ROOT / "app/src/main/res/drawable-nodpi"
ERRORS: list[str] = []

FANKIT_HOST = "media.ffycdn.net"
FANKIT_PREFIX = "/eu/supercell/"
OFFICIAL_SUPERCELL_HOSTS = {
    "sc-clashofclans.zendesk.com",
    "support.supercell.com",
    "clashofclans.inbox.supercell.com",
}


def fail(message: str) -> None:
    ERRORS.append(message)


def validate_url(url: str, source_type: str, label: str, optimized: bool = False) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        fail(f"{label} must use HTTPS: {url}")
        return

    if source_type == "official_fankit":
        if parsed.hostname != FANKIT_HOST or not parsed.path.startswith(FANKIT_PREFIX):
            fail(f"{label} is not from the official Supercell FanKit CDN: {url}")
        if optimized and parse_qs(parsed.query).get("width") != ["384"]:
            fail(f"{label} must request the 384px optimized FanKit rendition: {url}")
    elif source_type in {"official_supercell_support", "official_supercell_blog"}:
        if parsed.hostname not in OFFICIAL_SUPERCELL_HOSTS:
            fail(f"{label} is not from an approved official Supercell Support/Blog host: {url}")
    else:
        fail(f"{label} has an unknown source type: {source_type}")


def read_json(path: Path, label: str) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError("top-level JSON value must be an object")
        return value
    except (OSError, json.JSONDecodeError, ValueError) as error:
        fail(f"Cannot read {label}: {error}")
        return {}


# No artwork binary may remain in Android source resources.
if DRAWABLE_DIR.exists():
    for pattern in ("coc_official_*", "coc_resource_*.webp"):
        for asset in DRAWABLE_DIR.glob(pattern):
            fail(f"Bundled game artwork must be removed; found {asset.relative_to(ROOT)}")

for obsolete in (
    ROOT / "app/src/main/res/values/official_coc_artwork_aliases.xml",
    ROOT / "app/src/main/res/raw/keep.xml",
    APP_ASSETS / "official_coc_artwork/manifest.json",
):
    if obsolete.exists():
        fail(f"Obsolete bundled-artwork metadata must be removed: {obsolete.relative_to(ROOT)}")

runtime_path = APP_ASSETS / "coc_official_artwork.json"
audit_path = ROOT / "artwork/official_coc_artwork/manifest.json"
runtime = read_json(runtime_path, "runtime Supercell artwork manifest")
audit = read_json(audit_path, "official artwork audit manifest")

if runtime.get("schema_version") != 2:
    fail("Runtime artwork manifest schema_version must be 2.")
if runtime.get("source") != "Supercell official Clash of Clans FanKit and Support/News":
    fail("Runtime artwork manifest must identify only official Supercell sources.")

fingerprint = read_json(ROOT / "fingerprint.json", "fingerprint.json")
fingerprint_rows = fingerprint.get("files", [])
expected_fingerprint = {
    "version": fingerprint.get("version"),
    "sha1": fingerprint.get("sha"),
    "file_count": len(fingerprint_rows) if isinstance(fingerprint_rows, list) else 0,
    "image_directory_file_count": sum(
        1 for row in fingerprint_rows
        if isinstance(row, dict) and str(row.get("file", "")).startswith("image/")
    ) if isinstance(fingerprint_rows, list) else 0,
    "image_sctx_file_count": sum(
        1 for row in fingerprint_rows
        if isinstance(row, dict)
        and str(row.get("file", "")).startswith("image/")
        and str(row.get("file", "")).lower().endswith(".sctx")
    ) if isinstance(fingerprint_rows, list) else 0,
    "image_png_file_count": sum(
        1 for row in fingerprint_rows
        if isinstance(row, dict)
        and str(row.get("file", "")).startswith("image/")
        and str(row.get("file", "")).lower().endswith(".png")
    ) if isinstance(fingerprint_rows, list) else 0,
}
if not fingerprint_rows or audit.get("game_fingerprint") != expected_fingerprint:
    fail("Official artwork audit manifest does not match the supplied game fingerprint.json.")
if runtime.get("game_version") != fingerprint.get("version"):
    fail("Runtime artwork manifest game version does not match fingerprint.json.")
if runtime.get("game_fingerprint_sha1") != fingerprint.get("sha"):
    fail("Runtime artwork manifest fingerprint SHA-1 does not match fingerprint.json.")

if audit.get("document_id") != 338:
    fail("Artwork audit manifest must refer to official Clash of Clans FanKit document 338.")
if audit.get("source_url") != "https://fankit.supercell.com/d/vkEdmkUCngKw/game-assets":
    fail("Artwork audit manifest source URL is not the official Supercell FanKit.")
if audit.get("image_width_parameter") != 384:
    fail("FanKit runtime images must be requested at 384px.")

items = audit.get("items", [])
runtime_items = runtime.get("items", {})

# Validate artwork levels against the actual game-data records, not only against
# the image manifest. Official artwork for a real object can still be mapped
# to the wrong upgrade level.
catalog_dir = ROOT / "app/src/main/assets/coc_upgrade"
catalog_records = {}
catalog_part_files = sorted(catalog_dir.glob("part-*.json"))
expected_catalog_part_names = [f"part-{index:02d}.json" for index in range(1, len(catalog_part_files) + 1)]
if [path.name for path in catalog_part_files] != expected_catalog_part_names or len(catalog_part_files) != 19:
    fail("Upgrade catalog must contain the 19 contiguous part-XX.json files.")
for catalog_part in catalog_part_files:
    try:
        catalog_doc = json.loads(catalog_part.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"Cannot read upgrade catalog {catalog_part.name}: {error}")
        continue
    for game_item in catalog_doc.get("items", []):
        if not isinstance(game_item, dict) or not isinstance(game_item.get("dataId"), int):
            fail(f"Invalid catalog entry in {catalog_part.name}.")
            continue
        game_id = str(game_item["dataId"])
        if game_id in catalog_records:
            fail(f"Duplicate catalog dataId while validating artwork: {game_id}")
            continue
        catalog_records[game_id] = game_item

if not isinstance(items, list) or not isinstance(runtime_items, dict):
    fail("Artwork catalogue and runtime item index must be valid list/object values.")
    items = []
    runtime_items = {}

matched_count = 0
fallback_count = 0
expected_runtime_ids = set()
seen_audit_ids = set()
asset_uses: dict[int, list[dict]] = {}

def declared_asset_base(title: str) -> str | None:
    has_home = re.search(r"(?:^|_)HV(?:_|$)", title, re.I) is not None
    has_builder = re.search(r"(?:^|_)BB(?:_|$)", title, re.I) is not None
    if has_home and has_builder:
        return "MIXED"
    if has_home:
        return "home"
    if has_builder:
        return "builder"
    return None


def is_ambiguous_level_title(title: str) -> bool:
    return re.search(r"_(?:level|lvl)_?\d+(?:_\d+)+$", title, re.I) is not None


def is_transformed_form_title(title: str) -> bool:
    normalized = title.casefold()
    return (
        ("druid" in normalized and "bear" in normalized)
        or "transformed_form" in normalized
        or "transformedform" in normalized
    )


for item in items:
    if not isinstance(item, dict):
        fail("Artwork catalogue contains a non-object entry.")
        continue
    data_id = item.get("dataId")
    if not isinstance(data_id, int):
        fail("Artwork catalogue entry is missing an integer dataId.")
        continue
    if data_id in seen_audit_ids:
        fail(f"Duplicate artwork mapping entry for dataId {data_id}.")
        continue
    seen_audit_ids.add(data_id)

    images = item.get("images", [])
    if not isinstance(images, list):
        fail(f"Artwork catalogue item {data_id} has an invalid images list.")
        continue
    data_id_key = str(data_id)
    expected_runtime_ids.add(data_id_key)
    game_item = catalog_records.get(data_id_key)
    if game_item is None:
        fail(f"Artwork manifest contains dataId {data_id} that is missing from the game catalog.")
        valid_game_levels = set()
    else:
        for field in ("name", "category", "base"):
            if item.get(field) != game_item.get(field):
                fail(f"Artwork metadata for dataId {data_id} does not match catalog field {field}.")
        valid_game_levels = {
            row.get("level")
            for row in game_item.get("levels", [])
            if isinstance(row, dict)
            and isinstance(row.get("level"), int)
            and row.get("supercharge") is not True
        }

    runtime_item = runtime_items.get(str(data_id))
    if not isinstance(runtime_item, dict):
        fail(f"Runtime manifest is missing catalogue item metadata for {data_id}.")
        runtime_item = {}

    expected_runtime_images = []
    verified_image_count = 0
    unresolved_image_count = 0
    needs_review_image_count = 0
    rejected_image_count = 0

    for image in images:
        if not isinstance(image, dict):
            fail(f"Catalogue item {data_id} contains an invalid image record.")
            continue
        source_type = image.get("source_type", "")
        source_url = image.get("source_url", "")
        remote_url = image.get("url", "")
        validate_url(source_url, source_type, f"Catalogue source {data_id}")
        validate_url(remote_url, source_type, f"Catalogue URL {data_id}", optimized=source_type == "official_fankit")
        if source_type in {"official_supercell_support", "official_supercell_blog"}:
            fallback_count += 1

        image_level = image.get("level")
        title = str(image.get("title") or "")
        declared_base = declared_asset_base(title)
        pair = re.search(r"_(?:level|lvl)_?(\d+)\s*&\s*(\d+)$", title, re.I)
        transformed = is_transformed_form_title(title)
        ambiguous = is_ambiguous_level_title(title)

        if transformed:
            expected_type = "TRANSFORMED_FORM"
            expected_status = "NEEDS_REVIEW"
            if image.get("review_reason") != "TRANSFORMED_FORM_REQUIRES_CONTEXTUAL_MAPPING":
                fail(f"Artwork dataId {data_id}: transformed form lacks contextual review state.")
            if image.get("form") != "BEAR":
                fail(f"Artwork dataId {data_id}: Druid Bear form must remain explicitly identified as BEAR.")
        elif declared_base is not None and declared_base != item.get("base"):
            expected_type = "ENTITY_ICON" if image_level is None else "LEVEL_ARTWORK"
            expected_status = "REJECTED"
            if image.get("rejection_reason") != "ASSET_BASE_MISMATCH":
                fail(f"Artwork dataId {data_id}: cross-Base candidate must be REJECTED.")
        elif ambiguous:
            expected_type = "UNRESOLVED"
            expected_status = "NEEDS_REVIEW"
            if image.get("review_reason") != "AMBIGUOUS_MULTI_NUMBER_LEVEL_SUFFIX":
                fail(f"Artwork dataId {data_id}: ambiguous multi-number title must remain NEEDS_REVIEW.")
        elif declared_base is None:
            expected_type = "ENTITY_ICON" if image_level is None else "LEVEL_ARTWORK"
            expected_status = "NEEDS_REVIEW"
            if image.get("review_reason") != "BASE_NOT_DECLARED_REQUIRES_MANUAL_REVIEW":
                fail(f"Artwork dataId {data_id}: asset title without Base evidence must remain NEEDS_REVIEW.")
        elif image_level is None:
            expected_type = "ENTITY_ICON"
            expected_status = "VERIFIED"
        elif not isinstance(image_level, int):
            expected_type = "UNRESOLVED"
            expected_status = "UNRESOLVED"
            fail(f"Artwork dataId {data_id} has a non-integer level mapping.")
        elif image_level in valid_game_levels:
            expected_type = "LEVEL_ARTWORK"
            expected_status = "VERIFIED"
        else:
            expected_type = "UNRESOLVED"
            expected_status = "UNRESOLVED"
            if image.get("unresolved_reason") != "FANKIT_LEVEL_NOT_PRESENT_IN_GAME_CATALOG":
                fail(f"Artwork dataId {data_id} level {image_level}: unresolved reason is missing.")

        if image.get("asset_type") != expected_type:
            fail(f"Artwork dataId {data_id} level {image_level}: incorrect asset_type; expected {expected_type}.")
        if image.get("verification_status") != expected_status:
            fail(f"Artwork dataId {data_id} level {image_level}: incorrect verification_status; expected {expected_status}.")

        if expected_status == "VERIFIED":
            verified_image_count += 1
        elif expected_status == "UNRESOLVED":
            unresolved_image_count += 1
        elif expected_status == "NEEDS_REVIEW":
            needs_review_image_count += 1
        elif expected_status == "REJECTED":
            rejected_image_count += 1

        if pair:
            expected_alias_levels = [int(pair.group(1)), int(pair.group(2))]
            if image.get("alias_group") != f"fankit-asset-{image.get('asset_id')}":
                fail(f"Artwork dataId {data_id}: explicit shared-level asset lacks a canonical alias_group.")
            if image.get("alias_levels") != expected_alias_levels:
                fail(f"Artwork dataId {data_id}: alias_levels do not match the official FanKit title.")
            if image.get("alias_evidence") != "OFFICIAL_FANKIT_TITLE_EXPLICIT_LEVEL_PAIR":
                fail(f"Artwork dataId {data_id}: shared-level asset lacks official title evidence.")
            if image_level not in expected_alias_levels:
                fail(f"Artwork dataId {data_id}: mapped level is outside its official alias pair.")
        elif any(key in image for key in ("alias_group", "alias_levels", "alias_evidence")):
            fail(f"Artwork dataId {data_id}: alias metadata exists without an explicit official level pair.")

        asset_id = image.get("asset_id")
        if isinstance(asset_id, int):
            asset_uses.setdefault(asset_id, []).append({
                "dataId": data_id,
                "base": item.get("base"),
                "level": image_level,
                "status": expected_status,
                "aliasGroup": image.get("alias_group"),
                "aliasLevels": image.get("alias_levels"),
                "aliasEvidence": image.get("alias_evidence"),
            })

        runtime_image = {
            "level": image_level,
            "assetType": expected_type,
            "assetId": asset_id,
            "title": title,
            "sourceProvider": "Supercell",
            "sourceType": source_type,
            "sourceUrl": source_url,
            "url": remote_url,
            "verificationStatus": expected_status,
        }
        if image.get("alias_group"):
            runtime_image["aliasGroup"] = image["alias_group"]
            runtime_image["aliasLevels"] = image["alias_levels"]
            runtime_image["aliasEvidence"] = image["alias_evidence"]
        if image.get("unresolved_reason"):
            runtime_image["unresolvedReason"] = image["unresolved_reason"]
        if image.get("review_reason"):
            runtime_image["reviewReason"] = image["review_reason"]
        if image.get("rejection_reason"):
            runtime_image["rejectionReason"] = image["rejection_reason"]
        if image.get("form"):
            runtime_image["form"] = image["form"]
        expected_runtime_images.append(runtime_image)

    expected_availability = "AVAILABLE" if verified_image_count else "NOT_AVAILABLE"
    if verified_image_count and (unresolved_image_count or needs_review_image_count or rejected_image_count):
        expected_verification = "PARTIALLY_VERIFIED"
    elif verified_image_count:
        expected_verification = "VERIFIED"
    elif needs_review_image_count:
        expected_verification = "NEEDS_REVIEW"
    elif unresolved_image_count:
        expected_verification = "UNRESOLVED"
    elif rejected_image_count:
        expected_verification = "REJECTED"
    else:
        expected_verification = "NOT_AVAILABLE"

    for key, expected in (
        ("availability", expected_availability),
        ("verificationStatus", expected_verification),
        ("verifiedImageCount", verified_image_count),
        ("unresolvedImageCount", unresolved_image_count),
        ("needsReviewImageCount", needs_review_image_count),
        ("rejectedImageCount", rejected_image_count),
    ):
        if runtime_item.get(key) != expected:
            fail(f"Runtime {key} is incorrect for catalogue item {data_id}.")

    if verified_image_count:
        matched_count += 1

    runtime_images = runtime_item.get("images", [])
    if not isinstance(runtime_images, list):
        fail(f"Runtime images are not a list for catalogue item {data_id}.")
        runtime_images = []

    expected_runtime_item = {
        "name": item.get("name"),
        "category": item.get("category"),
        "base": item.get("base"),
        "availability": expected_availability,
        "verificationStatus": expected_verification,
        "verifiedImageCount": verified_image_count,
        "unresolvedImageCount": unresolved_image_count,
        "needsReviewImageCount": needs_review_image_count,
        "rejectedImageCount": rejected_image_count,
        "images": expected_runtime_images,
    }
    if runtime_item != expected_runtime_item:
        fail(f"Runtime asset metadata or level mappings do not match audit records for item {data_id}.")

# Only explicit title-pair aliases may reuse one asset ID within one item.
# A cross-item ID with any VERIFIED use is not accepted unless the conflicting
# mapping has already been rejected and therefore cannot enter runtime rendering.
for asset_id, uses in asset_uses.items():
    item_ids = {row["dataId"] for row in uses}
    verified_item_ids = {row["dataId"] for row in uses if row["status"] == "VERIFIED"}
    if len(verified_item_ids) > 1:
        fail(f"Asset ID {asset_id} is VERIFIED for multiple catalog item identities.")
    if len(item_ids) == 1 and len(uses) > 1:
        groups = {row["aliasGroup"] for row in uses}
        evidences = {row["aliasEvidence"] for row in uses}
        levels = [row["level"] for row in uses]
        if len(groups) != 1 or None in groups or evidences != {"OFFICIAL_FANKIT_TITLE_EXPLICIT_LEVEL_PAIR"}:
            fail(f"Asset ID {asset_id} is reused within one item without an approved alias group.")
        if len(levels) != len(set(levels)):
            fail(f"Asset ID {asset_id} maps to duplicate levels within one item.")
    elif len(item_ids) > 1 and len(verified_item_ids) == 1:
        # Keep the conflicting rejected candidate visible in audit; it is never renderable.
        if not any(row["status"] == "REJECTED" for row in uses):
            fail(f"Asset ID {asset_id} is reused across item identities without a rejected mapping.")

if len(seen_audit_ids) != len(catalog_records) or seen_audit_ids != {int(value) for value in catalog_records}:
    fail("Artwork audit manifest must contain exactly one explicit state for every catalog dataId.")
if audit.get("catalog_item_count") != len(items):
    fail("Audit catalogue item count does not match the item list.")
if audit.get("catalog_items_matched") != matched_count:
    fail("Audit catalogue matched count does not match verified image records.")
expected_counts = {
    "verified_catalog_images": sum(item.get("verified_image_count", 0) for item in items),
    "unresolved_catalog_images": sum(item.get("unresolved_image_count", 0) for item in items),
    "needs_review_catalog_images": sum(item.get("needs_review_image_count", 0) for item in items),
    "rejected_catalog_images": sum(item.get("rejected_image_count", 0) for item in items),
}
for key, expected in expected_counts.items():
    if audit.get(key) != expected:
        fail(f"Audit {key} does not match per-image mapping states.")
expected_unresolved_count = expected_counts["unresolved_catalog_images"]
expected_review_count = expected_counts["needs_review_catalog_images"]
expected_rejected_count = expected_counts["rejected_catalog_images"]
for key, expected in (
    ("unresolved_mappings", expected_unresolved_count),
    ("needs_review_mappings", expected_review_count),
    ("rejected_mappings", expected_rejected_count),
):
    value = audit.get(key)
    if not isinstance(value, list) or len(value) != expected:
        fail(f"Audit {key} does not match its mapping status count.")
unmatched = audit.get("unmatched", [])
expected_unmatched_ids = {
    item.get("dataId") for item in items
    if not isinstance(item, dict) or item.get("verified_image_count", 0) == 0
}
if not isinstance(unmatched, list) or {row.get("dataId") for row in unmatched if isinstance(row, dict)} != expected_unmatched_ids:
    fail("Audit unmatched list does not match items without VERIFIED mappings.")
if audit.get("official_supercell_fallback_images") != fallback_count:
    fail("Official Support/Blog fallback count does not match the audit records.")
if set(runtime_items) != expected_runtime_ids:
    fail("Runtime manifest contains missing or extra catalogue IDs.")
resource_names = (
    "gold", "elixir", "dark_elixir", "capital_gold", "builder_gold",
    "builder_elixir", "shiny_ore", "glowy_ore", "starry_ore",
)
audit_resources = audit.get("resources", {})
runtime_resources = runtime.get("resources", {})
if not isinstance(audit_resources, dict) or not isinstance(runtime_resources, dict):
    fail("Official resource image mappings must be objects.")
    audit_resources = {}
    runtime_resources = {}

for key in resource_names:
    record = audit_resources.get(key)
    if not isinstance(record, dict):
        fail(f"Official FanKit resource icon missing: {key}")
        continue
    if record.get("source_type") != "official_fankit":
        fail(f"Resource icon {key} must come from official Supercell FanKit.")
    if key == "gold" and record.get("title") != "Icon_HV_Resource_Gold_1":
        fail("Gold must use the standard Icon_HV_Resource_Gold_1 FanKit icon.")
    if key == "capital_gold" and record.get("title") != "Icon_CC_Resource_Capital_Gold_big":
        fail("Capital Gold must use the official big FanKit icon variant.")
    validate_url(record.get("source_url", ""), "official_fankit", f"Resource source {key}")
    validate_url(record.get("url", ""), "official_fankit", f"Resource URL {key}", optimized=True)
    if runtime_resources.get(key) != record.get("url"):
        fail(f"Runtime resource URL does not match the audited official icon for {key}.")

if set(runtime_resources) != set(resource_names):
    fail("Runtime manifest must contain exactly the nine verified resource icons.")


matcher_file = ROOT / ".github/scripts/build_fankit_asset_coverage.py"
if matcher_file.is_file():
    matcher_source = matcher_file.read_text(encoding="utf-8")
    for required in (
        "declared_asset_base",
        "is_ambiguous_level_title",
        "is_transformed_form_title",
        "rejected_cross_base_candidates",
    ):
        if required not in matcher_source:
            fail(f"FanKit matcher is missing strict Base/form guard: {required}")
else:
    fail("Missing official FanKit matcher.")

sync_file = ROOT / ".github/scripts/sync_official_fankit_assets.py"
if sync_file.is_file():
    sync_source = sync_file.read_text(encoding="utf-8")
    for required in (
        "BASE_NOT_DECLARED_REQUIRES_MANUAL_REVIEW",
        "AMBIGUOUS_MULTI_NUMBER_LEVEL_SUFFIX",
        "TRANSFORMED_FORM_REQUIRES_CONTEXTUAL_MAPPING",
        "OFFICIAL_FANKIT_TITLE_EXPLICIT_LEVEL_PAIR",
        "needs_review_mappings",
        "rejected_mappings",
    ):
        if required not in sync_source:
            fail(f"FanKit sync pipeline is missing verification rule: {required}")
else:
    fail("Missing official FanKit sync script.")

# Runtime code must resolve only approved URLs from the generated manifest.
artwork_file = APP / "OfficialCocArtwork.kt"
if not artwork_file.is_file():
    fail("Missing OfficialCocArtwork.kt.")
else:
    source = artwork_file.read_text(encoding="utf-8")
    for required in (
        "coc_official_artwork.json",
        "media.ffycdn.net",
        "AsyncImage(",
        "ContentScale.Fit",
        "resolveFromManifest(",
        "expectedBase",
        "expectedCategory",
        "INVALID_MAPPING",
        "titleBase",
        "isAmbiguousMultiLevelTitle",
        "isTransformedFormTitle",
        "CocUpgradeCatalog.all(context)",
        "MISSING_LEVEL_ARTWORK",
        "sourceProvider",
        "sourceUrl",
        "ImageRequest.Builder(context)",
        "CachePolicy.ENABLED",
        "maxSizeBytes(128L * 1024L * 1024L)",
    ):
        if required not in source:
            fail(f"Remote official artwork resolver is missing: {required}")
    for forbidden in (
        "getIdentifier(",
        "painterResource(",
        "fallbackIconRes",
        "levelOneOrBase",
        "firstAvailable",
    ):
        if forbidden in source:
            fail(f"OfficialCocArtwork.kt must not use bundled/vector or wrong-level fallback: {forbidden}")

game_icons = APP / "CocGameIcons.kt"
if not game_icons.is_file():
    fail("Missing CocGameIcons.kt.")
else:
    source = game_icons.read_text(encoding="utf-8")
    if "OfficialCocArtwork.resourceImageUrl" not in source or "AsyncImage(" not in source:
        fail("CocResourceIcon must load resource artwork from the official remote manifest.")

for obsolete in (
    APP / "data/CocAssets.kt",
    APP / "AnimatedCocVillageIcon.kt",
    APP / "data/CocAssetCache.kt",
):
    if obsolete.exists():
        fail(f"Obsolete vector/third-party artwork fallback has returned: {obsolete.name}")

main_activity = (APP / "MainActivity.kt").read_text(encoding="utf-8")
for forbidden in ("CocAssets.placeholderIconName", "fallbackIconRes", "AnimatedCocVillageIcon", "AsyncImage"):
    if forbidden in main_activity:
        fail(f"MainActivity.kt contains a disallowed image loader or placeholder: {forbidden}")
if "CocCatalogArtwork(" not in main_activity:
    fail("MainActivity.kt must display official catalogue artwork.")

# No app feature may fetch game art from third-party URLs.
features = (APP / "AppFeatures.kt").read_text(encoding="utf-8")
for forbidden in ("CocAssets.imageUrl", "downloadWidgetIcon", "WidgetIconPreloadWorker", "coc-widget-icons"):
    if forbidden in features:
        fail(f"AppFeatures.kt retains an obsolete image cache: {forbidden}")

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

# The upgrade data itself must never carry third-party image URLs.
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
            fail(f"{catalog_file.name} retains image metadata at {location}")
    except (OSError, json.JSONDecodeError) as error:
        fail(f"Could not verify {catalog_file.name}: {error}")

if ERRORS:
    for error in ERRORS:
        print("ERROR:", error)
    raise SystemExit(1)

print(
    "Official artwork checks passed: URL-only manifest, approved Supercell hosts, "
    "384px FanKit renditions, nine resource icons, and no bundled game-image binaries."
)
