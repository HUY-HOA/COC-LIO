#!/usr/bin/env python3
"""Verify official CoC Odin GLB samples and trace 3D particle emitters."""
from __future__ import annotations
import argparse, csv, hashlib, json, shutil, subprocess, time
from collections import Counter
from pathlib import Path

SAMPLES = (
    "sc3d/apprenticebuilder_default_geo.glb",
    "sc3d/dragonduke_default_geo.glb",
    "sc3d/mortar_rocket_01.glb",
)
ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"

def manifest_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def game_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    headers = [x.strip() for x in rows[0]]
    return [{headers[i]: (r[i].strip() if i < len(r) else "") for i in range(len(headers))} for r in rows[2:]]

def digest(path, algo="sha1"):
    h = hashlib.new(algo)
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def run(cmd, timeout=300):
    try:
        p = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout, check=False)
        return p.returncode, p.stdout[-12000:], p.stderr[-12000:]
    except Exception as e:
        return 127, "", f"{type(e).__name__}: {e}"

def validate_glb(path):
    raw = Path(path).read_bytes()
    if len(raw) < 20 or raw[:4] != b"glTF":
        raise ValueError("not a GLB v2 container")
    version, total, jlen = int.from_bytes(raw[4:8], "little"), int.from_bytes(raw[8:12], "little"), int.from_bytes(raw[12:16], "little")
    if version != 2 or total != len(raw) or raw[16:20] != b"JSON":
        raise ValueError(f"invalid GLB header (version={version}, length={total}/{len(raw)})")
    doc = json.loads(raw[20:20+jlen].decode("utf-8").rstrip("\x00 \t\r\n"))
    counts = {k: len(doc.get(k, [])) for k in ("nodes", "meshes", "materials", "skins", "animations", "images", "textures")}
    if counts["meshes"] < 1:
        raise ValueError(f"no mesh primitives in converted GLB: {counts}")
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "counts": counts, "asset": doc.get("asset", {})}

def decode_zflex(path, out):
    raw = Path(path).read_bytes()
    result = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "prefix_hex": raw[:24].hex(), "status": "UNRESOLVED"}
    try:
        import zstandard
        from flatbuffers import flexbuffers
    except Exception as e:
        return {**result, "status": "DEPENDENCY_MISSING", "error": str(e)}
    attempts = [(0, raw)] if raw.startswith(ZSTD_MAGIC) else [(i, raw[i:]) for i in range(min(33, len(raw)-3)) if raw[i:i+4] == ZSTD_MAGIC]
    if not attempts:
        attempts = [(0, raw)]
    errors = []
    for offset, data in attempts:
        try:
            payload = zstandard.ZstdDecompressor().decompress(data, max_output_size=512*1024*1024) if data.startswith(ZSTD_MAGIC) else data
            obj = flexbuffers.Loads(payload)
            def plain(v, depth=0):
                if depth > 40: return "<max-depth>"
                if isinstance(v, dict): return {str(k): plain(x, depth+1) for k,x in v.items()}
                if isinstance(v, (list,tuple)): return [plain(x, depth+1) for x in v]
                if isinstance(v, bytes): return {"bytes":len(v),"sha256":hashlib.sha256(v).hexdigest()}
                if v is None or isinstance(v,(str,int,float,bool)): return v
                return repr(v)
            normalized = plain(obj)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(normalized, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
            strings=[]; keys=Counter(); nodes=Counter()
            def walk(v,d=0):
                if d>40:return
                if isinstance(v,dict):
                    nodes["map"]+=1
                    for k,x in v.items(): keys[str(k)]+=1; walk(x,d+1)
                elif isinstance(v,(list,tuple)):
                    nodes["vector"]+=1
                    for x in v[:200000]: walk(x,d+1)
                elif isinstance(v,str): nodes["string"]+=1; strings.append(v)
                elif isinstance(v,bool): nodes["bool"]+=1
                elif isinstance(v,(int,float)): nodes["number"]+=1
                elif v is None: nodes["null"]+=1
            walk(obj)
            return {**result,"status":"DECODED_FLEXBUFFERS","compression":"zstandard" if data.startswith(ZSTD_MAGIC) else "none","zstd_offset":offset,"decoded_bytes":len(payload),"decoded_sha256":hashlib.sha256(payload).hexdigest(),"decoded_json":str(out),"root_type":type(obj).__name__,"node_counts":dict(nodes),"top_keys":keys.most_common(80),"string_count":len(strings),"string_candidates":sorted(set(strings))[:600]}
        except Exception as e: errors.append({"offset":offset,"error":f"{type(e).__name__}: {e}"})
    return {**result,"status":"DECODE_FAILED","attempts":errors}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for arg in ("raw-root","asset-index","download-manifest","particle-effects-csv","output-dir","blender-script"):
        ap.add_argument("--"+arg, required=True)
    ap.add_argument("--3d-csv", dest="three_d_csv", required=True)
    ap.add_argument("--blender", default="blender")
    a=ap.parse_args(); raw=Path(a.raw_root); out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
    index={r["embedded_path"]:r for r in manifest_csv(a.asset_index)}
    downloaded={r["embedded_path"]:r for r in manifest_csv(a.download_manifest)}
    required=SAMPLES+("data/particle_emitters_3d.zflex","csv/particle_effects_3d_logic.scindex","csv/particle_emitters_logic.scindex","csv/3d.csv","csv/3d_environment.csv","csv/particle_effects_3d.csv")
    provenance=[]
    for p in required:
        f=raw/p; ix=index.get(p); dl=downloaded.get(p)
        if not f.is_file() or not ix or not dl:
            provenance.append({"path":p,"status":"MISSING"}); continue
        actual=digest(f); expected=ix.get("expected_sha1","").lower()
        provenance.append({"path":p,"status":"VERIFIED" if actual==expected else "HASH_MISMATCH","expected_sha1":expected,"actual_sha1":actual,"bytes":f.stat().st_size})
    hashes_ok=all(x.get("status")=="VERIFIED" for x in provenance)

    three_d=game_csv(a.three_d_csv); effects=game_csv(a.particle_effects_csv)
    mortar=next((r for r in three_d if r.get("Geometry")=="sc3d/mortar_rocket_01.glb"),None)
    effect_link={"status":"NOT_FOUND"}
    if mortar:
        effect_name=mortar.get("ParticleEffect3D","")
        matches=[r for r in effects if r.get("Name")==effect_name]
        effect_link={"catalog_name":mortar.get("Name"),"global_id":mortar.get("GlobalID"),"geometry":mortar.get("Geometry"),"texture":mortar.get("Texture"),"normal_map":mortar.get("NormalMap"),"material_map":mortar.get("MaterialMap"),"particle_effect_3d":effect_name,"matching_effect_rows":matches,"status":"LINKED" if matches else "EFFECT_ROW_NOT_FOUND"}

    blender=shutil.which(a.blender); samples=[]
    for rel in SAMPLES:
        src=raw/rel; row={"source_path":rel,"status":"FAILED"}
        if not src.is_file(): row["error"]="source file missing"; samples.append(row); continue
        row["source"]={"bytes":src.stat().st_size,"sha1":digest(src)}
        rc,stdout,stderr=run(["bsx","inspect",str(src)])
        row["inspect"]={"exit_code":rc,"stdout":stdout,"stderr":stderr}
        if rc: row["error"]="bsx inspect failed"; samples.append(row); continue
        target=out/"converted"/(src.stem+".standard.glb"); target.parent.mkdir(parents=True,exist_ok=True)
        cmd=["bsx","convert",str(src),"--output",str(target),"--texture-dir",str(raw/"sc3d")]
        rc,stdout,stderr=run(cmd)
        row["convert"]={"exit_code":rc,"stdout":stdout,"stderr":stderr}
        if rc or not target.is_file(): row["error"]="bsx conversion failed"; samples.append(row); continue
        try: row["standard_glb"]=validate_glb(target)
        except Exception as e: row["error"]=str(e); samples.append(row); continue
        if blender:
            preview=out/"previews"/(src.stem+".png"); preview.parent.mkdir(parents=True,exist_ok=True)
            cmd=[blender,"--background","--factory-startup","--python",a.blender_script,"--","--input",str(target),"--output",str(preview)]
            rr,ro,re=run(cmd)
            row["render"]={"exit_code":rr,"stdout":ro,"stderr":re,"status":"RENDERED" if rr==0 and preview.exists() and preview.stat().st_size>1024 else "FAILED"}
            if row["render"]["status"]=="RENDERED": row["render"].update(path=str(preview),bytes=preview.stat().st_size,sha256=digest(preview,"sha256"))
        row["status"]="CONVERTED" if not blender else ("RENDERED" if row.get("render",{}).get("status")=="RENDERED" else "CONVERTED_RENDER_FAILED")
        samples.append(row)

    zflex=decode_zflex(raw/"data/particle_emitters_3d.zflex",out/"emitters"/"particle_emitters_3d.json") if (raw/"data/particle_emitters_3d.zflex").is_file() else {"status":"MISSING"}
    if zflex.get("status")=="DECODED_FLEXBUFFERS" and effect_link.get("matching_effect_rows"):
        names={r.get("Emitter") for r in effect_link["matching_effect_rows"] if r.get("Emitter")}
        zflex["mortar_emitter_names"]=sorted(names)
        zflex["mortar_emitter_names_found_in_payload"]=sorted(names & set(zflex.get("string_candidates",[])))

    converted=sum(x.get("status") in ("CONVERTED","RENDERED","CONVERTED_RENDER_FAILED") for x in samples)
    rendered=sum(x.get("status")=="RENDERED" for x in samples)
    report={"schema_version":1,"source":"Supercell official Clash of Clans CDN","generated_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"game_data_version":"19.32.5","fingerprint":"0f8af5ebc59dc7b88f884643c1fb8b57928113d6","decoder":{"name":"bsx","source":"https://github.com/edwardchamblee/brawl-graphics","commit":"4adf779991e8cc0faca8e680b3251c1e1f674411","license":"GPL-3.0-or-later","usage":"Pinned external CI audit tool only; not copied into COC-LIO or bundled into APK."},"provenance":provenance,"all_required_source_hashes_verified":hashes_ok,"mortar_projectile_effect_link":effect_link,"particle_emitters_3d_zflex":zflex,"sample_models":samples,"summary":{"sample_count":len(samples),"converted_count":converted,"rendered_count":rendered,"hash_verified_count":sum(x.get("status")=="VERIFIED" for x in provenance),"zflex_status":zflex.get("status"),"mortar_effect_link_status":effect_link.get("status")},"limitations":["Third-party Odin decoder support must be validated for each CoC asset family.","A converted model does not prove pixel-perfect in-game material or lighting equivalence.","The particle CSV records effect attachment/configuration; complete simulation still needs emitter/runtime interpretation."]}
    conversions_ok = hashes_ok and converted == len(samples)
    all_previews_ok = rendered == len(samples) and blender is not None
    report["conversion_status"] = "VERIFIED" if conversions_ok else "PARTIAL"
    report["preview_status"] = "VERIFIED" if all_previews_ok else "NOT_VERIFIED"
    report["status"] = "VERIFIED" if conversions_ok and all_previews_ok and zflex.get("status") == "DECODED_FLEXBUFFERS" and effect_link.get("status") == "LINKED" else "PARTIAL"
    report_path=out/"official-odin-3d-audit.json"; report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "report":str(report_path),"status":report["status"],"conversion_status":report["conversion_status"],
        "preview_status":report["preview_status"],"summary":report["summary"],"effect_link":effect_link,
        "zflex_diagnostics": {k:zflex.get(k) for k in ("status","compression","zstd_offset","root_type","node_counts","top_keys","string_count","mortar_emitter_names","mortar_emitter_names_found_in_payload","attempts")},
        "samples":[{"path":x["source_path"],"status":x["status"],"counts":x.get("standard_glb",{}).get("counts"),"render":x.get("render",{}).get("status"),"render_error":x.get("render",{}).get("stderr","")[-1800:]} for x in samples]
    },ensure_ascii=False,indent=2))
    # Conversion and provenance are required. Preview rendering is diagnostic and can be retried independently.
    return 0 if conversions_ok and effect_link.get("status") == "LINKED" else 1

if __name__=="__main__": raise SystemExit(main())
