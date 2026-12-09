# COC-LIO — Danh mục nguồn tài sản hình ảnh

**Ngày rà soát:** 09/12/2026  
**Phạm vi:** Snapshot ID cộng đồng trong `docs/data/coc_id_catalog_2026-12-09.json` và ảnh trong revision đã ghim của ClashKingAssets.

## Nguồn và tính chất dữ liệu

- Danh mục ID: `docs/data/coc_id_catalog_2026-12-09.json`, nhánh `data/coc-id-catalog-2026-12-09`.
- Trạng thái: snapshot nghiên cứu tổng hợp từ dữ liệu cộng đồng; **không phải registry ID chính thức của Supercell**.
- Nguồn ảnh chính: [ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets), CDN [assets.clashk.ing](https://assets.clashk.ing/).
- Revision ảnh: `996a639ec887560bead815f76bc3942d1c931930`.
- Giấy phép repository: GPL-3.0; giấy phép này không chuyển quyền sở hữu hình ảnh Clash of Clans từ chủ sở hữu gốc.

## Kết quả đối chiếu

| Nhóm | Có ảnh cộng đồng | Tổng |
|---|---:|---:|
| Tất cả bản ghi catalog | 1.089 | 1.221 |
| ID `dataId` | 1.083 | 1.212 |
| Crafted defense ID | 6 | 6 |
| Building variant ID | 0 | 3 |
| Vật phẩm kho (magic items/snacks/chests/resources) | 64 | 64 |
| Static references (league/labels) | 148 | 148 |
| Resource image keys | 17 | 17 |

Có **2.130 đường dẫn ảnh** được tham chiếu trong các bản ghi item đã ghép. Các đường dẫn này được đối chiếu với cây tệp của revision đã ghim; đây là kiểm tra đường dẫn và tên file, không phải kiểm tra thủ công từng pixel của toàn bộ ảnh.

### Theo nhóm đối tượng

| Nhóm | Có ảnh | Tổng |
|---|---:|---:|
| Công trình | 79 | 80 |
| Quân | 112 | 112 |
| Chướng ngại vật | 52 | 55 |
| Bẫy | 12 | 12 |
| Trang trí | 194 | 245 |
| Phép | 21 | 21 |
| Anh hùng | 8 | 8 |
| Skin | 283 | 339 |
| Cảnh quan | 77 | 95 |
| Thú cưng | 12 | 12 |
| Mảnh nhà Clan Capital | 163 | 163 |
| Trang bị anh hùng | 43 | 43 |
| Trợ thủ | 4 | 4 |
| Phòng thủ theo mùa | 6 | 6 |
| Hộ vệ | 3 | 3 |
| Emote | 20 | 20 |
| Biến thể công trình | 0 | 3 |

### 132 bản ghi chưa ghép được ảnh

| Trạng thái catalog | Số bản ghi | Xử lý |
|---|---:|---|
| `legacy_needs_current_verification` | 114 | Giữ trong danh sách kiểm toán; nhiều ID cũ/đồ trang trí unused cần xác minh lại. |
| `candidate` | 14 | Đối chiếu tiếp với ảnh đúng tên/ID và điều khoản nguồn. |
| `unknown` | 1 | `103000033 Hot Candle - HP`; không thay bằng ảnh toàn bộ Hot Candle khi chưa có ảnh đúng module. |
| `not_export_group` | 3 | `119000000` Wizard Hall, `119000001` Archer Hall, `119000002` Barbarian Hall; đây là `variantId`, không phải `dataId` thông thường. |

14 candidate gồm 12 skin WWE/Clash-O-Ween (`52000323`, `52000324`, `52000335`, `52000336`, `52000351`, `52000352`, `52000355`, `52000356`, `52000368`, `52000369`, `52000380`, `52000381`) và hai cảnh quan Money in the Bank (`60000094`) và Cosmic Portals (`60000096`). Một số kho wiki có trang và ảnh riêng cho các skin này, nhưng việc xuất hiện trên wiki không đồng nghĩa cho phép tái sử dụng ảnh trong ứng dụng. Các điều khoản của The Village Vault giới hạn quyền truy cập ở phạm vi cá nhân/phi thương mại và cấm thu thập tự động khi chưa có chấp thuận; vì vậy các ảnh đó chưa được thêm vào runtime. Không dùng ảnh Skin/Scenery khác chỉ vì tên tương tự.

## Tách namespace ID

Không gộp các loại định danh sau thành một bảng `dataId` duy nhất:

- `dataId`: ID đối tượng trong snapshot Village Export.
- `craftedDefenseId`: ID phòng thủ chế tạo.
- `variantId`: ID biến thể nằm bên trong một công trình.
- `inventoryStaticId`: ID vật phẩm kho.
- `staticReferenceId`: ID hạng giải đấu, league, player label và clan label.
- `emoteSetGroupId`: ID nhóm emote.
- `craftedDefenseModuleId`: ID module của phòng thủ chế tạo.

Mỗi nhóm có thể có hình ảnh riêng nhưng không thể thay thế lẫn nhau.

## Cách ứng dụng tải ảnh

- Runtime manifest: `app/src/main/assets/coc_artwork.json`.
- Bộ phân giải: `app/src/main/java/com/coc/lio/CocArtwork.kt`.
- Chỉ chấp nhận HTTPS từ hostname `assets.clashk.ing`.
- Công trình/phòng thủ chọn theo đúng cấp khi có ảnh cấp tương ứng; icon thực thể dùng ảnh icon/portrait đã ghép.
- Các mục phụ được đọc từ JSON (`decos`, `obstacles`, `skins`, `sceneries`, `house_parts`) hiển thị ảnh thu nhỏ khi ID có trong manifest.
- Dữ liệu kho, league và nhãn đã có ánh xạ trong manifest; giao diện chỉ hiển thị những nhóm khi có luồng dữ liệu thực tế tương ứng.
- Không đóng gói hàng nghìn ảnh game vào Android resources. Khi ngoại tuyến và ảnh chưa được cache, ảnh có thể không hiện; phân tích JSON vẫn hoạt động.
- Giữ `ic_launcher_foreground.webp` vì đây là artwork nhận diện COC-LIO, không phải ảnh đối tượng Clash of Clans.

## Quy trình kiểm soát

1. Nguồn ưu tiên đầu tiên: kho cộng đồng đã chuẩn bị sẵn, hiện tại là ClashKingAssets.
2. Khi thiếu ảnh, kiểm tra repository cộng đồng khác hoặc wiki để xác định đối tượng, nhưng không tự động hotlink/reuse ảnh nếu chưa có quyền sử dụng rõ ràng.
3. Nếu chỉ còn ảnh từ Supercell official, báo chủ dự án ID/tên và không tự động dùng.
4. Không gán ảnh gần giống; mục chưa xác minh phải ở danh sách `unmatched_items`.
5. Chạy `python3 .github/scripts/build_community_coc_artwork.py --check` để bảo đảm manifest tái tạo được từ catalog và revision ảnh đã ghim.
6. Chạy `python3 .github/scripts/validate_coc_artwork.py` để kiểm tra nguồn, URL, ID và tệp ảnh trong Android resources.

## Bản quyền và ghi công

Ghi công **ClashKing Assets / clashk.ing** theo yêu cầu của kho nguồn. GPL-3.0 của repository không chuyển quyền sở hữu artwork Clash of Clans; hình ảnh game vẫn thuộc chủ thể quyền tương ứng. COC-LIO là ứng dụng fan không chính thức, không được Supercell liên kết, tài trợ hoặc chứng thực. Việc phát hành phải tuân thủ [Supercell Fan Content Policy](https://supercell.com/en/fan-content-policy/).

## Tệp liên quan

- `docs/data/coc_id_catalog_2026-12-09.json`: snapshot ID đầu vào.
- `artwork/community_coc_artwork/asset_index.json`: danh sách đường dẫn ảnh theo revision đã ghim.
- `artwork/community_coc_artwork/catalog.json`: bản sao audit danh mục ID.
- `app/src/main/assets/coc_artwork.json`: manifest runtime.
- `artwork/community_coc_artwork/manifest.json`: manifest kiểm toán.
- `.github/scripts/build_community_coc_artwork.py`: bộ tạo manifest.
- `.github/scripts/validate_coc_artwork.py`: validator.
