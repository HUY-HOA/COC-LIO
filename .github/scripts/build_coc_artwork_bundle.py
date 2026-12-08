#!/usr/bin/env python3
"""Build a verified, optimized, offline multi-source Clash of Clans artwork pack."""

from __future__ import annotations

import concurrent.futures
import hashlib
import io
import json
import os
import re
import sys
import struct
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

from PIL import Image, ImageOps, ImageSequence
import cairosvg

from decode_official_sctx_icon import decode_official_sctx_icon

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "app/src/main/assets"
CATALOG_DIR = ASSETS / "coc_upgrade"
AUDIT = ROOT / "artwork/official_coc_artwork/manifest.json"
FANKIT_RUNTIME = ASSETS / "coc_official_artwork.json"
ZIP_PATH = ASSETS / "coc_artwork_bundle.zip"
MANIFEST_PATH = ASSETS / "coc_artwork_bundle.json"

CK_COMMIT = "996a639ec887560bead815f76bc3942d1c931930"
CK_ROOT = f"https://raw.githubusercontent.com/ClashKingInc/ClashKingAssets/{CK_COMMIT}"
CK_CDN = "https://assets.clashk.ing/"
OLD_REPO = "chiefpansancolt/clash-of-clans-data"
OLD_COMMIT = "7afaa0375e5865c04021836a3a4192ffcfea092d"
OLD_ROOT = f"https://raw.githubusercontent.com/{OLD_REPO}/{OLD_COMMIT}/"
OLD_TREE = f"https://api.github.com/repos/{OLD_REPO}/git/trees/{OLD_COMMIT}?recursive=1"

# Exact icon files published separately from scenery screenshots/views.
EXTRA_COSMETIC_ICONS = [
    {
        "key": "community_cosmetic:sceneries/money_in_the_bank_scenery/icon.webp",
        "url": "https://clashofclans-baselinks.com/wp-content/uploads/2026/11/Money-in-the-Bank-Scenery-Icon.webp",
        "category": "sceneries",
        "sourcePath": "sceneries/money_in_the_bank_scenery/icon.webp",
        "displayName": "Money in the Bank Scenery",
    },
    {
        "key": "community_cosmetic:sceneries/cosmic_portals_scenery/icon.webp",
        "url": "https://clashofclans-baselinks.com/wp-content/uploads/2026/11/Cosmic-Portals-Scenery-Icon.webp",
        "category": "sceneries",
        "sourcePath": "sceneries/cosmic_portals_scenery/icon.webp",
        "displayName": "Cosmic Portals Scenery",
    },
]


# Official game-client skin icon textures, mapped to the exact static-data IDs.
# Paths and SHA-1 values are read from the pinned Supercell fingerprint.json at build time.
OFFICIAL_SKIN_ICON_FILES = {
    "52000229": "image/skin_icons/aq_anfmanga_dl_opt.sctx",
    "52000268": "image/skin_icons/mp_anfmang_dl_opt.sctx",
    "52000290": "image/skin_icons/bk_anfmanga_dl_opt.sctx",
    "52000302": "image/skin_icons/rc_anf_dl_opt.sctx",
    "52000323": "image/skin_icons/aq_sept_dl_opt.sctx",
    "52000324": "image/skin_icons/aq_cosmic26_dl_opt.sctx",
    "52000329": "image/skin_icons/gw_anf_dl_opt.sctx",
    "52000335": "image/skin_icons/gw_sept_dl_opt.sctx",
    "52000336": "image/skin_icons/gw_cosmic26_dl_opt.sctx",
    "52000347": "image/skin_icons/dd_anf_dl_opt.sctx",
    "52000351": "image/skin_icons/dd_sept_dl_opt.sctx",
    "52000352": "image/skin_icons/dd_cosmic26_dl_opt.sctx",
    "52000355": "image/skin_icons/mp_sept_dl_opt.sctx",
    "52000356": "image/skin_icons/mp_cosmic26_dl_opt.sctx",
    "52000368": "image/skin_icons/bk_sept_dl_opt.sctx",
    "52000369": "image/skin_icons/bk_savage_dl_opt.sctx",
    "52000380": "image/skin_icons/rc_sept_dl_opt.sctx",
    "52000381": "image/skin_icons/rc_cosmic26_dl_opt.sctx",
}
SC_GAME_ASSET_ROOT = "https://game-assets.clashofclans.com/"
FINGERPRINT_PATH = ROOT / "fingerprint.json"

ALLOWED_HOSTS = {
    "media.ffycdn.net", "sc-clashofclans.zendesk.com",
    "support.supercell.com", "clashofclans.inbox.supercell.com",
}
RESOURCE_KEYS = (
    "gold", "elixir", "dark_elixir", "capital_gold", "builder_gold",
    "builder_elixir", "shiny_ore", "glowy_ore", "starry_ore",
)
ENTITY_GROUPS = {"troops", "heroes", "pets", "equipment", "spells", "guardians", "helpers"}
LEVEL_GROUPS = {"buildings", "traps"}


def log(message: str) -> None:
    print(message, flush=True)


def get_bytes(url: str, retries: int = 5) -> bytes:
    headers = {
        "User-Agent": "COC-LIO-Artwork-Pack/1.0",
        "Accept": "image/webp,image/png,image/*,application/json,*/*",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    error = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=50) as response:
                payload = response.read()
                if not payload:
                    raise RuntimeError("empty response")
                return payload
        except Exception as exc:
            error = exc
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 10))
    raise RuntimeError(f"Download failed: {url}: {error}")


def get_json(url: str) -> dict:
    return json.loads(get_bytes(url).decode("utf-8"))


def digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def slug(value: str, separator: str = "_") -> str:
    value = value.casefold().replace("&", "and")
    value = re.sub(r"[’']", "", value)
    value = re.sub(r"[^a-z0-9]+", separator, value)
    return value.strip(separator)


def cosmetic_key(value: str) -> str:
    """Normalize names/folders only for cross-source cosmetic coverage audits."""
    return re.sub(r"[^a-z0-9]", "", str(value).casefold())


def build_cosmetic_icon_coverage(static_data: dict, library: list[dict]) -> dict:
    """Compare static game cosmetic IDs against exact icon.webp files."""
    result = {}
    for category in ("skins", "sceneries"):
        rows = static_data.get(category, [])
        icon_records = [
            record for record in library
            if record.get("category") == category
            and PurePosixPath(record.get("path", "")).name.casefold() == "icon.webp"
        ]
        icon_by_key = {
            cosmetic_key(PurePosixPath(record["path"]).parent.name): record["path"]
            for record in icon_records
        }
        matched, missing = [], []
        for row in rows:
            item = {
                "dataId": row.get("_id"),
                "name": row.get("name", ""),
                "iconPath": icon_by_key.get(cosmetic_key(row.get("name", ""))),
            }
            if item["iconPath"]:
                matched.append(item)
            else:
                missing.append({"dataId": item["dataId"], "name": item["name"]})
        referenced_keys = {
            cosmetic_key(row.get("name", ""))
            for row in rows
            if cosmetic_key(row.get("name", "")) in icon_by_key
        }
        orphan_paths = sorted(
            path for key, path in icon_by_key.items()
            if key not in referenced_keys
        )
        result[category] = {
            "static_item_count": len(rows),
            "icon_file_count": len(icon_records),
            "items_with_icon": len(matched),
            "items_missing_icon": len(missing),
            "coverage_percent": round(100 * len(matched) / len(rows), 2) if rows else 100.0,
            "missing_items": missing,
            "unmatched_icon_paths": orphan_paths,
            "id_to_icon": {
                str(item["dataId"]): item["iconPath"]
                for item in matched if item.get("dataId") is not None
            },
        }
    return result


def max_dimension(path: str) -> int:
    group = path.split("/", 1)[0]
    if group in {"sceneries", "landscape", "capital-base", "capital_house_parts"}:
        return 1024
    if group in {
        "icons", "logos", "leagues", "country-flags", "clan_labels",
        "player_labels", "resources", "magic_items", "magic_snacks",
        "chests", "emotes", "stickers",
    }:
        return 256
    return 512


def optimize(payload: bytes, limit: int, quality: int) -> tuple[bytes, dict]:
    try:
        prefix = payload[:8192].lstrip(bytes((0xEF, 0xBB, 0xBF, 0x20, 0x09, 0x0D, 0x0A)))
        lowered = prefix.lower()
        is_svg = (
            lowered.startswith(b"<svg")
            or lowered.startswith(b"<!doctype svg")
            or (lowered.startswith(b"<?xml") and re.search(rb"<svg(?:\s|>)", lowered) is not None)
        )
        if is_svg:
            # Rasterize vector logos before the shared WebP optimizer. CairoSVG
            # keeps SVG paths crisp at the requested output size and preserves
            # transparent backgrounds.
            raster = cairosvg.svg2png(bytestring=payload, output_width=limit)
            source = Image.open(io.BytesIO(raster))
            source_format = "SVG"
        else:
            source = Image.open(io.BytesIO(payload))
            source_format = (source.format or "unknown").upper()
        original_size = source.size
        count = int(getattr(source, "n_frames", 1))
        frames, durations = [], []
        for frame in ImageSequence.Iterator(source):
            frame = ImageOps.exif_transpose(frame.copy()).convert("RGBA")
            if max(frame.size) > limit:
                factor = limit / max(frame.size)
                frame = frame.resize((
                    max(1, round(frame.width * factor)),
                    max(1, round(frame.height * factor)),
                ), Image.Resampling.LANCZOS)
            frames.append(frame)
            durations.append(int(frame.info.get("duration", source.info.get("duration", 100))))
        if not frames:
            raise RuntimeError("no image frames")
        output = io.BytesIO()
        save_args = {
            "format": "WEBP", "quality": quality, "method": 6,
            "alpha_quality": 100, "exact": True,
        }
        if len(frames) > 1:
            save_args.update({
                "save_all": True, "append_images": frames[1:],
                "duration": durations, "loop": int(source.info.get("loop", 0)),
                "minimize_size": True,
            })
        frames[0].save(output, **save_args)
        packed = output.getvalue()
        if source_format == "WEBP" and max(original_size) <= limit and len(packed) >= len(payload):
            packed = payload
        check = Image.open(io.BytesIO(packed))
        check.verify()
        width, height = Image.open(io.BytesIO(packed)).size
        return packed, {
            "width": width, "height": height, "frames": count,
            "animated": count > 1, "format": "WEBP",
            "sourceFormat": source_format, "sourceBytes": len(payload),
            "bytes": len(packed),
        }
    except Exception as exc:
        raise RuntimeError(f"Image decode/optimization failed: {exc}") from exc


def load_catalog() -> list[dict]:
    result = {}
    for path in sorted(CATALOG_DIR.glob("part-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for item in data.get("items", []):
            data_id = item.get("dataId")
            if not isinstance(data_id, int) or data_id in result:
                raise RuntimeError(f"Invalid or duplicate dataId in {path.name}: {data_id}")
            result[data_id] = {
                "dataId": data_id, "name": item.get("name", ""),
                "category": item.get("category", ""), "base": item.get("base", "home"),
                "levels": sorted({
                    row["level"] for row in item.get("levels", [])
                    if isinstance(row, dict) and isinstance(row.get("level"), int)
                    and row.get("supercharge") is not True
                }),
            }
    return [result[key] for key in sorted(result)]


def build_static_index(data: dict) -> dict[int, tuple[str, dict]]:
    result = {}
    for group, rows in data.items():
        if isinstance(rows, list):
            for row in rows:
                if isinstance(row, dict) and isinstance(row.get("_id"), int):
                    result[row["_id"]] = (group, row)
    return result


def base_matches(base: str, row: dict) -> bool:
    village = str(row.get("village", "")).casefold()
    return village in ({"home", "homevillage"} if base == "home" else {"builder", "builderbase"})


def old_paths_for(item: dict, static: tuple[str, dict] | None, path_set: set[str]) -> list[tuple[int | None, str]]:
    if not static:
        return []
    group, row = static
    base_dir = "builder" if item["base"] == "builder" else "home"
    name = str(row.get("name") or item["name"])
    kebab = slug(name, "-")
    if group == "buildings":
        kind = str(row.get("type", "")).casefold()
        folder = {
            "defense": "defenses", "resource": "resource-buildings",
            "army": "army-buildings", "town hall": "town-hall",
            "builder hall": "builder-hall",
        }.get(kind, "other")
        prefix = f"images/{base_dir}/{folder}/{kebab}/normal/"
        return [(level, prefix + f"level-{level}.png") for level in item["levels"]
                if prefix + f"level-{level}.png" in path_set]
    if group == "traps":
        prefix = f"images/{base_dir}/traps/{kebab}/normal/"
        return [(level, prefix + f"level-{level}.png") for level in item["levels"]
                if prefix + f"level-{level}.png" in path_set]
    if group in {"troops", "heroes", "pets"}:
        folder = "troops" if group == "troops" else group
        candidate = f"images/{base_dir}/{folder}/{kebab}/icon.png"
        return [(None, candidate)] if candidate in path_set else []
    return []


def allowed_official(url: str) -> bool:
    parsed = urllib.parse.urlparse(url.replace("{width}", "384"))
    return parsed.scheme == "https" and parsed.hostname in ALLOWED_HOSTS and not parsed.username and not parsed.password


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--max-total-mib", type=int, default=120)
    parser.add_argument("--quality", type=int, default=88)
    args = parser.parse_args()
    if not 1 <= args.workers <= 24 or not 70 <= args.quality <= 95:
        raise SystemExit("Invalid workers/quality setting.")

    log("Loading pinned source manifests…")
    ck_manifest = get_json(CK_ROOT + "/assets/manifest.json")
    ck_static = get_json(CK_ROOT + "/assets/static_data.json")
    if ck_manifest.get("version") != 2:
        raise RuntimeError("Unexpected ClashKing manifest schema.")
    ck_assets = [
        {"path": row["path"], "display_name": row.get("display_name", ""),
         "sha": row["sha"], "animated": bool(row.get("animated")), "category": group}
        for group, rows in ck_manifest["assets"].items() for row in rows
        # Cosmetic cards use icon.webp only. Do not pack scenery thumbnails or
        # any alternate preview files; they are neither selected nor displayed.
        if group not in {"skins", "sceneries"}
        or PurePosixPath(row["path"]).name.casefold() == "icon.webp"
    ]
    static_index = build_static_index(ck_static)
    catalog = load_catalog()
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    fankit = json.loads(FANKIT_RUNTIME.read_text(encoding="utf-8"))
    fingerprint = json.loads(FINGERPRINT_PATH.read_text(encoding="utf-8"))
    fingerprint_sha = fingerprint.get("sha", "")
    if not re.fullmatch(r"[0-9a-f]{40}", fingerprint_sha):
        raise RuntimeError("Official game fingerprint.json has an invalid SHA-1 fingerprint.")
    audit_version = audit.get("game_fingerprint", {}).get("version")
    if audit_version and fingerprint.get("version") != audit_version:
        raise RuntimeError(
            f"Official skin icon fingerprint version mismatch: {fingerprint.get('version')} != {audit_version}"
        )
    fingerprint_files = {
        row.get("file"): row.get("sha") for row in fingerprint.get("files", [])
        if isinstance(row, dict) and isinstance(row.get("file"), str)
    }

    tree = get_json(OLD_TREE)
    if tree.get("truncated"):
        raise RuntimeError("Legacy image tree is truncated.")
    old_image_paths = {
        row["path"] for row in tree.get("tree", [])
        if row.get("type") == "blob" and row.get("path", "").startswith("images/")
        and row.get("path", "").lower().endswith((".png", ".webp", ".jpg", ".jpeg"))
    }
    old_candidates = []
    for item in catalog:
        old_candidates.extend(old_paths_for(item, static_index.get(item["dataId"]), old_image_paths))

    tasks = []
    for row in ck_assets:
        if not re.fullmatch(r"[0-9a-f]{64}", row["sha"]):
            raise RuntimeError(f"Invalid expected SHA-256: {row['path']}")
        tasks.append({
            "key": "ck:" + row["path"],
            "url": CK_CDN + urllib.parse.quote(row["path"], safe="/"),
            "expected": row["sha"], "sourceProvider": "ClashKing",
            "sourceType": "clashking_assets", "sourcePath": row["path"],
            "category": row["category"], "maxDimension": max_dimension(row["path"]),
            "displayName": row["display_name"],
        })

    official_tasks = {}
    for item in audit.get("items", []):
        for image in item.get("images", []):
            url = image.get("url", "")
            if image.get("verification_status") != "VERIFIED" or not allowed_official(url):
                continue
            if image.get("source_type") not in {
                "official_fankit", "official_supercell_support", "official_supercell_blog"
            }:
                continue
            official_tasks[url] = {
                "key": "official:" + url, "url": url.replace("{width}", "384"),
                "sourceProvider": "Supercell", "sourceType": image["source_type"],
                "sourcePath": image.get("title", ""), "category": "official-fankit",
                "maxDimension": 512, "title": image.get("title", ""),
                "assetId": image.get("asset_id"),
                "sourceUrl": image.get("source_url", url),
            }
    tasks.extend(official_tasks.values())

    # Download the exact official in-game SCTX icon assets for skins absent from
    # the pinned community image manifest. Each source file is checked against
    # its SHA-1 entry in the pinned Supercell fingerprint before decoding.
    official_skin_tasks = []
    for data_id, source_path in OFFICIAL_SKIN_ICON_FILES.items():
        static = static_index.get(int(data_id))
        if not static or static[0] != "skins":
            raise RuntimeError(f"Official skin icon has no matching static skin ID: {data_id}")
        display_name = str(static[1].get("name") or "")
        expected_sha1 = fingerprint_files.get(source_path)
        if not display_name or not isinstance(expected_sha1, str) or not re.fullmatch(r"[0-9a-f]{40}", expected_sha1):
            raise RuntimeError(f"Official fingerprint is missing skin icon source: {source_path}")
        url = SC_GAME_ASSET_ROOT + fingerprint_sha + "/" + urllib.parse.quote(source_path, safe="/")
        official_skin_tasks.append({
            "key": "official_skin:" + data_id,
            "url": url,
            "expectedSha1": expected_sha1,
            "decoder": "sctx",
            "dataId": int(data_id),
            "sourceProvider": "Supercell",
            "sourceType": "official_game_client_sctx",
            "sourcePath": source_path,
            "category": "skins",
            "maxDimension": 256,
            "title": display_name,
        })
    tasks.extend(official_skin_tasks)

    # Use only the exact image labelled "Icon" for these two scenery items.
    # Normal, zoomed-out and village views are never included.
    for extra in EXTRA_COSMETIC_ICONS:
        tasks.append({
            "key": extra["key"], "url": extra["url"],
            "sourceProvider": "Clash of Clans Baselinks",
            "sourceType": "community_cosmetic_icon",
            "sourcePath": extra["sourcePath"], "category": extra["category"],
            "maxDimension": 1024, "title": extra["displayName"],
        })

    for key, url in fankit.get("resources", {}).items():
        if key in RESOURCE_KEYS and allowed_official(url):
            tasks.append({
                "key": "resource:" + key, "url": url.replace("{width}", "384"),
                "sourceProvider": "Supercell", "sourceType": "official_fankit",
                "sourcePath": "resource:" + key, "category": "resources",
                "maxDimension": 256, "title": key,
            })

    for path in sorted({path for _, path in old_candidates}):
        tasks.append({
            "key": "legacy:" + path, "url": OLD_ROOT + urllib.parse.quote(path, safe="/"),
            "sourceProvider": OLD_REPO, "sourceType": "legacy_clash_data",
            "sourcePath": path, "category": "legacy", "maxDimension": 512,
            "title": PurePosixPath(path).stem,
        })

    if len({task["key"] for task in tasks}) != len(tasks):
        raise RuntimeError("Duplicate image task keys.")
    log(f"Downloading {len(ck_assets)} library assets, {len(official_tasks)} unique FanKit URLs, "
        f"{len(official_skin_tasks)} official game-client skin icons, "
        f"and {len({p for _, p in old_candidates})} exact legacy candidates.")

    processed: dict[str, dict] = {}
    archive_data: dict[str, bytes] = {}
    errors = []

    def do_task(task: dict):
        raw = get_bytes(task["url"])
        if task.get("expected") and digest(raw) != task["expected"]:
            raise RuntimeError(f"Source SHA-256 mismatch for {task['sourcePath']}")
        if task.get("expectedSha1") and hashlib.sha1(raw).hexdigest() != task["expectedSha1"]:
            raise RuntimeError(f"Official fingerprint SHA-1 mismatch for {task['sourcePath']}")
        image_payload = decode_official_sctx_icon(raw) if task.get("decoder") == "sctx" else raw
        packed, info = optimize(image_payload, task["maxDimension"], args.quality)
        if task.get("expectedSha1"):
            info["sourceSha1"] = task["expectedSha1"]
        checksum = digest(packed)
        info.update({
            "assetPath": f"images/{checksum}.webp", "sha256": checksum,
            "sourceProvider": task["sourceProvider"], "sourceType": task["sourceType"],
            "sourcePath": task["sourcePath"], "sourceUrl": task["url"],
            "title": task.get("title", task.get("displayName", "")),
            "assetId": task.get("assetId"),
        })
        return task["key"], packed, info

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(do_task, task): task for task in tasks}
        for count, future in enumerate(concurrent.futures.as_completed(futures), 1):
            task = futures[future]
            try:
                key, payload, info = future.result()
                processed[key] = info
                archive_data.setdefault(info["assetPath"], payload)
            except Exception as exc:
                errors.append((task["key"], str(exc)))
            if count % 100 == 0 or count == len(tasks):
                log(f"Images {count}/{len(tasks)} processed; errors={len(errors)}; unique={len(archive_data)}")

    if errors:
        raise RuntimeError(
            f"{len(errors)} images failed download/decode/hash validation:\n" +
            "\n".join(f"- {key}: {reason}" for key, reason in errors[:20])
        )

    library = []
    ck_map = {}
    for row in ck_assets:
        info = processed["ck:" + row["path"]]
        record = {
            "path": row["path"], "displayName": row["display_name"],
            "category": row["category"], "assetPath": info["assetPath"],
            "sha256": info["sha256"], "width": info["width"], "height": info["height"],
            "bytes": info["bytes"], "animated": info["animated"] or row["animated"],
            "sourceProvider": "ClashKing", "sourceType": "clashking_assets",
            "sourceUrl": CK_CDN + row["path"],
        }
        library.append(record)
        ck_map[row["path"]] = record

    # Add official client SCTX skin icons under the exact cosmetic icon.webp
    # convention consumed by the ID-based skin/scenery resolver.
    existing_library_paths = {record["path"] for record in library}
    for task in official_skin_tasks:
        info = processed[task["key"]]
        icon_path = f"skins/{slug(task['title'])}/icon.webp"
        if icon_path in existing_library_paths:
            raise RuntimeError(f"Official skin icon would duplicate an existing library path: {icon_path}")
        existing_library_paths.add(icon_path)
        library.append({
            "path": icon_path,
            "displayName": task["title"],
            "category": "skins",
            "assetPath": info["assetPath"],
            "sha256": info["sha256"],
            "width": info["width"],
            "height": info["height"],
            "bytes": info["bytes"],
            "animated": info["animated"],
            "sourceProvider": "Supercell",
            "sourceType": "official_game_client_sctx",
            "sourceUrl": task["url"],
            "sourcePath": task["sourcePath"],
            "sourceSha1": info["sourceSha1"],
            "dataId": task["dataId"],
        })

    # Add the separate scenery icon files as normal exact library assets.
    for extra in EXTRA_COSMETIC_ICONS:
        info = processed[extra["key"]]
        library.append({
            "path": extra["sourcePath"],
            "displayName": extra["displayName"],
            "category": extra["category"],
            "assetPath": info["assetPath"],
            "sha256": info["sha256"],
            "width": info["width"],
            "height": info["height"],
            "bytes": info["bytes"],
            "animated": info["animated"],
            "sourceProvider": "Clash of Clans Baselinks",
            "sourceType": "community_cosmetic_icon",
            "sourceUrl": extra["url"],
        })

    audit_by_id = {int(row["dataId"]): row for row in audit.get("items", [])}
    source_counts = {"official_fankit": 0, "clashking_assets": 0, "legacy_clash_data": 0}
    catalogue_out = {}
    missing = []

    for item in catalog:
        data_id, base, category = item["dataId"], item["base"], item["category"]
        static = static_index.get(data_id)
        group = static[0] if static else None
        row = static[1] if static else {}
        official_images = [
            image for image in audit_by_id.get(data_id, {}).get("images", [])
            if image.get("verification_status") == "VERIFIED"
        ]
        chosen = []

        def official(level, asset_type):
            matches = [
                image for image in official_images
                if image.get("level") == level and image.get("asset_type") == asset_type
                and "official:" + image.get("url", "") in processed
            ]
            if not matches:
                return False
            image = matches[0]
            info = processed["official:" + image["url"]]
            chosen.append({
                "dataId": data_id, "base": base, "category": category,
                "level": level, "assetType": asset_type, "assetPath": info["assetPath"],
                "sha256": info["sha256"], "sourceProvider": "Supercell",
                "sourceType": image["source_type"], "sourceUrl": image.get("source_url", image["url"]),
                "assetId": image.get("asset_id"), "title": image.get("title", ""),
                "verificationStatus": "VERIFIED", "width": info["width"],
                "height": info["height"], "bytes": info["bytes"],
            })
            source_counts["official_fankit"] += 1
            return True

        def community(path, level, asset_type):
            info = ck_map.get(path)
            if not info:
                return False
            chosen.append({
                "dataId": data_id, "base": base, "category": category,
                "level": level, "assetType": asset_type, "assetPath": info["assetPath"],
                "sha256": info["sha256"], "sourceProvider": "ClashKing",
                "sourceType": "clashking_assets", "sourceUrl": info["sourceUrl"],
                "sourcePath": path, "title": info["displayName"],
                "verificationStatus": "VERIFIED", "width": info["width"],
                "height": info["height"], "bytes": info["bytes"],
                "animated": info["animated"],
            })
            source_counts["clashking_assets"] += 1
            return True

        def legacy(path, level, asset_type):
            info = processed.get("legacy:" + path)
            if not info:
                return False
            chosen.append({
                "dataId": data_id, "base": base, "category": category,
                "level": level, "assetType": asset_type, "assetPath": info["assetPath"],
                "sha256": info["sha256"], "sourceProvider": OLD_REPO,
                "sourceType": "legacy_clash_data", "sourceUrl": OLD_ROOT + path,
                "sourcePath": path, "title": PurePosixPath(path).stem,
                "verificationStatus": "VERIFIED", "width": info["width"],
                "height": info["height"], "bytes": info["bytes"],
            })
            source_counts["legacy_clash_data"] += 1
            return True

        if group in LEVEL_GROUPS and static and base_matches(base, row) and item["levels"]:
            village_dir = "builder-base" if base == "builder" else "home-village"
            entity_slug = slug(str(row.get("name") or item["name"]))
            prefix = f"{group}/{village_dir}/{entity_slug}/"
            for level in item["levels"]:
                if official(level, "LEVEL_ARTWORK"):
                    continue
                if community(prefix + f"level_{level}.webp", level, "LEVEL_ARTWORK"):
                    continue
                fallback_used = False
                for old_level, old_path in old_candidates:
                    if old_level == level and old_path.startswith(
                        f"images/{'builder' if base == 'builder' else 'home'}/"
                    ) and slug(PurePosixPath(old_path).parts[-3], "-") == slug(str(row.get("name") or item["name"]), "-"):
                        if legacy(old_path, level, "LEVEL_ARTWORK"):
                            fallback_used = True
                            break
                if not fallback_used:
                    missing.append({
                        "dataId": data_id, "name": item["name"], "base": base,
                        "category": category, "level": level,
                    })

        elif group in ENTITY_GROUPS and static and (
            group not in {"troops", "heroes"} or base_matches(base, row)
        ):
            # Some data files expose true per-level art for siege machines or units.
            # Include only exact, verified levels; the resolver may use a verified
            # entity icon for levels that have no separate visual.
            for level in item["levels"]:
                official(level, "LEVEL_ARTWORK")

            if not official(None, "ENTITY_ICON"):
                entity_slug = slug(str(row.get("name") or item["name"]))
                if group == "troops":
                    candidates = [f"troops/{entity_slug}/icon.webp", f"troops/{entity_slug}/portrait.webp"]
                elif group in {"heroes", "pets"}:
                    candidates = [f"{group}/{entity_slug}/icon.webp", f"{group}/{entity_slug}/portrait.webp"]
                elif group == "equipment":
                    candidates = [f"equipment/{entity_slug}.webp"]
                elif group == "spells":
                    candidates = [f"spells/{entity_slug}.webp"]
                else:
                    candidates = [f"{group}/{entity_slug}.webp", f"{group}/{entity_slug}/icon.webp"]
                found = next((path for path in candidates if path in ck_map), None)
                if found:
                    community(found, None, "ENTITY_ICON")
                else:
                    old = next((path for _, path in old_candidates
                                if path.startswith(f"images/{'builder' if base == 'builder' else 'home'}/")
                                and path.endswith(f"/{slug(str(row.get('name') or item['name']), '-')}/icon.png")), None)
                    if not old or not legacy(old, None, "ENTITY_ICON"):
                        missing.append({
                            "dataId": data_id, "name": item["name"], "base": base,
                            "category": category, "level": None,
                        })
        elif group in LEVEL_GROUPS and static and base_matches(base, row) and not item["levels"]:
            # Single-instance facilities (e.g. helper buildings) have no upgrade
            # level in the app catalogue. Prefer explicit FanKit entity art, then
            # use that building's own level-1 render as its exact representation.
            if not official(None, "ENTITY_ICON"):
                village_dir = "builder-base" if base == "builder" else "home-village"
                entity_slug = slug(str(row.get("name") or item["name"]))
                candidate = f"{group}/{village_dir}/{entity_slug}/level_1.webp"
                if not community(candidate, None, "ENTITY_ICON"):
                    missing.append({
                        "dataId": data_id, "name": item["name"], "base": base,
                        "category": category, "level": None,
                    })
        else:
            missing.append({
                "dataId": data_id, "name": item["name"], "base": base,
                "category": category, "level": None,
            })

        catalogue_out[str(data_id)] = {
            "name": item["name"], "base": base, "category": category,
            "availability": "AVAILABLE" if chosen else "NOT_AVAILABLE",
            "verificationStatus": (
                "PARTIALLY_VERIFIED" if chosen and any(row["dataId"] == data_id for row in missing)
                else "VERIFIED" if chosen else "NOT_AVAILABLE"
            ),
            "images": chosen,
        }

    resources = {}
    for key in RESOURCE_KEYS:
        info = processed.get("resource:" + key)
        if not info:
            raise RuntimeError(f"Missing official resource icon: {key}")
        resources[key] = {
            "assetPath": info["assetPath"], "sha256": info["sha256"],
            "sourceProvider": "Supercell", "sourceType": "official_fankit",
            "sourceUrl": fankit["resources"][key], "verificationStatus": "VERIFIED",
            "width": info["width"], "height": info["height"], "bytes": info["bytes"],
        }

    # Keep the complete curated ClashKing image library, but discard official
    # and legacy candidates that were not selected by an exact catalogue match.
    used_asset_paths = {record["assetPath"] for record in library}
    for record in catalogue_out.values():
        used_asset_paths.update(image["assetPath"] for image in record["images"])
    used_asset_paths.update(record["assetPath"] for record in resources.values())
    absent_payloads = used_asset_paths - set(archive_data)
    if absent_payloads:
        raise RuntimeError(
            f"Selected artwork payloads are missing before ZIP creation: {sorted(absent_payloads)[:10]}"
        )
    downloaded_candidate_count = len(archive_data)
    archive_data = {
        path: archive_data[path]
        for path in sorted(used_asset_paths)
    }
    log(
        f"Retained {len(archive_data)} unique APK images; "
        f"discarded {downloaded_candidate_count - len(archive_data)} unselected/duplicate candidates."
    )

    ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
        for path, payload in sorted(archive_data.items()):
            if not path.startswith("images/") or ".." in PurePosixPath(path).parts:
                raise RuntimeError(f"Unsafe ZIP entry: {path}")
            archive.writestr(path, payload)
    archive_entries = {}
    with zipfile.ZipFile(ZIP_PATH, "r") as archive:
        if archive.testzip():
            raise RuntimeError("Artwork ZIP integrity test failed.")
        names = set(archive.namelist())
        for info in archive.infolist():
            if info.compress_type != zipfile.ZIP_STORED:
                raise RuntimeError(f"Artwork entry must be stored without a second compression layer: {info.filename}")
            archive.fp.seek(info.header_offset)
            local_header = archive.fp.read(30)
            if len(local_header) != 30:
                raise RuntimeError(f"Invalid local ZIP header: {info.filename}")
            filename_length, extra_length = struct.unpack_from("<HH", local_header, 26)
            data_offset = info.header_offset + 30 + filename_length + extra_length
            archive_entries[info.filename] = {
                "offset": data_offset,
                "size": info.file_size,
                "sha256": info.filename.rsplit("/", 1)[-1].removesuffix(".webp"),
            }
        for record in library:
            if record["assetPath"] not in names:
                raise RuntimeError(f"Missing library image in ZIP: {record['path']}")
        for record in catalogue_out.values():
            for image in record["images"]:
                if image["assetPath"] not in names:
                    raise RuntimeError(f"Missing catalogue image in ZIP: {image['title']}")

    bundle_bytes = ZIP_PATH.stat().st_size
    if bundle_bytes > args.max_total_mib * 1024 * 1024:
        raise RuntimeError(
            f"Optimized bundle is {bundle_bytes / 1048576:.1f} MiB, over "
            f"{args.max_total_mib} MiB; no low-quality fallback was applied."
        )

    categories = {}
    for record in library:
        categories[record["category"]] = categories.get(record["category"], 0) + 1
    missing_ids = sorted({record["dataId"] for record in missing})
    cosmetic_icon_coverage = build_cosmetic_icon_coverage(ck_static, library)
    result = {
        "schema_version": 1,
        "game_version": audit.get("game_fingerprint", {}).get("version"),
        "bundle_file": ZIP_PATH.name, "image_format": "WEBP", "quality": args.quality,
        "sources": {
            "supercell_fankit": {
                "provider": "Supercell", "document_id": audit.get("document_id"),
                "project_id": audit.get("project_id"),
                "policy": "Only source audit records marked VERIFIED are used.",
            },
            "clashking_assets": {
                "repository": "ClashKingInc/ClashKingAssets", "commit": CK_COMMIT,
                "manifest_version": ck_manifest["version"], "cdn": CK_CDN,
                "policy": "All curated manifest images are bundled and attributed.",
            },
            "legacy_clash_data": {
                "repository": OLD_REPO, "commit": OLD_COMMIT,
                "policy": "Only exact Base/category/slug/level image paths are used as a fallback.",
            },
            "community_cosmetic_icons": {
                "provider": "Clash of Clans Baselinks",
                "policy": "Only the exact icon image is included; no scenery preview, normal view, zoomed-out view, village view or thumbnail.",
                "items": [extra["url"] for extra in EXTRA_COSMETIC_ICONS],
            },
            "official_game_client_skin_icons": {
                "provider": "Supercell",
                "game_version": fingerprint.get("version"),
                "fingerprint_sha1": fingerprint_sha,
                "source": "https://game-assets.clashofclans.com/{fingerprint_sha1}/{sourcePath}",
                "decoder": "decode_official_sctx_icon.py (SCTX header/mip-map parse + ASTC decode)",
                "policy": "Only exact image/skin_icons/*.sctx assets in the pinned official game fingerprint are accepted; each raw file is SHA-1 checked before decode.",
                "items": [
                    {"dataId": task["dataId"], "name": task["title"], "sourcePath": task["sourcePath"], "sourceSha1": task["expectedSha1"]}
                    for task in official_skin_tasks
                ],
            },
        },
        "library_count": len(library), "unique_image_count": len(archive_data),
        "official_game_client_skin_icon_count": len(official_skin_tasks),
        "catalog_item_count": len(catalogue_out),
        "catalog_items_with_images": sum(bool(x["images"]) for x in catalogue_out.values()),
        "catalog_items_missing_images": len(missing_ids),
        "missing_catalog_ids": missing_ids, "missing_catalog_slots": missing,
        "source_counts": source_counts, "resources": resources,
        "cosmetic_icon_coverage": cosmetic_icon_coverage,
        "cosmetic_icon_index": {
            category: coverage["id_to_icon"]
            for category, coverage in cosmetic_icon_coverage.items()
        },
        "catalog": catalogue_out, "library": library,
        "archive_entries": archive_entries,
        "bundle_sha256": digest(ZIP_PATH.read_bytes()),
        "bundle_bytes": bundle_bytes, "bundle_mib": round(bundle_bytes / 1048576, 2),
        "unique_image_bytes": sum(map(len, archive_data.values())),
        "category_counts": categories,
    }
    MANIFEST_PATH.write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    log("Artwork bundle complete:")
    log(f"  Library records: {len(library)}")
    log(f"  Unique optimized WebP: {len(archive_data)}")
    log(f"  Catalogue items with images: {result['catalog_items_with_images']}/{len(catalogue_out)}")
    log(f"  Missing exact slots: {len(missing)} across {len(missing_ids)} item IDs")
    log(f"  Sources: {source_counts}")
    for cosmetic_category, coverage in cosmetic_icon_coverage.items():
        log(
            f"  {cosmetic_category} icon coverage: "
            f"{coverage['items_with_icon']}/{coverage['static_item_count']} "
            f"({coverage['coverage_percent']}%)"
        )
        if coverage["missing_items"]:
            log(f"    Missing {cosmetic_category} icons: {coverage['missing_items']}")
    log(f"  Bundle size: {bundle_bytes:,} bytes ({result['bundle_mib']} MiB)")
    if missing:
        log("Some item/level images remain unavailable; no wrong image or neighbouring level was substituted.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr, flush=True)
        raise
