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
MANIFEST_DIR = ROOT / "artwork/official_coc_artwork"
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
MAX_OFFICIAL_SUPERCELL_IMAGE_BYTES = 64 * 1024 * 1024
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

# Official Supercell Support/News images used only where the official FanKit has no
# individual catalogue image. All are normalized and bundled locally by this sync.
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
        raise RuntimeError("Could not load the verified FanKit catalogue matcher.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def image_url(template: str, source_type: str) -> str:
    url = template.replace("{width}", str(IMAGE_WIDTH))
    url = url.replace("%7Bwidth%7D", str(IMAGE_WIDTH)).replace("%7bwidth%7d", str(IMAGE_WIDTH))
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https":
        raise ValueError(f"Refusing non-HTTPS official artwork URL: {url}")
    if source_type == "official_fankit":
        if parsed.hostname != CDN_HOST or not parsed.path.startswith(CDN_PATH_PREFIX):
            raise ValueError(f"Refusing non-FanKit CDN URL: {url}")
    elif source_type in {"official_supercell_support", "official_supercell_blog"}:
        if parsed.hostname not in OFFICIAL_SUPERCELL_HOSTS:
            raise ValueError(f"Refusing non-Supercell official image URL: {url}")
    else:
        raise ValueError(f"Unknown official artwork source type: {source_type}")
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
    source_type = spec.get("source_type", "official_fankit")
    max_image_bytes = (
        MAX_IMAGE_BYTES
        if source_type == "official_fankit"
        else MAX_OFFICIAL_SUPERCELL_IMAGE_BYTES
    )
    source_template = asset.get("generic_url") or asset["source_url"]
    url = image_url(source_template, source_type)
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
                if final_url.scheme != "https":
                    raise ValueError(f"Unexpected non-HTTPS redirect: {response.geturl()}")
                if source_type == "official_fankit":
                    valid_final_url = final_url.hostname == CDN_HOST and final_url.path.startswith(CDN_PATH_PREFIX)
                else:
                    valid_final_url = final_url.hostname in OFFICIAL_SUPERCELL_HOSTS
                if not valid_final_url:
                    raise ValueError(f"Unexpected redirect outside approved Supercell artwork hosts: {response.geturl()}")
                content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                if content_type and not content_type.startswith("image/") and content_type != "application/octet-stream":
                    raise ValueError(f"Unexpected content type {content_type} for asset {asset.get('id')}")
                content_length = response.headers.get("Content-Length")
                if content_length and int(content_length) > max_image_bytes:
                    raise ValueError(f"Asset {asset.get('id')} exceeds {max_image_bytes} bytes.")
                data = response.read(max_image_bytes + 1)
                if len(data) > max_image_bytes:
                    raise ValueError(f"Asset {asset.get('id')} exceeds {max_image_bytes} bytes.")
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
                    "asset_id": int(asset["id"]) if asset.get("id") is not None else None,
                    "source_type": source_type,
                    "title": asset.get("title") or spec.get("item_name") or "",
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
    raise RuntimeError(f"Could not download official image for {spec.get('item_name') or asset.get('title') or asset.get('id')}: {last_error}")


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

    fallback_specs = {}
    for data_id, fallback in OFFICIAL_SUPERCELL_IMAGES.items():
        record = next((row for row in item_specs if int(row["dataId"]) == data_id), None)
        if record is None or record["image_specs"]:
            continue
        spec = {
            "kind": "official_supercell_fallback",
            "data_id": data_id,
            "item_name": record["name"],
            "level": None,
            "stem": f"coc_official_{data_id}",
            "source_type": fallback["source_type"],
            "asset": {
                "source_url": fallback["source_url"],
                "title": fallback["name"],
            },
        }
        specs.append(spec)
        record["image_specs"].append(spec)
        record["match_type"] = fallback["source_type"]
        fallback_specs[data_id] = spec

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
                image["source_type"] = spec.get("source_type", "official_fankit")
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
    for old in DRAWABLE_DIR.glob("coc_official_*"):
        if old.is_file():
            old.unlink()
    for stem in canonical_by_sha.values():
        shutil.copy2(temp_drawable_dir / f"{stem}.webp", DRAWABLE_DIR / f"{stem}.webp")

    # Remove the old hand-made resource icons. CocGameIcons now resolves all nine
    # resources from official FanKit drawables, so retaining these only adds APK bytes.
    legacy_resource_images = sorted(DRAWABLE_DIR.glob("coc_resource_*.webp"))
    for obsolete in legacy_resource_images:
        obsolete.unlink()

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
                "source_type": image["source_type"],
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
            "source_type": image["source_type"],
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

    fingerprint_path = ROOT / "fingerprint.json"
    fingerprint = json.loads(fingerprint_path.read_text(encoding="utf-8"))
    fingerprint_rows = fingerprint.get("files", [])
    if not fingerprint_rows or not isinstance(fingerprint_rows, list):
        raise RuntimeError("fingerprint.json is missing its game asset inventory.")
    fingerprint_meta = {
        "version": fingerprint.get("version"),
        "sha1": fingerprint.get("sha"),
        "file_count": len(fingerprint_rows),
        "image_directory_file_count": sum(
            1 for entry in fingerprint_rows if str(entry.get("file", "")).startswith("image/")
        ),
        "image_sctx_file_count": sum(
            1 for entry in fingerprint_rows
            if str(entry.get("file", "")).startswith("image/") and str(entry.get("file", "")).lower().endswith(".sctx")
        ),
        "image_png_file_count": sum(
            1 for entry in fingerprint_rows
            if str(entry.get("file", "")).startswith("image/") and str(entry.get("file", "")).lower().endswith(".png")
        ),
    }

    manifest = {
        "source": "Supercell official Clash of Clans FanKit and verified official Supercell Support/News images",
        "source_url": "https://fankit.supercell.com/d/vkEdmkUCngKw/game-assets",
        "game_fingerprint": fingerprint_meta,
        "official_supercell_fallback_images": len(fallback_specs),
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
    legacy_manifest = ROOT / "app/src/main/assets/official_coc_artwork/manifest.json"
    if legacy_manifest.exists():
        legacy_manifest.unlink()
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
        f"unique files: {manifest['unique_drawable_files']}; "
        f"official fallbacks: {manifest['official_supercell_fallback_images']}; "
        f"total size: {manifest['total_bytes'] / (1024 * 1024):.1f} MiB"
    )
    print(f"Unmatched catalogue IDs: {', '.join(str(row['dataId']) for row in manifest['unmatched'])}")
    print(f"Created {len(aliases)} default-level drawable aliases.")
    if manifest["catalog_items_matched"] == 0:
        raise SystemExit("No exact official catalogue matches found; refusing to publish an empty package.")


if __name__ == "__main__":
    main()
