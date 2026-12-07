#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,hashlib,json,re,struct,time,urllib.request,urllib.error
from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath
CDN="https://game-assets.clashofclans.com"
PREFIXES=("base-attachments/","attachments/")

def fetch(url,n=None):
    headers={"User-Agent":"COC-LIO-Asset-Indexer/1.0"}
    if n: headers["Range"]=f"bytes=0-{n-1}"
    last=None
    for attempt in range(4):
        try:
            req=urllib.request.Request(url,headers=headers)
            with urllib.request.urlopen(req,timeout=35) as response:
                return response.read(n) if n else response.read()
        except (urllib.error.URLError,TimeoutError,OSError) as exc:
            last=exc
            if attempt<3: time.sleep(2**attempt)
    raise RuntimeError(f"download failed: {url}: {last}")

def safe_path(value):
    path=PurePosixPath(value)
    if (not value or "\\" in value or path.is_absolute() or path.as_posix()!=value
        or any(part in ("",".","..") for part in path.parts)):
        raise ValueError(f"unsafe embedded path: {value!r}")
    return value

def parse_header(data,label):
    if len(data)<12: raise ValueError(f"{label}: short attachment header")
    version,offset,path_len=struct.unpack_from("<III",data,0)
    if version!=1 or path_len<1 or offset<12+path_len or offset>4096:
        raise ValueError(f"{label}: invalid attachment header")
    if len(data)<offset: raise EOFError(offset)
    inner=data[12:12+path_len].decode("utf-8").removeprefix("source_assets:/")
    safe_path(inner)
    if any(data[12+path_len:offset]): raise ValueError(f"{label}: non-zero header padding")
    return inner,offset

def inspect(fp,item):
    remote=item["file"]; url=f"{CDN}/{fp}/{remote}"
    data=fetch(url,512)
    try: inner,offset=parse_header(data,remote)
    except EOFError as needed:
        data=fetch(url,int(needed.args[0]))
        inner,offset=parse_header(data,remote)
    return remote,inner,offset

def classify(path):
    ext=PurePosixPath(path).suffix.lower()
    return {
        ".png":"raster_image",".jpg":"raster_image",".jpeg":"raster_image",".webp":"raster_image",
        ".sctx":"supercell_texture",".sc":"scene_or_sprite",".swf":"scene_or_sprite",
        ".glb":"3d_model",".gltf":"3d_model",".ogg":"audio",".mp3":"audio",".mp4":"video",
        ".csv":"configuration",".json":"metadata",".scindex":"metadata",".scdb":"metadata",
        ".ttf":"font",".otf":"font"
    }.get(ext,"other")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--fingerprint",required=True)
    parser.add_argument("--manifest-file",default="")
    parser.add_argument("--output-dir",default="artifacts/official-supercell-asset-index")
    parser.add_argument("--workers",type=int,default=24)
    args=parser.parse_args()
    fp=args.fingerprint.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{40}",fp): parser.error("fingerprint must be 40 hex characters")
    raw=Path(args.manifest_file).read_bytes() if args.manifest_file else fetch(f"{CDN}/{fp}/fingerprint.json")
    manifest=json.loads(raw.decode("utf-8"))
    entries=manifest.get("files")
    if not isinstance(entries,list) or str(manifest.get("sha","")).lower()!=fp:
        raise ValueError("fingerprint manifest schema/hash mismatch")
    attachments=[item for item in entries if isinstance(item,dict)
        and isinstance(item.get("file"),str) and item["file"].startswith(PREFIXES)
        and item["file"].endswith(".scattachment")]
    resolved={}; failures=[]
    with ThreadPoolExecutor(max_workers=max(1,min(args.workers,64))) as pool:
        futures={pool.submit(inspect,fp,item):item for item in attachments}
        for count,future in enumerate(as_completed(futures),1):
            item=futures[future]
            try:
                remote,inner,offset=future.result()
                resolved[remote]={"path":inner,"offset":offset}
            except Exception as exc:
                failures.append({"file":item["file"],"error":f"{type(exc).__name__}: {exc}"})
            if count%250==0: print(f"Attachment headers inspected: {count}/{len(attachments)}",flush=True)
    rows=[]; seen={}; duplicates=[]
    for item in entries:
        if not isinstance(item,dict) or not isinstance(item.get("file"),str): continue
        remote=safe_path(item["file"]); sha=str(item.get("sha","")).lower()
        if not re.fullmatch(r"[0-9a-f]{40}",sha):
            failures.append({"file":remote,"error":"invalid SHA-1"}); continue
        attachment=resolved.get(remote)
        inner=attachment["path"] if attachment else ("" if remote.startswith(PREFIXES) else remote)
        ext=PurePosixPath(inner).suffix.lower() if inner else ""
        rows.append({
            "remote_path":remote,"expected_sha1":sha,"defer":bool(item.get("defer",False)),
            "embedded_path":inner,"resource_type":classify(inner or remote),
            "embedded_extension":ext,"payload_offset":attachment["offset"] if attachment else "",
            "header_checked":bool(attachment)
        })
        if inner:
            if inner in seen: duplicates.append({"path":inner,"first":seen[inner],"also":remote})
            else: seen[inner]=remote
    output=Path(args.output_dir); output.mkdir(parents=True,exist_ok=True)
    columns=["remote_path","expected_sha1","defer","embedded_path","resource_type",
        "embedded_extension","payload_offset","header_checked"]
    with (output/"asset-index.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=columns); writer.writeheader(); writer.writerows(rows)
    types=Counter(row["resource_type"] for row in rows)
    extensions=Counter(row["embedded_extension"] or "(unresolved)" for row in rows)
    summary={
        "source":"Supercell official Clash of Clans CDN","game_data_version":manifest.get("version"),
        "fingerprint":fp,"manifest_sha256":hashlib.sha256(raw).hexdigest(),
        "manifest_entries":len(entries),"indexed_entries":len(rows),"attachment_entries":len(attachments),
        "attachment_headers_checked":len(resolved),"attachment_header_failures":len(failures),
        "duplicate_embedded_paths":len(duplicates),
        "deferred_entries":sum(bool(x.get("defer")) for x in entries if isinstance(x,dict)),
        "resource_type_counts":dict(sorted(types.items())),
        "embedded_extension_counts":dict(sorted(extensions.items())),
        "retrieved_at_utc":datetime.now(timezone.utc).isoformat(),
        "note":"Index only; asset payloads are not downloaded or decoded in this step."
    }
    (output/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    (output/"attachment-failures.json").write_text(json.dumps(failures,ensure_ascii=False,indent=2),encoding="utf-8")
    (output/"duplicate-paths.json").write_text(json.dumps(duplicates,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return 1 if failures else 0

if __name__=="__main__":
    raise SystemExit(main())
