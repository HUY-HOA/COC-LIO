# COC-LIO Cloudflare Auth API

COC-LIO dùng Cloudflare Worker + D1 làm backend duy nhất cho xác thực Google, hồ sơ tài khoản, phân quyền và phiên đăng nhập. APK Android không tích hợp Firebase SDK. JSON làng và lịch sử JSON tiếp tục được lưu cục bộ trên điện thoại, không tải lên máy chủ.

## Tài nguyên Cloudflare

- Worker: `coc-lio-auth-api`
- D1 database: `coc_lio_auth`
- Database ID: `124bcbff-c580-4d58-8a4b-1879bfa78b24`
- API base URL: `https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev`
- D1 binding: `DB`
- Public website assets: `website/` are bundled into the same Worker using Workers Static Assets.

## Đăng nhập và phân quyền

- Android Credential Manager lấy Google ID token từ Web OAuth Client ID.
- Worker xác minh chữ ký RS256, issuer, audience, hạn token, email đã xác minh và nonce dùng một lần.
- Worker cấp bearer session ngẫu nhiên; chỉ hash của token được lưu trong D1.
- Hồ sơ OWNER đã nhập vào D1 được giữ nguyên. Tài khoản Google mới được cấp vai trò CUSTOMER.
- Chỉ OWNER được xem danh sách tài khoản, khóa/mở khóa và xóa hồ sơ.
- Không sử dụng access token của Google làm session token của ứng dụng.

## Cấu hình Worker

Bắt buộc:

- Secret `GOOGLE_CLIENT_ID`: cùng Web OAuth Client ID công khai được lưu trong GitHub Actions secret `GOOGLE_WEB_CLIENT_ID`.
- D1 binding `DB`: trỏ tới database `coc_lio_auth`.

Tùy chọn:

- Variable `OWNER_EMAIL`: chỉ dùng khi khởi tạo một hồ sơ OWNER mới. Hồ sơ OWNER hiện tại đã tồn tại trong D1 nên không cần khai báo lại.
- Variable `GOOGLE_ALLOWED_AZP`: danh sách Android OAuth Client ID, phân tách bằng dấu phẩy, chỉ khi token có claim `azp` riêng.
- Variable `SESSION_TTL_SECONDS`: thời hạn phiên, mặc định 2592000 giây.

Không đặt Google Client Secret, Cloudflare API token, service-account key hoặc private key vào APK hay mã nguồn.

## API

- `GET /health`
- `GET /terms` — Điều khoản sử dụng
- `GET /privacy` — Chính sách quyền riêng tư
- `POST /api/auth/challenge`
- `POST /api/auth/google`
- `GET /api/auth/me`
- `POST /api/auth/logout`
- `POST /api/account/consent`
- `PATCH /api/account/profile`
- `GET /api/admin/accounts`
- `PATCH /api/admin/accounts/:googleSub`
- `DELETE /api/admin/accounts/:googleSub`

Trang chủ, Điều khoản, Chính sách quyền riêng tư, `robots.txt` và `sitemap.xml` được phân phối bằng Cloudflare Workers Static Assets; các đường dẫn API và `/health` chạy qua Worker cùng D1. Không dùng dịch vụ hosting tách rời.

## Dữ liệu và quyền riêng tư

D1 lưu định danh Google, email đã xác minh, tên/ảnh hồ sơ, vai trò, trạng thái truy cập, phiên bản đồng ý, thời điểm/số lần đăng nhập và session hash. Thông tin kỹ thuật được giới hạn ở hãng/model thiết bị và phiên bản Android/ứng dụng.

JSON làng, Player Tag, tên làng, lịch sử nhập, nhắc nâng cấp và dữ liệu widget vẫn lưu trên thiết bị. Worker không nhận nội dung JSON làng.

Google OIDC subject (`google_sub`) là định danh tài khoản duy nhất. Mã định danh từ hệ thống xác thực cũ đã được loại khỏi schema D1 sau khi hoàn tất đối chiếu hồ sơ; 5 hồ sơ tài khoản hiện có, vai trò, trạng thái và lịch sử đăng nhập được giữ nguyên.

## Kiểm tra và triển khai

Từ thư mục `backend/`:

```bash
npm run check
npx wrangler d1 migrations apply coc_lio_auth --remote
npx wrangler secret put GOOGLE_CLIENT_ID
npx wrangler deploy
```

GitHub Actions workflow `deploy-coclio-website.yml` thực hiện các bước trên khi có secret `CLOUDFLARE_API_TOKEN` và `GOOGLE_WEB_CLIENT_ID`. Worker secret `GOOGLE_CLIENT_ID` được lấy từ Web OAuth Client ID; workflow kiểm tra `/health` cùng các trang công khai. Sau triển khai, cả `googleAuthConfigured` và `databaseConfigured` phải là `true`. Thử đăng nhập một tài khoản OWNER hiện có và một tài khoản CUSTOMER; kiểm tra chấp thuận điều khoản, khóa/mở khóa, đăng xuất, khôi phục phiên và xóa hồ sơ.

Không build APK trong workflow này. APK chỉ được build khi có yêu cầu riêng.
