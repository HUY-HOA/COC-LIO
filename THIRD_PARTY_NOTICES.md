# Third-party notices

## Clash of Clans game data mapping

The identifier-to-name mappings used by COC-LIO are informed by:

- clash-of-clans-data, Copyright (c) 2026 Christopher Pezza
- Repository: https://github.com/chiefpansancolt/clash-of-clans-data
- License: MIT

The dataset is used only as a reference for game entity names and data identifiers. COC-LIO does not load PNG artwork from that repository. The MIT notice remains because the name/identifier mapping data is still referenced.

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

The old FanKit-only runtime artwork manifest and automatic image-sync workflow are being replaced by the community artwork mapping documented below. The `clash-of-clans-data` package remains cited only for historical game name/identifier data; its bundled PNG artwork is not loaded by COC-LIO.

## Clash of Clans artwork — current source

COC-LIO's current 246-item catalogue and nine resource icons are mapped to the public community repository:

- Repository: https://github.com/ClashKingInc/ClashKingAssets
- CDN: https://assets.clashk.ing/
- Exact upstream revision: recorded in `app/src/main/assets/coc_artwork.json`.
- Attribution requested by the source maintainer: **ClashKing Assets / clashk.ing**.

The repository is distributed under GPL-3.0, but that code-repository license does not transfer ownership of the underlying Clash of Clans artwork. Game artwork remains the property of its respective rights holders, including Supercell. COC-LIO does not bundle the game-image binaries in Android resources; it loads mapped assets at runtime. The app launcher artwork is retained separately.

## Clash of Clans marks and game assets

Clash of Clans, Supercell and all related game marks and game artwork belong to their respective owners. COC-LIO is unofficial fan content and is not endorsed by Supercell. Use of Supercell game artwork is subject to the Supercell Fan Content Policy: https://supercell.com/en/fan-content-policy/. The policy permits online fan guides and guide apps within its stated scope. It generally prohibits charging fees for fan content or in-app functionality without Supercell's express approval; it identifies limited general exceptions for advertising, donations and coaching, subject to the policy. Fan Content must not promote cheats, hacks, exploits, automation software, bots, mods or unauthorized third-party software designed to modify or interfere with a Supercell game. A legible unofficial-content disclaimer must appear in connection with the use of Supercell Assets. Review the live policy before release because Supercell may change or revoke the permitted use.


## Optional public Clash of Clans lookup

COC-LIO's optional in-app lookup requests public game data through the RoyaleAPI Clash of Clans proxy endpoint:

- API base: https://cocproxy.royaleapi.dev/v1
- The app sends Player Tags, Clan Tags, filters, and pagination parameters for lookups explicitly initiated by the user. When the user opts a clan into the on-device watchlist, WorkManager can send that saved Clan Tag again for periodic public-profile checks (best-effort, approximately every six hours when connected).
- Search history (up to 25 items) and the clan watchlist (up to 10 clans) remain local to the device and are not synchronized to D1. The app does not upload village-export JSON, locally saved JSON history, Google profile data, or game credentials to this API.
- The COC-LIO Worker holds its own API credential as a server-side secret. It is not included in Android builds and is not shared automatically with BOT-COC-LIO.
- API response availability and fields are controlled by the upstream public API and may change independently of COC-LIO.


## Quyết định của chủ dự án về nguồn artwork COC-LIO — 09/12/2026

Chủ dự án yêu cầu ưu tiên kho ảnh cộng đồng/wiki đã được chuẩn bị sẵn thay vì bắt buộc lấy ảnh từ FanKit Supercell. COC-LIO dùng ClashKingAssets trước; nếu thiếu thì kiểm tra repository cộng đồng/wiki khác. Nếu chỉ tìm được ảnh từ Supercell, phải dừng và báo ID/tên cho chủ dự án, không tự động sử dụng.

Trong lần đối chiếu này, toàn bộ 246 mục catalogue và 9 biểu tượng tài nguyên có đường dẫn ảnh trong ClashKingAssets; chưa có mục nào phải dùng nguồn Supercell làm nguồn duy nhất. Giấy phép của repository không chuyển quyền sở hữu artwork trong game. Ghi công ClashKing Assets và tiếp tục tuân thủ chính sách Fan Content của Supercell.
