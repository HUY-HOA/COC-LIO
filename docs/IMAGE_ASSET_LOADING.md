# COC-LIO image asset loading policy

COC-LIO game artwork and catalogue icons are loaded from external image URLs. Image binaries must not be bundled into the APK under `res/drawable`, `assets`, or other packaged resource folders. This keeps release APK size smaller and avoids making APK builds wait for artwork downloads.

## Use original Supercell game artwork

For every Clash of Clans item or game feature for which Supercell provides an original icon or image, COC-LIO must use that original Supercell artwork. This applies across all relevant categories, including buildings, traps, troops, siege machines, heroes, spells, pets, hero equipment, squads, helpers, guardians, decorations, obstacles, skins, sceneries, and any future game categories.

- Match the artwork to the exact game entity and, where applicable, its level, village, skin, gear-up state, or other variant.
- Preserve the original artwork. Do not redraw it, generate an AI replacement, substitute a generic Material icon or emoji, use fan-made alternatives, recolor it, or apply visual filters.
- Keep borders, neon effects, glow, and other app decoration outside the original game image; do not tint or cover the artwork itself.
- Prefer a verifiable original Supercell asset source. If an external mirror or community-hosted repository is used for delivery, verify that the file is the original, unmodified Supercell artwork. A community mirror must not be described as an official Supercell-hosted service or as Supercell endorsement.
- If no authentic matching Supercell asset can be verified or the asset is unavailable, use a neutral missing-image placeholder or omit the image. Do not invent or substitute a different game icon.

This rule applies to game artwork and catalogue icons, not ordinary Android navigation or control symbols. Small native vector symbols for app controls may remain local.

When the app opens, it schedules a background prefetch of the full image catalogue and images referenced by the active profile's saved village JSON. The prefetch set includes available building and trap level artwork and supported gear-up variants, not only the currently imported village levels.

Downloaded images are cached in the app's private `filesDir/coc-lio-assets` directory, keyed by the SHA-256 hash of their source URL. UI image components use a cached local file first and fall back to the external URL when the image has not been cached yet. The cache is app data, not APK content.

On a first install, an internet connection is required and images may appear progressively while the initial background prefetch runs. Once the catalogue has been cached, subsequent launches should display those images immediately, including when temporarily offline. Failed or unavailable upstream image URLs are not treated as valid cached assets.

Only game artwork/catalogue images follow this remote-loading policy. Small native vector symbols used for Android controls and navigation may remain as vector resources.
