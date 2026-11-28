# COC-LIO Cloudflare Auth API

COC-LIO dùng Cloudflare Worker + D1 cho xác thực Google, hồ sơ tài khoản, phân quyền, phiên đăng nhập và công bố phiên bản cập nhật. Không sử dụng Firebase SDK hoặc dịch vụ Firebase; Cloudflare xử lý các chức năng trực tuyến và ứng dụng tự kiểm tra bản cập nhật. Cloudflare tiếp tục xử lý xác thực Google, hồ sơ, phân quyền, phiên đăng nhập và công bố phiên bản cập nhật; ứng dụng tự kiểm tra bản cập nhật khi khởi động hoặc khi người dùng chủ động kiểm tra. JSON làng và lịch sử JSON tiếp tục được lưu cục bộ trên điện thoại, không tải lên máy chủ.

## Tài nguyên Cloudflare

- Worker: `coc-lio-auth-api`
- D1 database: `coc_lio_auth`
- Database ID: `124bcbff-c580-4d58-8a4b-1879bfa78b24`
- API base URL: `https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev`
- D1 binding: `DB`
- Public website assets: `website/` được đóng gói trong cùng Worker bằng Workers Static Assets.

## Đăng nhập và phân quyền

- Android Credential Manager lấy Google ID token bằng Web OAuth Client ID công khai trong Android resource `default_web_client_id`.
- Worker xác minh chữ ký RS256, issuer, audience, hạn token, email đã xác minh và nonce dùng một lần.
- Worker cấp bearer session ngẫu nhiên; chỉ hash của token được lưu trong D1.
- D1 lưu một hồ sơ OWNER để quản trị; các tài khoản Google mới khác được cấp vai trò CUSTOMER.
- Chỉ OWNER được xem danh sách tài khoản, khóa/mở khóa và xóa hồ sơ.
- Không sử dụng access token của Google làm session token của ứng dụng.

## Cấu hình Worker

Bắt buộc:

- `vars.GOOGLE_CLIENT_ID`: cùng Web OAuth Client ID công khai đã đặt trong Android resource `default_web_client_id`.
- D1 binding `DB`: trỏ tới database `coc_lio_auth`.

Tùy chọn:

- Secret `OWNER_GOOGLE_SUB`: Google ID (`sub`) của chủ sở hữu; Worker chỉ dùng giá trị này để cấp hoặc khôi phục vai trò OWNER, không dùng email để phân quyền.
- Variable `GOOGLE_ALLOWED_AZP`: danh sách Android OAuth Client ID, phân tách bằng dấu phẩy, chỉ khi token có claim `azp` riêng.
- Phiên đăng nhập không tự hết hạn; chỉ bị vô hiệu hóa khi người dùng đăng xuất hoặc chủ sở hữu khóa/xóa tài khoản. Challenge và nonce đăng nhập vẫn chỉ có hiệu lực 5 phút và dùng một lần.

Không đặt Google Client Secret, Cloudflare API token, service-account key hoặc private key vào APK hay mã nguồn.

## Giới hạn đăng nhập

Hai endpoint Google OAuth công khai dùng Cloudflare Workers Rate Limiting:
- Tạo challenge: tối đa 90 yêu cầu/phút cho mỗi IP.
- Gửi Google ID token: tối đa 30 yêu cầu/phút cho mỗi IP.
- Nếu binding bị thiếu hoặc không khả dụng trong production, Worker từ chối yêu cầu đăng nhập thay vì bỏ qua lớp bảo vệ.

Giới hạn theo IP là lớp giảm lạm dụng gần đúng; người dùng trên cùng mạng di động/Wi-Fi có thể chia sẻ IP, và Cloudflare có thể trì hoãn/cộng dồn quyết định theo vị trí mạng. Không xem rate limiting là thay thế xác thực, xác minh Google ID token hoặc kiểm tra OWNER.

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

Trang chủ, Điều khoản, Chính sách quyền riêng tư, `robots.txt` và `sitemap.xml` được phân phối bằng Cloudflare Workers Static Assets; các đường dẫn API và `/health` chạy qua Worker cùng D1.

## Dữ liệu và quyền riêng tư

D1 lưu định danh Google, email đã xác minh, tên/ảnh hồ sơ, vai trò, trạng thái truy cập, phiên bản đồng ý, thời điểm/số lần đăng nhập và session hash. Thông tin kỹ thuật được giới hạn ở hãng/model thiết bị và phiên bản Android/ứng dụng.

JSON làng, Player Tag, tên làng, lịch sử nhập, nhắc nâng cấp và dữ liệu widget vẫn lưu trên thiết bị. Worker không nhận nội dung JSON làng.

## Kiểm tra và triển khai

Từ thư mục `backend/`:

```bash
npm run check
npx wrangler d1 migrations apply coc_lio_auth --remote
npx wrangler deploy
```

GitHub Actions workflow `deploy-coclio-website.yml` dùng `CLOUDFLARE_API_TOKEN` và `CLOUDFLARE_ACCOUNT_ID` để áp dụng migrations và triển khai Worker. Web Client ID được đọc từ `backend/wrangler.jsonc`, không lấy từ GitHub Secret. Workflow kiểm tra `/health` cùng các trang công khai.

Không build APK trong workflow này. APK chỉ được build khi có yêu cầu riêng.


## Notification inbox (Cloudflare + Android local notifications)

- GET /api/notifications: trả về tối đa 100 thông báo chưa đọc của phiên hiện tại; dữ liệu luôn được lọc theo session.user_id.
- POST /api/notifications/:id/read: chỉ đánh dấu đã đọc thông báo thuộc tài khoản đang đăng nhập.
- POST /api/admin/notifications: chỉ OWNER; gửi thông báo ngắn tới CUSTOMER hoặc một CUSTOMER cụ thể bằng targetUserId.
- Khi OWNER công bố bản cập nhật qua /api/admin/app-update-policy, Worker tự tạo thông báo cập nhật trong D1.
- Android WorkManager chạy một lần sau đăng nhập và định kỳ tối thiểu 15 phút khi có mạng; NotificationCompat hiển thị thông báo cục bộ và đánh dấu đã nhận sau khi Android chấp nhận hiển thị.
- Người dùng cần cấp quyền POST_NOTIFICATIONS trên Android 13+. Từ chối quyền không làm mất thông báo trên D1; ứng dụng có thể đồng bộ lại sau khi quyền được cấp.
- Đây không phải push tức thời: Doze, tiết kiệm pin, chính sách OEM, mất mạng hoặc force-stop có thể trì hoãn/gián đoạn việc kiểm tra. Không dùng Firebase/FCM hay dịch vụ push ngoài.


## Tra cứu Clash of Clans độc lập trong COC-LIO

COC-LIO có proxy API tra cứu riêng tại `GET /api/coc/lookup`. API yêu cầu phiên COC-LIO hợp lệ, xác nhận dữ liệu tài khoản hiện hành và giới hạn 30 yêu cầu/phút cho mỗi tài khoản. Các endpoint chỉ cho phép GET theo danh sách tài nguyên đã định nghĩa; tag, ID, bộ lọc và con trỏ phân trang được xác thực trước khi gọi upstream. Response bị giới hạn 8 MiB và timeout 12 giây.

Nguồn upstream là `https://cocproxy.royaleapi.dev/v1`, cùng loại nguồn dữ liệu Clash of Clans mà BOT-COC-LIO sử dụng. Tuy nhiên, COC-LIO có Worker, route, rate limit và secret riêng; không gọi endpoint hoặc Worker của BOT Discord. Khóa được lưu ở Cloudflare Worker Secret có tên `COC_API_TOKEN`, không đưa vào APK, biến vars, D1 hoặc log.

Để cấp khóa riêng cho COC-LIO, thêm GitHub Actions Secret `COC_LIO_COC_API_TOKEN` vào repository `HUY-HOA/COC-LIO`. Workflow deploy sẽ chuyển secret này vào Worker bằng `wrangler secret put`; secret của BOT-COC-LIO không được đọc hoặc dùng chung tự động. Nếu chưa thêm secret, đăng nhập và các chức năng hiện tại vẫn triển khai bình thường; màn hình tra cứu báo dịch vụ chưa cấu hình.

Các loại tài nguyên được cho phép gồm Player profile/Battle Log/League history; Clan profile/search/members/Current War/War Log/CWL/Raid Weekend; CWL war; Locations; các bảng xếp hạng Home Village/Builder Base/Clan Capital; League catalogues/seasons; Gold Pass hiện tại và Clan/Player labels. API truy vấn khi người dùng chủ động gửi tag hoặc bộ lọc; nếu người dùng thêm Clan vào danh sách theo dõi, Android WorkManager có thể gửi lại Clan Tag đã lưu khoảng 6 giờ/lần để so sánh hồ sơ công khai. Lịch sử tra cứu tối đa 25 mục và danh sách theo dõi tối đa 10 Clan được lưu cục bộ trên thiết bị, không ghi nội dung truy vấn hoặc Clan Tag vào D1. COC-LIO không tự gửi JSON làng và không đọc Player Tag từ JSON đã lưu để tra cứu.
