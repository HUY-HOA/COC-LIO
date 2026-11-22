# Cấu hình Google Sign-In và Cloudflare — COC-LIO

COC-LIO dùng Google Credential Manager trên Android và Cloudflare Worker + D1 cho toàn bộ xác thực, phiên đăng nhập, hồ sơ tài khoản và quyền OWNER/CUSTOMER. Không còn Firebase SDK, Firebase Authentication, Firestore, Firebase Hosting, workflow triển khai hoặc script migration Firebase trong mã nguồn COC-LIO. Google OAuth vẫn được dùng trực tiếp để xác thực danh tính; Cloudflare là backend của ứng dụng.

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
| `GOOGLE_WEB_CLIENT_ID` | Web OAuth Client ID công khai của COC-LIO; cũng được dùng để cấu hình Worker secret `GOOGLE_CLIENT_ID` |
| `ANDROID_KEYSTORE_BASE64` | Keystore release mã hóa Base64 |
| `ANDROID_KEYSTORE_PASSWORD` | Mật khẩu keystore |
| `ANDROID_KEY_ALIAS` | Alias của khóa ký |
| `ANDROID_KEY_PASSWORD` | Mật khẩu khóa ký |
| `CLOUDFLARE_API_TOKEN` | Token Cloudflare có quyền Workers Scripts: Edit và D1: Edit trên account COC-LIO để workflow cấu hình Worker, chạy migration D1 và triển khai website |

Bốn secret ký APK phải tiếp tục giữ nguyên giữa các bản cập nhật để APK mới có thể cài đè bản cũ. Không commit file keystore vào repository.

## 3. Cloudflare Worker

Workflow `.github/workflows/deploy-coclio-website.yml` tự đặt Worker Secret `GOOGLE_CLIENT_ID` bằng cùng giá trị `GOOGLE_WEB_CLIENT_ID` rồi triển khai Worker và website assets. Workflow cần GitHub Actions secret `CLOUDFLARE_API_TOKEN` có quyền triển khai Worker trong account COC-LIO. Không cần chép Client ID vào mã nguồn hoặc APK.

Khi cấu hình thủ công, mở Cloudflare → Workers & Pages → `coc-lio-auth-api` → Settings → Variables and Secrets, rồi tạo Secret `GOOGLE_CLIENT_ID` bằng Web OAuth Client ID. Đây là Client ID công khai, không phải Client Secret.

Worker cần D1 binding `DB` trỏ tới `coc_lio_auth`, Secret `GOOGLE_CLIENT_ID` và `SESSION_TTL_SECONDS` mặc định 2592000 giây. `OWNER_EMAIL` chỉ là cấu hình tùy chọn khi khởi tạo một hồ sơ chủ sở hữu mới; hồ sơ OWNER hiện có đã được giữ trong D1 nên không cần khai báo lại.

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

