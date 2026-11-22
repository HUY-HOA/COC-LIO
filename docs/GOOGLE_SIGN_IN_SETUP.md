# Cấu hình Google Sign-In và Cloudflare — COC-LIO

COC-LIO dùng Google Credential Manager trên Android và Cloudflare Worker + D1 để xác thực phiên, lưu hồ sơ tài khoản và quản lý quyền OWNER/CUSTOMER. Firebase SDK không còn là phụ thuộc của APK.

## 1. Google OAuth clients

Trong Google Cloud Console, mở đúng dự án OAuth COC-LIO và bảo đảm có hai OAuth clients thuộc cùng dự án:

- **Web application client**: dùng cùng Client ID cho GitHub Actions Secret `GOOGLE_WEB_CLIENT_ID` và Cloudflare Worker Secret `GOOGLE_CLIENT_ID`.
- **Android client**: package `com.huyhoa.coclio`, SHA-1 khớp chứng thư ký APK release.

Nếu phục vụ tài khoản Google bên ngoài tổ chức, Google Auth Platform → Audience phải là External. Chuyển Publishing status sang In production để bỏ giới hạn Test users.

Không dùng Google Client Secret trong APK. Không gửi Client Secret, khóa riêng hoặc keystore qua cuộc trò chuyện.

## 2. GitHub Actions Secret

Trong repository COC-LIO → Settings → Secrets and variables → Actions, cần có:

| Secret | Nội dung |
|---|---|
| `GOOGLE_WEB_CLIENT_ID` | Web OAuth Client ID công khai của COC-LIO |
| `ANDROID_KEYSTORE_BASE64` | Keystore release mã hóa Base64 |
| `ANDROID_KEYSTORE_PASSWORD` | Mật khẩu keystore |
| `ANDROID_KEY_ALIAS` | Alias của khóa ký |
| `ANDROID_KEY_PASSWORD` | Mật khẩu khóa ký |

Bốn secret ký APK phải tiếp tục giữ nguyên giữa các bản cập nhật để APK mới có thể cài đè bản cũ. Không commit file keystore vào repository.

## 3. Cloudflare Worker

Trong Cloudflare Dashboard, chọn account COC-LIO → Workers & Pages → `coc-lio-auth-api` → Settings → Variables and Secrets.

Tạo **Secret** có tên `GOOGLE_CLIENT_ID` và dán chính Web OAuth Client ID ở mục 1. Đây là Client ID công khai, không phải Client Secret.

Worker cần D1 binding `DB` trỏ tới `coc_lio_auth`, variable `OWNER_EMAIL` là email chủ sở hữu đã xác minh, secret `GOOGLE_CLIENT_ID` và `SESSION_TTL_SECONDS` mặc định 2592000 giây.

Hiện Worker và D1 đã được triển khai, nhưng đăng nhập Google chưa thể hoạt động cho đến khi `GOOGLE_CLIENT_ID` được đặt. Sau khi thêm secret, kiểm tra `/health`: `googleAuthConfigured` và `databaseConfigured` đều phải là `true`.

## 4. Kiểm tra đăng nhập

1. Xác nhận Android OAuth client có package đúng và SHA-1 trùng chứng thư release.
2. Xác nhận Web Client ID trong GitHub Actions và Cloudflare giống nhau.
3. Kiểm tra Worker `/health`.
4. Thử đăng nhập bằng tài khoản chủ sở hữu; xác nhận vai trò OWNER.
5. Thử một tài khoản Google người dùng; xác nhận vai trò CUSTOMER.
6. Chấp thuận thông báo dữ liệu phiên bản 3 trước khi sử dụng tính năng trực tuyến.
7. Thử khóa/mở khóa tài khoản, xóa hồ sơ, đăng xuất và đăng nhập lại.

Tài khoản thường chỉ dùng hồ sơ của chính mình. Chỉ OWNER được xem danh sách tài khoản và thay đổi trạng thái hồ sơ.

## 5. Dữ liệu và quyền riêng tư

Hồ sơ máy chủ lưu thông tin Google cần thiết, vai trò, trạng thái, thời điểm/số lần đăng nhập, metadata phiên và thông tin tối thiểu gồm hãng/model thiết bị, phiên bản Android/ứng dụng. Worker không lưu IP vào hồ sơ tài khoản và đã tắt Workers Logs/observability; hạ tầng Cloudflare vẫn có thể xử lý metadata kết nối cần thiết để định tuyến và bảo vệ dịch vụ.

JSON làng, Player Tag, tên làng, lịch sử nhập, nhắc nâng cấp và dữ liệu widget vẫn lưu cục bộ trên điện thoại. Ứng dụng không tải JSON làng lên Cloudflare.

Các workflow/tệp export Firebase còn lại chỉ phục vụ bảo toàn hồ sơ cũ trong giai đoạn chuyển đổi, không tham gia luồng đăng nhập mới.
