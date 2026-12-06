# COC-LIO — Danh mục nguồn tài sản hình ảnh

**Ngày rà soát:** 06/12/2026  
**Phạm vi:** Artwork Clash of Clans/Supercell được hiển thị hoặc đóng gói trong COC-LIO.

## Trạng thái hiện tại

| Thành phần | Vị trí | Nguồn | Trạng thái |
|---|---|---|---|
| Biểu tượng trung tính cho công trình, tường, bẫy, quân đội, anh hùng, thần chú, linh thú, trang bị và hộ vệ | `app/src/main/res/drawable/ic_coc_*.xml` và `CocAssets.placeholderIconBySection` | Vector do AILIO tự vẽ; ánh xạ theo nhóm JSON | Placeholder; không phải artwork chính thức |
| Artwork công trình, quân đội, anh hùng từng tải từ kho mirror cộng đồng | `CocAssets.kt`, `CocAssetCache.kt` và các nhánh tải ảnh trong widget | Kho cộng đồng, không phải kênh phân phối chính thức của Supercell | Đã xóa ánh xạ URL, bộ tải, cache và worker khỏi ứng dụng |
| Ảnh đại diện tài khoản Google trong giao diện quản lý/đăng nhập | `AppFeatures.kt` | Đã thay ảnh URL từ Google bằng biểu tượng tài khoản vector nội bộ | Không tải ảnh hồ sơ bên ngoài |
| Huy hiệu Clan/League/Nhãn trong kết quả Tra cứu API | `CocApiLookupScreen.kt` | URL do payload Clash of Clans API trả về trên miền Supercell `api-assets.clashofclans.com` | Chỉ tải HTTPS, đúng miền và các path `/badges/`, `/leagues/`, `/labels/`; URL khác bị từ chối |
| Bộ ảnh catalogue FanKit Supercell | `sync_official_fankit_assets.py`, `OfficialCocArtwork.kt` | FanKit chính thức, document ID 338; CDN `media.ffycdn.net/eu/supercell/` | Đồng bộ 224/246 mục, 914 ảnh cấp độ; app hiển thị ảnh đúng dataId/cấp độ bằng resource cục bộ; không vector, không ảnh thay thế khi thiếu |
| 18 ảnh công trình, anh hùng và quân riêng lẻ đã xác minh | `OfficialCocArtwork.kt` + `app/build.gradle.kts` | Bài Hỗ trợ Clash of Clans chính thức trên Supercell | Được đóng gói bổ sung làm nguồn ảnh chính thức cho các ID tương ứng nếu không có ảnh FanKit phù hợp; không dùng vector dự phòng |

Các trường `images` chứa đường dẫn ảnh tương đối từ dữ liệu cộng đồng đã được xóa khỏi `part-14.json`, `part-15.json` và `part-16.json` (133 trường); chi phí, thời gian, cấp độ và chỉ số không bị thay đổi. CI hiện kiểm tra để ngăn các trường ảnh này quay trở lại.

Đã kiểm kê cổng FanKit chính thức (document ID 338): 6.073 tài sản được báo cáo, 5.915 ảnh được lập chỉ mục. Bộ đồng bộ lấy được 914 ảnh theo cấp độ cho 224/246 mục catalogue và 9 ảnh tài nguyên chính thức, tổng cộng 923 ảnh (bản CDN 256 px, không crop, không đổi màu hay vẽ lại). 18 ảnh game riêng lẻ từ bài Hỗ trợ chính thức và Capital Gold tiếp tục được đóng gói bổ sung. Tất cả ảnh được lưu trong Android resources để dùng ngoại tuyến. Mục nào chưa tìm được ảnh Supercell khớp chính xác sẽ để trống phần artwork; tuyệt đối không thay bằng vector, ảnh tự tạo, ảnh cộng đồng hoặc hình gần giống.

FanKit đã được lập chỉ mục và đồng bộ qua script `.github/scripts/sync_official_fankit_assets.py`. Hiện còn 22 ID chưa có ảnh khớp chính xác: 1000037, 1000038, 1000043, 1000044, 1000079, 1000097, 1000102, 4000195, 4000204, 4000205, 12000020, 73000017, 90000009, 90000019, 90000042, 90000044, 90000047, 90000049, 90000051, 90000056, 90000060 và 93000000. Các ID này không hiển thị ảnh game; chỉ bổ sung khi xác minh được đúng artwork Supercell.

| Biểu tượng Capital Gold Mini (Vàng Thủ đô) | `CocGameIcons.kt` + `app/build.gradle.kts` | Ảnh riêng lẻ từ bài “Rewards” trên cổng Hỗ trợ Clash of Clans chính thức: `sc-clashofclans.zendesk.com/hc/article_attachments/49530526075675` | Ảnh Capital Gold từ bài Rewards được đóng gói bằng task Gradle, dùng làm fallback chính thức nếu asset FanKit không được đóng gói |
| Hiển thị artwork catalogue | `OfficialCocArtwork.kt`, `CocResourceAnimation.kt` | Android drawable resources | Chỉ hiển thị ảnh Supercell đã xác minh; không render vector thay thế và không tải ảnh runtime từ bên thứ ba |

## Bộ icon tài nguyên chính thức từ Supercell FanKit

Chín biểu tượng tài nguyên được ánh xạ theo tên tệp chính thức trong FanKit, tải từ CDN Supercell và kiểm tra SHA-256. Các drawable có tiền tố `coc_official_fankit_resource_`: Gold, Elixir, Dark Elixir, Capital Gold, Builder Gold, Builder Elixir, Shiny Ore, Glowy Ore và Starry Ore. Nếu không có file resource tương ứng, icon để trống; không dùng ảnh WebP tự tạo hoặc vector làm ảnh thay thế.

## Tệp artwork chính thức đã xác minh và đang sử dụng

Các URL sau là tệp ảnh gốc riêng lẻ được liên kết trực tiếp trong bài viết của cổng Hỗ trợ Clash of Clans chính thức. Ảnh được đối chiếu với đúng đối tượng trên bài viết trước khi ánh xạ:

### Icon tài nguyên

| Tên | URL tệp gốc | Trang nguồn | Cách dùng |
|---|---|---|---|
| Capital Gold Mini / Vàng Thủ đô | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530526075675 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529090161563-Rewards | Tải ở build-time, đóng gói dưới tên `coc_official_resource_capital_gold`; chỉ dùng làm fallback từ nguồn Supercell đã xác minh. |

Các icon tài nguyên hiện dùng ảnh FanKit chính thức đã đồng bộ (9 loại). Không lấy biểu tượng từ ảnh chụp giao diện, wiki, repo cộng đồng hoặc trang tổng hợp.

| Data ID | Đối tượng | URL tệp gốc | Trang nguồn |
|---:|---|---|---|
| 1000064 | B.O.B's Hut | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530518696731 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529083123227-Builders-Builder-s-Huts |
| 1000071 | Hero Hall | https://support.supercell.com/images/CC_HeroHallLevel1.png?v=1780928813 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529108034843-About-Heroes-Pets |
| 1000105 | Guardian Shrine / Đền Hộ vệ | https://sc-clashofclans.zendesk.com/hc/article_attachments/58611139518491 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/58611139541915-What-s-New |
| 1000106 | Squad Barracks / Trại lính Tiểu đội | https://sc-clashofclans.zendesk.com/hc/article_attachments/58611596200603 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/58611583748379-Squads |
| 1000107 | Spiky Tower / Tháp Gai nhọn | https://sc-clashofclans.zendesk.com/hc/article_attachments/58611094815131 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/58611139541915-What-s-New |
| 1000108 | Firecracker Tower / Tháp Pháo hoa | https://sc-clashofclans.zendesk.com/hc/article_attachments/58611094818459 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/58611139541915-What-s-New |
| 26000153 | Heroic Spell / Thần chú Anh hùng | https://sc-clashofclans.zendesk.com/hc/article_attachments/58611139520539 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/58611139541915-What-s-New |
| 28000003 | Battle Machine | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530536905371 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 28000005 | Battle Copter | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530548869659 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000033 | Beta Minion | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530570759451 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000034 | Boxer Giant | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530499033243 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000035 | Bomber | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530482532635 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000037 | Cannon Cart | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530499728411 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000038 | Drop Ship | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530544660763 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000041 | Baby Dragon | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530533191835 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000042 | Night Witch | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530541956635 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000070 | Hog Glider | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530554601883 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |
| 4000106 | Electrofire Wizard | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530570946587 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops |

FanKit được đồng bộ bằng GitHub Actions vào `app/src/main/res/drawable-nodpi`, kèm manifest tại `app/src/main/assets/official_coc_artwork/manifest.json`. Mỗi file được kiểm tra HTTPS, hostname CDN chính thức, định dạng ảnh, giới hạn dung lượng và SHA-256. Gradle task `downloadOfficialCocArtwork` vẫn tải các ảnh hỗ trợ Supercell riêng lẻ đã xác minh. Toàn bộ ảnh được đóng gói để dùng ngoại tuyến; khi không có ảnh chính thức đúng item/cấp độ, ứng dụng không hiển thị ảnh thay thế.

## Tài nguyên chính thức bổ sung đã đối chiếu

- **Builder Base Heroes & Troops:** https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops — các ảnh nhân vật/quân riêng lẻ có nhãn Battle Machine, Battle Copter, Boxer Giant, Bomber, Cannon Cart, Hog Glider, Sneaky Archer, Beta Minion, Baby Dragon, Night Witch, Power P.E.K.K.A và Electrofire Wizard. Chỉ các ID đã có trong catalogue và đã ánh xạ đúng mới được sử dụng.
- **Builders & Builder's Huts:** https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529083123227-Builders-Builder-s-Huts — ảnh B.O.B's Hut được ánh xạ theo dataId 1000064.
- **About Heroes & Pets:** https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529108034843-About-Heroes-Pets — ảnh Hero Hall riêng trên tên miền support.supercell.com, được ánh xạ theo dataId 1000071.
- **What's New? (Town Hall 19):** https://sc-clashofclans.zendesk.com/hc/en-us/articles/58611139541915-What-s-New — ảnh riêng Guardian Shrine, Spiky Tower, Firecracker Tower và Heroic Spell.

## Nguồn chính thức để tiếp tục tìm kiếm

- **Giới thiệu Fan Kit của Supercell Creators:** https://creators.supercell.com/en/features/fankit — Supercell xác nhận đây là kho asset chính thức gồm nhân vật, branding, illustrations và icons; điều kiện sử dụng vẫn theo Fan Content Policy.

- **Supercell Fan Kit:** https://fankit.supercell.com/  
  Cổng Fan Kit chính thức đã được đồng bộ; các lần tìm kiếm tiếp theo tập trung vào 22 ID còn thiếu, chỉ thêm khi xác minh đúng tên, đối tượng và cấp độ.
- **Supercell Media Center:** https://supercell.com/en/media-center/  
  Trang chính thức giới thiệu Asset Library và dẫn tới portal thương hiệu tại https://brand.supercell.com/media. Chỉ nhận tài sản khi xác minh được nguồn gốc trực tiếp và phạm vi sử dụng.
- **Supercell Fan Content Policy:** https://supercell.com/en/fan-content-policy/  
  Chính sách quy định phạm vi sử dụng tài sản, giới hạn thương mại hóa, cấm sử dụng tài sản trong nội dung quảng bá cheat/hack/exploit, phần mềm tự động hóa, bot hoặc mod trái phép, không được làm người dùng hiểu nhầm Supercell bảo trợ, và yêu cầu thông báo không chính thức dễ đọc khi dùng Supercell Assets.
- **Clash of Clans Developer API:** https://developer.clashofclans.com/  
  Chỉ sử dụng URL ảnh do payload Clash of Clans API trả về và được xác thực theo HTTPS + `api-assets.clashofclans.com` + path `/badges/`, `/leagues/` hoặc `/labels/`. Không tự dựng URL hay tải ảnh từ domain thay thế.

## Điều kiện bắt buộc trước khi thêm từng ảnh

1. Tệp được tải trực tiếp từ Supercell Fan Kit hoặc API/tài liệu chính thức.
2. Xác minh đúng đối tượng, tên, biến thể, cấp độ và mục đích sử dụng.
3. Ghi lại URL trang nguồn, URL/tên tệp gốc, chủ sở hữu, ngày xác minh và giới hạn giấy phép.
4. Không chỉnh sửa, tách nền, đổi màu hoặc biến đổi artwork nếu chính sách không cho phép.
5. Có tuyên bố dễ đọc trong ứng dụng: **“Đây là tư liệu không chính thức và không được bảo trợ bởi Supercell. Để biết thêm thông tin chi tiết, vui lòng xem Chính sách Nội dung tạo bởi Người hâm mộ của Supercell tại: www.supercell.com/fan-content-policy.”**
6. Nếu không xác minh được đúng artwork Supercell cho item/cấp độ, để trống ảnh; không tự thay bằng vector, ảnh tự tạo hoặc ảnh từ nguồn khác.

