#!/usr/bin/env python3
"""Download and verify every official artwork binary that COC-LIO may render."""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import io
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = ROOT / "artwork/official_coc_artwork/manifest.json"
RUNTIME_PATH = ROOT / "app/src/main/assets/coc_official_artwork.json"
FANKIT_HOST = "media.ffycdn.net"
FANKIT_PREFIX = "/eu/supercell/"
OFFICIAL_IMAGE_HOSTS = {
    FANKIT_HOST,
    "sc-clashofclans.zendesk.com",
    "support.supercell.com",
    "clashofclans.inbox.supercell.com",
}
MAX_IMAGE_PIXELS = 40_000_000
SUPPORTED_FORMATS = {"PNG", "JPEG", "WEBP", "GIF"}
FORMAT_MIME = {
    "PNG": {"image/png"},
    "JPEG": {"image/jpeg", "image/jpg"},
    "WEBP": {"image/webp"},
    "GIF": {"image/gif"},
}


def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as source:
        value = json.load(source)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def approved_image_url(value: str, label: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.hostname not in OFFICIAL_IMAGE_HOSTS:
        raise ValueError(f"{label}: URL is not an approved HTTPS Supercell image URL: {value}")
    if parsed.username or parsed.password or parsed.fragment or parsed.port not in (None, 443):
        raise ValueError(f"{label}: URL contains an unexpected authority/fragment component: {value}")
    if parsed.hostname == FANKIT_HOST and not parsed.path.startswith(FANKIT_PREFIX):
        raise ValueError(f"{label}: FanKit URL is outside the official Supercell asset path: {value}")
    return value


def collect_targets(audit: dict, runtime: dict) -> dict[str, dict]:
    audit_items = audit.get("items")
    runtime_items = runtime.get("items")
    if not isinstance(audit_items, list) or not isinstance(runtime_items, dict):
        raise ValueError("Audit items and runtime item index must be valid containers")

    targets: dict[str, dict] = {}
    audit_verified_urls: set[str] = set()
    runtime_verified_urls: set[str] = set()

    def add(url: str, source_type: str, reference: dict) -> None:
        label = str(reference.get("title") or reference.get("role") or "artwork")
        approved_image_url(url, label)
        current = targets.setdefault(url, {
            "url": url,
            "source_type": source_type,
            "references": [],
        })
        if current["source_type"] != source_type:
            raise ValueError(f"Same binary URL has conflicting source types: {url}")
        if reference not in current["references"]:
            current["references"].append(reference)

    for item in audit_items:
        if not isinstance(item, dict):
            raise ValueError("Audit contains a non-object item")
        data_id = item.get("dataId")
        name = str(item.get("name") or "")
        for image in item.get("images", []):
            if not isinstance(image, dict) or image.get("verification_status") != "VERIFIED":
                continue
            if image.get("asset_type") not in {"ENTITY_ICON", "LEVEL_ARTWORK"}:
                raise ValueError(f"Verified mapping {data_id} uses an unsupported render role")
            if image.get("source_type") not in {
                "official_fankit",
                "official_supercell_support",
                "official_supercell_blog",
            }:
                raise ValueError(f"Verified mapping {data_id} has an unsupported source type")
            url = str(image.get("url") or "")
            if not url:
                raise ValueError(f"Verified mapping {data_id} has no runtime URL")
            audit_verified_urls.add(url)
            add(url, image["source_type"], {
                "data_id": data_id,
                "name": name,
                "level": image.get("level"),
                "asset_id": image.get("asset_id"),
                "asset_type": image.get("asset_type"),
                "title": image.get("title"),
            })

    for data_id, item in runtime_items.items():
        if not isinstance(item, dict):
            raise ValueError(f"Runtime item {data_id} is not an object")
        for image in item.get("images", []):
            if isinstance(image, dict) and image.get("verificationStatus") == "VERIFIED":
                url = str(image.get("url") or "")
                if url:
                    runtime_verified_urls.add(url)

    if audit_verified_urls != runtime_verified_urls:
        missing_runtime = sorted(audit_verified_urls - runtime_verified_urls)
        extra_runtime = sorted(runtime_verified_urls - audit_verified_urls)
        raise ValueError(
            "Audit/runtime verified URL sets differ: "
            f"{len(missing_runtime)} missing from runtime, {len(extra_runtime)} extra in runtime"
        )

    resources = runtime.get("resources")
    if not isinstance(resources, dict) or len(resources) != 9:
        raise ValueError("Runtime manifest must contain exactly 9 official resource icons")
    for resource_key, url_value in sorted(resources.items()):
        url = str(url_value or "")
        if not url:
            raise ValueError(f"Resource icon {resource_key} has no URL")
        add(url, "official_fankit", {
            "role": "RESOURCE_ICON",
            "resource_key": resource_key,
        })

    if not targets:
        raise ValueError("No renderable official artwork URLs were found")
    return targets


def download_and_verify(target: dict, timeout: int, retries: int, max_bytes: int) -> dict:
    url = target["url"]
    last_error = "unknown error"
    for attempt in range(retries + 1):
        try:
            request = Request(
                url,
                headers={
                    "User-Agent": "COC-LIO-official-artwork-binary-audit/1.0",
                    "Referer": "https://fankit.supercell.com/",
                    "Accept": "image/avif,image/webp,image/apng,image/*;q=0.9,*/*;q=0.5",
                },
            )
            with urlopen(request, timeout=timeout) as response:
                status = int(response.status)
                final_url = response.geturl()
                content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                content_length_header = response.headers.get("Content-Length")
                etag = response.headers.get("ETag")
                last_modified = response.headers.get("Last-Modified")
                data = response.read(max_bytes + 1)

            if status != 200:
                raise ValueError(f"HTTP status {status}")
            if len(data) > max_bytes:
                raise ValueError(f"binary exceeds configured limit of {max_bytes} bytes")
            if not data:
                raise ValueError("empty response body")

            final = urlparse(final_url)
            if final.scheme != "https" or final.hostname not in OFFICIAL_IMAGE_HOSTS:
                raise ValueError(f"redirect ended at an unapproved host: {final_url}")
            if final.hostname == FANKIT_HOST and not final.path.startswith(FANKIT_PREFIX):
                raise ValueError(f"redirect left the official FanKit asset path: {final_url}")

            try:
                with Image.open(io.BytesIO(data)) as probe:
                    image_format = str(probe.format or "").upper()
                    width, height = probe.size
                    probe.verify()
                with Image.open(io.BytesIO(data)) as decoded:
                    decoded.load()
            except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
                raise ValueError(f"image binary cannot be decoded: {error}") from error

            if image_format not in SUPPORTED_FORMATS:
                raise ValueError(f"unsupported or non-image binary format: {image_format}")
            if width < 1 or height < 1 or width * height > MAX_IMAGE_PIXELS:
                raise ValueError(f"invalid image dimensions: {width}x{height}")
            if content_type not in FORMAT_MIME[image_format]:
                raise ValueError(
                    f"MIME/format mismatch: response={content_type or 'missing'}, decoded={image_format}"
                )

            content_length = None
            if content_length_header:
                try:
                    content_length = int(content_length_header)
                except ValueError:
                    raise ValueError(f"invalid Content-Length header: {content_length_header}")
                if content_length != len(data):
                    raise ValueError(
                        f"Content-Length mismatch: header={content_length}, downloaded={len(data)}"
                    )

            return {
                "url": url,
                "final_url": final_url,
                "source_type": target["source_type"],
                "http_status": status,
                "mime_type": content_type,
                "image_format": image_format,
                "width": width,
                "height": height,
                "byte_size": len(data),
                "content_length": content_length,
                "sha256": hashlib.sha256(data).hexdigest(),
                "etag": etag,
                "last_modified": last_modified,
                "references": target["references"],
                "_binary": data,
            }
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
            last_error = f"{type(error).__name__}: {error}"
            if attempt < retries:
                time.sleep(min(2 ** attempt, 8))

    return {
        "url": url,
        "source_type": target["source_type"],
        "error": last_error,
        "references": target["references"],
    }


def create_contact_sheets(records: list[dict], output_dir: Path) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    columns, rows = 5, 6
    tile_width, tile_height = 210, 166
    per_page = columns * rows
    font = ImageFont.load_default()
    sheet_count = 0

    for page_index in range(0, len(records), per_page):
        page_records = records[page_index:page_index + per_page]
        canvas = Image.new(
            "RGB",
            (columns * tile_width, rows * tile_height),
            (245, 245, 245),
        )
        draw = ImageDraw.Draw(canvas)
        for index, record in enumerate(page_records):
            column = index % columns
            row = index // columns
            left = column * tile_width
            top = row * tile_height
            draw.rectangle(
                (left + 3, top + 3, left + tile_width - 3, top + tile_height - 3),
                outline=(185, 185, 185),
                width=1,
                fill=(255, 255, 255),
            )
            image = Image.open(io.BytesIO(record["_binary"])).convert("RGBA")
            image.thumbnail((190, 126))
            paste_x = left + (tile_width - image.width) // 2
            paste_y = top + 6 + (126 - image.height) // 2
            canvas.paste(image, (paste_x, paste_y), image)

            reference = record["references"][0] if record["references"] else {}
            if reference.get("role") == "RESOURCE_ICON":
                label = f"RESOURCE {reference.get('resource_key', '')}"
            else:
                level = reference.get("level")
                level_label = "ICON" if level is None else f"L{level}"
                label = f"{reference.get('data_id')} {reference.get('name', '')} {level_label}"
            if len(record["references"]) > 1:
                label += f" (+{len(record['references']) - 1})"
            safe_label = label.encode("ascii", "replace").decode("ascii")
            draw.text((left + 6, top + 139), safe_label[:34], fill=(20, 20, 20), font=font)

        sheet_count += 1
        page_number = sheet_count
        canvas.save(output_dir / f"official-coc-artwork-{page_number:02d}.jpg", quality=88, optimize=True)

    return sheet_count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=AUDIT_PATH)
    parser.add_argument("--runtime", type=Path, default=RUNTIME_PATH)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contact-sheet-dir", type=Path)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--timeout", type=int, default=25)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--max-bytes", type=int, default=20 * 1024 * 1024)
    args = parser.parse_args()

    if not 1 <= args.workers <= 16:
        parser.error("--workers must be between 1 and 16")
    if args.timeout < 1 or args.retries < 0 or args.max_bytes < 1024:
        parser.error("timeout, retries or max-bytes is outside the accepted range")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        audit = read_json(args.audit)
        runtime = read_json(args.runtime)
        targets = collect_targets(audit, runtime)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Artwork binary audit setup failed: {error}", file=sys.stderr)
        return 2

    print(f"Downloading and validating {len(targets)} unique renderable official image binaries.")
    successes: list[dict] = []
    failures: list[dict] = []
    completed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        future_map = {
            pool.submit(download_and_verify, target, args.timeout, args.retries, args.max_bytes): target
            for target in targets.values()
        }
        for future in concurrent.futures.as_completed(future_map):
            completed += 1
            try:
                result = future.result()
            except Exception as error:
                target = future_map[future]
                result = {
                    "url": target["url"],
                    "error": f"Unexpected worker error: {type(error).__name__}: {error}",
                    "references": target["references"],
                }
            if result.get("error"):
                failures.append(result)
            else:
                successes.append(result)
            if completed % 50 == 0 or completed == len(targets):
                print(f"Verified {completed}/{len(targets)} image binaries.", flush=True)

    successes.sort(key=lambda row: row["url"])
    failures.sort(key=lambda row: row["url"])
    contact_sheet_count = 0
    if args.contact_sheet_dir and successes:
        try:
            contact_sheet_count = create_contact_sheets(successes, args.contact_sheet_dir)
        except (OSError, ValueError) as error:
            failures.append({
                "url": None,
                "error": f"Contact sheet generation failed: {type(error).__name__}: {error}",
                "references": [],
            })

    assets = []
    for record in successes:
        public_record = {key: value for key, value in record.items() if key != "_binary"}
        assets.append(public_record)

    report = {
        "schema_version": 1,
        "source": "Supercell official Clash of Clans FanKit and Support/News",
        "game_version": runtime.get("game_version"),
        "game_fingerprint_sha1": runtime.get("game_fingerprint_sha1"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "verification_scope": "Only exact mappings with verificationStatus=VERIFIED plus the 9 runtime resource icons.",
        "unique_urls_expected": len(targets),
        "binaries_verified": len(successes),
        "binaries_failed": len(failures),
        "contact_sheet_pages": contact_sheet_count,
        "limits": {
            "max_bytes_per_image": args.max_bytes,
            "max_pixels_per_image": MAX_IMAGE_PIXELS,
            "supported_formats": sorted(SUPPORTED_FORMATS),
        },
        "assets": assets,
        "failures": failures,
    }
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"Binary audit result: {len(successes)}/{len(targets)} passed; "
        f"{len(failures)} failed; {contact_sheet_count} contact-sheet pages."
    )
    if failures:
        print(f"See {args.output} for per-URL errors.", file=sys.stderr)
        return 1
    print(f"SHA-256 report written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
