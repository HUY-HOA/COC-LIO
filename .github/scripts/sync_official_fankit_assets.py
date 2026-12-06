#!/usr/bin/env python3
"""Download exact-match Clash of Clans art from the official Supercell FanKit."""

from __future__ import annotations

import concurrent.futures
import hashlib
import io
import importlib.util
import json
import mimetypes
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
COVERAGE_SCRIPT = ROOT / ".github/scripts/build_fankit_asset_coverage.py"
DRAWABLE_DIR = ROOT / "app/src/main/res/drawable-nodpi"
VALUES_DIR = ROOT / "app/src/main/res/values"
MANIFEST_DIR = ROOT / "app/src/main/assets/official_coc_artwork"
MANIFEST_PATH = MANIFEST_DIR / "manifest.json"
COVERAGE_OUT = ROOT / "artwork-fankit-coverage.json"
TEMP_DIR = ROOT / "build/fankit-sync"
CDN_HOST = "media.ffycdn.net"
CDN_PATH_PREFIX = "/eu/supercell/"
IMAGE_WIDTH = 1024  # Adequate official master for 384px in-app thumbnails.
CANVAS_SIZE = 384   # App artwork is displayed at up to 70dp; 384px remains crisp on high-density screens.
CONTENT_SIZE = 336  # Preserve the same transparent margin proportion for every image.
WEBP_QUALITY = 88   # High-quality lossy WebP; keep alpha edges lossless.
MAX_IMAGE_BYTES = 12 * 1024 * 1024
MAX_WORKERS = 6
USER_AGENT = "Mozilla/5.0 COC-LIO official Supercell FanKit asset synchronizer"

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


def load_coverage_module():
    spec = importlib.util.spec_from_file_location("fankit_coverage", COVERAGE_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the verified FanKit catalogue matcher.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def image_url(template: str) -> str:
    url = template.replace("{width}", str(IMAGE_WIDTH))
    url = url.replace("%7Bwidth%7D", str(IMAGE_WIDTH)).replace("%7bwidth%7d", str(IMAGE_WIDTH))
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != CDN_HOST or not parsed.path.startswith(CDN_PATH_PREFIX):
        raise ValueError(f"Refusing non-Supercell FanKit CDN URL: {url}")
    return url


def image_extension(data: bytes, content_type: str | None) -> str:
    if len(data) >= 8 and data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    raise ValueError(f"Unsupported image response ({content_type or 'unknown MIME'}).")


def download_image(spec: dict, temp_drawable_dir: Path) -> dict:
    asset = spec["asset"]
    source_template = asset["generic_url"]
    url = image_url(source_template)
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "image/png,image/webp,image/jpeg,*/*;q=0.8",
        },
    )
    last_error = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                final_url = urllib.parse.urlparse(response.geturl())
                if (
                    final_url.scheme != "https"
                    or final_url.hostname != CDN_HOST
                    or not final_url.path.startswith(CDN_PATH_PREFIX)
                ):
                    raise ValueError(f"Unexpected redirect outside official Supercell CDN: {response.geturl()}")
                content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                if content_type and not content_type.startswith("image/") and content_type != "application/octet-stream":
                    raise ValueError(f"Unexpected content type {content_type} for asset {asset.get('id')}")
                content_length = response.headers.get("Content-Length")
                if content_length and int(content_length) > MAX_IMAGE_BYTES:
                    raise ValueError(f"Asset {asset.get('id')} exceeds {MAX_IMAGE_BYTES} bytes.")
                data = response.read(MAX_IMAGE_BYTES + 1)
                if len(data) > MAX_IMAGE_BYTES:
                    raise ValueError(f"Asset {asset.get('id')} exceeds {MAX_IMAGE_BYTES} bytes.")
                source_extension = image_extension(data, content_type)
                with Image.open(io.BytesIO(data)) as opened:
                    source = ImageOps.exif_transpose(opened).convert("RGBA")
                    source_width, source_height = source.size
                    alpha_bounds = source.getchannel("A").getbbox()
                    if alpha_bounds is not None:
                        source = source.crop(alpha_bounds)
                    if source.width < 1 or source.height < 1:
                        raise ValueError(f"Asset {asset.get('id')} contains no visible pixels.")

                    scale = CONTENT_SIZE / max(source.width, source.height)
                    output_width = max(1, int(round(source.width * scale)))
                    output_height = max(1, int(round(source.height * scale)))
                    resampling = getattr(Image, "Resampling", Image).LANCZOS
                    artwork = source.resize((output_width, output_height), resampling)

                    canvas = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
                    offset = ((CANVAS_SIZE - output_width) // 2, (CANVAS_SIZE - output_height) // 2)
                    canvas.alpha_composite(artwork, dest=offset)

                    filename = f"{spec['stem']}.webp"
                    path = temp_drawable_dir / filename
                    canvas.save(
                        path,
                        format="WEBP",
                        lossless=False,
                        quality=WEBP_QUALITY,
                        alpha_quality=100,
                        method=6,
                        exact=True,
                    )
                    normalized_bytes = path.read_bytes()

                return {
                    "file": filename,
                    "source_url": source_template,
                    "download_url": url,
                    "asset_id": int(asset["id"]),
                    "title": asset.get("title") or "",
                    "width": asset.get("width"),
                    "height": asset.get("height"),
                    "normalized_width": CANVAS_SIZE,
                    "normalized_height": CANVAS_SIZE,
                    "source_width": source_width,
                    "source_height": source_height,
                    "source_format": source_extension,
                    "source_size_bytes": len(data),
                    "sha256": hashlib.sha256(normalized_bytes).hexdigest(),
                    "size_bytes": len(normalized_bytes),
                }
        except Exception as error:  # retry transient CDN failures, but never silently omit a selected image
            last_error = error
            if attempt < 4:
                time.sleep(min(2 ** attempt, 12))
    raise RuntimeError(f"Could not download FanKit asset {asset.get('id')} ({asset.get('title')}): {last_error}")


def main() -> None:
    matcher = load_coverage_module()
    assets, reported_total = matcher.get_assets()
    items = matcher.catalog_items()

    specs: list[dict] = []
    item_specs: list[dict] = []
    for item in items:
        candidates, match_type = matcher.candidates_for(item, assets)
        selected = matcher.choose_best_per_level(candidates) if candidates else []
        image_specs = []
        for level, asset in selected:
            if level is None:
                stem = f"coc_official_fankit_{item['dataId']}"
            else:
                stem = f"coc_official_fankit_{item['dataId']}_lvl{level}"
            spec = {
                "kind": "catalogue",
                "data_id": item["dataId"],
                "item_name": item["name"],
                "level": level,
                "stem": stem,
                "asset": asset,
            }
            specs.append(spec)
            image_specs.append(spec)
        item_specs.append({
            **item,
            "match_type": match_type,
            "matched": bool(image_specs),
            "image_specs": image_specs,
        })

    resources = matcher.resource_icon_matches(assets)
    missing_resources = [name for name in RESOURCE_NAMES if name not in resources]
    if missing_resources:
        raise RuntimeError("Official FanKit resource icons missing: " + ", ".join(missing_resources))

    resource_specs = {}
    for key in RESOURCE_NAMES:
        asset = resources[key]
        spec = {
            "kind": "resource",
            "resource_key": key,
            "stem": f"coc_official_fankit_resource_{key}",
            "asset": asset,
        }
        specs.append(spec)
        resource_specs[key] = spec

    names = [spec["stem"] for spec in specs]
    if len(names) != len(set(names)):
        raise RuntimeError("Duplicate Android drawable names would overwrite FanKit images.")

    temp_drawable_dir = TEMP_DIR / "drawable-nodpi"
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR)
    temp_drawable_dir.mkdir(parents=True, exist_ok=True)

    downloaded: dict[str, dict] = {}
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        future_map = {
            pool.submit(download_image, spec, temp_drawable_dir): spec
            for spec in specs
        }
        for future in concurrent.futures.as_completed(future_map):
            spec = future_map[future]
            try:
                image = future.result()
                image["resource_name"] = spec["stem"]
                image["level"] = spec.get("level")
                image["data_id"] = spec.get("data_id")
                image["resource_key"] = spec.get("resource_key")
                downloaded[spec["stem"]] = image
            except Exception as error:
                failures.append(str(error))
    if failures:
        raise RuntimeError(
            f"{len(failures)} of {len(specs)} selected official images failed to download:\n"
            + "\n".join(failures[:30])
        )

    # Store one physical WebP for byte-identical images. Every original drawable
    # name remains available through an XML alias, so runtime level lookup is unchanged.
    canonical_by_sha: dict[str, str] = {}
    duplicate_aliases: dict[str, str] = {}
    for spec in specs:
        stem = spec["stem"]
        image = downloaded[stem]
        canonical = canonical_by_sha.setdefault(image["sha256"], stem)
        if canonical != stem:
            duplicate_aliases[stem] = canonical
            image["alias_to"] = canonical
        image["file"] = f"{canonical}.webp"

    DRAWABLE_DIR.mkdir(parents=True, exist_ok=True)
    for old in DRAWABLE_DIR.glob("coc_official_fankit_*"):
        if old.is_file():
            old.unlink()
    for stem in canonical_by_sha.values():
        shutil.copy2(temp_drawable_dir / f"{stem}.webp", DRAWABLE_DIR / f"{stem}.webp")

    # XML aliases keep every dynamic resource name while avoiding duplicate bytes.
    aliases_by_name: dict[str, str] = dict(duplicate_aliases)
    # Entries with level-specific art also get a base alias to their lowest level.
    for record in item_specs:
        level_specs = [entry for entry in record["image_specs"] if entry["level"] is not None]
        base_exists = any(entry["level"] is None for entry in record["image_specs"])
        if level_specs and not base_exists:
            lowest = min(level_specs, key=lambda entry: int(entry["level"]))
            lowest_sha = downloaded[lowest["stem"]]["sha256"]
            target = canonical_by_sha[lowest_sha]
            alias = f"coc_official_fankit_{record['dataId']}"
            previous = aliases_by_name.get(alias)
            if previous is not None and previous != target:
                raise RuntimeError(f"Conflicting drawable aliases for {alias}: {previous} vs {target}")
            aliases_by_name[alias] = target
    aliases = sorted(aliases_by_name.items())

    VALUES_DIR.mkdir(parents=True, exist_ok=True)
    alias_xml = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<resources>",
    ]
    for alias, target in aliases:
        alias_xml.append(
            f'    <item type="drawable" name="{escape(alias)}">@drawable/{escape(target)}</item>'
        )
    alias_xml.append("</resources>")
    (VALUES_DIR / "official_coc_artwork_aliases.xml").write_text(
        "\n".join(alias_xml) + "\n", encoding="utf-8"
    )

    manifest_items = []
    for record in item_specs:
        images = []
        for spec in record["image_specs"]:
            image = downloaded[spec["stem"]]
            images.append({
                "level": image["level"],
                "resource_name": image["resource_name"],
                "file": image["file"],
                "alias_to": image.get("alias_to"),
                "asset_id": image["asset_id"],
                "title": image["title"],
                "source_url": image["source_url"],
                "download_url": image["download_url"],
                "sha256": image["sha256"],
                "size_bytes": image["size_bytes"],
                "width": image["width"],
                "height": image["height"],
                "normalized_width": image["normalized_width"],
                "normalized_height": image["normalized_height"],
                "source_width": image["source_width"],
                "source_height": image["source_height"],
                "source_format": image["source_format"],
                "source_size_bytes": image["source_size_bytes"],
            })
        manifest_items.append({
            "dataId": record["dataId"],
            "name": record["name"],
            "category": record["category"],
            "base": record["base"],
            "match_type": record["match_type"],
            "matched": bool(images),
            "images": images,
        })

    manifest_resources = {}
    for key, spec in resource_specs.items():
        image = downloaded[spec["stem"]]
        manifest_resources[key] = {
            "resource_name": image["resource_name"],
            "file": image["file"],
            "alias_to": image.get("alias_to"),
            "asset_id": image["asset_id"],
            "title": image["title"],
            "source_url": image["source_url"],
            "download_url": image["download_url"],
            "sha256": image["sha256"],
            "size_bytes": image["size_bytes"],
            "width": image["width"],
            "height": image["height"],
            "normalized_width": image["normalized_width"],
            "normalized_height": image["normalized_height"],
            "source_width": image["source_width"],
            "source_height": image["source_height"],
            "source_format": image["source_format"],
            "source_size_bytes": image["source_size_bytes"],
        }

    manifest = {
        "source": "Supercell official Clash of Clans FanKit",
        "source_url": "https://fankit.supercell.com/d/vkEdmkUCngKw/game-assets",
        "document_id": matcher.DOCUMENT_ID,
        "project_id": 160,
        "total_reported_assets": reported_total,
        "images_indexed": len(assets),
        "catalog_item_count": len(items),
        "catalog_items_matched": sum(1 for record in manifest_items if record["matched"]),
        "selected_catalog_images": sum(len(record["images"]) for record in manifest_items),
        "downloaded_resource_images": len(manifest_resources),
        "total_downloaded_images": len(downloaded),
        "unique_drawable_files": len(canonical_by_sha),
        "duplicate_drawable_aliases": len(duplicate_aliases),
        "total_bytes": sum(
            image["size_bytes"] for stem, image in downloaded.items()
            if stem not in duplicate_aliases
        ),
        "image_width_parameter": IMAGE_WIDTH,
        "normalized_canvas_px": CANVAS_SIZE,
        "normalized_content_px": CONTENT_SIZE,
        "normalized_format": f"lossy-webp-q{WEBP_QUALITY}",
        "webp_quality": WEBP_QUALITY,
        "normalization": "trim transparent bounds; preserve aspect ratio; center on transparent square canvas; high-quality WebP compression",
        "drawable_aliases": aliases_by_name,
        "items": manifest_items,
        "resources": manifest_resources,
        "unmatched": [
            {
                "dataId": record["dataId"],
                "name": record["name"],
                "category": record["category"],
                "base": record["base"],
            }
            for record in manifest_items if not record["matched"]
        ],
    }
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    COVERAGE_OUT.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"FanKit total: {reported_total}; indexed image assets: {len(assets)}")
    print(
        f"Catalogue: {manifest['catalog_item_count']}; matched: "
        f"{manifest['catalog_items_matched']}; "
        f"official images: {manifest['selected_catalog_images']}"
    )
    print(
        f"Resources: {manifest['downloaded_resource_images']}; "
        f"all downloaded: {manifest['total_downloaded_images']}; "
        f"total size: {manifest['total_bytes'] / (1024 * 1024):.1f} MiB"
    )
    print(f"Unmatched catalogue IDs: {', '.join(str(row['dataId']) for row in manifest['unmatched'])}")
    print(f"Created {len(aliases)} default-level drawable aliases.")
    if manifest["catalog_items_matched"] == 0:
        raise SystemExit("No exact official catalogue matches found; refusing to publish an empty package.")


if __name__ == "__main__":
    main()
