# COC-LIO Cloudflare Auth API

COC-LIO dùng Cloudflare Worker + D1 cho xác thực Google, hồ sơ tài khoản, phân quyền, phiên đăng nhập, tra cứu Clash of Clans, theo dõi Player/Clan phía máy chủ và hộp thư thông báo. Ứng dụng Android dùng Firebase Messaging SDK (FCM) chỉ để nhận push; không dùng Firebase Authentication, Firestore, Analytics hoặc Crashlytics. JSON làng và lịch sử JSON tiếp tục được lưu cục bộ trên điện thoại, không tải lên máy chủ.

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
- `GET /api/tracking/targets`, `POST /api/tracking/targets`, `POST /api/tracking/targets/:id/check`, `DELETE /api/tracking/targets/:id`
- `POST /api/push/devices`, `DELETE /api/push/devices`
- `GET /api/notifications`, `POST /api/notifications/:id/read`

Trang chủ, Điều khoản, Chính sách quyền riêng tư, `robots.txt` và `sitemap.xml` được phân phối bằng Cloudflare Workers Static Assets; các đường dẫn API và `/health` chạy qua Worker cùng D1.

## Dữ liệu và quyền riêng tư

D1 lưu định danh Google, email đã xác minh, tên/ảnh hồ sơ, vai trò, trạng thái truy cập, phiên bản đồng ý, thời điểm/số lần đăng nhập và session hash. Thông tin kỹ thuật được giới hạn ở hãng/model thiết bị và phiên bản Android/ứng dụng.

JSON làng, lịch sử nhập, nhắc nâng cấp và dữ liệu widget vẫn lưu trên thiết bị. Worker không nhận nội dung JSON làng. Nếu người dùng chủ động thêm Player Tag hoặc Clan Tag vào theo dõi, Worker lưu tag và snapshot giới hạn các trường hồ sơ công khai trong D1. Mỗi tài khoản được theo dõi tối đa 10 hồ sơ.

## Kiểm tra và triển khai

Từ thư mục `backend/`:

```bash
npm run check
npx wrangler d1 migrations apply coc_lio_auth --remote
npx wrangler deploy
```

GitHub Actions workflow `deploy-coclio-website.yml` dùng `CLOUDFLARE_API_TOKEN` và `CLOUDFLARE_ACCOUNT_ID` để áp dụng migrations và triển khai Worker. Web Client ID được đọc từ `backend/wrangler.jsonc`, không lấy từ GitHub Secret. Workflow kiểm tra `/health` cùng các trang công khai.

Không build APK trong workflow này. APK chỉ được build khi có yêu cầu riêng.


## Notification inbox và push

- D1 lưu thông báo theo user_id; Android WorkManager vẫn đồng bộ inbox như phương án dự phòng khi push không nhận được hoặc người dùng vừa cấp lại quyền.
- Android 13+ cần quyền POST_NOTIFICATIONS. FCM dùng data-only message ưu tiên HIGH; Android service hiển thị notification trên channel riêng và đánh dấu inbox item đã đọc.
- FCM registration token được ghi trong bảng push_devices theo tài khoản; tối đa 3 thiết bị/tài khoản, thiết bị đăng ký mới nhất thay thế thiết bị cũ nhất; đăng xuất xóa đăng ký trên máy chủ.
- Secret Worker bắt buộc để gửi push: `FCM_SERVICE_ACCOUNT_JSON`, là JSON của Google service account có quyền gửi Firebase Cloud Messaging HTTP v1. Không đưa khóa này vào APK, repository hoặc vars công khai.
- Ứng dụng cần các GitHub Actions secrets `COC_LIO_FIREBASE_API_KEY`, `COC_LIO_FIREBASE_APP_ID`, `COC_LIO_FIREBASE_PROJECT_ID`, `COC_LIO_FIREBASE_SENDER_ID` để khởi tạo Firebase Messaging.

### Firebase Cloud Messaging setup (one-time)

1. Tạo/chọn một Firebase project riêng cho COC-LIO; thêm Android app với package `com.coc.lio` và bật Firebase Cloud Messaging API (HTTP v1).
2. Trong Firebase Console → Project settings → Your apps, lấy Web API key (API key), App ID, Project ID và Sender ID. Đưa lần lượt vào GitHub Actions Secrets `COC_LIO_FIREBASE_API_KEY`, `COC_LIO_FIREBASE_APP_ID`, `COC_LIO_FIREBASE_PROJECT_ID`, `COC_LIO_FIREBASE_SENDER_ID` của repository này. Đây là giá trị cấu hình client; không dùng Google OAuth Web Client ID thay cho Firebase API key.
3. Tạo service account trong cùng Firebase/Google Cloud project và cấp role IAM **Firebase Cloud Messaging API Admin** (`roles/firebasecloudmessaging.admin`), có quyền `cloudmessaging.messages.create`. Tải JSON key rồi lưu nguyên JSON vào GitHub Actions Secret `COC_LIO_FCM_SERVICE_ACCOUNT_JSON`. Workflow deploy chỉ đọc secret này và cài vào Worker secret `FCM_SERVICE_ACCOUNT_JSON`; tuyệt đối không commit file JSON hoặc gửi private key vào chat.
4. Sau khi secrets có đủ, deploy Worker và cài bản APK được build từ commit đã chứa Firebase client config. Người dùng đăng nhập, chấp nhận phiên bản quyền riêng tư mới và cấp quyền thông báo Android 13+.
5. Kiểm tra `GET /health`: `trackingSchedulerConfigured: true` xác nhận Worker có handler Cron trong mã; `pushConfigured: true` xác nhận service account đã được đặt. Hai giá trị này chưa thay thế bài kiểm tra thực tế gửi/nhận FCM.

Nếu chưa có service account hoặc Firebase app config, Cron vẫn theo dõi và ghi sự kiện vào D1, nhưng push chưa gửi được. Không cần Firebase Authentication, Firestore, Analytics, Crashlytics, Google Services Gradle plugin hoặc `google-services.json`.
- Nếu FCM chưa cấu hình, tracking vẫn lưu thay đổi/thông báo vào D1 nhưng không gửi push; Android chỉ lấy inbox theo WorkManager khi ứng dụng/đồng bộ nền hoạt động.


## Tra cứu Clash of Clans độc lập trong COC-LIO

COC-LIO có proxy API tra cứu riêng tại `GET /api/coc/lookup`. API yêu cầu phiên COC-LIO hợp lệ, xác nhận dữ liệu tài khoản hiện hành và giới hạn 30 yêu cầu/phút cho mỗi tài khoản. Các endpoint chỉ cho phép GET theo danh sách tài nguyên đã định nghĩa; tag, ID, bộ lọc và con trỏ phân trang được xác thực trước khi gọi upstream. Response bị giới hạn 8 MiB và timeout 12 giây.

Nguồn upstream là `https://cocproxy.royaleapi.dev/v1`, cùng loại nguồn dữ liệu Clash of Clans mà BOT-COC-LIO sử dụng. Tuy nhiên, COC-LIO có Worker, route, rate limit và secret riêng; không gọi endpoint hoặc Worker của BOT Discord. Khóa được lưu ở Cloudflare Worker Secret có tên `COC_API_TOKEN`, không đưa vào APK, biến vars, D1 hoặc log.

Để cấp khóa riêng cho COC-LIO, thêm GitHub Actions Secret `COC_LIO_COC_API_TOKEN` vào repository `HUY-HOA/COC-LIO`. Workflow deploy sẽ chuyển secret này vào Worker bằng `wrangler secret put`; secret của BOT-COC-LIO không được đọc hoặc dùng chung tự động. Nếu chưa thêm secret, đăng nhập và các chức năng hiện tại vẫn triển khai bình thường; màn hình tra cứu báo dịch vụ chưa cấu hình.

Các loại tài nguyên được cho phép gồm Player profile/Battle Log/League history; Clan profile/search/members/Current War/War Log/CWL/Raid Weekend; CWL war; Locations; các bảng xếp hạng Home Village/Builder Base/Clan Capital; League catalogues/seasons; Gold Pass hiện tại và Clan/Player labels. Tra cứu thông thường chỉ chạy khi người dùng chủ động gửi tag hoặc bộ lọc. Theo dõi máy chủ hỗ trợ Player Tag và Clan Tag do người dùng chủ động chọn, tối đa 10 hồ sơ mỗi tài khoản; dữ liệu snapshot có giới hạn được lưu trong D1. Cron Trigger `* * * * *` kích hoạt sweep mỗi phút; mỗi sweep xử lý tối đa 5 hồ sơ đến hạn với 2 request đồng thời để giữ trong giới hạn CPU 10 ms và 50 subrequest của Workers Free. Nếu có hơn 5 hồ sơ đến hạn, hàng đợi D1 tiếp tục ở các lượt Cron sau; vì vậy một tài khoản dùng đủ 10 hồ sơ có thể cần khoảng 2 lượt Cron (xấp xỉ 2 phút) để quay vòng hết danh sách, chưa tính độ trễ API/FCM. Snapshot được so sánh trên máy chủ; với Clan, Worker cũng lấy tối đa 50 thành viên công khai để phát hiện người vào/rời hội, đổi vai trò, tăng Nhà chính/cấp kinh nghiệm hoặc thay đổi cúp. Vì vậy mỗi chu kỳ Clan có thêm một API request thành viên. Khi có thay đổi, Worker tạo thông báo D1 rồi gửi FCM nếu đã cấu hình. Đây là polling, không phải game webhook; không cam kết phát hiện tức thời từng giây. Lịch sử tra cứu tối đa 25 mục vẫn lưu cục bộ trên thiết bị. COC-LIO không tự gửi JSON làng và không trích Player Tag từ JSON đã lưu.


## Server-side tracking schedule

- Cron Trigger trong `backend/wrangler.jsonc` chạy mỗi phút.
- Workers Free chỉ có 10 ms CPU cho mỗi Cron invocation. Để giảm rủi ro vượt quota, mỗi invocation chỉ xử lý tối đa 1 target và không chạy song song; với 10 target đến hạn, một vòng quét đầy đủ có thể mất khoảng 10 phút, chưa tính lỗi, retry hoặc độ trễ Cron.
- D1 migration `0009_server_tracking_and_push.sql` tạo `tracked_targets` và `push_devices`.
- Mỗi sweep đọc tối đa 5 hồ sơ đến hạn, 2 request đồng thời; mỗi hồ sơ được đặt next_check_at sau 60 giây khi thành công. Quá tải sẽ được tiếp tục ở sweep kế tiếp; 10 hồ sơ trong cùng tài khoản cần khoảng 2 lượt Cron để quay vòng.
- Snapshot chỉ gồm những trường API công khai cung cấp; API không cung cấp building-by-building village layout. API không có webhook sự kiện, nên độ trễ phát hiện xấp xỉ chu kỳ kiểm tra cộng độ trễ upstream/queue.
