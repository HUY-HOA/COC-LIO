# Ký APK COC-LIO bằng khóa riêng

Khóa ký là định danh lâu dài của ứng dụng Android. Giữ an toàn file keystore và các mật khẩu. Không tải keystore lên GitHub, không commit vào kho mã và không gửi khóa hoặc mật khẩu qua cuộc trò chuyện.

## 1. Dùng keystore AILIO dùng chung

COC-LIO dùng cùng keystore ký Release AILIO với AUTU-LIO và GPS-LIO theo cấu hình đã chọn. Không tạo keystore COC-LIO mới hoặc tự đổi khóa giữa các phiên bản. Lưu file keystore và mật khẩu ở nơi an toàn, có bản sao dự phòng ngoại tuyến. Việc dùng chung chứng thư ký khiến cả ba ứng dụng cùng chịu ảnh hưởng nếu khóa bị lộ; không đưa file keystore hoặc mật khẩu vào repository.

## 2. Lấy SHA-1

Chạy:

```bash
keytool -list -v -keystore "<đường-dẫn-file-keystore- AILIO>" -alias "<giá-trị-AILIO_KEY_ALIAS>"
```

Dùng SHA-1 để tạo Android OAuth Client cho package `com.huyhoa.coclio` trong cùng dự án Google Cloud với Web OAuth Client. Với bản release do GitHub Actions ký, ưu tiên SHA-1 in ra ở bước kiểm tra chứng thư release trong log build.

## 3. Mã hóa keystore thành Base64

PowerShell:

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes(".\coclio-release.jks")) | Set-Content -NoNewline ".\coclio-release.base64"
```

Linux/macOS/Termux:

```bash
base64 -w 0 <AILIO_KEYSTORE_FILE> > ailio-release.base64
```

File Base64 vẫn là dữ liệu bí mật vì có thể khôi phục keystore.

## 4. GitHub Actions Secrets

Thêm bốn secret ký APK:

| Name | Giá trị |
|---|---|
| `AILIO_KEYSTORE_BASE64` | Nội dung file Base64 |
| `AILIO_KEYSTORE_PASSWORD` | Mật khẩu keystore |
| `AILIO_KEY_ALIAS` | Alias chính xác của keystore AILIO đang dùng |
| `AILIO_KEY_PASSWORD` | Mật khẩu khóa |

Web OAuth Client ID là mã định danh công khai, không phải Client Secret. Đặt cùng một giá trị trong Android resource `app/src/main/res/values/strings.xml` với tên `default_web_client_id` và trong `backend/wrangler.jsonc` ở `vars.GOOGLE_CLIENT_ID`. Không cần GitHub Secret `GOOGLE_WEB_CLIENT_ID` và không tạo Worker Secret `GOOGLE_CLIENT_ID`.

Dùng cùng một keystore release cho các bản cập nhật để cài đè phiên bản cũ. Chỉ build APK khi có yêu cầu build rõ ràng.
