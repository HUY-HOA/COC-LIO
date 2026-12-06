#!/usr/bin/env python3
"""Extract technical CSV fields from Supercell's official Clash of Clans asset CDN."""
from __future__ import annotations
import argparse, csv, hashlib, json, lzma, re, sys, time, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

CDN = "https://game-assets.clashofclans.com"
UA = "COC-LIO-Official-Game-Data-Audit/1.0"
CANDIDATE = re.compile(
    r"attack.?speed|alt.?attack|attack.?delay|new.?target|retarget|damage.?per.?shot|"
    r"damage.?2|damage.?delay|burst|cool.?down|cooldown|reload|projectile|"
    r"movement.?speed|combat.?activation|activation.?delay|fire.?rate|heal.?rate|"
    r"spawn.?delay|spawn.?time|hit.?count|push.?strength|push.?back|knock.?back|"
    r"life.?time|tick.?rate|attack.?interval|minimum.?range|beam|chain|bounce|"
    r"stun|slow.?down|freeze.?time|poison.?damage|splash.?radius|target.?delay|"
    r"target.?switch|charge.?time|impact.?delay|shots.?per.?burst|velocity",
    re.I,
)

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

def parse_csv(path: str, text: str) -> dict:
    rows = list(csv.reader(text.splitlines()))
    if not rows:
        return {"file": path, "candidate_fields": [], "records": []}
    headers = [x.strip() for x in rows[0]]
    type_row = rows[1] if len(rows) > 1 else []
    types = {h: (type_row[i].strip() if i < len(type_row) else "")
             for i, h in enumerate(headers) if h}
    candidates = [h for h in headers if h and CANDIDATE.search(h)]
    counts, samples, records = Counter(), {h: [] for h in candidates}, []
    name_col = next((h for h in headers if h.lower() in {"name", "buildingname", "charactername"}), None)
    level_col = next((h for h in headers if h.lower() in {"level", "visuallevel"}), None)
    id_cols = [h for h in headers if h.lower() in {"tid", "id", "globalid", "dataid"}]
    name, level, ids = "", "", {}
    for row_no, row in enumerate(rows[2:], 3):
        values = {headers[i]: row[i].strip() for i in range(min(len(headers), len(row))) if headers[i]}
        if name_col and values.get(name_col): name = values[name_col]
        if level_col and values.get(level_col): level = values[level_col]
        for col in id_cols:
            if values.get(col): ids[col] = values[col]
        found = {k: v for k, v in values.items()
                 if k in candidates and v not in {"", "-", "NULL", "null"}}
        for key, value in found.items():
            counts[key] += 1
            if len(samples[key]) < 8 and value not in samples[key]: samples[key].append(value)
        if found:
            records.append({"source_row": row_no, "entity_name": name or None,
                            "entity_ids": dict(ids), "level": level or None, "values": found})
    return {
        "file": path,
        "row_count": max(0, len(rows) - 2),
        "candidate_fields": [
            {"name": h, "declared_type": types.get(h, ""), "non_empty_rows": counts[h],
             "sample_values": samples[h]} for h in candidates
        ],
        "records": records,
    }

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fingerprint", required=True)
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
    (out / "fingerprint.json").write_bytes(manifest_bytes)

    files = []
    for item in manifest["files"]:
        if not isinstance(item, dict): continue
        path, sha = item.get("file"), item.get("sha")
        if isinstance(path, str) and isinstance(sha, str) and path.endswith(".csv") and path.startswith(("logic/", "csv/")):
            rel = Path(path)
            if rel.is_absolute() or ".." in rel.parts: raise ValueError(f"Unsafe manifest path: {path}")
            files.append((path, sha.lower()))
    if not files: raise RuntimeError("No logic/*.csv or csv/*.csv files in Supercell manifest")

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
        "fingerprint": fingerprint, "manifest_url": manifest_url,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "manifest_file_count": len(manifest["files"]),
        "csv_resources_selected": len(files),
        "csv_resources_verified_and_decoded": len(provenance),
        "csv_resources_failed": len(failures),
        "note": "Field names and values are raw game data. Unit, semantics and whether a field is hidden from every game screen require review before app integration.",
        "candidate_fields": fields, "failures": failures,
    }
    (out / "hidden-field-inventory.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "combat-values.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "provenance.json").write_text(json.dumps({
        "source": "Supercell official game asset CDN", "fingerprint": fingerprint,
        "manifest_url": manifest_url, "manifest_sha256": report["manifest_sha256"],
        "files": provenance, "failures": failures,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# COC-LIO — Official Supercell data extraction", "",
             f"- Fingerprint: {fingerprint}", f"- Manifest: {manifest_url}",
             f"- Retrieved: {report['retrieved_at_utc']}",
             f"- CSV selected: {len(files)}; verified and decoded: {len(provenance)}; failed: {len(failures)}",
             "", "> Candidate fields are a technical inventory. Verify units, meaning and UI visibility before treating them as hidden stats.", "",
             "| CSV | Field | Type | Non-empty rows | Sample values |", "|---|---|---|---:|---|"]
    for field in fields:
        sample = ", ".join(map(str, field["sample_values"])).replace("|", "\\|")
        lines.append(f"| {field['file']} | {field['name']} | {field['declared_type']} | {field['non_empty_rows']} | {sample} |")
    if failures:
        lines.extend(["", "## Failed files", ""])
        lines.extend(f"- {x}" for x in failures)
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Done: {len(provenance)}/{len(files)} verified; {len(fields)} candidate fields; {len(records)} records.", flush=True)
    return 1 if failures else 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FATAL: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
