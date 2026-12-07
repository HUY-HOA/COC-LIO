# COC-LIO — Official 3D, texture and animation audit

**Snapshot:** Supercell Clash of Clans CDN 19.32.5  
**Fingerprint SHA-1:** `0f8af5ebc59dc7b88f884643c1fb8b57928113d6`  
**Audit pipeline:** `.github/workflows/index-official-supercell-assets.yml`  
**Purpose:** Exact source mapping, source-hash verification, controlled GLB conversion and reference rendering. This is not a claim that the Android app simulates the full game renderer.

## 1. Official fingerprint inventory

The pinned fingerprint contains 10,899 manifest entries. The asset index resolves 10,899 entries and inspects all 5,004 `.scattachment` headers; the previous completed index run reported zero attachment-header failures.

| Resource | Count |
|---|---:|
| GLB 3D models | 3,759 |
| SCTX textures | 2,383 |
| SC scene/sprite resources | 804 |
| CSV configuration tables | 144 |
| JSON metadata | 169 |
| PNG images | 83 |
| Other indexed types | Remainder of the 10,899-entry manifest |

GLB filenames are grouped by naming heuristics (geometry, LOD, rig, animation/state and projectile). These are inventory classifications, not a semantic verification of every file.

## 2. Full official skin-to-asset mapping

The manifest builder consumes Supercell's `logic/skins.csv` and `csv/animations.csv`, then joins every referenced path against the complete CDN fingerprint and the sample download manifest.

The completed source inventory reported:

| Measure | Count |
|---|---:|
| Skin records | 449 |
| Default skins | 49 |
| Skin model/texture/icon references | 1,811 |
| Unique skin media paths | 1,712 |
| Animation group references | 401 |
| Animation clip references | 3,824 |
| Unique animation clip paths | 2,795 |
| Unique skin + animation asset paths | 4,507 |
| Referenced paths absent from the fingerprint | 0 |
| Skin animation groups not found in animations.csv | 0 |

The sample download stage reported 96 of those 4,507 unique paths downloaded and SHA-1 verified (2.13%). The other references are indexed with their official path and expected SHA-1; they are **not** marked as downloaded.

### Verified default-skin identities

The seven sample character models are linked to exact default rows in `skins.csv`:

| Skin GlobalID | Skin | Geometry | Albedo |
|---:|---|---|---|
| 52000000 | BarbarianKingDefault | `sc3d/barbking_default_geo.glb` | `sc3d/barbking_default2_01.sctx` |
| 52000002 | ArcherQueenDefault | `sc3d/archerqueen_default_geo.glb` | `sc3d/archerqueen_default_a.sctx` |
| 52000003 | GrandWardenDefault | `sc3d/rig_gw_default_26_ig.glb` | `sc3d/tex_gw_default_26_ig_d.sctx` |
| 52000028 | WarriorPrincessDefault | `sc3d/royalchampion_default_geo.glb` | `sc3d/royalchampion_default_a.sctx` |
| 52000140 | BuilderApprentice | `sc3d/apprenticebuilder_default_geo.glb` | `sc3d/apprenticebuilder_default_a.sctx` |
| 52000250 | MinionHeroDefault | `sc3d/princeminion_default_geo.glb` | `sc3d/princeminion_default_a.sctx` |
| 52000342 | DragonDukeDefault | `sc3d/dragonduke_default_geo.glb` | `sc3d/dragonduke_default_a.sctx` |

Grand Warden is intentionally mapped to the rig file and texture family declared by Supercell's default-skin row, not to a similarly named legacy geometry. Normal, material and emission maps are preserved as separate source references.

**ID note:** these are skin-table GlobalIDs. They are not silently substituted for the troop/hero/building Data IDs used by the village catalog. Where the official CSV does not expose a matching entity GlobalID, the manifest records the Character name and leaves the entity ID unresolved.

## 3. Controlled GLB and animation samples

The CI sample set contains nine GLB models: seven character/hero defaults and two projectile models. The latest audit now checks the model, SCTX maps and selected animation clips against the exact skin/animation manifest before conversion.

The sample conversion gate requires:
- source SHA-1 and extracted-payload SHA-256 checks to match;
- all nine sample models to convert to valid GLB v2 files with mesh data;
- all nine preview PNGs to be rendered and valid;
- each selected external animation clip to be present in the converted GLB;
- every selected skin texture to come from the corresponding official skins.csv row.

The accepted visual-audit workflow run converted and rendered all nine sample models, passed the 16-clip animation gate, and generated nine valid preview PNGs. The missing King maps and the incorrect legacy Grand Warden geometry were corrected; the accepted sample now uses the exact `rig_gw_default_26_ig.glb` rig plus its diffuse, normal, material and emission maps.

| Sample model | Meshes | Embedded images/textures | Embedded animations |
|---|---:|---:|---:|
| Builder Apprentice | 14 | 1 / 1 | 2 |
| Dragon Duke | 9 | 1 / 1 | 2 |
| Mortar Rocket | 1 | 1 / 1 | 0 |
| Firecracker/Scattershot projectile | 1 | 1 / 1 | 0 |
| Archer Queen | 17 | 1 / 1 | 2 |
| Barbarian King | 14 | 1 / 1 | 2 |
| Grand Warden (official rig) | 18 | 2 / 2 | 4 |
| Royal Champion | 15 | 1 / 1 | 2 |
| Minion Prince | 11 | 2 / 2 | 2 |

The latest final visual audit was re-run with a neutral display transform, stronger key/fill/rim illumination and tighter framing. It completed successfully as GitHub Actions run [#61](https://github.com/HUY-HOA/COC-LIO/actions/runs/47837402136); the uploaded artifact is `coc-lio-official-building-sc6-visual-audit`. The nine model previews and contact sheet are inside that artifact. This improves reference-preview readability only; it does not alter the original Supercell assets or claim a live-client visual match.

The run summary is `conversion_status=VERIFIED`, `preview_status=VERIFIED`, `animation_clip_status=VERIFIED`; 9/9 converted, 9/9 rendered, 7 models with external animation clips, and 16 external clips embedded. The overall label is still `RENDERED_SAMPLES_NOT_GAME_MATCHED` because no equivalent screenshots from the live client were captured.

The full fingerprint inventory classifies 3,759 GLBs under `sc3d/`; 3,337 carry the manifest's defer flag. The filename-based inventory also links six rows from `csv/3d.csv`, 48 environment records and 96 texture references. The classification of all GLBs is heuristic; only the nine sample models above have had their converted geometry/textures/previews checked in this run.

The pipeline does not download all 3,759 GLBs or all 2,383 SCTX files. It inventories all references and downloads a controlled, provenance-checked sample. The complete path/identity manifest is separate from download coverage.

## 4. 3D configuration and particle references

The official 3D configuration includes six projectile visual records with exact GlobalIDs, geometry/texture references and ParticleEffect3D links. The sample audit also resolves the Mortar Rocket and Firecracker Tower projectile emitter references against the official particle-effects table and FlexBuffers emitter payload.

The accepted visual audit decoded the particle-emitter FlexBuffers payload and cross-referenced 10,269 particle-effect rows, 1,587 unique effect names and 7,321 unique emitter names. All 7,321 catalogued emitter names were found in the decoded FlexBuffers root. It rendered both referenced SWF movieclips:
- `rocket_trail_01` → `rocket_trail_smoke` from `sc/buildings_cc.sc`;
- `e_projectile_firecrackertower_smoketrail` → `vfx_env_building_rocketrider_Trail` from `sc/vfx_env.sc`.

Both movieclips rendered without texture fallback; the particle audit status is `RENDERED`. This is reference rendering of authored movieclips; it does not simulate in-game particle spawning, motion, collision, depth or attachment behavior.

## 5. Native SC6 building reference renders

The reference workflow has successfully parsed and rendered Town Hall levels 1, 10 and 19 using official SC scene/base-scene data, frame transforms, matrices and SCTX texture sources. The renderer is pinned to SC-Studio 0.6.2 commit `be656dcd12ac88d1ca7986c8985dacb812bf9506` and runs only in CI; it is not bundled into the Android application.

Town Hall levels 1, 10 and 19 each produced a valid PNG; all three passed native SC6 scene parsing and source texture SHA-1 verification. Their report status deliberately remains `PARTIAL` for comparison to the installed game client. A valid PNG and verified source hashes establish that the reference scene was parsed and rendered, not that camera, lighting, material and pixel output are identical to the live game.

## 6. Source version identity

The fingerprint in `main` is labelled 19.32.2, while the pinned CDN manifest is labelled 19.32.5. The completed file-by-file comparison found the same fingerprint SHA-1, file paths, per-file SHA-1 values, order and defer flags. The version labels differ.

This establishes equivalence of the indexed asset manifest, not proof that the uploaded APK binaries, running client, server-side logic or gameplay version are identical.

## 7. Remaining acceptance boundaries

- The latest GLB sample run must complete with all required texture and animation gates.
- No full download/decode/render of every 3,759 GLB and 2,383 SCTX file is claimed.
- No live-client screenshot comparison has been completed for every building/skin level.
- No in-game runtime simulation of all particle emitters or animation state transitions has been completed.
- No Android on-device offline-cache test has been performed.
- The CI renderers and third-party Odin conversion library are audit tools only; they are not copied into the Android APK.

The PR keeps these states separate: fingerprint presence, downloaded SHA-1 verification, decoder conversion, preview render, animation embedding, and live-client comparison must not be collapsed into a single `VERIFIED` label.
