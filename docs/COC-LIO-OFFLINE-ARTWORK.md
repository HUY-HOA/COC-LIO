# COC-LIO — Offline Artwork Library

## Goal

COC-LIO packages its game artwork inside the Android APK. Normal image display does not call the Supercell FanKit CDN, a community CDN, or GitHub. The app reads the embedded archive, extracts only the requested image to app-private storage, verifies its SHA-256, and then displays the local WebP file.

The artwork archive is generated during Android validation and before an explicitly requested APK release build. The generated ZIP and JSON index are build outputs; they are not committed as binary source files.

## Source priority

Every catalogue image is chosen in this order:

1. A Supercell FanKit / Supercell Support image only when the artwork audit marks the image VERIFIED and the image has the exact item ID, Base, category, role, and level.
2. ClashKing Assets when the pinned static data identifies the exact game item ID and the village matches the catalogue Base. Buildings and traps require the exact per-level path. Entity images require the exact item path and icon role.
3. The historical COC-LIO image repository only when the exact Base, category, item slug, and level path exists and the first two sources do not supply that slot.

There is no nearest-level fallback. A Home Village image cannot be assigned to a Builder Base item. A transformed form, marketing image, or generic icon cannot be passed off as a level render. Ambiguous or absent artwork stays missing and is reported.

## Image library coverage

The pinned ClashKing manifest at commit 996a639ec887560bead815f76bc3942d1c931930 contains 2,914 curated image records in 29 categories. COC-LIO keeps the curated library but deliberately excludes scenery thumbnails: the APK contains 2,840 records after removing 74 scenery thumbnail files. For cosmetic items, only `icon.webp` is packed and displayed.

Current source comparison against the same pinned `static_data.json`:

| Cosmetic type | Game item IDs | Exact icon folders | Item IDs with icon | Missing |
|---|---:|---:|---:|---:|
| Hero skins | 295 | 279 | 277 | 18 |
| Sceneries | 79 | 74 | 77 | 2 |

Repeated scenery IDs named "Classic Scenery" share the same scenery icon. The 18 skin IDs without a matching icon are: P.E.K.K.A King, Champions' Champion, Clash-A-Rama Champion, Clash-A-Rama King, Clash-A-Rama Queen, P.E.Q.Q.A, Manga Fury Queen, Clash-A-Rama Warden, Clash-A-Rama Prince, Manga Fury Prince, Manga Fury King, Manga Fury Champion, Manga Fury Warden, Manga Fury Duke, Alexa Queen, Shroud Queen, Undertaker Warden, Spider Warden, KANE DUKE, Behemoth Duke, Uso Prince, Nasty Prince, King Rhodes, Savage King, Sky Champion and Terror Champion.

The current missing scenery IDs are Money in the Bank Scenery and Cosmic Portals Scenery. The generator and validator publish these coverage gaps in the QA manifest/report rather than substituting a different image.

The complete remaining library includes:
- Buildings, troops, spells, traps, heroes, pets, equipment, guardians and helpers.
- Decorations, obstacles, scenery icons and hero-skin icons.
- Clan Capital base art and house parts.
- Resources, magic items, chests, flags, leagues, labels, logos, emotes, stickers and icons.

Library presence does not by itself mean COC-LIO already has a UI page for that cosmetic item.

The old COC-LIO image source is pinned to chiefpansancolt/clash-of-clans-data commit 7afaa0375e5865c04021836a3a4192ffcfea092d. It is a community-maintained fallback source, not an official Supercell source.

## Image normalization

- Encoding: WebP. SVG logo assets are rasterized with CairoSVG before optimization.
- Quality: 88 (configurable within the generator's allowed 70–95 range).
- Maximum longest edge: 512 px by default.
- Sceneries, landscape and large Clan Capital artwork: up to 1,024 px.
- Small UI assets such as resource icons, logos, leagues, flags, labels, emotes and stickers: up to 256 px.
- Aspect ratio is preserved; images are never stretched.
- Transparency is retained. Animated WebP sources remain animated when the source contains multiple frames.
- Every downloaded image is decoded, optimized, checked again, and assigned a SHA-256 content-addressed filename.
- The total optimized archive has a 120 MiB hard budget. The build fails instead of silently degrading image quality further.

The dimensions above are storage ceilings, not a promise that every source has that resolution. The generator never upscales small originals.

## Cosmetic icon-only display

Hero skins and sceneries use only the exact item's `icon.webp`. No preview image, scenery thumbnail, or alternate artwork is used as a fallback. Scenery `thumbnail.webp` files are excluded from the APK to reduce storage. If an item has no exact icon, its image remains unavailable and is listed in `cosmetic_icon_coverage`; COC-LIO does not show a substitute.

The app-facing lookup is `CocArtworkLibrary.iconAsset(context, category, itemFolder)`; the composable `CocCosmeticIcon` displays that local icon from the APK bundle.

## APK storage and runtime

The generated files are:

- app/src/main/assets/coc_artwork_bundle.zip
- app/src/main/assets/coc_artwork_bundle.json

The ZIP contains the optimized WebP files. It uses ZIP_STORED because WebP is already compressed and because Android needs random access to its entries. Gradle marks .zip as noCompress, allowing AssetManager.openFd() to read the archive without AAPT wrapping it in another compression layer.

The JSON index records each image's path, size, SHA-256 and byte offset in the ZIP. CocArtworkBundle seeks directly to the selected image, copies only that image to app-private storage, verifies its hash, and reuses the local file. It does not unpack the whole archive and does not fetch images over the network.

## Generate and verify

Requirements: Python 3, Pillow and CairoSVG (for rasterizing SVG logos).

    python3 -m pip install Pillow==11.1.0 CairoSVG==2.7.1

    GITHUB_TOKEN=... python3 .github/scripts/build_coc_artwork_bundle.py \
      --workers 12 \
      --quality 88 \
      --max-total-mib 120

    python3 .github/scripts/validate_coc_artwork_bundle.py \
      --output artwork-qa.json \
      --contact-sheet-dir artwork-contact-sheets

The generator pins the source commits, verifies the ClashKing source SHA-256 values, decodes every image, optimizes them, and builds the archive. The validator checks the ZIP CRC, image hashes, file format, image dimensions, source metadata, item/Base/category/level mapping, and every random-access offset. It also creates contact sheets grouped by asset category for visual review.

CI uploads the QA report and contact sheets as a workflow artifact. A failed download, checksum, decode, image mapping, ZIP index, dimension, or 120 MiB budget check blocks the Android build.

## Known boundaries

- The 2,914 record figure is the count in the pinned ClashKing manifest, not proof that every possible game asset or every historical release exists in that repository. The build reports any file that cannot be fetched or decoded.
- Scenery records in the community manifest may be icons or thumbnails; they are not necessarily complete 3D scenery models or animated in-game scenes.
- The package preserves all categories in the pinned image manifest, while the current catalogue resolver covers the item IDs present in coc_upgrade/part-*.json. Adding a new cosmetic collection screen requires a corresponding item catalogue/UI consumer.
- Raw .sc/.sctx extraction can be investigated for exact missing models or animation resources when the matching original game files are available. That is an advanced supplement, not a substitute for the verified image pack.

## Attribution and rights

The FanKit is the official Supercell source. ClashKing Assets and the historical clash-of-clans-data repository are community-maintained sources. Their repository licenses do not grant a license to underlying Supercell game artwork. COC-LIO records source attribution and must follow the current Supercell Fan Content Policy and display a clear unofficial-content disclaimer before distributing an APK.
