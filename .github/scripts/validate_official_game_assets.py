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

# Individually verified images from the official Clash of Clans Support Portal.
official_artwork_file = APP / "OfficialCocArtwork.kt"
if not official_artwork_file.is_file():
    fail("Missing OfficialCocArtwork.kt.")
else:
    official_artwork_source = official_artwork_file.read_text(encoding="utf-8")
    expected_support_assets = {
        "1000064": "49530518696731",  # B.O.B's Hut
        "1000071": "CC_HeroHallLevel1.png",  # Hero Hall
        "1000105": "58611139518491",  # Guardian Shrine
        "1000107": "58611094815131",  # Spiky Tower
        "1000108": "58611094818459",  # Firecracker Tower
        "1000106": "58611596200603",  # Squad Barracks
        "26000153": "58611139520539", # Heroic Spell
        "28000003": "49530536905371", # Battle Machine
        "28000005": "49530548869659", # Battle Copter
        "4000033": "49530570759451",  # Beta Minion
        "4000034": "49530499033243",  # Boxer Giant
        "4000035": "49530482532635",  # Bomber
        "4000037": "49530499728411",  # Cannon Cart
        "4000038": "49530544660763",  # Drop Ship
        "4000041": "49530533191835",  # Baby Dragon
        "4000042": "49530541956635",  # Night Witch
        "4000070": "49530554601883",  # Hog Glider
        "4000106": "49530570946587",  # Electrofire Wizard
    }
    for data_id, attachment_id in expected_support_assets.items():
        if data_id not in official_artwork_source or attachment_id not in official_artwork_source:
            fail(f"Official Supercell artwork mapping missing for dataId {data_id}.")
    for line in official_artwork_source.splitlines():
        if "https://" in line and not (
            "sc-clashofclans.zendesk.com/hc/article_attachments/" in line
            or "https://support.supercell.com/images/CC_HeroHallLevel1.png?v=1780928813" in line
        ):
            fail("OfficialCocArtwork.kt contains an unapproved image URL.")
    build_gradle = ROOT / "app/build.gradle.kts"
    if not build_gradle.is_file():
        fail("Missing Gradle official artwork download task.")
    else:
        build_source = build_gradle.read_text(encoding="utf-8")
        for data_id, asset_marker in expected_support_assets.items():
            if str(data_id) not in build_source or asset_marker not in build_source:
                fail(f"Gradle build-time artwork bundle is missing dataId {data_id}.")
        expected_resource_assets = {
            "resource_capital_gold": "49530526075675",  # Capital Gold Mini
        }
        for asset_key, attachment_id in expected_resource_assets.items():
            if asset_key not in build_source or attachment_id not in build_source:
                fail(f"Gradle official resource artwork missing: {asset_key}.")
        if "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530526075675" not in build_source:
            fail("Capital Gold icon must come from the official Supercell Support attachment URL.")
        resource_icon_source = (APP / "CocGameIcons.kt").read_text(encoding="utf-8")
        if "coc_official_resource_capital_gold" not in resource_icon_source:
            fail("Capital Gold must use its verified official artwork when bundled.")
        for required_build_rule in (
            "downloadOfficialCocArtwork",
            "generated/officialCoc/res",
            'srcDir(officialCocGeneratedResRoot)',
            "drawable-nodpi",
            "10 * 1024 * 1024",
        ):
            if required_build_rule not in build_source:
                fail(f"Gradle official artwork bundling rule missing: {required_build_rule}")

    keep_file = ROOT / "app/src/main/res/raw/keep.xml"
    if not keep_file.is_file() or "@drawable/coc_official_*" not in keep_file.read_text(encoding="utf-8"):
        fail("Release resource shrinker must keep generated official artwork drawables.")

    if 'getIdentifier(' not in official_artwork_source or 'coc_official_${item.dataId}' not in official_artwork_source:
        fail("Runtime must resolve packaged official artwork resources by the verified dataId.")

    for required in (
        'uri.scheme.equals("https", ignoreCase = true)',
        'uri.host.equals(SUPPORT_HOST, ignoreCase = true)',
        'uri.host.equals(SUPER_CELL_SUPPORT_HOST, ignoreCase = true)',
        'path.startsWith("/images/")',
        'path.endsWith(".png", ignoreCase = true)',
        'path.startsWith(ATTACHMENTS_PATH)',
        "AsyncImage(",
        "ContentScale.Fit",
    ):
        if required not in official_artwork_source:
            fail(f"Official artwork safety/display rule missing: {required}")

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

print("Official artwork checks passed: third-party image loaders and catalogue paths are blocked; verified Supercell Support images are host/path allowlisted; official API badge images are allowlisted; local vector animations remain available as fallbacks.")
