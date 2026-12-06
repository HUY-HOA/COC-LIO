# COC-LIO — Danh mục nguồn tài sản hình ảnh

**Ngày rà soát:** 06/12/2026  
**Phạm vi:** Artwork Clash of Clans/Supercell được hiển thị hoặc đóng gói trong COC-LIO.

## Trạng thái hiện tại

| Thành phần | Vị trí | Nguồn | Trạng thái |
|---|---|---|---|
| Biểu tượng trung tính cho công trình, tường, bẫy, quân đội, anh hùng, thần chú, linh thú, trang bị và hộ vệ | `app/src/main/res/drawable/ic_coc_*.xml` và `CocAssets.placeholderIconBySection` | Vector do AILIO tự vẽ; ánh xạ theo nhóm JSON | Placeholder; không phải artwork chính thức |
| Artwork công trình, quân đội, anh hùng từng tải từ URL trong `CocAssets.kt` | Không còn tải trong ứng dụng | Kho mirror cộng đồng, không phải kênh phân phối chính thức của Supercell | Đã vô hiệu hóa; không dùng trong bản phát hành |
| Huy hiệu/ảnh được trả trực tiếp bởi Clash of Clans Developer API | Theo URL thực tế trong phản hồi API | API chính thức của Supercell | Chỉ dùng đúng trường URL API trả về; không tự suy đoán URL |

Hiện chưa có tệp artwork Fan Kit chính thức nào được xác minh và đóng gói trong repository. Ứng dụng dùng placeholder vector theo từng nhóm JSON, không gọi placeholder là ảnh game gốc. Không dùng ảnh từ wiki, kho mirror, trang tổng hợp hoặc kết quả tìm kiếm.

Supercell mô tả Fan Kit là bộ sưu tập nhân vật, yếu tố thương hiệu, minh họa và biểu tượng, mở cho cả người ngoài chương trình Creators. Tuy nhiên, hiện chưa xác minh được trong cổng Fan Kit một gói tài sản đầy đủ ánh xạ cho từng ID/cấp của toàn bộ 246 mục trong danh mục COC-LIO. Không tự suy đoán URL ảnh hoặc gắn ảnh gần giống.

## Nguồn chính thức để bổ sung sau

- **Giới thiệu Fan Kit của Supercell Creators:** https://creators.supercell.com/en/features/fankit — Supercell xác nhận đây là kho asset chính thức gồm nhân vật, branding, illustrations và icons; điều kiện sử dụng vẫn theo Fan Content Policy.

- **Supercell Fan Kit:** https://fankit.supercell.com/  
  Cổng Fan Kit chính thức có bộ sưu tập nhân vật, yếu tố thương hiệu, minh họa và biểu tượng. Cần lấy tệp gốc trực tiếp từ cổng này, lưu đường dẫn/tên tệp và ghi nhận điều khoản cụ thể trước khi thêm vào repository.
- **Supercell Media Center:** https://supercell.com/en/media-center/  
  Trang chính thức giới thiệu Asset Library và dẫn tới portal thương hiệu tại https://brand.supercell.com/media. Chỉ nhận tài sản khi xác minh được nguồn gốc trực tiếp và phạm vi sử dụng.
- **Supercell Fan Content Policy:** https://supercell.com/en/fan-content-policy/  
  Chính sách quy định phạm vi sử dụng tài sản, giới hạn thương mại hóa, cấm sử dụng tài sản trong nội dung quảng bá cheat/hack/exploit, phần mềm tự động hóa, bot hoặc mod trái phép, không được làm người dùng hiểu nhầm Supercell bảo trợ, và yêu cầu thông báo không chính thức dễ đọc khi dùng Supercell Assets.
- **Clash of Clans Developer API:** https://developer.clashofclans.com/  
  Chỉ sử dụng các URL ảnh được API chính thức trả về cho đối tượng tương ứng, ví dụ huy hiệu bang hội/League khi endpoint có cung cấp.

## Điều kiện bắt buộc trước khi thêm từng ảnh

1. Tệp được tải trực tiếp từ Supercell Fan Kit hoặc API/tài liệu chính thức.
2. Xác minh đúng đối tượng, tên, biến thể, cấp độ và mục đích sử dụng.
3. Ghi lại URL trang nguồn, URL/tên tệp gốc, chủ sở hữu, ngày xác minh và giới hạn giấy phép.
4. Không chỉnh sửa, tách nền, đổi màu hoặc biến đổi artwork nếu chính sách không cho phép.
5. Có tuyên bố dễ đọc trong ứng dụng: **“Đây là tư liệu không chính thức và không được bảo trợ bởi Supercell. Để biết thêm thông tin chi tiết, vui lòng xem Chính sách Nội dung tạo bởi Người hâm mộ của Supercell tại: www.supercell.com/fan-content-policy.”**
6. Nếu không xác minh được quyền sử dụng, giữ placeholder trung tính; không tự thay bằng ảnh từ nguồn khác.

