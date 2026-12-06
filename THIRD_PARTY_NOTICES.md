# Third-party notices

## Clash of Clans game data mapping

The identifier-to-name mappings used by COC-LIO are informed by:

- clash-of-clans-data, Copyright (c) 2026 Christopher Pezza
- Repository: https://github.com/chiefpansancolt/clash-of-clans-data
- License: MIT

The dataset is used only as a reference for game entity names and data identifiers. COC-LIO does not bundle or load PNG artwork from this repository. All runtime downloads of third-party game artwork and the related Android image cache/prefetch workers have been removed. The MIT notice remains because the name/identifier mapping data is still referenced.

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
- The app sends Player Tags, Clan Tags, filters, and pagination parameters for lookups explicitly initiated by the user. When the user opts a clan into the on-device watchlist, WorkManager can send that saved Clan Tag again for periodic public-profile checks (best-effort, approximately every six hours when connected).
- Search history (up to 25 items) and the clan watchlist (up to 10 clans) remain local to the device and are not synchronized to D1. The app does not upload village-export JSON, locally saved JSON history, Google profile data, or game credentials to this API.
- The COC-LIO Worker holds its own API credential as a server-side secret. It is not included in Android builds and is not shared automatically with BOT-COC-LIO.
- API response availability and fields are controlled by the upstream public API and may change independently of COC-LIO.


## Kiểm tra theo quy chuẩn nguồn tài sản chính thức (2026-12-01)

Quy chuẩn chung mới của AILIO được lưu tại [docs/QUY_CHUAN_NGUON_TAI_SAN_HINH_ANH.md](docs/QUY_CHUAN_NGUON_TAI_SAN_HINH_ANH.md).

**Lưu ý về tình trạng hiện tại:** phần ghi chú ở trên xác nhận ứng dụng từng tải PNG artwork từ thư mục ảnh công khai của repository `chiefpansancolt/clash-of-clans-data`. Đây là nguồn dữ liệu cộng đồng, không phải nguồn artwork chính thức của Supercell. Giấy phép MIT của repository đó không thay thế quyền đối với nhãn hiệu hoặc artwork Clash of Clans. Vì vậy, các hình ảnh này được xem là tài sản cũ chưa đạt quy chuẩn chính thức mới.

Yêu cầu xử lý:
- Không thêm mới hoặc tiếp tục coi các ảnh community repository này là ảnh chính thức.
- Kiểm kê mọi URL/asset đang sử dụng từ nguồn đó.
- Chỉ thay bằng tài sản được Supercell công bố chính thức và được phép dùng cho mục đích cụ thể theo Fan Content Policy.
- Nếu không có ảnh chính thức phù hợp hoặc quyền chưa rõ, hiển thị tên/ID và placeholder trung tính.
- Giữ lại attribution/license của nguồn cộng đồng đối với phần dữ liệu tên/ID nếu tiếp tục dùng các mapping đó; không dùng giấy phép dữ liệu để suy ra quyền sử dụng artwork.
- Chỉ đánh dấu hoàn tất sau khi asset manifest và bản phát hành đã được rà soát.

Tại thời điểm cập nhật tài liệu này, việc thay thế toàn bộ artwork cũ **chưa được xác nhận hoàn thành**.
