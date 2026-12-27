# Third-party notices

## Clash of Clans game data mapping

The identifier-to-name mappings used by COC-LIO are informed by:

- clash-of-clans-data, Copyright (c) 2026 Christopher Pezza
- Repository: https://github.com/chiefpansancolt/clash-of-clans-data
- License: MIT

The dataset is used as a reference for game entity names, data identifiers, and (only where a higher-priority exact match is unavailable) legacy artwork paths. Legacy image files are converted to optimized WebP and included in the generated offline artwork archive only when their item ID, village/Base, category, and level match the COC-LIO catalogue. The original MIT license covers the repository's code/data as stated by that project; it does not grant rights to Supercell's game artwork.

MIT License

Copyright (c) 2026 Christopher Pezza

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Offline artwork bundle and source attribution

The generated Android artwork archive combines carefully matched assets from the following pinned or identifiable sources:

- **Supercell FanKit**: official assets are preferred when the audit manifest marks the mapping as verified and the asset matches the game's item ID, village/Base, category, visual role, and exact level. Source: https://fankit.supercell.com/
- **ClashKing Assets**: additional images for buildings, troops, decorations, obstacles, sceneries, hero skins, equipment, pets, spells, flags, labels, and other catalogue categories. Repository: https://github.com/ClashKingInc/ClashKingAssets. Static asset paths are pinned to commit `996a639ec887560bead815f76bc3942d1c931930`. The project requests attribution when its hosted assets are used; COC-LIO records the provider and original asset path in its generated bundle manifest.
- **Legacy clash-of-clans-data images**: the original COC-LIO source may be used as a final fallback only when the exact object/Base/category/level path is present and no higher-priority exact image exists. Repository: https://github.com/chiefpansancolt/clash-of-clans-data; image snapshot pinned to commit `7afaa0375e5865c04021836a3a4192ffcfea092d`.

Images are normalized to WebP while preserving transparency and supported animation, bounded to category-appropriate dimensions, and included in `app/src/main/assets/coc_artwork_bundle.zip`. The generated `coc_artwork_bundle.json` stores source attribution, item/Base/category/level mappings, SHA-256 hashes, image dimensions, and random-access offsets. The APK embeds the archive; the app extracts only the requested image to app-private storage and verifies its hash before display. It does not need a remote image CDN at runtime.

The source repositories are community projects except for Supercell FanKit. Their presence in the bundle does not make every underlying Clash of Clans image an independently licensed work. Supercell and other respective rights holders retain ownership of their game marks and game artwork. The GPL-3.0 or MIT license of a repository must not be interpreted as a license to Supercell's artwork.

Unknown, ambiguous, wrong-Base, or wrong-level mappings are not substituted with a neighbouring image. They are reported as missing and shown with the app's neutral placeholder until an exact asset is found. The generated QA report and contact sheets are produced by CI so source files, decoded images, dimensions, hashes, and mappings can be reviewed.

## Clash of Clans marks and game assets

Clash of Clans, Supercell and all related game marks and game artwork belong to their respective owners. COC-LIO is unofficial fan content and is not endorsed by Supercell. Use of Supercell game artwork is subject to the Supercell Fan Content Policy: https://supercell.com/en/fan-content-policy/. The policy permits online fan guides and guide apps within its stated scope. It generally prohibits charging fees for fan content or in-app functionality without Supercell's express approval; it identifies limited general exceptions for advertising, donations and coaching, subject to the policy. Fan Content must not promote cheats, hacks, exploits, automation software, bots, mods or unauthorized third-party software designed to modify or interfere with a Supercell game. A legible unofficial-content disclaimer must appear in connection with the use of Supercell Assets. Review the live policy before release because Supercell may change or revoke the permitted use.


## Optional public Clash of Clans lookup

COC-LIO's optional in-app lookup requests public game data through the RoyaleAPI Clash of Clans proxy endpoint:

- API base: https://cocproxy.royaleapi.dev/v1
- The app sends Player Tags, Clan Tags, filters, and pagination parameters for lookups explicitly initiated by the user. When the user opts a clan into the on-device watchlist, WorkManager can send that saved Clan Tag again for periodic public-profile checks (best-effort, approximately every six hours when connected).
- Search history (up to 25 items) and the clan watchlist (up to 10 clans) remain local to the device and are not synchronized to D1. The app does not upload village-export JSON, locally saved JSON history, Google profile data, or game credentials to this API.
- The COC-LIO Worker holds its own API credential as a server-side secret. It is not included in Android builds and is not shared automatically with BOT-COC-LIO.
- API response availability and fields are controlled by the upstream public API and may change independently of COC-LIO.


## Quy tắc chọn và phân phối artwork

COC-LIO does not require every image to originate from an official website. It prefers the official Supercell FanKit when the artwork is available and correctly matched. When FanKit does not provide the correct image, a community asset may be used only after exact item/Base/category/level matching and binary validation. Every selected record retains its provider and original path.

This quality rule does not replace the rights-holder's usage policy. Before distributing a build, review the current Supercell Fan Content Policy: https://supercell.com/en/fan-content-policy/. COC-LIO is an unofficial fan project and must display a clear disclaimer that it is not affiliated with, endorsed, sponsored, or approved by Supercell. Repository attribution is not a substitute for permission to use the underlying game art.