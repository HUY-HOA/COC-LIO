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
| B.O.B’s Hut, Hero Hall, Đền Hộ vệ, Tháp Gai nhọn, Tháp Pháo hoa, Trại lính Tiểu đội, Thần chú Anh hùng | `OfficialCocArtwork.kt` + `CategoryImage` | Tệp gốc từ hai tên miền hỗ trợ chính thức của Supercell: `sc-clashofclans.zendesk.com`, `support.supercell.com` | Đã ánh xạ theo dataId 1000064, 1000071, 1000105, 1000106, 1000107, 1000108, 26000153; ảnh giữ nguyên và vừa khung bằng ContentScale.Fit; lỗi/mất mạng thì dùng vector dự phòng |
| Battle Machine, Battle Copter và 9 quân Builder Base | `OfficialCocArtwork.kt` + `CategoryImage` | Ảnh cá thể được liên kết trong bài Hỗ trợ chính thức “Builder Base Heroes & Troops” | Đã ánh xạ theo dataId 28000003, 28000005, 4000033, 4000034, 4000035, 4000037, 4000038, 4000041, 4000042, 4000070, 4000106; tải HTTPS, ảnh giữ nguyên, vector dự phòng khi lỗi |

Các trường `images` chứa đường dẫn ảnh tương đối từ dữ liệu cộng đồng đã được xóa khỏi `part-14.json`, `part-15.json` và `part-16.json` (133 trường); chi phí, thời gian, cấp độ và chỉ số không bị thay đổi. CI hiện kiểm tra để ngăn các trường ảnh này quay trở lại.

Hiện chưa truy xuất được danh sách tệp gốc từ danh mục Fan Kit vì cổng dùng nội dung động. Đã xác minh Capital Gold Mini từ bài Rewards và 18 ảnh game riêng lẻ: hai công trình B.O.B’s Hut và Hero Hall, năm mục TH19 (gồm Trại lính Tiểu đội), hai Anh hùng Builder Base và chín quân Builder Base. Các ảnh được tải trực tiếp từ tên miền hỗ trợ Supercell, không lấy từ wiki, kho mirror, trang tổng hợp hoặc kết quả tìm kiếm ảnh. Ảnh chỉ được co giãn vừa khung, không crop, đổi màu hoặc chỉnh sửa. Khi ngoại tuyến hoặc ảnh lỗi, app hiển thị vector nội bộ dự phòng. Các mục công trình, quân, tướng và vật phẩm chưa có artwork Supercell đúng đối tượng vẫn dùng vector trung tính do AILIO tự vẽ. Nhóm tài nguyên đã có bộ minh họa riêng cho COC-LIO; không được gọi các ảnh này là artwork Supercell.

Supercell mô tả Fan Kit là bộ sưu tập nhân vật, yếu tố thương hiệu, minh họa và biểu tượng, mở cho cả người ngoài chương trình Creators. Tuy nhiên, hiện chưa xác minh được trong cổng Fan Kit một gói tài sản đầy đủ ánh xạ cho từng ID/cấp của toàn bộ 246 mục trong danh mục COC-LIO. Không tự suy đoán URL ảnh hoặc gắn ảnh gần giống.

| Biểu tượng Capital Gold Mini (Vàng Thủ đô) | `CocGameIcons.kt` + `app/build.gradle.kts` | Ảnh riêng lẻ từ bài “Rewards” trên cổng Hỗ trợ Clash of Clans chính thức: `sc-clashofclans.zendesk.com/hc/article_attachments/49530526075675` | Ảnh gốc vẫn được xác minh và đóng gói ở bước build; giao diện ưu tiên ảnh Supercell `coc_official_resource_capital_gold` khi có trong APK, còn minh họa riêng `coc_resource_capital_gold.webp` làm dự phòng |
| Hiệu ứng động cho tài nguyên, vector dự phòng và ảnh Supercell | `CocResourceAnimation.kt`, `AnimatedCocVillageIcon.kt`, `OfficialCocArtwork.kt` | Kotlin + Jetpack Compose Canvas/Animation; hiệu ứng được vẽ độc lập phía sau ảnh/vector | Giữ nguyên artwork gốc; hiệu ứng chỉ là lớp trang trí riêng |

## Bộ icon tài nguyên minh họa riêng cho COC-LIO

Ngày 06/12/2026 đã tạo và tách riêng sáu biểu tượng 3D theo phong cách hoạt hình của game, nền trong suốt, định dạng WebP 160×160. Các ảnh được đóng gói trực tiếp trong Android resources và dùng bởi `CocResourceIcon`:

| Tài nguyên | Android drawable |
|---|---|
| Gold / Vàng | `coc_resource_gold.webp` |
| Elixir / Tiên dược | `coc_resource_elixir.webp` |
| Dark Elixir / Hắc tiên dược | `coc_resource_dark_elixir.webp` |
| Capital Gold / Vàng Thủ đô | `coc_resource_capital_gold.webp` |
| Builder Gold / Vàng Thợ xây | `coc_resource_builder_gold.webp` |
| Builder Elixir / Tiên dược Thợ xây | `coc_resource_builder_elixir.webp` |

Đây là artwork minh họa được tạo riêng cho COC-LIO, không phải hình ảnh gốc hoặc tài sản chính thức của Supercell. Năm icon Gold, Elixir, Dark Elixir, Builder Gold và Builder Elixir được dùng trực tiếp; Capital Gold chỉ dùng ảnh này khi ảnh Supercell đã xác minh không có trong APK. Các tên resource Android và ánh xạ runtime được giữ độc lập với bộ ảnh Supercell đã xác minh.

## Tệp artwork chính thức đã xác minh và đang sử dụng

Các URL sau là tệp ảnh gốc riêng lẻ được liên kết trực tiếp trong bài viết của cổng Hỗ trợ Clash of Clans chính thức. Ảnh được đối chiếu với đúng đối tượng trên bài viết trước khi ánh xạ:

### Icon tài nguyên

| Tên | URL tệp gốc | Trang nguồn | Cách dùng |
|---|---|---|---|
| Capital Gold Mini / Vàng Thủ đô | https://sc-clashofclans.zendesk.com/hc/article_attachments/49530526075675 | https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529090161563-Rewards | Tải ở build-time, đóng gói dưới tên `coc_official_resource_capital_gold`; giao diện ưu tiên hiển thị ảnh gốc, minh họa riêng `coc_resource_capital_gold.webp` chỉ dùng làm dự phòng. |

Chưa tìm được tệp icon riêng tương đương từ nguồn Supercell công khai cho Gold, Elixir, Dark Elixir, Builder Gold và Builder Elixir. Các biểu tượng Gold, Elixir, Dark Elixir, Builder Gold và Builder Elixir hiện dùng minh họa tự tạo cho COC-LIO, không phải artwork gốc của Supercell. Capital Gold có ảnh tự tạo dự phòng nhưng vẫn ưu tiên artwork Supercell đã xác minh khi ảnh đó được đóng gói. Không dùng ảnh chụp giao diện chứa icon làm ảnh thay thế, không cắt/ghép ảnh chụp màn hình.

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

Trong quá trình build Android, Gradle task `downloadOfficialCocArtwork` tải từng ảnh từ các URL Supercell đã xác minh, kiểm tra HTTPS, tên miền, content type, chữ ký PNG/WebP/JPEG và giới hạn 10 MB, rồi đưa vào resource `drawable-nodpi` được đóng gói trong APK. Khi app chạy, `OfficialCocArtwork.kt` ưu tiên resource cục bộ nên ảnh đã tải thành công vẫn hiển thị khi ngoại tuyến. Nếu build không tải được một tệp, app giữ vector dự phòng và có thể tải ảnh trực tiếp từ URL Supercell khi có mạng. Không ánh xạ ảnh banner, ảnh chụp màn hình hoặc ảnh ghép vào item riêng lẻ.

## Tài nguyên chính thức bổ sung đã đối chiếu

- **Builder Base Heroes & Troops:** https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529094478875-Builder-Base-Heroes-Troops — các ảnh nhân vật/quân riêng lẻ có nhãn Battle Machine, Battle Copter, Boxer Giant, Bomber, Cannon Cart, Hog Glider, Sneaky Archer, Beta Minion, Baby Dragon, Night Witch, Power P.E.K.K.A và Electrofire Wizard. Chỉ các ID đã có trong catalogue và đã ánh xạ đúng mới được sử dụng.
- **Builders & Builder's Huts:** https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529083123227-Builders-Builder-s-Huts — ảnh B.O.B's Hut được ánh xạ theo dataId 1000064.
- **About Heroes & Pets:** https://sc-clashofclans.zendesk.com/hc/en-us/articles/49529108034843-About-Heroes-Pets — ảnh Hero Hall riêng trên tên miền support.supercell.com, được ánh xạ theo dataId 1000071.
- **What's New? (Town Hall 19):** https://sc-clashofclans.zendesk.com/hc/en-us/articles/58611139541915-What-s-New — ảnh riêng Guardian Shrine, Spiky Tower, Firecracker Tower và Heroic Spell.

## Nguồn chính thức để tiếp tục tìm kiếm

- **Giới thiệu Fan Kit của Supercell Creators:** https://creators.supercell.com/en/features/fankit — Supercell xác nhận đây là kho asset chính thức gồm nhân vật, branding, illustrations và icons; điều kiện sử dụng vẫn theo Fan Content Policy.

- **Supercell Fan Kit:** https://fankit.supercell.com/  
  Cổng Fan Kit chính thức có bộ sưu tập nhân vật, yếu tố thương hiệu, minh họa và biểu tượng. Cần lấy tệp gốc trực tiếp từ cổng này, lưu đường dẫn/tên tệp và ghi nhận điều khoản cụ thể trước khi thêm vào repository.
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
6. Nếu không xác minh được quyền sử dụng, giữ placeholder trung tính; không tự thay bằng ảnh từ nguồn khác.

