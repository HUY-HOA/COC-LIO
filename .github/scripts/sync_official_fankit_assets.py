#!/usr/bin/env python3
"""Build a URL-only catalogue manifest from verified official Supercell artwork.

No image bytes are downloaded, stored in the repository, or packaged in the APK.
The Android app requests the optimized FanKit CDN rendition at runtime.
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COVERAGE_SCRIPT = ROOT / ".github/scripts/build_fankit_asset_coverage.py"
DRAWABLE_DIR = ROOT / "app/src/main/res/drawable-nodpi"
VALUES_DIR = ROOT / "app/src/main/res/values"
APP_ASSETS_DIR = ROOT / "app/src/main/assets"
RUNTIME_MANIFEST_PATH = APP_ASSETS_DIR / "coc_official_artwork.json"
MANIFEST_DIR = ROOT / "artwork/official_coc_artwork"
MANIFEST_PATH = MANIFEST_DIR / "manifest.json"
COVERAGE_OUT = ROOT / "artwork-fankit-coverage.json"
FINGERPRINT_PATH = ROOT / "fingerprint.json"

CDN_HOST = "media.ffycdn.net"
CDN_PATH_PREFIX = "/eu/supercell/"
IMAGE_WIDTH = 384

RESOURCE_NAMES = (
    "gold",
    "elixir",
    "dark_elixir",
    "capital_gold",
    "builder_gold",
    "builder_elixir",
    "shiny_ore",
    "glowy_ore",
    "starry_ore",
)

# Only exact catalogue matches are filled from official Supercell Support/News.
# All URLs are checked against the approved Supercell hosts before being emitted.
OFFICIAL_SUPERCELL_IMAGES = {
    1000097: {
        "name": "Crafting Station",
        "source_type": "official_supercell_support",
        "source_url": "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530604643483",
    },
    73000017: {
        "name": "Greedy Raven",
        "source_type": "official_supercell_support",
        "source_url": "https://sc-clashofclans.zendesk.com/hc/article_attachments/49530767663131",
    },
    90000019: {
        "name": "Heroic Torch",
        "source_type": "official_supercell_blog",
        "source_url": "https://clashofclans.inbox.supercell.com/lqe2co20rkhw/1NfP8meqq8lxgpehl12GpG/7a5d56e175f4d29447afa0014b4e5b7d/HeroGear_GW_Olympic_Torch_hh0000.png",
    },
    90000051: {
        "name": "Stick Horse",
        "source_type": "official_supercell_blog",
        "source_url": "https://clashofclans.inbox.supercell.com/lqe2co20rkhw/6qkZl2nXBbH7URdbhwjSOW/3f9b65cb541528c19bd16e7d2f03206d/HeroGear_BK_StickFireHorse.png",
    },
}

OFFICIAL_SUPERCELL_HOSTS = {
    "sc-clashofclans.zendesk.com",
    "support.supercell.com",
    "clashofclans.inbox.supercell.com",
}


def load_coverage_module():
    spec = importlib.util.spec_from_file_location("fankit_coverage", COVERAGE_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the official FanKit catalogue matcher.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def approved_image_url(template: str, source_type: str) -> str:
    url = template.replace("{width}", str(IMAGE_WIDTH))
    url = url.replace("%7Bwidth%7D", str(IMAGE_WIDTH)).replace("%7bwidth%7d", str(IMAGE_WIDTH))
    parsed = urllib.parse.urlparse(url)

    if parsed.scheme != "https":
        raise ValueError(f"Artwork URL must use HTTPS: {url}")

    if source_type == "official_fankit":
        if parsed.hostname != CDN_HOST or not parsed.path.startswith(CDN_PATH_PREFIX):
            raise ValueError(f"Refusing URL outside official Supercell FanKit CDN: {url}")
    elif source_type in {"official_supercell_support", "official_supercell_blog"}:
        if parsed.hostname not in OFFICIAL_SUPERCELL_HOSTS:
            raise ValueError(f"Refusing URL outside official Supercell Support/Blog: {url}")
    else:
        raise ValueError(f"Unknown official artwork source type: {source_type}")

    return url


def image_record(spec: dict) -> dict:
    asset = spec["asset"]
    source_type = spec.get("source_type", "official_fankit")
    source_template = asset.get("generic_url") or asset.get("source_url")
    if not source_template:
        raise RuntimeError(f"Official artwork URL missing for {spec.get('item_name') or asset.get('title')}")

    url = approved_image_url(source_template, source_type)
    title = asset.get("title") or spec.get("item_name") or ""
    record = {
        "level": spec.get("level"),
        "asset_id": int(asset["id"]) if asset.get("id") is not None else None,
        "title": title,
        "source_type": source_type,
        "source_url": source_template,
        "url": url,
    }
    # Explicit ampersand pairs in the official title are source-level alias evidence.
    alias_match = re.search(r"_(?:level|lvl)_?(\d+)\s*&\s*(\d+)$", title, re.I)
    if alias_match and record["asset_id"] is not None:
        record["alias_group"] = f"fankit-asset-{record['asset_id']}"
        record["alias_levels"] = [int(alias_match.group(1)), int(alias_match.group(2))]
        record["alias_evidence"] = "OFFICIAL_FANKIT_TITLE_EXPLICIT_LEVEL_PAIR"
    return record


def load_catalog_level_index() -> dict[str, set[int]]:
    catalog_dir = ROOT / "app/src/main/assets/coc_upgrade"
    level_index: dict[str, set[int]] = {}
    part_files = sorted(catalog_dir.glob("part-*.json"))
    expected_names = [f"part-{index:02d}.json" for index in range(1, len(part_files) + 1)]
    if len(part_files) != 19 or [path.name for path in part_files] != expected_names:
        raise RuntimeError("Expected the 19 contiguous upgrade catalog part files.")

    for path in part_files:
        document = json.loads(path.read_text(encoding="utf-8"))
        for item in document.get("items", []):
            if not isinstance(item, dict) or not isinstance(item.get("dataId"), int):
                raise RuntimeError(f"Invalid dataId in {path.name}.")
            key = str(item["dataId"])
            if key in level_index:
                raise RuntimeError(f"Duplicate dataId in upgrade catalog: {key}")
            levels = {
                row.get("level")
                for row in item.get("levels", [])
                if isinstance(row, dict)
                and isinstance(row.get("level"), int)
                and row.get("supercharge") is not True
            }
            level_index[key] = levels
    return level_index


def classify_artwork_levels(item_records: list[dict], level_index: dict[str, set[int]]) -> None:
    for item in item_records:
        valid_levels = level_index.get(str(item["dataId"]), set())
        base = item.get("base")
        verified_count = 0
        unresolved_count = 0
        review_count = 0
        rejected_count = 0
        for image in item["images"]:
            title = image.get("title") or ""
            level = image.get("level")
            declared_base = None
            has_home = re.search(r"(?:^|_)HV(?:_|$)", title, re.I) is not None
            has_builder = re.search(r"(?:^|_)BB(?:_|$)", title, re.I) is not None
            if has_home and has_builder:
                declared_base = "MIXED"
            elif has_home:
                declared_base = "home"
            elif has_builder:
                declared_base = "builder"

            is_ambiguous = re.search(r"_(?:level|lvl)_?\d+(?:_\d+)+$", title, re.I) is not None
            is_transformed = (
                ("druid" in title.casefold() and "bear" in title.casefold())
                or "transformed_form" in title.casefold()
                or "transformedform" in title.casefold()
            )

            if is_transformed:
                image["asset_type"] = "TRANSFORMED_FORM"
                image["verification_status"] = "NEEDS_REVIEW"
                image["review_reason"] = "TRANSFORMED_FORM_REQUIRES_CONTEXTUAL_MAPPING"
                image["form"] = "BEAR" if "druid" in title.casefold() and "bear" in title.casefold() else "UNKNOWN"
                review_count += 1
            elif declared_base is not None and declared_base != base:
                image["asset_type"] = "ENTITY_ICON" if level is None else "LEVEL_ARTWORK"
                image["verification_status"] = "REJECTED"
                image["rejection_reason"] = "ASSET_BASE_MISMATCH"
                rejected_count += 1
            elif is_ambiguous:
                image["asset_type"] = "UNRESOLVED"
                image["verification_status"] = "NEEDS_REVIEW"
                image["review_reason"] = "AMBIGUOUS_MULTI_NUMBER_LEVEL_SUFFIX"
                review_count += 1
            elif declared_base is None:
                image["asset_type"] = "ENTITY_ICON" if level is None else "LEVEL_ARTWORK"
                image["verification_status"] = "NEEDS_REVIEW"
                image["review_reason"] = "BASE_NOT_DECLARED_REQUIRES_MANUAL_REVIEW"
                review_count += 1
            elif level is None:
                image["asset_type"] = "ENTITY_ICON"
                image["verification_status"] = "VERIFIED"
                verified_count += 1
            elif level in valid_levels:
                image["asset_type"] = "LEVEL_ARTWORK"
                image["verification_status"] = "VERIFIED"
                verified_count += 1
            else:
                image["asset_type"] = "UNRESOLVED"
                image["verification_status"] = "UNRESOLVED"
                image["unresolved_reason"] = "FANKIT_LEVEL_NOT_PRESENT_IN_GAME_CATALOG"
                unresolved_count += 1

        item["matched"] = verified_count > 0
        item["verified_image_count"] = verified_count
        item["unresolved_image_count"] = unresolved_count
        item["needs_review_image_count"] = review_count
        item["rejected_image_count"] = rejected_count


def main() -> None:
    matcher = load_coverage_module()
    assets, reported_total = matcher.get_assets()
    items = matcher.catalog_items()
    catalog_level_index = load_catalog_level_index()

    item_records: list[dict] = []
    resource_records: dict[str, dict] = {}
    fallback_count = 0

    for item in items:
        candidates, match_type = matcher.candidates_for(item, assets)
        selected = matcher.choose_best_per_level(candidates) if candidates else []
        image_specs = [
            {
                "level": level,
                "item_name": item["name"],
                "asset": asset,
            }
            for level, asset in selected
        ]

        if not image_specs and int(item["dataId"]) in OFFICIAL_SUPERCELL_IMAGES:
            fallback = OFFICIAL_SUPERCELL_IMAGES[int(item["dataId"])]
            image_specs.append({
                "level": None,
                "item_name": item["name"],
                "source_type": fallback["source_type"],
                "asset": {
                    "source_url": fallback["source_url"],
                    "title": fallback["name"],
                },
            })
            match_type = fallback["source_type"]
            fallback_count += 1

        images = [image_record(spec) for spec in image_specs]
        item_records.append({
            "dataId": item["dataId"],
            "name": item["name"],
            "category": item["category"],
            "base": item["base"],
            "match_type": match_type,
            "matched": bool(images),
            "images": images,
        })

    classify_artwork_levels(item_records, catalog_level_index)

    resources = matcher.resource_icon_matches(assets)
    missing_resources = [key for key in RESOURCE_NAMES if key not in resources]
    if missing_resources:
        raise RuntimeError("Official FanKit resource icons missing: " + ", ".join(missing_resources))

    for key in RESOURCE_NAMES:
        resource_records[key] = image_record({
            "asset": resources[key],
            "source_type": "official_fankit",
            "item_name": key,
        })

    fingerprint = json.loads(FINGERPRINT_PATH.read_text(encoding="utf-8"))
    fingerprint_rows = fingerprint.get("files", [])
    if not isinstance(fingerprint_rows, list) or not fingerprint_rows:
        raise RuntimeError("fingerprint.json is missing its game asset inventory.")

    fingerprint_meta = {
        "version": fingerprint.get("version"),
        "sha1": fingerprint.get("sha"),
        "file_count": len(fingerprint_rows),
        "image_directory_file_count": sum(
            1 for row in fingerprint_rows if str(row.get("file", "")).startswith("image/")
        ),
        "image_sctx_file_count": sum(
            1 for row in fingerprint_rows
            if str(row.get("file", "")).startswith("image/")
            and str(row.get("file", "")).lower().endswith(".sctx")
        ),
        "image_png_file_count": sum(
            1 for row in fingerprint_rows
            if str(row.get("file", "")).startswith("image/")
            and str(row.get("file", "")).lower().endswith(".png")
        ),
    }

    # Compact runtime metadata only. No image content is placed in source or APK.
    runtime_items = {}
    for item in item_records:
        runtime_images = []
        for image in item["images"]:
            runtime_images.append({
                "level": image["level"],
                "assetType": image["asset_type"],
                "assetId": image["asset_id"],
                "title": image["title"],
                "sourceProvider": "Supercell",
                "sourceType": image["source_type"],
                "sourceUrl": image["source_url"],
                "url": image["url"],
                "verificationStatus": image["verification_status"],
                **({"aliasGroup": image["alias_group"]} if image.get("alias_group") else {}),
                **({"aliasLevels": image["alias_levels"]} if image.get("alias_levels") else {}),
                **({"aliasEvidence": image["alias_evidence"]} if image.get("alias_evidence") else {}),
                **({"unresolvedReason": image["unresolved_reason"]} if image.get("unresolved_reason") else {}),
                **({"reviewReason": image["review_reason"]} if image.get("review_reason") else {}),
                **({"rejectionReason": image["rejection_reason"]} if image.get("rejection_reason") else {}),
                **({"form": image["form"]} if image.get("form") else {}),
            })
        has_verified = item["verified_image_count"] > 0
        has_unresolved = item["unresolved_image_count"] > 0
        has_review = item["needs_review_image_count"] > 0
        has_rejected = item["rejected_image_count"] > 0
        if has_verified and (has_unresolved or has_review or has_rejected):
            item_verification = "PARTIALLY_VERIFIED"
        elif has_verified:
            item_verification = "VERIFIED"
        elif has_review:
            item_verification = "NEEDS_REVIEW"
        elif has_unresolved:
            item_verification = "UNRESOLVED"
        elif has_rejected:
            item_verification = "REJECTED"
        else:
            item_verification = "NOT_AVAILABLE"
        runtime_items[str(item["dataId"])] = {
            "name": item["name"],
            "category": item["category"],
            "base": item["base"],
            "availability": "AVAILABLE" if has_verified else "NOT_AVAILABLE",
            "verificationStatus": item_verification,
            "verifiedImageCount": item["verified_image_count"],
            "unresolvedImageCount": item["unresolved_image_count"],
            "needsReviewImageCount": item["needs_review_image_count"],
            "rejectedImageCount": item["rejected_image_count"],
            "images": runtime_images,
        }

    runtime_manifest = {
        "schema_version": 2,
        "source": "Supercell official Clash of Clans FanKit and Support/News",
        "game_version": fingerprint_meta["version"],
        "game_fingerprint_sha1": fingerprint_meta["sha1"],
        "image_width": IMAGE_WIDTH,
        "items": runtime_items,
        "resources": {
            key: record["url"] for key, record in resource_records.items()
        },
    }

    manifest = {
        "source": "Supercell official Clash of Clans FanKit and verified official Supercell Support/News images",
        "source_url": "https://fankit.supercell.com/d/vkEdmkUCngKw/game-assets",
        "game_fingerprint": fingerprint_meta,
        "document_id": matcher.DOCUMENT_ID,
        "project_id": 160,
        "total_reported_assets": reported_total,
        "images_indexed": len(assets),
        "catalog_item_count": len(items),
        "catalog_items_matched": sum(1 for item in item_records if item["matched"]),
        "selected_catalog_images": sum(len(item["images"]) for item in item_records),
        "verified_catalog_images": sum(item["verified_image_count"] for item in item_records),
        "unresolved_catalog_images": sum(item["unresolved_image_count"] for item in item_records),
        "needs_review_catalog_images": sum(item["needs_review_image_count"] for item in item_records),
        "rejected_catalog_images": sum(item["rejected_image_count"] for item in item_records),
        "remote_resource_images": len(resource_records),
        "total_remote_images": sum(len(item["images"]) for item in item_records) + len(resource_records),
        "official_supercell_fallback_images": fallback_count,
        "delivery": "runtime HTTPS from official Supercell CDN; no image binaries in repository or APK",
        "image_width_parameter": IMAGE_WIDTH,
        "runtime_manifest": "app/src/main/assets/coc_official_artwork.json",
        "items": item_records,
        "resources": resource_records,
        "unresolved_mappings": [
            {
                "dataId": item["dataId"],
                "name": item["name"],
                "level": image["level"],
                "asset_id": image["asset_id"],
                "title": image["title"],
                "source_type": image["source_type"],
                "source_url": image["source_url"],
                "reason": image["unresolved_reason"],
            }
            for item in item_records
            for image in item["images"]
            if image.get("verification_status") == "UNRESOLVED"
        ],
        "needs_review_mappings": [
            {
                "dataId": item["dataId"],
                "name": item["name"],
                "base": item["base"],
                "level": image["level"],
                "asset_id": image["asset_id"],
                "title": image["title"],
                "reason": image["review_reason"],
            }
            for item in item_records
            for image in item["images"]
            if image.get("verification_status") == "NEEDS_REVIEW"
        ],
        "rejected_mappings": [
            {
                "dataId": item["dataId"],
                "name": item["name"],
                "base": item["base"],
                "level": image["level"],
                "asset_id": image["asset_id"],
                "title": image["title"],
                "reason": image["rejection_reason"],
            }
            for item in item_records
            for image in item["images"]
            if image.get("verification_status") == "REJECTED"
        ],
        "unmatched": [
            {
                "dataId": item["dataId"],
                "name": item["name"],
                "category": item["category"],
                "base": item["base"],
            }
            for item in item_records if not item["matched"]
        ],
    }

    # Remove all old bundled game artwork. The app now uses only remote official URLs.
    DRAWABLE_DIR.mkdir(parents=True, exist_ok=True)
    removed_files = 0
    for pattern in ("coc_official_*", "coc_resource_*.webp"):
        for obsolete in DRAWABLE_DIR.glob(pattern):
            if obsolete.is_file():
                obsolete.unlink()
                removed_files += 1

    alias_xml = VALUES_DIR / "official_coc_artwork_aliases.xml"
    if alias_xml.exists():
        alias_xml.unlink()

    keep_file = ROOT / "app/src/main/res/raw/keep.xml"
    if keep_file.exists():
        keep_file.unlink()

    legacy_manifest_dir = APP_ASSETS_DIR / "official_coc_artwork"
    if legacy_manifest_dir.exists():
        shutil.rmtree(legacy_manifest_dir)

    APP_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    RUNTIME_MANIFEST_PATH.write_text(
        json.dumps(runtime_manifest, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    MANIFEST_PATH.write_text(manifest_text, encoding="utf-8")
    COVERAGE_OUT.write_text(manifest_text, encoding="utf-8")

    print(f"Official FanKit assets indexed: {len(assets)} / {reported_total}")
    print(
        f"Catalogue: {manifest['catalog_item_count']}; "
        f"matched with official artwork: {manifest['catalog_items_matched']}; "
        f"verified images: {manifest['verified_catalog_images']}; "
        f"unresolved image mappings: {manifest['unresolved_catalog_images']}"
    )
    print(
        f"Official resource icons: {manifest['remote_resource_images']}; "
        f"Support/Blog fallbacks: {fallback_count}; "
        f"total remote images: {manifest['total_remote_images']}"
    )
    print(f"Removed old bundled image files: {removed_files}")
    print(f"Runtime manifest size: {RUNTIME_MANIFEST_PATH.stat().st_size} bytes")
    print(f"Items still without a verified official image: {len(manifest['unmatched'])}")
    for row in manifest["unmatched"]:
        print(f"UNMATCHED: {row['dataId']} {row['name']} ({row['category']})")

    if manifest["catalog_items_matched"] == 0:
        raise SystemExit("No exact official catalogue matches found; refusing an empty manifest.")


if __name__ == "__main__":
    main()
