#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,hashlib,json,struct,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path,PurePosixPath
CDN="https://game-assets.clashofclans.com"
PREFIXES=("base-attachments/","attachments/")
KINDS={"raster_image","supercell_texture","scene_or_sprite","3d_model"}

def fetch(url):
    error=None
    for attempt in range(5):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"COC-LIO-Asset-Downloader/1.0"})
            with urllib.request.urlopen(req,timeout=90) as response:
                return response.read()
        except (urllib.error.URLError,TimeoutError,OSError) as exc:
            error=exc
            if attempt<4: time.sleep(min(2**attempt,15))
    raise RuntimeError(f"download failed: {url}: {error}")

def safe_path(value):
    p=PurePosixPath(value)
    if not value or "\\" in value or p.is_absolute() or p.as_posix()!=value or any(x in ("",".","..") for x in p.parts):
        raise ValueError(f"unsafe path: {value!r}")
    return value

def unpack(raw,remote,expected_path):
    if len(raw)<12: raise ValueError(f"{remote}: truncated SC attachment")
    version,offset,n=struct.unpack_from("<III",raw,0)
    if version!=1 or n<1 or offset<12+n or offset>4096 or len(raw)<offset:
        raise ValueError(f"{remote}: invalid SC attachment header")
    path=raw[12:12+n].decode("utf-8").removeprefix("source_assets:/")
    safe_path(path)
    if path!=expected_path: raise ValueError(f"{remote}: embedded path mismatch: {path} != {expected_path}")
    if any(raw[12+n:offset]): raise ValueError(f"{remote}: non-zero header padding")
    return raw[offset:],offset

def process(row,fp,raw_root):
    remote=safe_path(row["remote_path"])
    expected=row["expected_sha1"].lower()
    url=f"{CDN}/{fp}/{remote}"
    payload=fetch(url)
    actual=hashlib.sha1(payload).hexdigest()
    if actual!=expected: raise ValueError(f"{remote}: SHA-1 mismatch expected={expected} actual={actual}")
    embedded=safe_path(row["embedded_path"])
    offset=0
    if remote.startswith(PREFIXES):
        payload,offset=unpack(payload,remote,embedded)
    target=raw_root.joinpath(*PurePosixPath(embedded).parts)
    target.parent.mkdir(parents=True,exist_ok=True)
    payload_hash=hashlib.sha256(payload).hexdigest()
    duplicate=False
    if target.exists():
        previous=hashlib.sha256(target.read_bytes()).hexdigest()
        if previous==payload_hash:
            duplicate=True
        else:
            target=raw_root/"_duplicates"/remote
            target.parent.mkdir(parents=True,exist_ok=True)
    if not duplicate:
        temp=target.with_name(target.name+".part")
        temp.write_bytes(payload)
        temp.replace(target)
    return {
        "remote_path":remote,"embedded_path":embedded,"saved_path":target.relative_to(raw_root).as_posix(),
        "resource_type":row["resource_type"],"expected_sha1":expected,"verified_sha1":actual,
        "payload_sha256":payload_hash,"payload_bytes":len(payload),"wrapper_header_bytes":offset,
        "defer":row["defer"].lower()=="true","duplicate_identical":duplicate
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--fingerprint",required=True)
    p.add_argument("--asset-index",required=True)
    p.add_argument("--output-dir",default="artifacts/official-supercell-visual-assets/raw")
    p.add_argument("--workers",type=int,default=16)
    p.add_argument("--include-path",action="append",default=[],
                   help="Exact embedded asset path to include; repeatable")
    p.add_argument("--include-prefix",action="append",default=[],
                   help="Embedded asset path prefix to include; repeatable")
    p.add_argument("--include-any-path",action="append",default=[],
                   help="Exact path to include even when it is not classified as a visual asset")
    a=p.parse_args(); fp=a.fingerprint.lower()
    if len(fp)!=40 or any(c not in "0123456789abcdef" for c in fp): p.error("invalid fingerprint")
    include_paths={safe_path(value) for value in a.include_path}
    include_any_paths={safe_path(value) for value in a.include_any_path}
    include_prefixes=[]
    for value in a.include_prefix:
        prefix=value.strip()
        if not prefix or prefix.startswith("/") or "\\" in prefix or ".." in PurePosixPath(prefix).parts:
            p.error(f"unsafe include prefix: {value!r}")
        include_prefixes.append(prefix)
    rows=[]
    with Path(a.asset_index).open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            embedded=row["embedded_path"]
            if not embedded:
                continue
            selected = embedded in include_paths or embedded in include_any_paths or any(embedded.startswith(prefix) for prefix in include_prefixes)
            if (include_paths or include_prefixes or include_any_paths) and not selected:
                continue
            if row["resource_type"] not in KINDS and embedded not in include_any_paths:
                continue
            rows.append(row)
    if not rows: raise RuntimeError("no visual assets selected from the index and path filters")
    root=Path(a.output_dir); root.mkdir(parents=True,exist_ok=True)
    results=[]; failures=[]
    with ThreadPoolExecutor(max_workers=max(1,min(a.workers,48))) as pool:
        futures={pool.submit(process,row,fp,root):row for row in rows}
        for n,future in enumerate(as_completed(futures),1):
            row=futures[future]
            try: results.append(future.result())
            except Exception as exc: failures.append({"remote_path":row["remote_path"],"error":f"{type(exc).__name__}: {exc}"})
            if n%100==0: print(f"Visual resources processed: {n}/{len(rows)}; failures={len(failures)}",flush=True)
    results.sort(key=lambda x:x["embedded_path"])
    failures.sort(key=lambda x:x["remote_path"])
    columns=list(results[0].keys()) if results else []
    with (root/"download-manifest.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=columns); writer.writeheader(); writer.writerows(results)
    (root/"download-failures.json").write_text(json.dumps(failures,indent=2),encoding="utf-8")
    summary={
        "fingerprint":fp,"selected_manifest_assets":len(rows),"downloaded_and_sha1_verified":len(results),
        "failures":len(failures),"unique_embedded_files":len({x["embedded_path"] for x in results}),
        "payload_bytes":sum(x["payload_bytes"] for x in results),
        "types":{kind:sum(x["resource_type"]==kind for x in results) for kind in sorted(KINDS)},
        "deferred_downloaded":sum(x["defer"] for x in results),
        "resource_types":{kind:sum(x["resource_type"]==kind for x in results) for kind in sorted({x["resource_type"] for x in results})},
        "filters":{"include_paths":sorted(include_paths),"include_prefixes":include_prefixes,"include_any_paths":sorted(include_any_paths)},
        "retrieved_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
    }
    (root/"download-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2),flush=True)
    return 1 if failures else 0

if __name__=="__main__":
    raise SystemExit(main())
