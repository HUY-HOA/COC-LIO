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

The first sample run exposed missing texture maps for Barbarian King and an incorrect Grand Warden geometry selection. The workflow has been corrected to fetch the named Barbarian King maps and the exact Grand Warden rig/map files. The next CI run is the acceptance run for those corrections; previews from the earlier run must not be treated as final.

The pipeline does not download all 3,759 GLBs or all 2,383 SCTX files. It inventories all references and downloads a controlled, provenance-checked sample. The complete path/identity manifest is separate from download coverage.

## 4. 3D configuration and particle references

The official 3D configuration includes six projectile visual records with exact GlobalIDs, geometry/texture references and ParticleEffect3D links. The sample audit also resolves the Mortar Rocket and Firecracker Tower projectile emitter references against the official particle-effects table and FlexBuffers emitter payload.

A completed earlier reference pass decoded the particle-emitter FlexBuffers payload, found the referenced emitter definitions and rendered two referenced SWF movieclips (including a 14-frame trail contact sheet). This is reference rendering of authored movieclips; it does not simulate in-game particle spawning, motion, collision, depth or attachment behavior.

## 5. Native SC6 building reference renders

The reference workflow has successfully parsed and rendered Town Hall levels 1, 10 and 19 using official SC scene/base-scene data, frame transforms, matrices and SCTX texture sources. The renderer is pinned to SC-Studio 0.6.2 commit `be656dcd12ac88d1ca7986c8985dacb812bf9506` and runs only in CI; it is not bundled into the Android application.

Those reports remain `PARTIAL` for comparison to the installed game client. A valid PNG and verified source hashes establish that the reference scene was parsed and rendered, not that camera, lighting, material and pixel output are identical to the live game.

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
