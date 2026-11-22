# COC-LIO image asset loading policy

COC-LIO game artwork and catalogue icons are loaded from external image URLs. Image binaries must not be bundled into the APK under `res/drawable`, `assets`, or other packaged resource folders. This keeps release APK size smaller and avoids making APK builds wait for artwork downloads.

When the app opens, it schedules a background prefetch of the full image catalogue and images referenced by the active profile's saved village JSON. The prefetch set includes available building and trap level artwork and supported gear-up variants, not only the currently imported village levels.

Downloaded images are cached in the app's private `filesDir/coc-lio-assets` directory, keyed by the SHA-256 hash of their source URL. UI image components use a cached local file first and fall back to the external URL when the image has not been cached yet. The cache is app data, not APK content.

On a first install, an internet connection is required and images may appear progressively while the initial background prefetch runs. Once the catalogue has been cached, subsequent launches should display those images immediately, including when temporarily offline. Failed or unavailable upstream image URLs are not treated as valid cached assets.

Only game artwork/catalogue images follow this remote-loading policy. Small native vector symbols used for Android controls and navigation may remain as vector resources.
