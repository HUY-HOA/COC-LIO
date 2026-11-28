# COC-LIO Cloudflare Auth API

COC-LIO dùng Cloudflare Worker + D1 cho xác thực Google, hồ sơ tài khoản, phân quyền, phiên đăng nhập, API tra cứu và theo dõi dữ liệu Clash of Clans. Firebase Cloud Messaging (FCM) chỉ dùng để chuyển thông báo đẩy đến Android; không sử dụng Firebase Auth, Firestore, Storage, Functions, Analytics, Crashlytics hoặc Hosting. JSON làng và lịch sử JSON tiếp tục được lưu cục bộ trên điện thoại, không tải lên máy chủ.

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
- `GET/POST /api/coc/tracking`
- `POST /api/coc/tracking/remove`
- `POST /api/push/register`
- `POST /api/push/unregister`

Trang chủ, Điều khoản, Chính sách quyền riêng tư, `robots.txt` và `sitemap.xml` được phân phối bằng Cloudflare Workers Static Assets; các đường dẫn API và `/health` chạy qua Worker cùng D1.

## Dữ liệu và quyền riêng tư

D1 lưu định danh Google, email đã xác minh, tên/ảnh hồ sơ, vai trò, trạng thái truy cập, phiên bản đồng ý, thời điểm/số lần đăng nhập và session hash. Thông tin kỹ thuật được giới hạn ở hãng/model thiết bị và phiên bản Android/ứng dụng.

JSON làng, lịch sử nhập, nhắc nâng cấp và dữ liệu widget vẫn lưu trên thiết bị. Khi người dùng chủ động bật theo dõi, Player Tag/Clan Tag, tên hiển thị và snapshot giới hạn các trường công khai được lưu trong D1 để so sánh; không tải tệp JSON hoặc lịch sử JSON lên máy chủ. FCM registration token của thiết bị cũng được lưu trong D1 để định tuyến push.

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
- Worker lưu notification vào D1 theo user_id. Với thay đổi theo dõi Player/Clan, Worker gọi FCM HTTP v1 bằng service account secret và gửi data message Android priority HIGH; D1 là hộp thư dự phòng.
- Android khởi tạo Firebase Messaging từ cấu hình Firebase app được truyền qua BuildConfig, nhận message trong CocFirebaseMessagingService và hiển thị qua CocLocalNotificationCenter.
- Android WorkManager vẫn đồng bộ hộp thư D1 tối thiểu 15 phút khi có mạng; tác vụ này chỉ là dự phòng, không tham gia chu trình quét Clash of Clans.
- Người dùng cần cấp quyền POST_NOTIFICATIONS trên Android 13+. Từ chối quyền không dừng việc quét máy chủ nhưng ngăn Android hiển thị push.
- FCM chỉ là kênh chuyển thông báo; Cloudflare Cron kiểm tra dữ liệu khoảng mỗi phút. API, mạng, FCM, Doze và chính sách OEM có thể gây trễ; không cam kết chính xác từng giây.



## Theo dõi Clash of Clans phía máy chủ

- `wrangler.jsonc` bật Cron Trigger `* * * * *`; mỗi lần chạy xử lý tối đa 5 tag đến hạn để giữ biên an toàn cho CPU/subrequest của Workers Free. Với 10 mục trong một tài khoản, mỗi mục thường được kiểm tra trong khoảng hai phút nếu hệ thống chỉ có tài khoản đó; nhiều mục từ nhiều tài khoản sẽ làm tăng thời gian chờ. Đây là giới hạn của phương án giữ Workers Free, không phải cam kết SLA.
- D1 lưu `coc_tracking_targets` theo tài khoản, `coc_tracking_snapshots` theo loại/tag và lease 90 giây để tránh hai lịch chạy xử lý cùng một tag đồng thời.
- Worker chỉ lưu whitelist dữ liệu hồ sơ công khai cần so sánh; không lưu tệp JSON làng. Mỗi tag được chia sẻ một snapshot khi có nhiều tài khoản theo dõi cùng mục.
- Khi upstream trả 429, Worker tôn trọng `x-ratelimit-retry-after` và lùi thời gian kiểm tra; 404/timeout/lỗi upstream cũng được retry theo lịch lùi. Chỉ các trường API trả về mới có thể được theo dõi.
- FCM backend secret: GitHub Actions Secret `COC_LIO_FCM_SERVICE_ACCOUNT_JSON` chứa service-account JSON dành riêng cho Firebase project COC-LIO. Workflow ghi nó vào Cloudflare Worker Secret `FCM_SERVICE_ACCOUNT_JSON`; không commit file JSON hoặc private key.
- Android build config được truyền qua GitHub Secrets `COC_LIO_FCM_PROJECT_ID`, `COC_LIO_FCM_APPLICATION_ID`, `COC_LIO_FCM_API_KEY` và `COC_LIO_FCM_SENDER_ID`. Nếu chưa cấu hình, app vẫn build và D1 inbox vẫn hoạt động nhưng push FCM chưa bật.
- Firebase project cần đăng ký Android app với package `com.coc.lio` và bật Firebase Cloud Messaging API. Service account cần quyền gửi FCM cho đúng project; project ID của client và service account phải trùng.
- COC-LIO dùng Chỉ sử dụng Firebase Messaging SDK; không bật Google Services Gradle plugin hoặc `google-services.json`, và không dùng Firebase Auth/Firestore/Analytics/Crashlytics.

## Tra cứu Clash of Clans độc lập trong COC-LIO

COC-LIO có proxy API tra cứu riêng tại `GET /api/coc/lookup`. API yêu cầu phiên COC-LIO hợp lệ, xác nhận dữ liệu tài khoản hiện hành và giới hạn 30 yêu cầu/phút cho mỗi tài khoản. Các endpoint chỉ cho phép GET theo danh sách tài nguyên đã định nghĩa; tag, ID, bộ lọc và con trỏ phân trang được xác thực trước khi gọi upstream. Response bị giới hạn 8 MiB và timeout 12 giây.

Nguồn upstream là `https://cocproxy.royaleapi.dev/v1`, cùng loại nguồn dữ liệu Clash of Clans mà BOT-COC-LIO sử dụng. Tuy nhiên, COC-LIO có Worker, route, rate limit và secret riêng; không gọi endpoint hoặc Worker của BOT Discord. Khóa được lưu ở Cloudflare Worker Secret có tên `COC_API_TOKEN`, không đưa vào APK, biến vars, D1 hoặc log.

Để cấp khóa riêng cho COC-LIO, thêm GitHub Actions Secret `COC_LIO_COC_API_TOKEN` vào repository `HUY-HOA/COC-LIO`. Workflow deploy sẽ chuyển secret này vào Worker bằng `wrangler secret put`; secret của BOT-COC-LIO không được đọc hoặc dùng chung tự động. Nếu chưa thêm secret, đăng nhập và các chức năng hiện tại vẫn triển khai bình thường; màn hình tra cứu báo dịch vụ chưa cấu hình.

Các loại tài nguyên được cho phép gồm Player profile/Battle Log/League history; Clan profile/search/members/Current War/War Log/CWL/Raid Weekend; CWL war; Locations; các bảng xếp hạng Home Village/Builder Base/Clan Capital; League catalogues/seasons; Gold Pass hiện tại và Clan/Player labels. API truy vấn khi người dùng chủ động gửi tag hoặc bộ lọc; nếu người dùng thêm Clan vào danh sách theo dõi, Android WorkManager có thể gửi lại Clan Tag đã lưu khoảng 6 giờ/lần để so sánh hồ sơ công khai. Lịch sử tra cứu tối đa 25 mục và danh sách theo dõi tối đa 10 Clan được lưu cục bộ trên thiết bị, không ghi nội dung truy vấn hoặc Clan Tag vào D1. COC-LIO không tự gửi JSON làng và không đọc Player Tag từ JSON đã lưu để tra cứu.
