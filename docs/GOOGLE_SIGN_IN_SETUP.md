# Cấu hình Google Sign-In và Cloudflare — COC-LIO

COC-LIO dùng Google Credential Manager trên Android để xác thực danh tính. Cloudflare Worker + D1 xử lý toàn bộ backend ứng dụng: xác minh ID token, tạo phiên đăng nhập, lưu hồ sơ tài khoản, phân quyền OWNER/CUSTOMER và cung cấp API cùng website. Không cần Firebase.

## 1. Google OAuth clients

Trong Google Cloud Console, dự án OAuth COC-LIO cần có hai OAuth clients thuộc cùng một dự án:

- **Web application client**: Web Client ID dùng làm audience của Google ID token. Đây là mã định danh công khai, không phải Client Secret.
- **Android client**: package `com.huyhoa.coclio`, SHA-1 phải khớp chứng thư của APK Release đang phát hành.

Trong Google Auth Platform → Audience, chọn External nếu tài khoản Google ngoài tổ chức cần đăng nhập. Chuyển Publishing status sang In production để bỏ giới hạn Test users khi sẵn sàng phát hành.

Không đưa Google Client Secret hoặc khóa riêng vào APK, repository hay GitHub Actions.

## 2. Đặt Web Client ID giống GPS-LIO

Dùng cùng một Web Client ID tại hai vị trí:

1. Android resource `app/src/main/res/values/strings.xml`, tên resource `default_web_client_id`.
2. `backend/wrangler.jsonc`, trong `vars.GOOGLE_CLIENT_ID`.

Hai giá trị phải giống hệt nhau. Android Credential Manager dùng resource `default_web_client_id`; Worker dùng `env.GOOGLE_CLIENT_ID` để xác minh audience.

Không lưu Web Client ID trong GitHub Secret `GOOGLE_WEB_CLIENT_ID`. Không dùng Google Client Secret thay cho Client ID.

## 3. GitHub Actions Secrets

Repository COC-LIO chỉ cần các giá trị bảo mật sau:

| Secret | Mục đích |
|---|---|
| `CLOUDFLARE_API_TOKEN` | Triển khai Worker và áp dụng D1 migrations |
| `CLOUDFLARE_ACCOUNT_ID` | Chọn đúng tài khoản Cloudflare khi chạy Wrangler |
| `AILIO_KEYSTORE_BASE64` | Keystore ký APK Release |
| `AILIO_KEYSTORE_PASSWORD` | Mật khẩu keystore |
| `AILIO_KEY_ALIAS` | Alias khóa ký |
| `AILIO_KEY_PASSWORD` | Mật khẩu khóa ký |

Bốn secret ký APK `AILIO_*` phải có trong Repository secrets của từng kho GitHub. AUTU-LIO, COC-LIO và GPS-LIO đang dùng chung bộ tên secret và keystore AILIO; các bản cập nhật phải tiếp tục dùng đúng chứng thư này để cài đè bản cũ. Không commit file keystore vào repository.

## 4. Cloudflare Worker và D1

- Worker: `coc-lio-auth-api`
- D1 database: `coc_lio_auth`
- D1 binding: `DB`
- Public API: `https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev`
- Cấu hình Google: `vars.GOOGLE_CLIENT_ID` trong `backend/wrangler.jsonc`
- Thời hạn session mặc định: 2.592.000 giây.

Workflow `.github/workflows/deploy-coclio-website.yml` áp dụng D1 migrations, triển khai Worker và website assets, sau đó kiểm tra `/health`. Không cần chạy `wrangler secret put GOOGLE_CLIENT_ID`.

`OWNER_EMAIL` chỉ cần thiết nếu khởi tạo một hồ sơ OWNER mới trên D1 trống. D1 hiện giữ một hồ sơ OWNER để bạn tiếp tục quản trị; không xóa hồ sơ đó trong lúc dọn tài khoản thử nghiệm.

## 5. Kiểm tra đăng nhập

1. Xác nhận Android OAuth client có package đúng và SHA-1 trùng chứng thư Release.
2. Xác nhận Web Client ID trong Android resource và Worker vars giống hệt nhau.
3. Mở `/health`; `googleAuthConfigured` và `databaseConfigured` phải là `true`.
4. Đăng nhập bằng tài khoản OWNER; xác nhận có quyền quản trị.
5. Thử tài khoản Google khác; xác nhận được cấp vai trò CUSTOMER.
6. Kiểm tra chấp thuận điều khoản, khóa/mở khóa tài khoản, đăng xuất và đăng nhập lại.

