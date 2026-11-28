# COC-LIO Cloudflare Auth API

COC-LIO dùng Cloudflare Worker + D1 cho xác thực Google, hồ sơ tài khoản, phân quyền, phiên đăng nhập, danh sách Clan theo dõi, snapshot, lịch sử thay đổi và hộp thư thông báo. Firebase chỉ được dùng cho Firebase Cloud Messaging (FCM) để gửi push; không dùng Firebase Auth, Firestore, Analytics, Crashlytics, Performance Monitoring hoặc Storage. JSON làng và lịch sử JSON tiếp tục được lưu cục bộ trên điện thoại, không tải lên máy chủ.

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
- Android WorkManager vẫn đồng bộ hộp thư thông báo dự phòng khi có mạng; thông báo Clan có thể được gửi trực tiếp qua FCM khi máy chủ phát hiện thay đổi.
- Worker Cron chạy mỗi phút; mỗi lượt kiểm tra tối đa 5 Clan duy nhất đến hạn để giữ CPU trong giới hạn Workers Free. Snapshot lưu tập trung theo Clan Tag, không tạo truy vấn trùng cho từng tài khoản.
- D1 lưu tối đa 10 Clan theo dõi cho mỗi tài khoản, snapshot hồ sơ Clan/thành viên công khai, sự kiện thay đổi 30 ngày, FCM token và hàng đợi gửi push.
- Cần cấp quyền POST_NOTIFICATIONS trên Android 13+. Nếu từ chối quyền, tắt kênh, mất mạng hoặc thiết bị bị buộc dừng, push có thể không hiển thị; thông báo vẫn lưu trong hộp thư D1.
- Cron một phút không đồng nghĩa API game cập nhật từng giây. Upstream API có thể cache/giới hạn và FCM/Android/OEM có thể trì hoãn. Khi API trả 429/5xx, Worker tự lùi lịch.


## Tra cứu Clash of Clans độc lập trong COC-LIO

COC-LIO có proxy API tra cứu riêng tại `GET /api/coc/lookup`. API yêu cầu phiên COC-LIO hợp lệ, xác nhận dữ liệu tài khoản hiện hành và giới hạn 30 yêu cầu/phút cho mỗi tài khoản. Các endpoint chỉ cho phép GET theo danh sách tài nguyên đã định nghĩa; tag, ID, bộ lọc và con trỏ phân trang được xác thực trước khi gọi upstream. Response bị giới hạn 8 MiB và timeout 12 giây.

Nguồn upstream là `https://cocproxy.royaleapi.dev/v1`, cùng loại nguồn dữ liệu Clash of Clans mà BOT-COC-LIO sử dụng. Tuy nhiên, COC-LIO có Worker, route, rate limit và secret riêng; không gọi endpoint hoặc Worker của BOT Discord. Khóa được lưu ở Cloudflare Worker Secret có tên `COC_API_TOKEN`, không đưa vào APK, biến vars, D1 hoặc log.

Để cấp khóa riêng cho COC-LIO, thêm GitHub Actions Secret `COC_LIO_COC_API_TOKEN` vào repository `HUY-HOA/COC-LIO`. Workflow deploy sẽ chuyển secret này vào Worker bằng `wrangler secret put`; secret của BOT-COC-LIO không được đọc hoặc dùng chung tự động. Nếu chưa thêm secret, đăng nhập và các chức năng hiện tại vẫn triển khai bình thường; màn hình tra cứu báo dịch vụ chưa cấu hình.

Các loại tài nguyên được cho phép gồm Player profile/Battle Log/League history; Clan profile/search/members/Current War/War Log/CWL/Raid Weekend; CWL war; Locations; các bảng xếp hạng Home Village/Builder Base/Clan Capital; League catalogues/seasons; Gold Pass hiện tại và Clan/Player labels. API truy vấn khi người dùng chủ động gửi tag hoặc bộ lọc. Khi người dùng thêm Clan vào danh sách theo dõi, Clan Tag và snapshot hồ sơ công khai được lưu trên D1; Cron kiểm tra khoảng mỗi phút, tối đa 5 Clan duy nhất mỗi lượt. Danh sách theo dõi tối đa 10 Clan/tài khoản được đồng bộ lên D1; lịch sử tra cứu tối đa 25 mục vẫn chỉ lưu cục bộ trên thiết bị. COC-LIO không tự gửi JSON làng và không đọc Player Tag từ JSON đã lưu để tra cứu.


## Server-side Clan monitoring and FCM

- The scheduled Worker polls due Clan profiles once per minute (up to 5 unique Clan tags per tick), compares a normalized snapshot, writes D1 change events and queues per-account FCM messages.
- The shared snapshot includes public Clan properties and member-list fields (member tag, name, role, Town Hall level). It can detect joins, departures, and Town Hall level changes when exposed by the upstream API.
- Add these repository secrets: `COC_LIO_FCM_ANDROID_APP_ID`, `COC_LIO_FCM_API_KEY`, `COC_LIO_FCM_PROJECT_ID`, `COC_LIO_FCM_SENDER_ID`, and `COC_LIO_FCM_SERVICE_ACCOUNT_JSON`. The last value is deployed only as Cloudflare secret `FCM_SERVICE_ACCOUNT_JSON`; never put it in Android or source control.
- See [FCM setup](../docs/FCM-SETUP.md) for Firebase project setup and quotas.
