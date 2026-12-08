# COC-LIO — Danh mục dữ liệu và tài nguyên Clash of Clans

**Ngày kiểm toán:** 07/12/2026  
**Nhánh làm việc:** `fix/coc-data-artwork-audit`  
**Nhánh nền:** `main`  
**PR mechanics riêng:** [#53](https://github.com/HUY-HOA/COC-LIO/pull/53) — vẫn mở, chưa merge.

## 1. Catalog gameplay

| Hạng mục | Kết quả kiểm tra |
|---|---:|
| Tệp phân mảnh | 19/19, `part-01.json` đến `part-19.json` |
| Bản ghi | 246 |
| `dataId` duy nhất | 246 |
| ID trùng | 0 |
| Bản ghi thiếu tên | 0 |
| Home Village | 196 |
| Builder Base | 50 |

Catalog có nhiều nhóm: công trình/phòng thủ, tài nguyên, tường, bẫy, quân, máy công thành, anh hùng, thần chú, thú cưng, trang bị, hộ vệ và Squad.

### Provenance của dữ liệu

Không được gọi toàn bộ catalog nâng cấp là dữ liệu gameplay chính thức của Supercell. Nguồn hiện tại được khai báo theo từng phân mảnh:

- 99 bản ghi công trình: ClashKingAssets static buildings data, snapshot 17/11/2026, commit `6da8ce864afe2b4510d3342e1c7374e48d7f5a49`.
- 89 bản ghi quân: ClashKingAssets static troop data, cùng snapshot/commit.
- 46 bản ghi: dữ liệu nền từ `chiefpansancolt/clash-of-clans-data`, commit `7afaa0375e5865c04021836a3a4192ffcfea092d`, snapshot 15/11/2026.
- 12 bản ghi Squad: nguồn ghi rõ Supercell Support kết hợp tham chiếu cộng đồng TH19, snapshot 18/11/2026.

Các nguồn cộng đồng chỉ là dữ liệu bổ sung/đối chiếu và được giữ provenance riêng. Supercell Release Notes/Support không tự động xác nhận mọi con số chi phí, thời gian hoặc chỉ số trong catalog.

### Cấp thường, Supercharge và giới hạn nâng cấp

- `maxLevel` là cấp thường tối đa được lưu trong bản ghi.
- Các dòng có `levels[].supercharge == true` được tách khỏi cấp thường.
- 71 giá trị giới hạn cấp hiệu lực và 4 ngưỡng Town Hall mở khóa hiện được lưu tập trung trong `app/src/main/assets/coc_upgrade/source.json`, không khai báo cứng trong Kotlin.
- Nguồn và ngày snapshot của các override được giữ tại `currentMaxLevelSource` và `currentMaxLevelSnapshotDate`.
- Cấp người chơi thực tế chỉ được lấy từ JSON làng; không suy ra từ cấp tối đa trong catalog.

Tám đối tượng cần rà soát được xác minh theo bảng sau. Tất cả đều có cấp thường liên tục đến `maxLevel` và hai bậc Supercharge được lưu riêng:

| Đối tượng | Data ID | MAX cấp thường | Supercharge tiers |
|---|---:|---:|---:|
| Bomb Tower | 1000032 | 13 | 1–2 |
| Firespitter | 1000089 | 3 | 1–2 |
| Inferno Tower | 1000027 | 12 | 1–2 |
| Monolith | 1000077 | 5 | 1–2 |
| Mortar | 1000013 | 18 | 1–2 |
| Revenge Tower | 1000086 | 2 | 1–2 |
| Scattershot | 1000067 | 7 | 1–2 |
| Super Wizard Tower | 1000102 | 2 | 1–2 |

Validator cũng kiểm tra đủ 71 `currentMaxLevelOverrides`: mỗi ID phải tồn tại, chỉ thuộc Home Village, có dữ liệu cấp thường liên tục từ cấp đầu tiên đang có đến cấp override; các ngưỡng Town Hall phải liên kết với một override hợp lệ. Các bậc Supercharge không được tính thành cấp thường trùng lặp.

## 2. Artwork chính thức

**Nguồn:** Supercell Clash of Clans FanKit, document ID 338, project 160; các fallback riêng lẻ chỉ nhận domain Support/Blog chính thức được cho phép.

**Fingerprint artwork hiện có trong `main`:**

- Game asset version ghi trong fingerprint: `19.32.2`
- SHA-1: `0f8af5ebc59dc7b88f884643c1fb8b57928113d6`
- Manifest fingerprint inventory: 10.899 file.

**Coverage đã kiểm kê:**

| Chỉ số | Giá trị |
|---|---:|
| Chỉ số | Số lượng |
|---|---:|
| ID catalog có trong manifest audit | 246 |
| ID có ít nhất một candidate artwork | 231 |
| ID chưa có candidate artwork | 15 |
| ID chưa có mapping `VERIFIED` | 90 |
| Bản ghi candidate artwork từ FanKit/nguồn Supercell được liệt kê | 921 |
| Mapping `VERIFIED` | 783 |
| Mapping `NEEDS_REVIEW` | 135 |
| Mapping `UNRESOLVED` | 2 |
| Mapping `REJECTED` | 1 |
| ID có ít nhất một mapping `VERIFIED` | 156 |
| Icon tài nguyên | 9 |
| URL ảnh duy nhất thuộc mapping `VERIFIED` | 751 |
| URL runtime duy nhất, gồm 9 icon tài nguyên | 760 |
| Tổng URL artwork/runtime records (bao gồm candidate chưa render) | 930 |

Danh sách 15 ID chưa có bất kỳ candidate artwork nào từ nguồn đã kiểm kê:

`1000037`, `1000038`, `1000043`, `1000044`, `1000079`, `1000102`, `4000204`, `4000205`, `12000020`, `90000042`, `90000044`, `90000047`, `90000056`, `90000060`, `93000000`.

Các ID này được giữ trong runtime manifest với trạng thái `NOT_AVAILABLE`. Không dùng ảnh gần giống hoặc ảnh cấp khác để lấp chỗ trống. Ngoài 15 ID không có candidate, còn 75 ID có candidate nhưng chưa có mapping `VERIFIED` do thiếu bằng chứng Base/role/level hoặc đang ở trạng thái review/rejected/unresolved. Tổng cộng 90/246 ID hiện chưa có ảnh đủ điều kiện render; danh sách đầy đủ nằm trong mảng `unmatched` của audit manifest.

### Hai tài nguyên FanKit có mapping cấp chưa xác minh

FanKit có 2 tài nguyên đúng tên đối tượng nhưng tên file chỉ cấp vượt quá dữ liệu cấp hiện tại. Không đủ bằng chứng để gọi chúng là cấp mới hoặc Supercharge, nên các ảnh được lưu trong audit manifest với `asset_type=UNRESOLVED`, `verification_status=UNRESOLVED` và không được resolver hiển thị:

| Data ID | Đối tượng | Tên FanKit | Level gắn trong FanKit | Cấp hiện có trong catalog |
|---|---|---|---:|---:|
| 1000009 | Archer Tower | `Building_HV_Archer_Tower_level_22` | 22 | tối đa 21 |
| 1000024 | Dark Elixir Storage | `Building_HV_Dark_Elixir_Storage_level_19_full` | 19 | tối đa 14 |

Ghi chú phát hành Supercell ngày 16/11/2026 nêu Archer Tower level 21 là cấp dùng để hợp nhất tạo Firecracker Tower và Dark Elixir Storage có cấp tối đa 14. Do đó không được tự động nhận hai tên file FanKit trên thành cấp trong game. Nguồn: [The Clash of Titans Update Is Rolling Out](https://supercell.com/en/games/clashofclans/blog/release-notes/the-clash-of-titans-update-is-rolling-out/).

Tổng hợp sau khi áp dụng rule nghiêm ngặt: 156/246 ID còn ít nhất một mapping `VERIFIED`; trong 921 candidate, 783 mapping được xác minh theo item/Base/role/level, 135 giữ ở `NEEDS_REVIEW`, 2 ở `UNRESOLVED` và 1 ở `REJECTED`.

### Metadata và quy tắc phân giải

Runtime manifest schema 2 tại `app/src/main/assets/coc_official_artwork.json` giữ đủ 246 ID. Mỗi item có Base/category/availability; mỗi image record giữ URL, asset ID, title gốc, source type, level, role và trạng thái mapping. Các candidate không đủ bằng chứng vẫn được lưu trong audit/runtime với trạng thái riêng nhưng resolver không render chúng.

- `ENTITY_ICON`: ảnh đại diện không gắn cấp.
- `LEVEL_ARTWORK`: artwork gắn với một cấp thường cụ thể.
- `TRANSFORMED_FORM`: dạng biến hình; không thay thế ảnh cấp thường hoặc portrait.
- `VERIFIED`: mapping được xác minh theo item, Base, role và level; không đồng nghĩa binary đã được kiểm MIME/kích thước/SHA-256.
- `NEEDS_REVIEW`: thiếu bằng chứng Base, title level mơ hồ hoặc cần review ngữ cảnh biến hình.
- `UNRESOLVED`: level/title không khớp dữ liệu catalog hiện tại.
- `REJECTED`: mapping sai Base hoặc vi phạm invariant.
- `NOT_AVAILABLE`: chưa có candidate artwork phù hợp.
- `MISSING_LEVEL_ARTWORK`: request cấp N không có ảnh đúng cấp N.

Resolver đối chiếu `dataId + Base + category + role + level`; Base/category lấy từ catalog hiện hành. Không fallback sang Level 1, cấp gần nhất, ảnh đầu tiên, portrait hoặc Base khác. Asset title không khai báo Base không được render trước khi có bằng chứng khác và review thủ công.

**Phân biệt mapping và binary:** `VERIFIED` chỉ xác nhận việc ghép item/Base/category/role/level với nguồn chính thức. PR #54 bổ sung job CI tải 760 URL runtime duy nhất (751 URL artwork thuộc mapping `VERIFIED` và 9 icon tài nguyên), sau đó kiểm HTTP 200, MIME đối chiếu định dạng ảnh thực giải mã, byte size, Content-Length khi server cung cấp, kích thước pixel và SHA-256. CI cũng tạo contact sheet JPEG để rà soát nhanh toàn bộ ảnh đã tải. Báo cáo JSON chứa hash/metadata theo từng URL; contact sheet được tạo thành 26 trang JPEG. Lượt chạy #1028 trên commit `02441e74dbe56aacdb7780258497f7df2f1af558` đã kiểm tra thành công 760/760 URL: HTTP 200, 760/760 MIME `image/webp` khớp định dạng giải mã `WEBP`, 760/760 Content-Length khớp số byte tải, kích thước 1.308–49.342 byte và SHA-256 có cho từng URL. Ảnh có kích thước từ 43×42 đến 384×576 pixel. Artifact `official-coc-artwork-binary-qa` được tạo; thời hạn thực tế do thiết lập lưu artifact của repository chi phối (lượt chạy này hết hạn 09/12/2026 02:54 UTC, khoảng 1 ngày). Job Android bị hủy sau bước binary khi có commit mới, nên kết quả này chỉ chứng nhận bước binary của commit nêu trên, chưa chứng nhận toàn bộ Android CI trên head mới nhất. Báo cáo này không tự biến `verificationStatus` trong runtime thành trạng thái pin hash, cũng không thay thế kiểm thử cache/offline trên Android thật.

Resolver không được fallback âm thầm về cấp 1 hoặc ảnh đầu tiên. Khi yêu cầu cấp N, chỉ ảnh có `level == N` được chấp nhận; khi yêu cầu ảnh đại diện, chỉ ảnh có `level == null` được chấp nhận.

Artwork được tải runtime qua HTTPS. Coil đã được cấu hình memory cache và disk cache có giới hạn 128 MiB trong app cache directory. Đây là cache tái sử dụng sau khi ảnh tải thành công; chưa có xác minh ngoại tuyến trên thiết bị thật, chưa có metadata riêng ghi SHA-256 của từng file ảnh đã tải. Android có thể xóa app cache khi cần dung lượng.

## 3. Fingerprint và tài nguyên client 3D/animation

Fingerprint `19.32.2` có 10.899 mục. Inventory theo phần mở rộng đã đọc được:

| Loại file | Số lượng |
|---|---:|
| `.glb` | 3.759 |
| `.sctx` | 1.602 |
| `.scattachment` | 5.004 |
| `.csv` | 144 |
| `.json` | 169 |
| `.png` | 83 |
| `.mp4` | 2 |
| `.sc` | 1 |

Đây mới là inventory của fingerprint, không phải bằng chứng đã tải, giải mã, dựng texture/material, liên kết đúng Data ID/cấp, hoặc phát được toàn bộ model/animation. Cần có pipeline kiểm tra nhị phân, decoder tương thích và QA so sánh ngoại hình trong game. Hiệu ứng lửa/particle chưa được xác nhận nếu chưa tìm thấy và dựng được tài nguyên gốc.

## 4. Thay đổi trong nhánh kiểm toán

1. Di chuyển 71 override `currentMaxLevel` và 4 ngưỡng Town Hall sang `source.json`; Kotlin đọc metadata nguồn duy nhất.
2. Giữ runtime artwork manifest schema 2 cho đủ 246 ID và đồng bộ trạng thái candidate.
3. Sửa resolver exact-match theo dataId/Base/category/role/level; không fallback sang ảnh sai cấp, sai Base hoặc sai role.
4. Thêm test cho cross-Base, category mismatch, Druid Bear, title đa cấp, asset thiếu Base evidence và URL FanKit `{width}`.
5. Mở rộng matcher/validator để lọc Base, nhận dạng form, alias cấp có bằng chứng và trạng thái `NEEDS_REVIEW`/`REJECTED`.
6. Bật Coil memory/disk/network caching với giới hạn disk cache 128 MiB.
7. Cập nhật manifest, báo cáo coverage và tài liệu nguồn; binary MIME/hash và visual QA vẫn là bước nghiệm thu còn lại.

## 5. Các phần chưa nghiệm thu

- Chưa tải và giải mã toàn bộ 3D/texture/animation từ fingerprint.
- Chưa xác định toàn bộ liên kết asset 3D với từng Data ID và từng cấp.
- Chưa khôi phục/kiểm tra hiệu ứng flame, smoke, glow, sparks và destruction cho các công trình liên quan.
- Kiểm tra binary SHA-256/MIME/size đã đạt 760/760 ở lượt chạy #1028 trên commit `02441e74dbe56aacdb7780258497f7df2f1af558`; lượt chạy bị hủy trước Gradle do commit mới. Cần một lần chạy trọn vẹn trên head cuối để nghiệm thu đồng thời cả binary và Android lint/unit tests/compile. Hash ở artifact là bằng chứng kiểm toán theo lần chạy, không được runtime app pin/đối chiếu lại khi tải ảnh.
- Chưa chạy kiểm thử mất mạng/cache trên thiết bị Android thật.
- Chưa so sánh ảnh ở từng cấp với ảnh chụp game thực tế.
- Chưa hoàn thành audit giao diện mọi danh mục, so sánh cấp, trang 3D và animation.
- Không tạo APK; không merge PR #53.

## 6. File chuẩn

- Catalog: `app/src/main/assets/coc_upgrade/part-01.json` … `part-19.json`.
- Provenance và max-level: `app/src/main/assets/coc_upgrade/source.json`.
- Artwork runtime: `app/src/main/assets/coc_official_artwork.json`.
- Artwork audit: `artwork/official_coc_artwork/manifest.json`.
- Fingerprint: `fingerprint.json`.
- Validator catalog: `.github/scripts/validate_coc_catalog.py`.
- Validator artwork: `.github/scripts/validate_official_game_assets.py`.
- Đồng bộ FanKit: `.github/scripts/sync_official_fankit_assets.py`.

**Kết luận:** catalog 246 ID và coverage artwork đã được định lượng, provenance được tách bạch; resolver/cache/validation đang được hoàn thiện trên branch riêng. Kho dữ liệu tổng thể chưa đạt nghiệm thu cuối cùng cho tới khi hoàn tất giải mã 3D/animation, hash/cache offline, QA thực tế và các kiểm thử Android.
