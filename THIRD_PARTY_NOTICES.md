# Third-party notices

## Clash of Clans game data mapping

The identifier-to-name mappings used by COC-LIO are informed by:

- clash-of-clans-data, Copyright (c) 2026 Christopher Pezza
- Repository: https://github.com/chiefpansancolt/clash-of-clans-data
- License: MIT

The dataset is used as a reference for game entity names and data identifiers. COC-LIO loads published PNG artwork directly from the repository's public images directory at runtime; the full Node.js package is not bundled in the APK. These images are cached by the Android image loader after retrieval.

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

## Legacy third-party data removal note

The earlier mixed-source supplemental catalogue has been removed from the Android package. The remaining primary catalogue still has historical source attributions recorded in `app/src/main/assets/coc_upgrade/source.json`; entries attributed there to the retired source must be independently re-sourced and validated before redistribution. No runtime API or CDN connection to that retired source remains.

## Clash of Clans marks and game assets

Clash of Clans, Supercell and all related game marks and game artwork belong to their respective owners. COC-LIO is unofficial fan content and is not endorsed by Supercell. Use of Supercell game artwork is subject to the Supercell Fan Content Policy: https://supercell.com/en/fan-content-policy/. The policy permits online fan guides and guide apps within its stated scope. It generally prohibits charging fees for fan content or in-app functionality without Supercell's express approval; it identifies limited general exceptions for advertising, donations and coaching, subject to the policy. Fan Content must not promote cheats, hacks, exploits, automation software, bots, mods or unauthorized third-party software designed to modify or interfere with a Supercell game. A legible unofficial-content disclaimer must appear in connection with the use of Supercell Assets. Review the live policy before release because Supercell may change or revoke the permitted use.


## Optional public Clash of Clans lookup

COC-LIO's optional in-app lookup requests public game data through the RoyaleAPI Clash of Clans proxy endpoint:

- API base: https://cocproxy.royaleapi.dev/v1
- The app sends Player Tags, Clan Tags, filters, and pagination parameters for lookups explicitly initiated by the user. When the user opts a Clan into server-side monitoring, the Clan Tag is stored in COC-LIO D1 and queried by a one-minute Cron schedule (up to 15 unique Clan tags per invocation). The server snapshot includes public Clan/member-list fields needed to detect changes; it does not include village-export JSON.
- Search history (up to 25 items) remains local. The Clan watchlist (up to 10 Clans/account), public snapshots, change events (30-day retention), FCM device tokens, and notification inbox are stored in COC-LIO D1. The app does not upload village-export JSON or locally saved JSON history.
- The COC-LIO Worker holds its own API credential and FCM service-account credential as server-side secrets. Neither is included in Android builds or shared automatically with BOT-COC-LIO. Android uses Firebase Cloud Messaging only for push delivery; no Firebase Auth, Firestore, Analytics, Crashlytics, or Performance Monitoring.
- API response availability and fields are controlled by the upstream public API and may change independently of COC-LIO.
