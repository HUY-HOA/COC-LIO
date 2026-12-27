#!/usr/bin/env python3
"""Validate COC-LIO's optimized offline artwork pack and build visual QA sheets."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "app/src/main/assets"
MANIFEST_PATH = ASSETS / "coc_artwork_bundle.json"
BUNDLE_PATH = ASSETS / "coc_artwork_bundle.zip"

REQUIRED_CATEGORIES = {
    "buildings", "troops", "decorations", "sceneries", "skins",
    "obstacles", "traps", "equipment", "heroes", "pets", "spells",
    "guardians", "helpers", "resources", "capital-base", "capital_house_parts",
}
MAX_DIMENSIONS = {
    "sceneries": 1024, "landscape": 1024,
    "capital-base": 1024, "capital_house_parts": 1024,
    "icons": 256, "logos": 256, "leagues": 256, "country-flags": 256,
    "clan_labels": 256, "player_labels": 256, "resources": 256,
    "magic_items": 256, "magic_snacks": 256, "chests": 256,
    "emotes": 256, "stickers": 256,
}
SOURCE_TYPES = {
    "Supercell": {"official_fankit", "official_supercell_support", "official_supercell_blog", "official_game_client_sctx"},
    "ClashKing": {"clashking_assets"},
    "Clash of Clans Baselinks": {"community_cosmetic_icon"},
    "chiefpansancolt/clash-of-clans-data": {"legacy_clash_data"},
}
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_asset_path(value: str) -> bool:
    return (
        isinstance(value, str)
        and re.fullmatch(r"images/[0-9a-f]{64}\.webp", value) is not None
        and ".." not in PurePosixPath(value).parts
    )


def actual_data_offset(archive: zipfile.ZipFile, info: zipfile.ZipInfo) -> int:
    assert archive.fp is not None
    archive.fp.seek(info.header_offset)
    header = archive.fp.read(30)
    if len(header) != 30 or header[:4] != b"PK\x03\x04":
        raise ValueError(f"Invalid local ZIP header for {info.filename}")
    filename_length, extra_length = struct.unpack_from("<HH", header, 26)
    return info.header_offset + 30 + filename_length + extra_length


def load_font(size: int):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def make_contact_sheets(
    archive: zipfile.ZipFile,
    library: list[dict],
    output_dir: Path,
    columns: int = 7,
    rows: int = 8,
) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    per_page = columns * rows
    tile_width, image_height, label_height = 160, 150, 36
    tile_height = image_height + label_height
    font = load_font(11)
    categories: dict[str, list[dict]] = {}
    for record in library:
        categories.setdefault(record["category"], []).append(record)

    page_count = 0
    for category, records in sorted(categories.items()):
        records.sort(key=lambda item: (item.get("displayName", "").casefold(), item["path"]))
        for page_start in range(0, len(records), per_page):
            page = records[page_start:page_start + per_page]
            sheet = Image.new(
                "RGB",
                (columns * tile_width, rows * tile_height),
                (246, 246, 246),
            )
            draw = ImageDraw.Draw(sheet)
            for index, record in enumerate(page):
                x = (index % columns) * tile_width
                y = (index // columns) * tile_height
                try:
                    source = Image.open(io.BytesIO(archive.read(record["assetPath"]))).convert("RGBA")
                    source.thumbnail((tile_width - 16, image_height - 12), Image.Resampling.LANCZOS)
                    cell = Image.new("RGBA", (tile_width, image_height), (246, 246, 246, 255))
                    cell.alpha_composite(
                        source,
                        ((tile_width - source.width) // 2, (image_height - source.height) // 2),
                    )
                    sheet.paste(cell.convert("RGB"), (x, y))
                except Exception as exc:
                    draw.text((x + 6, y + 8), f"IMAGE ERROR: {exc}", fill=(180, 0, 0), font=font)
                label = record.get("displayName", record["path"])
                label = label[:42]
                draw.text((x + 5, y + image_height + 2), label, fill=(20, 20, 20), font=font)
                draw.text(
                    (x + 5, y + image_height + 17),
                    record["path"][:46],
                    fill=(90, 90, 90),
                    font=font,
                )
            output = output_dir / f"{category}-page-{page_start // per_page + 1:02d}.jpg"
            sheet.save(output, format="JPEG", quality=86, optimize=True)
            page_count += 1
    return page_count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--contact-sheet-dir", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if not MANIFEST_PATH.is_file() or not BUNDLE_PATH.is_file():
        raise SystemExit("Artwork bundle manifest or ZIP is missing. Run build_coc_artwork_bundle.py first.")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        fail("Unsupported artwork bundle schema_version.")
    if manifest.get("bundle_file") != BUNDLE_PATH.name:
        fail("Manifest bundle_file does not match the embedded APK asset.")
    if manifest.get("image_format") != "WEBP":
        fail("All packed artwork must be normalized to WebP.")

    actual_bundle_sha = sha256(BUNDLE_PATH.read_bytes())
    if manifest.get("bundle_sha256") != actual_bundle_sha:
        fail("Bundle SHA-256 does not match the generated manifest.")
    actual_bundle_bytes = BUNDLE_PATH.stat().st_size
    if manifest.get("bundle_bytes") != actual_bundle_bytes:
        fail("Bundle byte size does not match the generated manifest.")
    if actual_bundle_bytes > 120 * 1024 * 1024:
        fail("Artwork ZIP exceeds the 120 MiB APK artwork budget.")

    library = manifest.get("library", [])
    catalogue = manifest.get("catalog", {})
    entries = manifest.get("archive_entries", {})
    if len(library) != manifest.get("library_count"):
        fail("Library count does not match its manifest records.")
    if len(catalogue) != manifest.get("catalog_item_count"):
        fail("Catalogue item count does not match the catalogue map.")
    if len(entries) != manifest.get("unique_image_count"):
        fail("Unique image count does not match archive_entries.")

    category_counts = Counter(record.get("category") for record in library)
    if dict(category_counts) != manifest.get("category_counts"):
        fail("Category counts do not match library contents.")
    missing_categories = REQUIRED_CATEGORIES - set(category_counts)
    if missing_categories:
        fail(f"Required image categories missing from library: {sorted(missing_categories)}")

    # Skins and sceneries must use their icon.webp only. Thumbnails/previews are
    # intentionally excluded from the APK and must never become fallbacks.
    cosmetic_non_icons = [
        record.get("path")
        for record in library
        if record.get("category") in {"skins", "sceneries"}
        and PurePosixPath(record.get("path", "")).name.casefold() != "icon.webp"
    ]
    if cosmetic_non_icons:
        fail(
            "Cosmetic library contains non-icon artwork (thumbnail/preview forbidden): "
            f"{cosmetic_non_icons[:20]}"
        )

    cosmetic_icon_coverage = manifest.get("cosmetic_icon_coverage", {})
    for category in ("skins", "sceneries"):
        coverage = cosmetic_icon_coverage.get(category, {})
        static_count = coverage.get("static_item_count")
        with_icon = coverage.get("items_with_icon")
        missing_count = coverage.get("items_missing_icon")
        if not all(isinstance(value, int) for value in (static_count, with_icon, missing_count)):
            fail(f"Missing/invalid {category} icon coverage report.")
        elif with_icon + missing_count != static_count:
            fail(f"{category} icon coverage totals do not reconcile.")
        elif missing_count != 0:
            fail(f"{category} exact icon coverage is incomplete: {missing_count} static items have no icon.")

    library_paths = [record.get("path") for record in library]
    if len(library_paths) != len(set(library_paths)):
        fail("Duplicate source paths exist in the library manifest.")
    for record in library:
        provider = record.get("sourceProvider")
        source_type = record.get("sourceType")
        if source_type not in SOURCE_TYPES.get(provider, set()):
            fail(
                f"Unapproved artwork-library provenance for {record.get('path')}: "
                f"{provider}/{source_type}"
            )
        if source_type == "official_game_client_sctx":
            if not re.fullmatch(r"[0-9a-f]{40}", str(record.get("sourceSha1", ""))):
                fail(f"Official SCTX icon has no valid source SHA-1: {record.get('path')}")
            if not str(record.get("sourceUrl", "")).startswith("https://game-assets.clashofclans.com/"):
                fail(f"Official SCTX icon does not use the Supercell game asset CDN: {record.get('path')}")

    cosmetic_icon_index = manifest.get("cosmetic_icon_index", {})
    for category in ("skins", "sceneries"):
        id_index = cosmetic_icon_index.get(category, {})
        coverage = cosmetic_icon_coverage.get(category, {})
        if len(id_index) != coverage.get("items_with_icon", -1):
            fail(f"{category} ID-to-icon index does not match reported coverage.")
        for data_id, icon_path in id_index.items():
            if (
                not str(data_id).isdigit()
                or not isinstance(icon_path, str)
                or not icon_path.startswith(f"{category}/")
                or not icon_path.endswith("/icon.webp")
                or icon_path not in set(library_paths)
            ):
                fail(f"Invalid {category} icon index entry: {data_id} -> {icon_path}")

    missing_archive_paths = []
    corrupt_images = []
    oversize_images = []
    bad_image_metadata = []
    seen_hashes = set()
    archive_entry_names = set()
    actual_offsets = {}

    animated_assets = {
        record.get("assetPath")
        for record in library
        if record.get("animated") is True
    }
    with zipfile.ZipFile(BUNDLE_PATH, "r") as archive:
        bad_entry = archive.testzip()
        if bad_entry:
            fail(f"ZIP CRC failed for {bad_entry}")
        infos = archive.infolist()
        archive_entry_names = {info.filename for info in infos}
        if len(archive_entry_names) != len(infos):
            fail("Duplicate ZIP filenames exist.")
        if archive_entry_names != set(entries):
            fail("ZIP file list and archive_entries index do not match exactly.")

        for info in infos:
            if info.compress_type != zipfile.ZIP_STORED:
                fail(f"ZIP entry is compressed twice; expected ZIP_STORED: {info.filename}")
            if not safe_asset_path(info.filename):
                fail(f"Unsafe or non-WebP archive path: {info.filename}")
                continue
            row = entries.get(info.filename, {})
            try:
                offset = actual_data_offset(archive, info)
                actual_offsets[info.filename] = offset
                if row.get("offset") != offset or row.get("size") != info.file_size:
                    fail(f"Random-access offset/size mismatch: {info.filename}")
                digest_from_path = info.filename.rsplit("/", 1)[-1].removesuffix(".webp")
                if row.get("sha256") != digest_from_path:
                    fail(f"Archive hash index does not match image path: {info.filename}")
                if info.file_size > 12 * 1024 * 1024:
                    fail(f"Single image exceeds the app's 12 MiB extraction guard: {info.filename}")
                payload = archive.read(info.filename)
                actual_sha = sha256(payload)
                if actual_sha != digest_from_path:
                    fail(f"Optimized image SHA-256 mismatch: {info.filename}")
                image = Image.open(io.BytesIO(payload))
                image.load()
                if image.format != "WEBP":
                    fail(f"Decoded image is not WebP: {info.filename}")
                if image.width < 1 or image.height < 1:
                    fail(f"Invalid image dimensions: {info.filename}")
                if info.filename in animated_assets and getattr(image, "n_frames", 1) < 2:
                    fail(f"Source marks image animated but packed WebP has only one frame: {info.filename}")
                if actual_sha not in seen_hashes:
                    seen_hashes.add(actual_sha)
            except Exception as exc:
                corrupt_images.append({"path": info.filename, "error": str(exc)})

        records_by_asset: dict[str, list[dict]] = {}
        for record in library:
            path = record.get("assetPath", "")
            if not safe_asset_path(path) or path not in archive_entry_names:
                missing_archive_paths.append(record.get("path", path))
                continue
            if record.get("sha256") != path.rsplit("/", 1)[-1].removesuffix(".webp"):
                fail(f"Library record path/hash mismatch: {record.get('path')}")
            records_by_asset.setdefault(path, []).append(record)
            info = entries.get(path, {})
            if record.get("width", 0) < 1 or record.get("height", 0) < 1:
                bad_image_metadata.append(record.get("path"))
            elif max(record["width"], record["height"]) > MAX_DIMENSIONS.get(record.get("category"), 512):
                oversize_images.append({
                    "path": record.get("path"),
                    "dimensions": [record.get("width"), record.get("height")],
                    "max": MAX_DIMENSIONS.get(record.get("category"), 512),
                })

        for data_id, item in catalogue.items():
            if not isinstance(item, dict):
                fail(f"Invalid catalogue record: {data_id}")
                continue
            base = item.get("base")
            category = item.get("category")
            if base not in {"home", "builder"}:
                fail(f"Invalid Base for item {data_id}: {base}")
            seen_slots = set()
            for image in item.get("images", []):
                if image.get("dataId") != int(data_id):
                    fail(f"Image dataId mismatch for catalogue item {data_id}.")
                if image.get("base") != base or image.get("category") != category:
                    fail(f"Image Base/category mismatch for catalogue item {data_id}.")
                asset_type = image.get("assetType")
                level = image.get("level")
                if asset_type == "LEVEL_ARTWORK":
                    if not isinstance(level, int) or level < 1:
                        fail(f"Level artwork has no exact level for dataId {data_id}.")
                elif asset_type == "ENTITY_ICON":
                    if level is not None:
                        fail(f"Entity icon must not pretend to be a level image for dataId {data_id}.")
                else:
                    fail(f"Unknown image role {asset_type!r} for dataId {data_id}.")
                slot = (asset_type, level)
                if slot in seen_slots:
                    fail(f"Duplicate image role/level for dataId {data_id}: {slot}")
                seen_slots.add(slot)

                provider = image.get("sourceProvider")
                source_type = image.get("sourceType")
                if source_type not in SOURCE_TYPES.get(provider, set()):
                    fail(f"Unapproved source provenance for dataId {data_id}: {provider}/{source_type}")
                path = image.get("assetPath", "")
                if not safe_asset_path(path) or path not in archive_entry_names:
                    fail(f"Catalogue image not found in embedded ZIP for dataId {data_id}.")
                if image.get("sha256") != path.rsplit("/", 1)[-1].removesuffix(".webp"):
                    fail(f"Catalogue image hash/path mismatch for dataId {data_id}.")

        if args.contact_sheet_dir:
            sheet_count = make_contact_sheets(archive, library, args.contact_sheet_dir)
        else:
            sheet_count = 0

    if missing_archive_paths:
        fail(f"{len(missing_archive_paths)} library image records are missing from ZIP.")
    if corrupt_images:
        fail(f"{len(corrupt_images)} archived images failed decode/hash validation.")
    if oversize_images:
        fail(f"{len(oversize_images)} images exceed their dimension profile.")
    if bad_image_metadata:
        fail(f"{len(bad_image_metadata)} image records have invalid dimensions.")

    report = {
        "schema_version": manifest.get("schema_version"),
        "bundle_sha256": actual_bundle_sha,
        "bundle_bytes": actual_bundle_bytes,
        "bundle_mib": round(actual_bundle_bytes / 1048576, 2),
        "library_records": len(library),
        "unique_images": len(entries),
        "catalogue_items": len(catalogue),
        "catalogue_items_with_images": sum(bool(item.get("images")) for item in catalogue.values()),
        "category_counts": dict(category_counts),
        "cosmetic_icon_coverage": cosmetic_icon_coverage,
        "official_game_client_skin_icon_count": manifest.get("official_game_client_skin_icon_count", 0),
        "cosmetic_non_icon_assets": len(cosmetic_non_icons),
        "catalogue_source_counts": manifest.get("source_counts"),
        "catalogue_missing_ids": manifest.get("missing_catalog_ids", []),
        "catalogue_missing_slots": manifest.get("missing_catalog_slots", []),
        "decoded_image_count": len(infos) if "infos" in locals() else 0,
        "contact_sheet_pages": sheet_count,
        "errors": ERRORS,
    }
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    for category in ("skins", "sceneries"):
        coverage = cosmetic_icon_coverage.get(category, {})
        if coverage.get("items_missing_icon", 0):
            print(
                f"WARNING: {category}: {coverage.get('items_with_icon', 0)}/"
                f"{coverage.get('static_item_count', 0)} static items have an icon; "
                "no thumbnail/preview fallback will be used.",
                file=sys.stderr,
            )
    if ERRORS:
        for error in ERRORS:
            print("ERROR:", error, file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
