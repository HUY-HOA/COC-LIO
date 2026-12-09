# COC-LIO — Danh mục nguồn tài sản hình ảnh

**Ngày rà soát:** 09/12/2026  
**Phạm vi:** 246 mục hiện có trong catalogue COC-LIO và 9 biểu tượng tài nguyên.

## Kết quả đối chiếu

| Hạng mục | Kết quả |
|---|---:|
| Catalogue có đường dẫn ảnh cộng đồng | **246/246 (100%)** |
| Ảnh công trình theo cấp và icon thực thể được tham chiếu | **1.040** |
| Icon tài nguyên | **9/9** |
| Mục chỉ có ảnh từ nguồn chính thức Supercell | **0** |
| Mục còn thiếu ảnh trong catalogue hiện tại | **0** |

Nguồn ảnh hiện tại: [ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets), CDN [assets.clashk.ing](https://assets.clashk.ing/). Kho này có các nhóm ảnh công trình, quân đội, máy công thành, tiểu đội, bẫy, anh hùng, thú cưng, trang bị, thần chú, hộ vệ, trợ thủ, trang trí, chướng ngại vật, cảnh quan và skin. README của kho nêu cách truy cập CDN và yêu cầu ghi công nguồn ClashKing.

## 15 mục FanKit cũ chưa có ảnh, nay tìm thấy trong ClashKingAssets

- Công trình/phòng thủ: 1000037 Gold Mine (Builder Base), 1000038 Gold Storage (Builder Base), 1000043 Hidden Tesla (Builder Base), 1000044 Cannon (Builder Base), 1000079 Multi-Gear Tower, 1000102 Super Wizard Tower.
- Tiểu đội/bẫy: 4000204 P.E.K.K.A Titan Squad, 4000205 Dragons Squad, 12000020 Giga Bomb.
- Trang bị: 90000042 Henchmen Puppet, 90000044 Metal Pants, 90000047 Noble Iron, 90000056 Stun Blaster, 90000060 Revenge Deck.
- Trợ thủ: 93000000 Builder's Apprentice.

## Phạm vi thực tế của lần làm lại

Con số 246/246 bao phủ catalogue ID hiện có trong COC-LIO, không có nghĩa toàn bộ ảnh trong game đã được đưa vào giao diện. ClashKingAssets còn có các nhóm như decorations (trang trí), obstacles (chướng ngại vật), sceneries (cảnh quan), skins và tài sản Clan Capital. Các nhóm này hiện chưa có catalogue ID hoặc luồng hiển thị tương ứng trong COC-LIO; chúng là phạm vi mở rộng tiếp theo, không tính vào 246 mục trên.

## Cách ứng dụng tải ảnh

- Runtime manifest: `app/src/main/assets/coc_artwork.json`.
- Bộ nạp: `CocArtwork.kt`; chỉ chấp nhận HTTPS từ hostname `assets.clashk.ing`.
- Ảnh được chọn theo dataId, base và level; ảnh công trình dùng đúng cấp, quân/vật phẩm dùng icon đã ánh xạ.
- Dùng Coil để tải ảnh khi cần; không đóng gói hàng nghìn ảnh game vào APK.
- Giữ `ic_launcher_foreground.webp` vì đó là hình thương hiệu COC-LIO, không phải artwork trong game. Giữ các vector XML `ic_coc_*.xml` vì đó là icon UI/điều hướng.
- Khi ngoại tuyến và ảnh chưa nằm trong cache, artwork có thể chưa hiển thị; dữ liệu và phân tích JSON không phụ thuộc ảnh.
- URL badge/league/label trả về từ Clash of Clans API trong tính năng Tra cứu không thuộc manifest này và không bị thay đổi.

## Thứ tự nguồn theo chỉ thị của chủ dự án

1. Kho cộng đồng có sẵn, hiện tại là ClashKingAssets.
2. Nếu thiếu, kiểm tra repository cộng đồng khác và wiki; phải đối chiếu đúng đối tượng, làng, cấp độ và ghi nguồn.
3. Nếu chỉ còn ảnh chính thức Supercell, dừng và báo ID/tên cho chủ dự án; không tự động dùng ảnh đó.

Không gắn ảnh gần giống, không tạo artwork giả và không tự ý crop/đổi màu/biến đổi ảnh gốc.

## Bản quyền và ghi công

ClashKingAssets yêu cầu ghi công và repository dùng GPL-3.0. Giấy phép repository không chuyển quyền sở hữu artwork Clash of Clans — hình ảnh game vẫn thuộc chủ thể quyền tương ứng, bao gồm Supercell. COC-LIO là ứng dụng fan không chính thức, không được Supercell liên kết, tài trợ hoặc chứng thực. Việc phát hành phải tiếp tục tuân thủ [Supercell Fan Content Policy](https://supercell.com/en/fan-content-policy/), nhất là giới hạn mục đích fan content, thương mại hóa và yêu cầu không gây hiểu nhầm về quan hệ với Supercell.

## Tệp liên quan

- `app/src/main/assets/coc_artwork.json`: manifest runtime.
- `artwork/community_coc_artwork/catalog.json`: catalogue ID/tên/base/category.
- `artwork/community_coc_artwork/manifest.json`: manifest kiểm toán, cùng nội dung runtime.
- `.github/scripts/validate_coc_artwork.py`: kiểm tra ID, URL nguồn, cấp độ và ảnh nhị phân trong Android resources.
