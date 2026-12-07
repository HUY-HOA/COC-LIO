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
    "sc3d/merged_archer_scattershot_projectile_lvl1.glb",
    "sc3d/archerqueen_default_geo.glb",
    "sc3d/barbking_default_geo.glb",
    "sc3d/rig_gw_default_26_ig.glb",
    "sc3d/royalchampion_default_geo.glb",
    "sc3d/princeminion_default_geo.glb",
)
SAMPLE_TEXTURES = {
    "sc3d/apprenticebuilder_default_geo.glb": (
        "sc3d/apprenticebuilder_default_a.sctx",
        "sc3d/apprenticebuilder_default_m.sctx",
        "sc3d/apprenticebuilder_default_n.sctx",
    ),
    "sc3d/dragonduke_default_geo.glb": (
        "sc3d/dragonduke_default_a.sctx",
        "sc3d/dragonduke_default_m.sctx",
        "sc3d/dragonduke_default_n.sctx",
    ),
    "sc3d/mortar_rocket_01.glb": (
        "sc3d/mortar_rocket_01_tex.sctx",
        "sc3d/mortar_rocket_01_normal.sctx",
        "sc3d/mortar_rocket_01_material.sctx",
    ),
    "sc3d/merged_archer_scattershot_projectile_lvl1.glb": (
        "sc3d/merged_archer_scattershot_projectile_lvl1_tex.sctx",
        "sc3d/merged_archer_scattershot_projectile_lvl1_normal.sctx",
        "sc3d/merged_archer_scattershot_projectile_lvl1_material.sctx",
    ),
    "sc3d/archerqueen_default_geo.glb": (
        "sc3d/archerqueen_default_a.sctx",
        "sc3d/archerqueen_default_m.sctx",
        "sc3d/archerqueen_default_n.sctx",
    ),
    "sc3d/barbking_default_geo.glb": (
        "sc3d/barbking_default2_01.sctx",
        "sc3d/barbking_default2_01_material.sctx",
        "sc3d/barbking_default2_01_normal.sctx",
    ),
    "sc3d/rig_gw_default_26_ig.glb": (
        "sc3d/tex_gw_default_26_ig_d.sctx",
        "sc3d/tex_gw_default_26_ig_n.sctx",
        "sc3d/tex_gw_default_26_ig_m.sctx",
        "sc3d/tex_gw_default_26_ig_e.sctx",
    ),
    "sc3d/royalchampion_default_geo.glb": (
        "sc3d/royalchampion_default_a.sctx",
        "sc3d/royalchampion_default_m.sctx",
        "sc3d/royalchampion_default_n.sctx",
    ),
    "sc3d/princeminion_default_geo.glb": (
        "sc3d/princeminion_default_a.sctx",
        "sc3d/princeminion_default_e.sctx",
        "sc3d/princeminion_default_m.sctx",
        "sc3d/princeminion_default_n.sctx",
    ),
}

SAMPLE_ANIMATIONS = {
    "sc3d/apprenticebuilder_default_geo.glb": (
        "sc3d/apprenticebuilder_default_idle1.glb",
        "sc3d/apprenticebuilder_default_work1.glb",
    ),
    "sc3d/dragonduke_default_geo.glb": (
        "sc3d/dragonduke_default_idle1.glb",
        "sc3d/dragonduke_default_attack1.glb",
    ),
    "sc3d/archerqueen_default_geo.glb": (
        "sc3d/archerqueen_default_idle1.glb",
        "sc3d/archerqueen_default_attack1.glb",
    ),
    "sc3d/barbking_default_geo.glb": (
        "sc3d/barbking_default_idle1.glb",
        "sc3d/barbking_default_attack1.glb",
    ),
    "sc3d/rig_gw_default_26_ig.glb": (
        "sc3d/anm_gw_default_26_ig_idle1.glb",
        "sc3d/anm_gw_default_26_ig_attack1.glb",
        "sc3d/anm_gw_default_26_ig_fly_idle1.glb",
        "sc3d/anm_gw_default_26_ig_fly_attack1.glb",
    ),
    "sc3d/royalchampion_default_geo.glb": (
        "sc3d/royalchampion_default_idle1.glb",
        "sc3d/royalchampion_default_attack1.glb",
    ),
    "sc3d/princeminion_default_geo.glb": (
        "sc3d/princeminion_default_idle1.glb",
        "sc3d/princeminion_default_attack1.glb",
    ),
}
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
    ap.add_argument("--skin-visual-manifest", required=True)
    a=ap.parse_args(); raw=Path(a.raw_root); out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
    skin_manifest=json.loads(Path(a.skin_visual_manifest).read_text(encoding="utf-8"))
    skin_entries=skin_manifest.get("skins", [])
    skins_by_geometry={}
    for skin in skin_entries:
        media_refs = skin.get("asset_references", [])
        geometry = skin.get("geometry") or next(
            (item.get("path") for item in media_refs if item.get("role") == "geometry"),
            None,
        )
        if skin.get("is_default_skin") is True and geometry:
            normalized_skin = dict(skin)
            normalized_skin["geometry"] = geometry
            skins_by_geometry.setdefault(geometry, []).append(normalized_skin)
    sample_skin_ids={
        "sc3d/apprenticebuilder_default_geo.glb": "52000140",
        "sc3d/dragonduke_default_geo.glb": "52000342",
        "sc3d/archerqueen_default_geo.glb": "52000002",
        "sc3d/barbking_default_geo.glb": "52000000",
        "sc3d/rig_gw_default_26_ig.glb": "52000003",
        "sc3d/royalchampion_default_geo.glb": "52000028",
        "sc3d/princeminion_default_geo.glb": "52000250",
    }
    for geometry, skin_id in sample_skin_ids.items():
        candidates=skins_by_geometry.get(geometry, [])
        selected=next((x for x in candidates if str(x.get("global_id")) == skin_id), None)
        if selected is None:
            raise RuntimeError(f"Official skins.csv does not confirm default skin {skin_id} for {geometry}")
        referenced={x.get("path") for x in selected.get("asset_references", [])}
        if not set(SAMPLE_TEXTURES[geometry]).issubset(referenced):
            raise RuntimeError(f"Sample texture list is not an exact subset of official skins.csv for {geometry}")
        animation_paths={
            x.get("scw_path")
            for group in selected.get("animation_groups", [])
            for x in group.get("clips", [])
        }
        if not set(SAMPLE_ANIMATIONS.get(geometry, ())).issubset(animation_paths):
            raise RuntimeError(f"Sample animation clips are not referenced by official skins.csv for {geometry}")
    index={r["embedded_path"]:r for r in manifest_csv(a.asset_index)}
    downloaded={r["embedded_path"]:r for r in manifest_csv(a.download_manifest)}
    animation_paths=tuple(path for paths in SAMPLE_ANIMATIONS.values() for path in paths)
    texture_paths = tuple(path for paths in SAMPLE_TEXTURES.values() for path in paths)
    required=tuple(dict.fromkeys(SAMPLES+animation_paths+texture_paths+("data/particle_emitters_3d.zflex","csv/particle_effects_3d_logic.scindex","csv/particle_emitters_logic.scindex","csv/3d.csv","csv/3d_environment.csv","csv/particle_effects_3d.csv","sc/buildings_cc.sc","sc/vfx_env.sc")))
    provenance=[]
    for p in required:
        f=raw/p; ix=index.get(p); dl=downloaded.get(p)
        if not f.is_file() or not ix or not dl:
            provenance.append({"path":p,"status":"MISSING"}); continue
        expected=str(ix.get("expected_sha1","")).lower()
        downloaded_expected=str(dl.get("expected_sha1","")).lower()
        downloaded_verified=str(dl.get("verified_sha1","")).lower()
        payload_sha256=hashlib.sha256(f.read_bytes()).hexdigest()
        expected_payload_sha256=str(dl.get("payload_sha256","")).lower()
        wrapper_header_bytes=int(dl.get("wrapper_header_bytes") or 0)
        remote_hash_ok=bool(expected and expected==downloaded_expected==downloaded_verified)
        payload_hash_ok=bool(expected_payload_sha256 and payload_sha256==expected_payload_sha256)
        unwrapped_sha1=digest(f) if wrapper_header_bytes==0 else None
        unwrapped_hash_ok=(unwrapped_sha1==expected) if wrapper_header_bytes==0 else True
        verified=remote_hash_ok and payload_hash_ok and unwrapped_hash_ok
        provenance.append({
            "path":p,"status":"VERIFIED" if verified else "HASH_OR_PROVENANCE_MISMATCH",
            "expected_remote_sha1":expected,"downloaded_expected_sha1":downloaded_expected,
            "downloaded_verified_sha1":downloaded_verified,"remote_sha1_verified_by_downloader":remote_hash_ok,
            "wrapper_header_bytes_removed":wrapper_header_bytes,
            "payload_sha256":payload_sha256,"expected_payload_sha256":expected_payload_sha256,
            "payload_sha256_verified":payload_hash_ok,"unwrapped_payload_sha1":unwrapped_sha1,
            "bytes":f.stat().st_size
        })
    hashes_ok=all(x.get("status")=="VERIFIED" for x in provenance)

    three_d=game_csv(a.three_d_csv); effects=game_csv(a.particle_effects_csv)
    target_catalog_rows = [
        r for r in three_d
        if "mortar rocket" in r.get("Name", "").casefold()
        or "firecracker tower projectile" in r.get("Name", "").casefold()
    ]
    effect_links=[]
    for catalog in target_catalog_rows:
        effect_name=catalog.get("ParticleEffect3D","")
        matches=[r for r in effects if r.get("Name")==effect_name]
        effect_links.append({
            "catalog_name":catalog.get("Name"),"global_id":catalog.get("GlobalID"),
            "geometry":catalog.get("Geometry"),"texture":catalog.get("Texture"),
            "normal_map":catalog.get("NormalMap"),"material_map":catalog.get("MaterialMap"),
            "particle_effect_3d":effect_name,"matching_effect_rows":matches,
            "status":"LINKED" if matches else "EFFECT_ROW_NOT_FOUND"
        })
    effect_link=next((x for x in effect_links if x.get("catalog_name")=="Mortar Rocket"),{"status":"NOT_FOUND"})

    blender=shutil.which(a.blender); samples=[]
    for rel in SAMPLES:
        src=raw/rel; row={"source_path":rel,"status":"FAILED"}
        if not src.is_file(): row["error"]="source file missing"; samples.append(row); continue
        row["source"]={"bytes":src.stat().st_size,"sha1":digest(src)}
        rc,stdout,stderr=run(["bsx","inspect",str(src)])
        row["inspect"]={"exit_code":rc,"stdout":stdout,"stderr":stderr}
        if rc: row["error"]="bsx inspect failed"; samples.append(row); continue
        target=out/"converted"/(src.stem+".standard.glb"); target.parent.mkdir(parents=True,exist_ok=True)
        animation_sources=[]
        animation_failure=None
        for anim_rel in SAMPLE_ANIMATIONS.get(rel, ()):
            anim_path=raw/anim_rel
            if not anim_path.is_file():
                animation_failure=f"animation source missing: {anim_rel}"
                break
            inspect_rc,inspect_out,inspect_err=run(["bsx","inspect",str(anim_path)])
            animation_sources.append({
                "path":anim_rel,"sha1":digest(anim_path),"bytes":anim_path.stat().st_size,
                "inspect_exit_code":inspect_rc,"inspect_stdout":inspect_out,"inspect_stderr":inspect_err
            })
            if inspect_rc:
                animation_failure=f"animation inspect failed: {anim_rel}"
                break
        row["animation_sources"]=animation_sources
        if animation_failure:
            row["error"]=animation_failure
            samples.append(row)
            continue
        cmd=["bsx","convert",str(src),"--output",str(target),"--texture-dir",str(raw/"sc3d")]
        for anim_rel in SAMPLE_ANIMATIONS.get(rel, ()):
            cmd.extend(["--anim",str(raw/anim_rel)])
        rc,stdout,stderr=run(cmd)
        row["convert"]={"exit_code":rc,"stdout":stdout,"stderr":stderr,"animation_count_expected":len(SAMPLE_ANIMATIONS.get(rel, ()))}
        if rc or not target.is_file(): row["error"]="bsx conversion failed"; samples.append(row); continue
        try:
            row["standard_glb"]=validate_glb(target)
            expected_textures = SAMPLE_TEXTURES.get(rel, ())
            row["standard_glb"]["expected_external_texture_sources"] = list(expected_textures)
            image_count = row["standard_glb"]["counts"]["images"]
            texture_count = row["standard_glb"]["counts"]["textures"]
            if expected_textures and (image_count < 1 or texture_count < 1):
                raise ValueError(
                    f"converted GLB has no embedded image/texture despite {len(expected_textures)} "
                    f"verified official SCTX sources for {rel}"
                )
            converted_animation_count=row["standard_glb"]["counts"]["animations"]
            row["standard_glb"]["animation_sources"]=animation_sources
            row["standard_glb"]["animation_count_expected"]=len(SAMPLE_ANIMATIONS.get(rel, ()))
            row["standard_glb"]["animation_clips_verified"]=converted_animation_count >= len(SAMPLE_ANIMATIONS.get(rel, ()))
            if not row["standard_glb"]["animation_clips_verified"]:
                raise ValueError(f"converted {converted_animation_count} animations but expected at least {len(SAMPLE_ANIMATIONS.get(rel, ()))}")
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
    emitter_definitions={}
    emitter_json_path=out/"emitters"/"particle_emitters_3d.json"
    emitter_payload={}
    if zflex.get("status")=="DECODED_FLEXBUFFERS" and emitter_json_path.is_file():
        emitter_payload=json.loads(emitter_json_path.read_text(encoding="utf-8"))
    for link in effect_links:
        for effect_row in link.get("matching_effect_rows",[]):
            emitter_name=effect_row.get("Emitter","")
            definition=emitter_payload.get(emitter_name) if emitter_name else None
            if emitter_name:
                emitter_definitions[emitter_name]={
                    "found_as_flexbuffers_root_key": isinstance(definition,dict),
                    "emitterDataVersion":definition.get("emitterDataVersion") if isinstance(definition,dict) else None,
                    "emitter":definition.get("emitter") if isinstance(definition,dict) else None,
                    "render":definition.get("render") if isinstance(definition,dict) else None,
                    "movieclip":definition.get("movieclip") if isinstance(definition,dict) else None,
                }
    if effect_link.get("matching_effect_rows"):
        names={r.get("Emitter") for r in effect_link["matching_effect_rows"] if r.get("Emitter")}
        zflex["mortar_emitter_names"]=sorted(names)
        zflex["mortar_emitter_names_found_in_payload_root_keys"]=sorted(names & set(emitter_payload.keys()))
    swf_references=[]
    for emitter_name,definition in emitter_definitions.items():
        for movie in definition.get("movieclip") or []:
            swf=movie.get("swf","")
            swf_path=raw/swf if swf else None
            swf_references.append({
                "emitter":emitter_name,"movieclip":movie.get("name"),"swf":swf,
                "source_available":bool(swf_path and swf_path.is_file()),
                "source_sha1":digest(swf_path) if swf_path and swf_path.is_file() else None
            })
    (out/"emitters"/"emitter-detail-audit.json").write_text(
        json.dumps({"effect_links":effect_links,"emitter_definitions":emitter_definitions,"movieclip_swf_references":swf_references},ensure_ascii=False,indent=2)+"\n",
        encoding="utf-8"
    )

    converted=sum(x.get("status") in ("CONVERTED","RENDERED","CONVERTED_RENDER_FAILED") for x in samples)
    rendered=sum(x.get("status")=="RENDERED" for x in samples)
    all_links_ok=bool(effect_links) and all(x.get("status")=="LINKED" for x in effect_links)
    all_emitters_found=bool(emitter_definitions) and all(x.get("found_as_flexbuffers_root_key") for x in emitter_definitions.values())
    swf_sources_ok=bool(swf_references) and all(x.get("source_available") for x in swf_references)
    report={"schema_version":1,"source":"Supercell official Clash of Clans CDN","generated_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"game_data_version":"19.32.5","fingerprint":"0f8af5ebc59dc7b88f884643c1fb8b57928113d6","decoder":{"name":"bsx","source":"https://github.com/edwardchamblee/brawl-graphics","commit":"4adf779991e8cc0faca8e680b3251c1e1f674411","license":"GPL-3.0-or-later","usage":"Pinned external CI audit tool only; not copied into COC-LIO or bundled into APK."},"provenance":provenance,"all_required_source_hashes_verified":hashes_ok,"projectile_effect_links":effect_links,"mortar_projectile_effect_link":effect_link,"particle_emitters_3d_zflex":zflex,"emitter_definitions":emitter_definitions,"movieclip_swf_references":swf_references,"sample_models":samples,"summary":{"sample_count":len(samples),"converted_count":converted,"rendered_count":rendered,"models_with_external_animation_clips":sum(bool(x.get("animation_sources")) and x.get("standard_glb",{}).get("animation_clips_verified") for x in samples),"external_animation_clip_count":sum(len(x.get("animation_sources",[])) for x in samples),"hash_verified_count":sum(x.get("status")=="VERIFIED" for x in provenance),"zflex_status":zflex.get("status"),"projectile_effect_links_ok":all_links_ok,"emitter_definitions_found":all_emitters_found,"movieclip_sources_available":swf_sources_ok},"limitations":["Third-party Odin decoder support must be validated for each CoC asset family.","A converted model does not prove pixel-perfect in-game material or lighting equivalence to the live client.","Particle emitter configuration is decoded from the official FlexBuffers payload; complete playback simulation still depends on the referenced SWF movieclip assets and the game runtime."]}
    conversions_ok = hashes_ok and converted == len(samples)
    all_previews_ok = rendered == len(samples) and blender is not None
    expected_animation_samples = [
        sample for sample in samples if SAMPLE_ANIMATIONS.get(sample.get("source_path"), ())
    ]
    animation_coverage_ok = bool(expected_animation_samples) and all(
        sample.get("standard_glb", {}).get("animation_clips_verified") is True
        and len(sample.get("animation_sources", [])) == len(SAMPLE_ANIMATIONS.get(sample.get("source_path"), ()))
        for sample in expected_animation_samples
    )
    report["conversion_status"] = "VERIFIED" if conversions_ok else "PARTIAL"
    report["preview_status"] = "VERIFIED" if all_previews_ok else "NOT_VERIFIED"
    report["animation_clip_status"] = "VERIFIED" if animation_coverage_ok else "PARTIAL"
    report["emitter_payload_status"] = "VERIFIED" if zflex.get("status")=="DECODED_FLEXBUFFERS" and all_emitters_found else "PARTIAL"
    report["movieclip_source_status"] = "VERIFIED" if swf_sources_ok else "PARTIAL"
    # Overall status remains partial until live-client visual comparison and runtime playback verification.
    report["status"] = "PARTIAL" if not (
        conversions_ok
        and all_previews_ok
        and animation_coverage_ok
        and zflex.get("status")=="DECODED_FLEXBUFFERS"
        and all_links_ok
        and all_emitters_found
        and swf_sources_ok
    ) else "RENDERED_SAMPLES_NOT_GAME_MATCHED"
    report_path=out/"official-odin-3d-audit.json"; report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "report":str(report_path),"status":report["status"],"conversion_status":report["conversion_status"],
        "preview_status":report["preview_status"],"animation_clip_status":report["animation_clip_status"],
        "summary":report["summary"],"effect_links":effect_links,
        "emitter_definitions": {k:{"found":v.get("found_as_flexbuffers_root_key"),"emitter":v.get("emitter"),"render":v.get("render"),"movieclip":v.get("movieclip")} for k,v in emitter_definitions.items()},
        "movieclip_swf_references":swf_references,
        "samples":[{"path":x["source_path"],"status":x["status"],"counts":x.get("standard_glb",{}).get("counts"),"render":x.get("render",{}).get("status"),"render_error":x.get("render",{}).get("stderr","")[-1800:]} for x in samples]
    },ensure_ascii=False,indent=2))
    # Require valid source provenance, all model conversions, real preview renders,
    # expected external animation clips, emitter resolution and exact SWF dependencies.
    return 0 if (
        conversions_ok
        and all_previews_ok
        and animation_coverage_ok
        and all_links_ok
        and all_emitters_found
        and swf_sources_ok
    ) else 1

if __name__=="__main__": raise SystemExit(main())
