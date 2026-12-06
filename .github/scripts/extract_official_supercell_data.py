#!/usr/bin/env python3
"""Extract technical combat fields from Supercell's official Clash of Clans asset CDN."""
from __future__ import annotations
import argparse, csv, hashlib, json, lzma, re, sys, time, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

CDN = "https://game-assets.clashofclans.com"
UA = "COC-LIO-Official-Game-Data-Audit/1.1"
FIELD_RE = re.compile(
    r"attack.?speed|alt.?attack|attack.?delay|new.?target|retarget|damage.?per.?shot|"
    r"damage.?2|^damage$|burst|cool.?down|cooldown|reload|projectile|"
    r"movement.?speed|movementoffset|combat.?activation|activation.?delay|fire.?rate|"
    r"heal.?rate|spawn.?delay|spawn.?time|hit.?count|push.?strength|push.?back|"
    r"knock.?back|life.?time|tick.?rate|attack.?interval|minimum.?range|"
    r"beam|chain|bounce|stun|slow.?down|freeze.?time|poison.?damage|splash.?radius|"
    r"target.?delay|target.?switch|charge.?time|impact.?delay|shots.?per.?burst|"
    r"velocity|damage.?delay|fixed.?travel|max.?travel|travel.?time|stop.?to.?target|"
    r"retarget.?radius|retarget.?timer|summon|attack.?count|multi.?hits|num.?multi|"
    r"speed.?mod|turn.?speed|hit.?time|deploy.?time|charging.?time|time.?between.?hits|"
    r"duration.?ms|hit.?delay|spawn.?initial|time.?between.?spawns|fade.?time|"
    r"activation.?cooldown|prepare.?speed|evolve.?time|freeze.?percent|"
    r"health.?reduction|frost.?on.?hit|target.?groups|target.?killed|"
    r"projectile.?bounces|penetrating|damage.?radius|attack.?range|trigger.?radius|"
    r"num.?spawns|spawn.?on.?attack|spawn.?when.?damaged|spawn.?delays|"
    r"attack.?percentage|cooldown.?s|time.?limit|lifetime|respawn|regeneration|"
    r"special.?abilities|ability.?attack.?count|ability.?summon|"
    r"active.?after|deactivate.?after|max.?activations|dont.?activate|"
    r"disable.?attacking|active.?on.?attack|animationactivationlength|"
    r"preferredtarget|preferedtarget|targeting.?cone|targeting.?immunity|"
    r"targetgroups|minweight|attackmultiplebuildings|randomhitposition|"
    r"randomizetarget|preferredmovementtarget|targetalwaysvalid|"
    r"customtargethit|areadamageignoreswalls|damage.?multiplier|damage.?reduction|"
    r"reflects.?damage|damagepermil|healthrecovery|heal.?on.?activation|"
    r"weapon|weaponlevel|hitspell|aoespell|characters|counts|distances|"
    r"spawnpatterns|spawndelays|frontdirection|squad.?special.?abilities|"
    r"member.?special.?abilities|specialability|modules|archetypes|"
    r"characterdatas|characterlevels|spawnamounts|activationradius|"
    r"leaptimems|leapdistance|patrolradius|stat.?type|upgradedata|spawnedtroop",
    re.I,
)
LEVEL_FIELDS = ("BuildingLevel", "VisualLevel", "TroopLevel", "Level", "WeaponLevel")

def fetch(url: str, attempts: int = 4) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    error = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=45) as res:
                return res.read()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            error = exc
            if attempt + 1 < attempts:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Download failed: {url}: {error}")

def decode(payload: bytes) -> bytes:
    data = payload
    if data.startswith(b"Sig:"):
        if len(data) <= 68:
            raise ValueError("Truncated Sig: wrapper")
        data = data[68:]
    if data.startswith(b"SCLZ"):
        try:
            import pylzham
        except ImportError as exc:
            raise RuntimeError("LZHAM asset found; pylzham is required") from exc
        dictionary_bits = int.from_bytes(data[4:5], "big")
        size = int.from_bytes(data[5:9], "little")
        return pylzham.decompress(data[9:], size, {"dict_size_log2": dictionary_bits})
    if data.startswith(b"\x28\xb5\x2f\xfd"):
        try:
            import zstandard
        except ImportError as exc:
            raise RuntimeError("Zstandard asset found; zstandard is required") from exc
        return zstandard.ZstdDecompressor().decompress(data)
    probe = data.lstrip(b"\xef\xbb\xbf\r\n \t")[:80].lower()
    if probe.startswith((b'"name"', b"name,", b'"tid"', b"tid,")):
        return data
    if len(data) > 9 and data[0] <= 224:
        stream = data[:9] + b"\x00" * 4 + data[9:]
        try:
            return lzma.decompress(stream, format=lzma.FORMAT_ALONE)
        except lzma.LZMAError:
            return lzma.decompress(data, format=lzma.FORMAT_ALONE)
    raise ValueError(f"Unknown wrapper: {data[:12]!r}")

def candidate_fields(path: str, headers: list[str]) -> list[str]:
    filename = Path(path).name.lower()
    result = []
    for field in headers:
        if not field:
            continue
        if FIELD_RE.search(field):
            result.append(field)
        elif field == "Speed" and filename in {
            "characters.csv", "heroes.csv", "pets.csv", "guardians.csv",
            "capital_characters.csv", "projectiles.csv", "capital_projectiles.csv"
        }:
            result.append(field)
    return result

def hint_for(path: str, field: str) -> str:
    filename = Path(path).name.lower()
    if field == "Speed" and filename in {"projectiles.csv", "capital_projectiles.csv"}:
        return "projectile_speed_raw; unit not assumed"
    if field == "Speed" and filename in {
        "characters.csv", "heroes.csv", "pets.csv", "guardians.csv", "capital_characters.csv"
    }:
        return "movement_speed_raw; unit not assumed"
    if field in {"AttackSpeed", "AltAttackSpeed"}:
        return "attack_interval_or_rate_raw; unit must be validated"
    if field in {"CoolDownOverride", "AltCoolDownOverride", "ActivationCooldown", "SummonCooldown"}:
        return "cooldown_raw; unit/trigger must be validated"
    if "Delay" in field or "Time" in field or field.endswith("MS"):
        return "timing_raw; preserve original unit suffix/type"
    if "Damage" in field:
        return "damage_mechanic_raw; distinguish direct/secondary/area damage"
    if "Projectile" in field:
        return "projectile reference or projectile behaviour"
    return "combat/mechanics field; inspect table context"

def parse_csv(path: str, text: str) -> dict:
    rows = list(csv.reader(text.splitlines()))
    if not rows:
        return {"file": path, "candidate_fields": [], "records": []}
    headers = [x.strip() for x in rows[0]]
    type_row = rows[1] if len(rows) > 1 else []
    types = {h: (type_row[i].strip() if i < len(type_row) else "")
             for i, h in enumerate(headers) if h}
    candidates = candidate_fields(path, headers)
    counts = Counter()
    samples = {h: [] for h in candidates}
    effective_counts = Counter()
    records = []
    name_col = next((h for h in headers if h.lower() in {"name", "buildingname", "charactername"}), None)
    level_col = next((h for h in LEVEL_FIELDS if h in headers), None)
    id_cols = [h for h in headers if h.lower() in {"tid", "id", "globalid", "dataid"}]
    current_name, current_level = "", ""
    current_ids, current_state = {}, {}

    for row_no, row in enumerate(rows[2:], 3):
        values = {headers[i]: row[i].strip() for i in range(min(len(headers), len(row))) if headers[i]}
        incoming_name = values.get(name_col, "") if name_col else ""
        incoming_ids = {k: values[k] for k in id_cols if values.get(k)}
        new_identity = bool(incoming_name and incoming_name != current_name)
        if not new_identity and incoming_ids:
            for key, value in incoming_ids.items():
                if key in current_ids and current_ids[key] != value:
                    new_identity = True
                    break
        if new_identity:
            current_name = incoming_name or current_name
            current_ids = {}
            current_state = {}
            current_level = ""
        elif incoming_name:
            current_name = incoming_name

        current_ids.update(incoming_ids)
        if level_col and values.get(level_col):
            current_level = values[level_col]

        explicit = {}
        for field in candidates:
            value = values.get(field, "")
            if value not in {"", "-", "NULL", "null"}:
                current_state[field] = value
                counts[field] += 1
                explicit[field] = value
                if len(samples[field]) < 8 and value not in samples[field]:
                    samples[field].append(value)

        # Supercell CSV continuation rows inherit blank cells from the prior
        # row within the same entity. Export effective values at each level.
        effective = {field: current_state[field] for field in candidates if field in current_state}
        for field in effective:
            effective_counts[field] += 1
        if effective:
            records.append({
                "source_row": row_no,
                "entity_name": current_name or None,
                "entity_ids": dict(current_ids),
                "level_field": level_col,
                "level": current_level or None,
                "explicit_fields": explicit,
                "values": effective,
            })

    fields = [
        {"name": h, "declared_type": types.get(h, ""),
         "classification_hint": hint_for(path, h),
         "explicit_non_empty_rows": counts[h],
         "effective_rows_after_csv_inheritance": effective_counts[h],
         "sample_values": samples[h]}
        for h in candidates if counts[h] > 0
    ]
    return {"file": path, "row_count": max(0, len(rows) - 2),
            "candidate_fields": fields, "records": records}

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fingerprint", required=True)
    ap.add_argument("--expected-version", default="", help="Fail unless fingerprint.json reports this exact game data version")
    ap.add_argument("--output-dir", default="artifacts/official-supercell-data")
    args = ap.parse_args()
    fingerprint = args.fingerprint.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{40}", fingerprint):
        ap.error("fingerprint must be 40 hexadecimal characters")

    out = Path(args.output_dir)
    raw_root, decoded_root = out / "raw", out / "decoded"
    raw_root.mkdir(parents=True, exist_ok=True)
    decoded_root.mkdir(parents=True, exist_ok=True)
    manifest_url = f"{CDN}/{fingerprint}/fingerprint.json"
    manifest_bytes = fetch(manifest_url)
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
        raise RuntimeError("Unexpected Supercell fingerprint manifest schema")
    manifest_version = str(manifest.get("version", "")).strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", manifest_version):
        raise RuntimeError(f"Invalid or missing game data version in fingerprint.json: {manifest_version!r}")
    manifest_content_hash = str(manifest.get("sha", "")).strip().lower()
    if manifest_content_hash != fingerprint:
        raise RuntimeError(
            f"Fingerprint/contentHash mismatch: URL uses {fingerprint}, manifest sha is {manifest_content_hash!r}"
        )
    expected_version = args.expected_version.strip()
    if expected_version and manifest_version != expected_version:
        raise RuntimeError(
            f"Game data version mismatch: expected {expected_version}, manifest reports {manifest_version}"
        )
    (out / "fingerprint.json").write_bytes(manifest_bytes)

    files = []
    for item in manifest["files"]:
        if not isinstance(item, dict):
            continue
        path, sha = item.get("file"), item.get("sha")
        if isinstance(path, str) and isinstance(sha, str) and path.endswith(".csv") and path.startswith(("logic/", "csv/")):
            if not re.fullmatch(r"[0-9a-fA-F]{40}", sha):
                raise ValueError(f"Invalid SHA-1 in fingerprint manifest for {path}: {sha!r}")
            rel = Path(path)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError(f"Unsafe manifest path: {path}")
            files.append((path, sha.lower()))
    if not files:
        raise RuntimeError("No logic/*.csv or csv/*.csv files in Supercell manifest")

    inventories, provenance, failures = [], [], []
    for index, (path, expected_sha1) in enumerate(sorted(files), 1):
        print(f"[{index}/{len(files)}] {path}", flush=True)
        url = f"{CDN}/{fingerprint}/{path}"
        try:
            original = fetch(url)
            sha1 = hashlib.sha1(original).hexdigest()
            sha256 = hashlib.sha256(original).hexdigest()
            if sha1 != expected_sha1:
                raise RuntimeError(f"SHA-1 mismatch: expected {expected_sha1}, got {sha1}")
            decoded = decode(original)
            text = decoded.decode("utf-8-sig")
            rel = Path(path)
            raw_path = raw_root / (str(rel) + ".bin")
            decoded_path = decoded_root / rel
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            decoded_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path.write_bytes(original)
            decoded_path.write_text(text, encoding="utf-8", newline="")
            inventories.append(parse_csv(path, text))
            provenance.append({"file": path, "url": url, "manifest_sha1": expected_sha1,
                               "downloaded_sha1": sha1, "downloaded_sha256": sha256,
                               "sha1_verified": True, "raw_bytes": len(original),
                               "decoded_bytes": len(decoded)})
        except Exception as exc:
            failure = f"{path}: {type(exc).__name__}: {exc}"
            failures.append(failure)
            print("ERROR " + failure, file=sys.stderr, flush=True)

    fields = [{"file": item["file"], **field}
              for item in inventories for field in item["candidate_fields"]]
    records = [{"file": item["file"], **record}
               for item in inventories for record in item["records"]]
    report = {
        "source": "Supercell official game asset CDN",
        "game_data_version": manifest_version,
        "fingerprint": fingerprint, "manifest_content_hash": manifest_content_hash,
        "expected_version": expected_version or None, "manifest_url": manifest_url,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "manifest_file_count": len(manifest["files"]),
        "csv_resources_selected": len(files),
        "csv_resources_verified_and_decoded": len(provenance),
        "csv_resources_failed": len(failures),
        "note": "Raw technical values preserve their original CSV field names. Empty continuation cells are inherited within their entity. Units and gameplay meaning still require validation.",
        "candidate_fields": fields, "failures": failures,
        "field_count": len(fields), "effective_combat_records": len(records),
    }
    (out / "hidden-field-inventory.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "combat-values.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "provenance.json").write_text(json.dumps({
        "source": "Supercell official game asset CDN", "game_data_version": manifest_version,
        "fingerprint": fingerprint, "manifest_content_hash": manifest_content_hash,
        "expected_version": expected_version or None,
        "manifest_url": manifest_url, "manifest_sha256": report["manifest_sha256"],
        "files": provenance, "failures": failures,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# COC-LIO — Official Supercell technical data extraction", "",
             f"- Game data version: {manifest_version}",
             f"- Fingerprint/contentHash: {fingerprint}", f"- Manifest: {manifest_url}",
             f"- Retrieved: {report['retrieved_at_utc']}",
             f"- CSV selected: {len(files)}; verified and decoded: {len(provenance)}; failed: {len(failures)}",
             f"- Non-empty candidate fields: {len(fields)}",
             f"- Effective records after CSV inheritance: {len(records)}",
             "", "> This is a raw technical field inventory. It does not assume units or claim every field is hidden from every screen.", "",
             "| CSV | Field | Type | Explicit rows | Effective rows | Meaning hint | Samples |",
             "|---|---|---|---:|---:|---|---|"]
    for field in fields:
        sample = ", ".join(map(str, field["sample_values"])).replace("|", "\\|")
        hint = field["classification_hint"].replace("|", "\\|")
        lines.append(f"| {field['file']} | {field['name']} | {field['declared_type']} | {field['explicit_non_empty_rows']} | {field['effective_rows_after_csv_inheritance']} | {hint} | {sample} |")
    if failures:
        lines.extend(["", "## Failed files", ""])
        lines.extend(f"- {x}" for x in failures)
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Done: {len(provenance)}/{len(files)} verified; {len(fields)} candidate fields; {len(records)} effective records.", flush=True)
    return 1 if failures else 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FATAL: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
