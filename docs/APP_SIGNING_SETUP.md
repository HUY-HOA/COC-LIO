# Ký APK COC-LIO bằng khóa riêng

Khóa ký là định danh lâu dài của ứng dụng Android. Giữ an toàn file keystore và các mật khẩu. Không tải keystore lên GitHub, không commit vào kho mã và không gửi khóa hoặc mật khẩu qua cuộc trò chuyện.

## 1. Tạo keystore một lần

Cần Java JDK 17 trở lên. Chạy:

```bash
keytool -genkeypair -v -keystore coclio-release.jks -alias coclio -keyalg RSA -keysize 4096 -validity 10000
```

Lưu file keystore và mật khẩu an toàn, có bản sao dự phòng ngoại tuyến. Không tạo khóa mới cho mỗi phiên bản.

## 2. Lấy SHA-1

Chạy:

```bash
keytool -list -v -keystore coclio-release.jks -alias coclio
```

Dùng SHA-1 để tạo Android OAuth Client cho package `com.huyhoa.coclio` trong cùng dự án Google Cloud với Web OAuth Client. Với bản release do GitHub Actions ký, ưu tiên SHA-1 in ra ở bước kiểm tra chứng thư release trong log build.

## 3. Mã hóa keystore thành Base64

PowerShell:

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes(".\coclio-release.jks")) | Set-Content -NoNewline ".\coclio-release.base64"
```

Linux/macOS/Termux:

```bash
base64 -w 0 coclio-release.jks > coclio-release.base64
```

File Base64 vẫn là dữ liệu bí mật vì có thể khôi phục keystore.

## 4. GitHub Actions Secrets

Thêm bốn secret ký APK:

| Name | Giá trị |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | Nội dung file Base64 |
| `ANDROID_KEYSTORE_PASSWORD` | Mật khẩu keystore |
| `ANDROID_KEY_ALIAS` | Alias, ví dụ `coclio` |
| `ANDROID_KEY_PASSWORD` | Mật khẩu khóa |

Thêm `GOOGLE_WEB_CLIENT_ID` bằng Web OAuth Client ID công khai cho quy trình build Android. Cùng Client ID này phải được cấu hình dưới dạng Secret `GOOGLE_CLIENT_ID` trong Cloudflare Worker. Đây là Client ID công khai, không phải Google Client Secret.

## 5. Cấu hình Worker riêng

GitHub Actions Secret không tự động chuyển thành Cloudflare Secret. Trong Worker `coc-lio-auth-api`, tạo Secret `GOOGLE_CLIENT_ID` với cùng Web OAuth Client ID để máy chủ xác minh Google ID token. Không đặt Google Client Secret vào APK hoặc source code.

Dùng cùng một keystore release cho các bản cập nhật để cài đè phiên bản cũ. Chỉ build APK khi có yêu cầu build rõ ràng.
