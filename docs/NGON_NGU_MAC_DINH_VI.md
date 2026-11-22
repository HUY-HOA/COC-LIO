# Quy tắc ngôn ngữ mặc định của COC-LIO

## Quy định bắt buộc

- Tiếng Việt là ngôn ngữ mặc định của toàn bộ giao diện COC-LIO, không phụ thuộc ngôn ngữ hệ thống của điện thoại.
- Mọi nội dung do ứng dụng tự hiển thị phải dùng tiếng Việt: đăng nhập, hồ sơ, trang làng, dữ liệu JSON, lịch sử, tìm kiếm, tiện ích, cài đặt, cửa sổ nhập JSON nổi, bong bóng và thông báo nền, hộp thoại, trạng thái rỗng, lỗi và hướng dẫn.
- Không hiển thị song ngữ Việt–Anh trong giao diện thông thường. Các chuỗi đầu vào của `AppText.translate` phải là tiếng Việt; hàm này không tự dịch và không đổi ngôn ngữ theo hệ thống.
- Không đưa nguyên văn lỗi tiếng Anh từ Firebase, Google, Android hoặc thư viện vào giao diện. Hãy ánh xạ sang tiếng Việt hoặc dùng thông báo dự phòng tiếng Việt.
- Khi bổ sung tính năng mới, phải viết chuỗi giao diện bằng tiếng Việt ngay từ đầu.

## Nội dung được giữ nguyên

Giữ nguyên COC-LIO, Clash of Clans, Supercell, Google, Firebase, tên công trình/quân/đơn vị theo thuật ngữ game đã chuẩn hóa, JSON, Player Tag, API, mã trạng thái, ID, khóa JSON, cú pháp, định dạng tệp và tên trường dữ liệu. Ưu tiên thuật ngữ tiếng Việt đang dùng trong game; khi cần có thể giữ tên riêng tiếng Anh để không nhầm thực thể.

## Dữ liệu trò chơi chưa có bản dịch

Tên hoặc thông số nhận từ dữ liệu trò chơi được dịch bằng bảng đối chiếu đã xác nhận. Không tự dịch phỏng đoán tên riêng, ID hoặc trường dữ liệu không rõ nghĩa; cần bổ sung bảng dịch có kiểm chứng trước khi hiển thị. Không thay đổi giá trị gốc JSON.

## Giới hạn của nền tảng

Hộp thoại chọn tài khoản Google, bộ chọn tệp và hộp thoại cấp quyền do Android/Google sở hữu theo ngôn ngữ hệ thống. COC-LIO không thể ép ngôn ngữ các màn hình đó; phần do ứng dụng tự tạo vẫn phải là tiếng Việt.

## Kiểm tra khi thay đổi

Rà màn hình chính, từng tab, hồ sơ, JSON, lịch sử đã xóa, tiện ích, cửa sổ nổi, bong bóng, thông báo, quyền và lỗi. Chạy kiểm tra nguồn và kiểm thử liên quan. Chỉ build APK khi người dùng gửi đúng lệnh `BUILD APK`.
