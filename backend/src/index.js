const encoder = new TextEncoder();
const REQUIRED_CONSENT_VERSION = 3;
const REQUIRED_MONITORING_CONSENT_VERSION = 1;
const TERMS_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"Điều khoản sử dụng ứng dụng Android COC-LIO.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/terms\">\n  <title>Điều khoản sử dụng — AILIO | COC-LIO</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--line:#263b55;--text:#eef5ff;--muted:#b4c3d7;--cyan:#48e8e8}\n    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.75 system-ui,-apple-system,\"Segoe UI\",sans-serif}.wrap{width:min(900px,calc(100% - 32px));margin:auto}\n    header{padding:22px 0;border-bottom:1px solid var(--line)}header a,a{color:var(--cyan);text-decoration:none}a:hover{text-decoration:underline}.brand{font-weight:850;letter-spacing:.12em}\n    main{padding:38px 0 56px}h1{font-size:clamp(1.9rem,5vw,2.7rem);line-height:1.2;margin:14px 0}h2{font-size:1.2rem;margin:30px 0 8px;color:#bdefff}p,li{color:var(--muted)}ul{padding-left:24px}.meta{color:#8fa8c5;font-size:.92rem}footer{border-top:1px solid var(--line);padding:20px 0 32px;color:var(--muted);font-size:.9rem}\n  </style>\n</head>\n<body>\n  <header><div class=\"wrap\"><a class=\"brand\" href=\"/\">AILIO</a> · <a href=\"/\">Trang chủ COC-LIO</a> · <a href=\"/privacy\">Quyền riêng tư</a></div></header>\n  <main class=\"wrap\">\n    <p class=\"meta\">Có hiệu lực từ ngày 28 tháng 11 năm 2026</p>\n    <h1>Điều khoản sử dụng</h1>\n    <p>Điều khoản này áp dụng cho ứng dụng Android COC-LIO do thương hiệu AILIO vận hành. Khi cài đặt hoặc sử dụng ứng dụng, bạn đồng ý tuân thủ các điều khoản dưới đây.</p>\n\n    <h2>1. Mục đích và phạm vi</h2>\n    <p>COC-LIO là công cụ cộng đồng độc lập giúp người chơi xem và so sánh dữ liệu làng Clash of Clans từ JSON do chính người chơi xuất. Ứng dụng không đăng nhập vào Supercell ID, không yêu cầu mật khẩu trò chơi và không tự truy cập tài khoản trò chơi của bạn.</p>\n\n    <h2>2. Tư cách độc lập</h2>\n    <p>COC-LIO không thuộc sở hữu, không liên kết, không được tài trợ và không được Supercell chứng thực. Clash of Clans, tên gọi, hình ảnh và tài sản liên quan thuộc về Supercell hoặc chủ sở hữu tương ứng. Việc sử dụng nội dung trò chơi phải tuân thủ <a href=\"https://supercell.com/en/fan-content-policy/\" target=\"_blank\" rel=\"noopener noreferrer\">Chính sách nội dung người hâm mộ của Supercell</a> và các quy định áp dụng.</p>\n\n    <h2>3. Trách nhiệm của người dùng</h2>\n    <ul>\n      <li>Chỉ nhập hoặc đồng bộ dữ liệu mà bạn có quyền sử dụng.</li>\n      <li>Không sử dụng ứng dụng để xâm phạm quyền riêng tư, quyền sở hữu trí tuệ hoặc quyền của người khác.</li>\n      <li>Bảo vệ tài khoản Google và thiết bị của bạn; không chia sẻ thông tin đăng nhập.</li>\n      <li>Chỉ cung cấp dữ liệu cần thiết cho tính năng tài khoản; không gửi dữ liệu cá nhân của người khác nếu không có quyền phù hợp.</li>\n    </ul>\n\n    <h2>4. Độ chính xác của dữ liệu</h2>\n    <p>COC-LIO phân tích dữ liệu từ bản JSON mà người dùng cung cấp. Dữ liệu có thể không đầy đủ, không còn mới hoặc thay đổi theo bản cập nhật của trò chơi và nguồn dữ liệu tham chiếu. Đồng hồ nâng cấp và trạng thái hiển thị là ước tính từ dữ liệu đã nhập; bạn cần nhập JSON mới để xác nhận thay đổi trong trò chơi.</p>\n\n    <h2>5. Tài khoản và dịch vụ trực tuyến</h2>\n    <p>Đăng nhập Google được xác thực thông qua Cloudflare Worker. Hồ sơ tài khoản, vai trò, trạng thái truy cập và phiên đăng nhập cần thiết được lưu trong Cloudflare D1. Trước khi sử dụng chức năng trực tuyến, bạn phải xác nhận đã đọc và đồng ý với Điều khoản sử dụng và Chính sách quyền riêng tư. Hồ sơ kỹ thuật chỉ lưu hãng/model thiết bị và phiên bản Android/ứng dụng. JSON làng và lịch sử JSON vẫn được xử lý, lưu trên điện thoại; không tải JSON làng lên máy chủ. Thông báo tài khoản/cập nhật được lưu trong Cloudflare D1; WorkManager đồng bộ hộp thư dự phòng khi có mạng. Với Clan bạn chủ động theo dõi, máy chủ kiểm tra hồ sơ công khai theo lịch khoảng mỗi phút, so sánh snapshot và dùng Firebase Cloud Messaging (FCM) gửi thông báo đẩy đến thiết bị. Trước khi bật tính năng lần đầu, ứng dụng hiển thị nội dung đồng ý riêng về Clan Tag, dữ liệu thành viên công khai và mã thiết bị thông báo. Dữ liệu theo dõi gồm Clan Tag, hồ sơ bang hội và danh sách thành viên công khai; tối đa 10 Clan mỗi tài khoản. Worker kiểm tra tối đa 5 Clan duy nhất mỗi lượt Cron một phút trên cấu hình Free; danh sách lớn hơn được xoay vòng qua các lượt tiếp theo. API có thể giới hạn hoặc trì hoãn dữ liệu; FCM, Android/OEM và mạng cũng có thể làm chậm việc nhận thông báo, nên không thể bảo đảm tức thời tuyệt đối. Chi tiết được mô tả trong <a href=\"/privacy\">Chính sách quyền riêng tư</a>.</p>\n\n    <p>Ứng dụng cung cấp chức năng tra cứu dữ liệu công khai của người chơi và bang hội Clash of Clans qua API bên thứ ba. Khi bạn chọn theo dõi Clan, Clan Tag được gửi lên máy chủ và lưu trong D1 để kiểm tra định kỳ khoảng mỗi phút; snapshot hồ sơ Clan và danh sách thành viên công khai được lưu để so sánh. COC-LIO gửi thông báo đẩy qua FCM khi phát hiện thay đổi. Việc bỏ theo dõi sẽ xóa liên kết tài khoản; snapshot dùng chung được xóa khi không còn ai theo dõi. API có giới hạn, có thể trả dữ liệu trễ hoặc từ chối yêu cầu; FCM/Android/OEM và mạng cũng có thể trì hoãn thông báo. Không có cam kết cập nhật từng giây hay phát hiện ngay thời điểm thay đổi trong game.</p>\n\n    <h2>6. Quyền sở hữu và giới hạn sử dụng</h2>\n    <p>Mã nguồn và thiết kế riêng của COC-LIO thuộc về chủ dự án hoặc các bên cấp phép tương ứng. Tài sản của trò chơi và thư viện bên thứ ba vẫn thuộc chủ sở hữu của chúng. Bạn không được giả mạo COC-LIO là ứng dụng chính thức của Supercell hoặc dùng ứng dụng để thực hiện hành vi trái pháp luật.</p>\n\n    <h2>7. Tính sẵn sàng và giới hạn trách nhiệm</h2>\n    <p>Ứng dụng được cung cấp theo hiện trạng và có thể thay đổi, gián đoạn hoặc không tương thích với một số thiết bị/bản cập nhật trò chơi. Trong phạm vi pháp luật cho phép, chủ dự án không bảo đảm ứng dụng luôn không có lỗi hoặc dữ liệu hiển thị luôn chính xác tuyệt đối. Bạn chịu trách nhiệm kiểm tra thông tin quan trọng trong trò chơi trước khi đưa ra quyết định.</p>\n\n    <h2>8. Nghiên cứu, phát triển và kiểm thử bảo mật</h2>\n    <p>AILIO có thể thực hiện kiểm thử nội bộ, nghiên cứu kỹ thuật, phân tích lỗi và kiểm tra bảo mật nhằm duy trì, phát triển, phát hiện lỗ hổng và sửa lỗi COC-LIO. Công việc ưu tiên môi trường thử nghiệm và dữ liệu giả lập; nếu cần kiểm tra trên hệ thống đang vận hành, chỉ sử dụng phạm vi dữ liệu tối thiểu cần thiết, giới hạn người được truy cập và che/mã hóa thông tin nhận dạng khi phù hợp. Mục đích này không bao gồm quảng cáo, bán dữ liệu hoặc theo dõi hành vi ngoài chức năng ứng dụng.</p>\n    <p>Không tự ý dò quét, khai thác, truy cập dữ liệu hoặc làm gián đoạn tài khoản/hệ thống của người khác. Báo cáo lỗ hổng nên gửi riêng qua <a href=\"https://github.com/HUY-HOA/COC-LIO/security/advisories/new\">GitHub Security Advisory</a>; không đăng chi tiết khai thác, token, mật khẩu, tệp JSON làng hoặc dữ liệu cá nhân lên Issue/Discussion công khai. Khi báo cáo, chỉ gửi phiên bản bị ảnh hưởng, bước tái hiện an toàn và tác động đã quan sát.</p>\n    <p>Nếu phát hiện sự cố có nguy cơ ảnh hưởng dữ liệu, AILIO sẽ đánh giá phạm vi, hạn chế truy cập/rủi ro, thu hồi phiên hoặc thông tin xác thực liên quan khi cần, khắc phục và thông báo cho người bị ảnh hưởng/cơ quan có thẩm quyền khi pháp luật yêu cầu. Các biện pháp bảo vệ làm giảm rủi ro nhưng không thể bảo đảm tuyệt đối rằng sự cố hoặc rò rỉ dữ liệu sẽ không bao giờ xảy ra.</p>\n\n    <h2>9. Thay đổi điều khoản</h2>\n    <p>Điều khoản có thể được cập nhật khi ứng dụng thay đổi. Phiên bản mới được đăng trên trang này cùng ngày hiệu lực. Việc tiếp tục sử dụng sau khi thay đổi có hiệu lực đồng nghĩa với việc bạn chấp nhận điều khoản mới trong phạm vi pháp luật cho phép.</p>\n\n    <h2>10. Liên hệ</h2>\n    <p>Hỗ trợ và phản hồi: <a href=\"mailto:phunghuyhoahaikba@gmail.com\">phunghuyhoahaikba@gmail.com</a>.</p>\n    <p><a href=\"/\">Quay lại trang chủ AILIO · COC-LIO</a></p>\n  </main>\n  <footer><div class=\"wrap\">© 2026 AILIO · Dự án COC-LIO · <a href=\"/privacy\">Chính sách quyền riêng tư</a></div></footer>\n</body>\n</html>\n";
const PRIVACY_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"Chính sách bảo vệ dữ liệu cá nhân và quyền riêng tư của AILIO đối với ứng dụng COC-LIO.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/privacy\">\n  <title>Chính sách quyền riêng tư — AILIO | COC-LIO</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--panel:#121e30;--line:#263b55;--text:#eef5ff;--muted:#b4c3d7;--cyan:#48e8e8}\n    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.75 system-ui,-apple-system,\"Segoe UI\",sans-serif}.wrap{width:min(860px,calc(100% - 32px));margin:auto}\n    header{padding:22px 0;border-bottom:1px solid var(--line)}header a,a{color:var(--cyan);text-decoration:none}header a:hover,a:hover{text-decoration:underline}.brand{font-weight:850;letter-spacing:.12em}\n    main{padding:34px 0 52px}h1{font-size:clamp(1.9rem,5vw,2.6rem);line-height:1.2;margin:12px 0 8px}h2{font-size:1.12rem;margin:26px 0 6px;color:#bdefff}p,li{color:var(--muted)}p{margin:8px 0}ul{padding-left:22px;margin:8px 0}.meta{color:#8fa8c5;font-size:.9rem}.callout{padding:14px 16px;border:1px solid var(--line);border-left:3px solid var(--cyan);border-radius:10px;background:var(--panel);margin:18px 0}\n    footer{border-top:1px solid var(--line);padding:20px 0 30px;color:var(--muted);font-size:.9rem}\n  </style>\n</head>\n<body>\n  <header><div class=\"wrap\"><a class=\"brand\" href=\"/\">AILIO</a> · <a href=\"/\">Trang chủ COC-LIO</a></div></header>\n  <main class=\"wrap\">\n    <p class=\"meta\">Có hiệu lực từ ngày 28 tháng 11 năm 2026 · Cập nhật lần cuối: 28 tháng 11 năm 2026</p>\n    <h1>Chính sách bảo vệ dữ liệu và quyền riêng tư</h1>\n    <p>Chính sách này giải thích cách dữ liệu được xử lý và bảo vệ khi bạn sử dụng ứng dụng Android COC-LIO do thương hiệu <strong>AILIO</strong> vận hành. AILIO là đầu mối tiếp nhận các yêu cầu và câu hỏi liên quan đến dữ liệu cá nhân.</p>\n    <div class=\"callout\">\n      AILIO · Liên hệ về dữ liệu cá nhân: <a href=\"mailto:phunghuyhoahaikba@gmail.com\">phunghuyhoahaikba@gmail.com</a>.\n    </div>\n\n    <h2>1. Dữ liệu được xử lý</h2>\n    <ul>\n      <li><strong>Hồ sơ tài khoản Google:</strong> UID, email, tên hiển thị, họ tên và ảnh hồ sơ theo thông tin Google, tên hiển thị bạn đặt, trạng thái xác minh email và nhà cung cấp đăng nhập.</li>\n      <li><strong>Thông tin duy trì tài khoản:</strong> số lần đăng nhập, số lần mở ứng dụng được ghi nhận khi đồng bộ hồ sơ, cùng các mốc tạo, cập nhật, mở ứng dụng và đăng nhập gần nhất.</li>\n      <li><strong>Thông tin kỹ thuật thiết bị:</strong> hãng, model, thương hiệu, mã sản phẩm và codename; kiến trúc CPU được hệ điều hành công bố; phiên bản Android/API và COC-LIO/build; ngôn ngữ hệ thống, múi giờ, kích thước màn hình và mật độ điểm ảnh. Các trường này được đọc từ thông tin hệ thống thông thường khi đăng nhập.</li>\n      <li><strong>Dữ liệu làng:</strong> JSON, Player Tag, tên làng, công trình và tiến trình do bạn tự nhập; được phân tích và lưu cục bộ trên điện thoại.</li>\n    </ul>\n    <p>Đăng nhập Google được xác thực tại Cloudflare Worker; hồ sơ tài khoản, vai trò, trạng thái truy cập và phiên được lưu trong Cloudflare D1. Phiên bản hiện tại không tải JSON làng lên máy chủ và không cung cấp đồng bộ JSON đám mây.</p>\n\n    <p>Chức năng tra cứu Clash of Clans là tùy chọn. Khi bạn nhập Player Tag, Clan Tag, tên bang hội, Location ID hoặc bộ lọc rồi nhấn tra cứu, ứng dụng gửi đúng dữ liệu tìm kiếm đó tới Worker COC-LIO; Worker chuyển tiếp yêu cầu đến proxy RoyaleAPI để lấy dữ liệu công khai. Khi bạn chủ động bật theo dõi một bang hội, Clan Tag được lưu trên Cloudflare D1 gắn với tài khoản để máy chủ kiểm tra độc lập; không phụ thuộc ứng dụng đang mở. Worker chạy lịch khoảng mỗi phút và xử lý tối đa 15 Clan duy nhất trong một lượt, so sánh hồ sơ công khai với snapshot trước đó. Snapshot có thể gồm Clan Tag, tên bang hội, cấp/điểm, mô tả, trạng thái War, thông tin Clan Capital và danh sách thành viên công khai (Player Tag, tên, vai trò, cấp Nhà chính) để phát hiện thành viên vào/rời hoặc thay đổi cấp Nhà chính. Nhiều tài khoản cùng theo dõi một Clan dùng chung một snapshot máy chủ; mỗi tài khoản chỉ xem thông báo gắn với danh sách theo dõi của mình. Nếu API bị giới hạn hoặc lỗi, máy chủ tự lùi lịch thử lại; vì vậy không bảo đảm phát hiện ngay giây phút thay đổi. Danh sách theo dõi tối đa 10 Clan/tài khoản được đồng bộ lên D1; lịch sử tra cứu (tối đa 25 mục) vẫn chỉ lưu cục bộ trên điện thoại. Bạn có thể bỏ theo dõi để máy chủ ngừng kiểm tra Clan đó nếu không còn người theo dõi. Sự kiện thay đổi được lưu tối đa 30 ngày; snapshot bị xóa khi không còn tài khoản nào theo dõi. COC-LIO không gửi tệp JSON làng, lịch sử JSON, hồ sơ Google hay thông tin đăng nhập trò chơi cho API tra cứu và không tự động trích tag từ JSON làng đã lưu. Khóa API được giữ riêng trên Worker COC-LIO và không nằm trong APK; BOT Discord có cấu hình máy chủ và khóa riêng, không phải thành phần phụ thuộc của ứng dụng.</p>\n\n    <h2>2. Mục đích sử dụng</h2>\n    <ul>\n      <li><strong>Xác thực:</strong> xác minh tài khoản Google để cung cấp chức năng đăng nhập.</li>\n      <li><strong>Quản lý tài khoản và bảo mật:</strong> duy trì hồ sơ, kiểm tra khả năng tương thích thiết bị/phiên bản, xác định loại kết nối để hỗ trợ chẩn đoán lỗi kết nối và bảo vệ quyền truy cập.</li>\n      <li><strong>Phân tích dữ liệu làng:</strong> xử lý JSON bạn tự nhập và lưu lịch sử trên thiết bị để hiển thị tiến trình.</li>\n    </ul>\n    <p>Chủ sở hữu đã được xác thực ở phía máy chủ có thể xem hồ sơ tài khoản, số lần đăng nhập/mở ứng dụng, thời điểm hoạt động và thông tin kỹ thuật nêu trên trong trang quản lý người dùng. Ứng dụng không bật Analytics, Crashlytics, Performance Monitoring hoặc theo dõi thao tác chi tiết trên từng màn hình. Worker COC-LIO đã tắt Workers Logs/observability; ứng dụng và Worker không ghi địa chỉ IP vào hồ sơ tài khoản. Hạ tầng Cloudflare vẫn có thể xử lý metadata kết nối cần thiết để định tuyến và bảo vệ dịch vụ theo chính sách của nhà cung cấp.</p>\n    <p>Thông báo tài khoản/cập nhật được lưu trong Cloudflare D1; Android WorkManager đồng bộ hộp thư dự phòng khi có mạng. Đối với bang hội bạn chủ động chọn theo dõi, Worker Cloudflare kiểm tra hồ sơ Clan công khai theo lịch khoảng mỗi phút, lưu snapshot và so sánh thay đổi trên máy chủ. Dữ liệu theo dõi gồm Clan Tag, hồ sơ Clan và danh sách thành viên công khai (Player Tag, tên, vai trò, cấp Nhà chính); không gồm JSON làng hoặc thông tin đăng nhập trò chơi. COC-LIO lưu mã đăng ký FCM của thiết bị gắn với tài khoản để máy chủ gửi thông báo đẩy khi phát hiện thay đổi. Token được gỡ khỏi D1 khi người dùng đăng xuất, tắt quyền thông báo hoặc khi lần đồng bộ tiếp theo xác nhận tài khoản không còn Clan nào theo dõi trên máy chủ; FCM token hết hiệu lực cũng được máy chủ dọn khi gửi thất bại. FCM xử lý mã thiết bị và nội dung thông báo để chuyển tới Android; khóa dịch vụ máy chủ chỉ được lưu trong Cloudflare Worker Secret. Bạn có thể từ chối quyền POST_NOTIFICATIONS hoặc tắt thông báo trong Android; khi đó máy chủ vẫn lưu thông báo trong hộp thư D1 để đồng bộ khi mở ứng dụng. FCM, Android/OEM, mạng hoặc giới hạn API có thể trì hoãn thông báo; hệ thống không bảo đảm độ trễ bằng 0. COC-LIO chỉ sử dụng Firebase Cloud Messaging cho push, không sử dụng Firebase Auth, Firestore, Analytics, Crashlytics hoặc Performance Monitoring.</p>\n\n    <h2>3. Lựa chọn xử lý dữ liệu</h2>\n    <p>Trước khi đăng nhập Google, bạn cần tích một ô xác nhận đã đọc và đồng ý với Điều khoản sử dụng và Chính sách quyền riêng tư. Trang chi tiết trong ứng dụng giải thích các trường hồ sơ tài khoản cần thiết. Không có các ô bật/tắt thu thập dữ liệu tùy chọn trong phiên bản hiện tại.</p>\n    <p>Thông tin kỹ thuật nêu tại mục 1 được đọc từ API hệ thống thông thường và không cần thêm quyền Android nhạy cảm hoặc hộp thoại xin quyền chạy-time. Ứng dụng dùng quyền <code>INTERNET</code> để kết nối dịch vụ; quyền này được Android cấp khi cài đặt. COC-LIO không thu thập hoặc lưu IP vào hồ sơ tài khoản, IMEI, số sê-ri phần cứng, địa chỉ MAC, Android ID thô, vị trí GPS, nội dung màn hình, danh bạ, SMS, nhật ký cuộc gọi, micro hoặc camera. JSON Clash of Clans, Player Tag, tên làng và tiến trình vẫn được xử lý cục bộ trên điện thoại.</p>\n    <p>Những bản JSON từng được đồng bộ từ phiên bản cũ (nếu có) không tự động bị xóa khi cập nhật ứng dụng. Bạn có thể liên hệ email hỗ trợ để yêu cầu kiểm tra và xử lý dữ liệu cũ thuộc tài khoản.</p>\n    <p>Thông tin đăng nhập Google được Google xử lý để xác thực danh tính; Cloudflare Worker/D1 xử lý hồ sơ tài khoản, phiên và thông tin kỹ thuật tối thiểu. Quyền xem hồ sơ người dùng bị giới hạn cho chủ sở hữu đã xác thực ở phía máy chủ và người có nhiệm vụ quản trị hợp lệ. Dữ liệu không được bán hoặc chia sẻ cho bên khác để quảng cáo.</p>\n    <p>Tùy dịch vụ và vị trí máy chủ, dữ liệu tài khoản trực tuyến có thể được lưu trữ hoặc xử lý ngoài Việt Nam. Việc chuyển dữ liệu xuyên biên giới, nếu phát sinh, phải được thực hiện theo quy định pháp luật áp dụng.</p>\n\n    <h2>4. Lưu trữ và xóa dữ liệu</h2>\n    <p>JSON làng và lịch sử nhập được lưu trên thiết bị cho đến khi bạn xóa dữ liệu ứng dụng hoặc gỡ ứng dụng. Hồ sơ tài khoản trực tuyến được lưu trong thời gian cần thiết để cung cấp chức năng đăng nhập và quản lý tài khoản. Bạn có thể yêu cầu xem, chỉnh sửa hoặc xóa hồ sơ trực tuyến qua email hỗ trợ; các bản JSON cũ từng được đồng bộ (nếu có) cần được xử lý riêng.</p>\n\n    <h2>5. Quyền và trách nhiệm của bạn</h2>\n    <p>Bạn có quyền được biết, đồng ý hoặc từ chối và rút lại sự đồng ý; xem, chỉnh sửa hoặc yêu cầu chỉnh sửa; yêu cầu cung cấp, xóa hoặc hạn chế xử lý dữ liệu; phản đối việc xử lý và gửi khiếu nại theo quy định pháp luật.</p>\n    <p>Để thực hiện quyền, hãy gửi yêu cầu từ email liên quan đến tài khoản, nêu rõ nội dung cần xử lý. Yêu cầu sẽ được xác minh và giải quyết theo thời hạn pháp luật quy định. Bạn có trách nhiệm cung cấp thông tin chính xác, bảo vệ tài khoản và chỉ chia sẻ dữ liệu của người khác khi có quyền hoặc sự cho phép phù hợp.</p>\n\n    <h2>6. Bảo vệ dữ liệu và cập nhật chính sách</h2>\n    <p>COC-LIO áp dụng các biện pháp kỹ thuật và quản lý phù hợp để hạn chế truy cập trái phép, mất mát hoặc sử dụng dữ liệu sai mục đích. Không nhập mật khẩu, thông tin tài chính hoặc dữ liệu cá nhân nhạy cảm vào JSON hay các trường nội dung của ứng dụng.</p>\n    <h2>7. Nghiên cứu, chẩn đoán và xử lý lỗi bảo mật</h2>\n    <p>Thông tin tài khoản, phiên, phiên bản ứng dụng/Android, hãng/model thiết bị và thông tin kỹ thuật mà người dùng tự nguyện gửi trong báo cáo có thể được sử dụng trong phạm vi cần thiết để nghiên cứu phát triển sản phẩm, tái hiện lỗi, kiểm thử quyền truy cập, phát hiện lỗ hổng và xác minh bản vá bảo mật. COC-LIO ưu tiên dữ liệu giả lập hoặc dữ liệu đã giảm nhận dạng; chỉ người được giao nhiệm vụ mới được truy cập dữ liệu thật khi thực sự cần, trong phạm vi giới hạn và thời gian cần thiết.</p>\n    <p>JSON làng, Player Tag, tên làng và lịch sử làng được xử lý trên thiết bị, không được tải lên máy chủ trong phiên bản hiện tại. Không gửi mật khẩu, token phiên, khóa ký, dữ liệu tài khoản người khác hoặc toàn bộ JSON lên báo cáo công khai. COC-LIO không dùng dữ liệu cho quảng cáo hoặc bán dữ liệu; ứng dụng không bật Analytics, Crashlytics hay Performance Monitoring. Nhà cung cấp hạ tầng vẫn có thể xử lý metadata kết nối cần thiết để định tuyến và bảo vệ dịch vụ.</p>\n    <p>Để báo cáo lỗ hổng, hãy dùng <a href=\"https://github.com/HUY-HOA/COC-LIO/security/advisories/new\">kênh báo cáo bảo mật riêng của COC-LIO</a>. Không công bố lỗ hổng chưa được khắc phục hoặc thử nghiệm trên tài khoản/thiết bị không thuộc quyền của bạn. Khi có sự cố, AILIO sẽ đánh giá ảnh hưởng, giới hạn rủi ro, thu hồi phiên liên quan nếu cần, sửa lỗi và thông báo theo quy định pháp luật áp dụng. Không có biện pháp kỹ thuật nào bảo đảm an toàn tuyệt đối.</p>\n    <p>Dữ liệu của trẻ em, nếu phát sinh, được xử lý theo điều kiện đồng ý của người đại diện và quy định pháp luật về bảo vệ trẻ em. Chính sách này sẽ được cập nhật khi cách xử lý dữ liệu thay đổi; phiên bản mới được đăng tại trang này cùng ngày cập nhật.</p>\n\n    <p><a href=\"/\">Quay lại trang chủ AILIO · COC-LIO</a></p>\n  </main>\n  <footer><div class=\"wrap\">© 2026 AILIO · Dự án COC-LIO · <a href=\"/terms\">Điều khoản sử dụng</a></div></footer>\n</body>\n</html>\n";
const GPS_LIO_HOME_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"google-site-verification\" content=\"4jtwj1In32b-ZMtsAzAkqz5oGxIgURd_PkiDtRGV-4Y\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"GPS-LIO là ứng dụng Android giúp bạn chủ động theo dõi, quản lý và chia sẻ vị trí thiết bị với sự đồng ý của chủ thiết bị.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/gps-lio/\">\n  <title>GPS-LIO — AILIO | Theo dõi và chia sẻ vị trí có kiểm soát</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--panel:#121e30;--line:#263b55;--text:#eef5ff;--muted:#a9bbd2;--cyan:#48e8e8}\n    *{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 85% 0,#173b52 0,transparent 38%),var(--bg);color:var(--text);font:16px/1.7 system-ui,-apple-system,\"Segoe UI\",sans-serif}\n    .wrap{width:min(920px,calc(100% - 32px));margin:auto}.top{padding:24px 0;border-bottom:1px solid var(--line)}.brand{font-weight:850;letter-spacing:.12em;color:var(--cyan);font-size:1.1rem}.nav{float:right;display:flex;gap:18px;flex-wrap:wrap}.nav a,a{color:var(--cyan);text-decoration:none}.nav a:hover,a:hover{text-decoration:underline}\n    main{padding:54px 0 44px}.eyebrow{color:var(--cyan);font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:.78rem}.hero h1{font-size:clamp(2rem,6vw,3.4rem);line-height:1.15;margin:14px 0}.hero p{font-size:1.1rem;color:var(--muted);max-width:780px}\n    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin:32px 0}.card{background:linear-gradient(145deg,#17263b,#101a2a);border:1px solid var(--line);border-radius:18px;padding:22px}.card h2{font-size:1.05rem;margin:0 0 8px}.card p{color:var(--muted);margin:0}\n    .note{border-left:3px solid var(--cyan);background:#102238;padding:16px 18px;border-radius:8px;color:var(--muted);margin:28px 0}.links{display:flex;gap:14px;flex-wrap:wrap;margin:24px 0}.links a{border:1px solid var(--line);border-radius:10px;padding:10px 14px}\n    footer{border-top:1px solid var(--line);padding:22px 0 36px;color:var(--muted);font-size:.9rem}footer p{margin:5px 0}\n    @media(max-width:560px){.nav{float:none;margin-top:12px;gap:14px}main{padding-top:38px}}\n  </style>\n</head>\n<body>\n  <header class=\"top\"><div class=\"wrap\"><span class=\"brand\">AILIO</span><nav class=\"nav\" aria-label=\"Điều hướng\"><a href=\"/\">Trang chủ AILIO</a><a href=\"/privacy\">COC-LIO</a><a href=\"/gps-lio/\">GPS-LIO</a></nav></div></header>\n  <main class=\"wrap\">\n    <section class=\"hero\">\n      <div class=\"eyebrow\">Ứng dụng Android · AILIO</div>\n      <h1>GPS-LIO</h1>\n      <p>GPS-LIO giúp bạn chủ động theo dõi vị trí thiết bị của mình, xem lịch sử và chia sẻ vị trí với tài khoản được mời. Việc theo dõi cần quyền vị trí của Android và phải do người sử dụng thiết bị chủ động bật.</p>\n      <div class=\"links\"><a href=\"/gps-lio/privacy\">Chính sách quyền riêng tư GPS-LIO</a><a href=\"/gps-lio/terms\">Điều khoản sử dụng GPS-LIO</a></div>\n    </section>\n    <section class=\"grid\" aria-label=\"Chức năng GPS-LIO\">\n      <article class=\"card\"><h2>Chủ động theo dõi</h2><p>Chủ thiết bị tự cấp quyền Android, bật hoặc dừng dịch vụ theo dõi. Ứng dụng hiển thị thông báo khi dịch vụ theo dõi nền đang chạy.</p></article>\n      <article class=\"card\"><h2>Chia sẻ có chấp thuận</h2><p>Chủ thiết bị gửi lời mời và chọn quyền xem vị trí trực tiếp hoặc lịch sử. Người nhận cần chấp nhận; quyền chia sẻ có thể được thu hồi.</p></article>\n      <article class=\"card\"><h2>Lịch sử và vùng địa lý</h2><p>GPS-LIO lưu các điểm vị trí đã đồng bộ, hỗ trợ xem lịch sử và tạo cảnh báo khi thiết bị đi vào hoặc rời vùng địa lý do người dùng thiết lập.</p></article>\n      <article class=\"card\"><h2>Nhóm thiết bị</h2><p>Nhóm giúp sắp xếp thành viên và thiết bị. Tham gia nhóm không tự động cấp quyền xem vị trí của thiết bị.</p></article>\n    </section>\n    <div class=\"note\">GPS-LIO không phải công cụ theo dõi bí mật. Không thể bật theo dõi từ xa trên thiết bị khác. Không sử dụng ứng dụng để theo dõi người khác khi chưa có sự đồng ý hoặc căn cứ pháp luật phù hợp. GPS-LIO không phải dịch vụ định vị khẩn cấp.</div>\n    <p>Nhà phát triển: AILIO · Hỗ trợ và yêu cầu dữ liệu: <a href=\"mailto:phunghuyhoahkb@gmail.com\">phunghuyhoahkb@gmail.com</a>.</p>\n  </main>\n  <footer><div class=\"wrap\"><p>© 2026 AILIO · GPS-LIO</p><p><a href=\"/gps-lio/privacy\">Chính sách quyền riêng tư</a> · <a href=\"/gps-lio/terms\">Điều khoản sử dụng</a> · <a href=\"/\">Trang chủ AILIO</a></p></div></footer>\n</body>\n</html>\n";
const GPS_LIO_PRIVACY_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"google-site-verification\" content=\"4jtwj1In32b-ZMtsAzAkqz5oGxIgURd_PkiDtRGV-4Y\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"Chính sách quyền riêng tư GPS-LIO của AILIO, bao gồm dữ liệu tài khoản, thiết bị, vị trí và cách chia sẻ vị trí.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/gps-lio/privacy\">\n  <title>Chính sách quyền riêng tư — GPS-LIO | AILIO</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--line:#263b55;--text:#eef5ff;--muted:#b4c3d7;--cyan:#48e8e8;--panel:#121e30}\n    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.75 system-ui,-apple-system,\"Segoe UI\",sans-serif}.wrap{width:min(900px,calc(100% - 32px));margin:auto}\n    header{padding:22px 0;border-bottom:1px solid var(--line)}header a,a{color:var(--cyan);text-decoration:none}a:hover{text-decoration:underline}.brand{font-weight:850;letter-spacing:.12em}\n    main{padding:34px 0 52px}h1{font-size:clamp(1.9rem,5vw,2.6rem);line-height:1.2;margin:12px 0 8px}h2{font-size:1.12rem;margin:26px 0 6px;color:#bdefff}p,li{color:var(--muted)}p{margin:8px 0}ul{padding-left:22px;margin:8px 0}.meta{color:#8fa8c5;font-size:.9rem}.callout{padding:14px 16px;border:1px solid var(--line);border-left:3px solid var(--cyan);border-radius:10px;background:var(--panel);margin:18px 0}\n    footer{border-top:1px solid var(--line);padding:20px 0 30px;color:var(--muted);font-size:.9rem}\n  </style>\n</head>\n<body>\n  <header><div class=\"wrap\"><a class=\"brand\" href=\"/gps-lio/\">AILIO · GPS-LIO</a> · <a href=\"/\">Trang chủ AILIO</a> · <a href=\"/gps-lio/terms\">Điều khoản</a></div></header>\n  <main class=\"wrap\">\n    <p class=\"meta\">Có hiệu lực từ ngày 24 tháng 11 năm 2026 · Cập nhật lần cuối: 24 tháng 11 năm 2026</p>\n    <h1>Chính sách quyền riêng tư GPS-LIO</h1>\n    <p>Chính sách này mô tả cách AILIO xử lý dữ liệu khi bạn sử dụng ứng dụng Android GPS-LIO. GPS-LIO là ứng dụng theo dõi vị trí do người dùng chủ động điều khiển; không được thiết kế để theo dõi bí mật người khác.</p>\n    <div class=\"callout\"><strong>Đầu mối quyền riêng tư:</strong> AILIO · <a href=\"mailto:phunghuyhoahkb@gmail.com\">phunghuyhoahkb@gmail.com</a>. Bạn có thể gửi yêu cầu xem, chỉnh sửa hoặc xóa dữ liệu từ địa chỉ email liên quan đến tài khoản.</div>\n\n    <h2>1. Dữ liệu tài khoản Google</h2>\n    <p>Khi bạn chọn đăng nhập bằng Google, GPS-LIO nhận thông tin xác thực do Google cung cấp để xác minh tài khoản. Máy chủ GPS-LIO lưu mã định danh tài khoản Google (Google subject ID), địa chỉ email, tên hiển thị, vai trò tài khoản, thời điểm tạo tài khoản và lần đăng nhập gần nhất. GPS-LIO không nhận hoặc lưu mật khẩu Google.</p>\n\n    <h2>2. Dữ liệu thiết bị</h2>\n    <p>Để đăng ký và phân biệt thiết bị trong tài khoản, GPS-LIO tạo một mã cài đặt ngẫu nhiên riêng cho tài khoản trên thiết bị; lưu tên thiết bị dựa trên model, hãng/model thiết bị, thời điểm tạo và lần cuối thiết bị đồng bộ. Ứng dụng không yêu cầu quyền danh bạ, SMS hoặc lịch sử cuộc gọi.</p>\n\n    <h2>3. Dữ liệu vị trí</h2>\n    <p>GPS-LIO chỉ lấy vị trí khi người dùng đã cấp quyền vị trí cho Android và chủ động bật chức năng theo dõi trên chính thiết bị đó. Người dùng có thể dừng theo dõi trong ứng dụng hoặc từ thông báo dịch vụ đang chạy. Android có thể hiển thị yêu cầu quyền vị trí và thông báo tùy theo phiên bản hệ điều hành và cách cấp quyền.</p>\n    <p>Khi chức năng theo dõi hoạt động, ứng dụng có thể xử lý và đồng bộ các trường: vĩ độ, kinh độ, độ chính xác ước tính, tốc độ, độ cao, thời điểm ghi nhận vị trí và thời điểm máy chủ nhận dữ liệu. Nếu thiết bị tạm thời không có mạng, các điểm GPS chờ đồng bộ được lưu trong hàng đợi cục bộ đã mã hóa bằng Android Keystore; khi có kết nối, hàng đợi được gửi đến máy chủ GPS-LIO.</p>\n\n    <h2>4. Chia sẻ vị trí và quyền truy cập</h2>\n    <p>Chủ thiết bị có thể gửi lời mời chia sẻ tới tài khoản GPS-LIO khác và cấu hình quyền xem vị trí trực tiếp, lịch sử hoặc cả hai. Người nhận phải chấp nhận lời mời trước khi truy cập. Chủ thiết bị có thể thu hồi quyền chia sẻ; người nhận cũng có thể dừng nhận chia sẻ. Việc thu hồi ngăn truy cập mới qua GPS-LIO, nhưng không thể xóa thông tin mà người nhận đã xem, chụp lại hoặc lưu riêng trước đó.</p>\n    <p>Thành viên và thiết bị trong cùng một nhóm chỉ được sắp xếp trong nhóm; việc tham gia nhóm không tự động cấp quyền xem vị trí.</p>\n\n    <h2>5. Vùng địa lý, lịch sử và thông báo</h2>\n    <p>Nếu bạn tạo vùng địa lý (Geofence), máy chủ lưu tên vùng, tọa độ trung tâm, bán kính, trạng thái bật/tắt và các mốc thời gian cần thiết. GPS-LIO có thể xử lý sự kiện thiết bị đi vào hoặc rời vùng dựa trên các điểm vị trí đã đồng bộ.</p>\n    <p>Ứng dụng có thể lưu tên nhóm, người tạo nhóm, thành viên/lời mời, thiết bị được thêm vào nhóm và trạng thái tham gia. Hệ thống cũng lưu thông báo như lời mời, sự kiện vùng địa lý, trạng thái thiết bị và trạng thái đã đọc; nội dung thông báo có thể chứa mã thiết bị, mã vùng và thời điểm liên quan.</p>\n\n    <h2>6. Mục đích xử lý</h2>\n    <ul>\n      <li>Xác thực đăng nhập Google và duy trì tài khoản.</li>\n      <li>Đăng ký thiết bị, đồng bộ vị trí do người dùng chủ động bật và hiển thị bản đồ/lịch sử.</li>\n      <li>Thực hiện lời mời, chia sẻ vị trí, kiểm tra quyền truy cập và thu hồi chia sẻ.</li>\n      <li>Vận hành nhóm, vùng địa lý, thông báo, bảo mật và xử lý lỗi kỹ thuật.</li>\n    </ul>\n\n    <h2>7. Nhà cung cấp dịch vụ và truyền dữ liệu</h2>\n    <p>Google xử lý thông tin đăng nhập theo dịch vụ Google Sign-In/OAuth. Dữ liệu tài khoản, thiết bị, vị trí, chia sẻ, nhóm, vùng địa lý và thông báo được gửi qua kết nối HTTPS đến Cloudflare Workers và lưu trong cơ sở dữ liệu Cloudflare D1 dùng cho GPS-LIO. Cơ sở dữ liệu D1 của dự án được cấu hình tại khu vực APAC; hạ tầng Cloudflare có thể xử lý metadata kết nối ở các địa điểm khác để vận hành, định tuyến và bảo vệ dịch vụ.</p>\n    <p>GPS-LIO lưu sự kiện thông báo trong Cloudflare D1 theo tài khoản có quyền nhận. WorkManager kiểm tra API theo chu kỳ định kỳ tối thiểu 15 phút khi có mạng; Android hiển thị thông báo cục bộ nếu chủ thiết bị cấp quyền POST_NOTIFICATIONS. Android/OEM có thể trì hoãn tác vụ; máy chủ không thể đánh thức ứng dụng đã bị buộc dừng. GPS-LIO không sử dụng Firebase Cloud Messaging (FCM) hay dịch vụ push bên ngoài.</p>\n    <p>Bản đồ sử dụng thư viện MapLibre, kiểu bản đồ và ô bản đồ từ OpenFreeMap cùng dữ liệu bản đồ OpenStreetMap. Khi tải bản đồ, nhà cung cấp bản đồ có thể nhận thông tin kết nối như địa chỉ IP và các yêu cầu ô bản đồ của khu vực đang hiển thị. Dữ liệu vị trí lưu trong tài khoản GPS-LIO được gửi đến máy chủ GPS-LIO, không phải gửi như một bản ghi theo dõi riêng đến OpenStreetMap.</p>\n    <p>Ứng dụng không bán dữ liệu vị trí hoặc hồ sơ tài khoản. Dữ liệu chỉ được cung cấp cho người dùng khác theo quyền chia sẻ đã được chủ thiết bị thiết lập và người nhận chấp nhận, hoặc khi cần thiết để vận hành dịch vụ, bảo vệ an toàn và tuân thủ pháp luật.</p>\n\n    <h2>8. Lưu trữ và thời hạn lưu</h2>\n    <p>Hồ sơ tài khoản, thiết bị, thiết lập chia sẻ, nhóm, vùng địa lý và thông báo được lưu khi cần để cung cấp chức năng tương ứng. Lịch sử vị trí trên máy chủ được giữ cho đến khi chủ thiết bị sử dụng chức năng xóa lịch sử hoặc yêu cầu xóa dữ liệu/tài khoản. Một số bản ghi kỹ thuật tối thiểu có thể được giữ trong thời gian cần thiết để bảo vệ dịch vụ, giải quyết tranh chấp hoặc đáp ứng nghĩa vụ pháp luật.</p>\n    <p>Bạn có thể xóa lịch sử vị trí trong ứng dụng. Để yêu cầu xóa hồ sơ tài khoản hoặc dữ liệu liên quan khác, gửi email tới địa chỉ hỗ trợ ở đầu trang từ email gắn với tài khoản; yêu cầu sẽ được xác minh trước khi xử lý. Việc xóa dữ liệu trên máy chủ không tự động xóa bản chụp hoặc bản sao mà người nhận đã tự lưu.</p>\n\n    <h2>9. Bảo vệ dữ liệu</h2>\n    <p>GPS-LIO sử dụng HTTPS khi kết nối máy chủ. Phiên đăng nhập được lưu mã hóa trên thiết bị bằng Android Keystore; hàng đợi GPS chờ đồng bộ cũng được mã hóa cục bộ. Quyền truy cập dữ liệu trên máy chủ được kiểm tra theo tài khoản, quyền sở hữu thiết bị và trạng thái chia sẻ. Không có biện pháp truyền hoặc lưu trữ nào bảo đảm an toàn tuyệt đối; bạn cần bảo vệ tài khoản Google và thiết bị của mình.</p>\n\n    <h2>10. Quyền của bạn và trẻ em</h2>\n    <p>Bạn có thể dừng theo dõi, không tạo lời mời chia sẻ, từ chối lời mời, thu hồi chia sẻ, xóa lịch sử và gửi yêu cầu truy cập, chỉnh sửa hoặc xóa dữ liệu. Yêu cầu được xử lý sau khi xác minh tài khoản và theo pháp luật áp dụng. Không sử dụng GPS-LIO để theo dõi trẻ em hoặc người khác khi chưa có sự đồng ý hoặc thẩm quyền hợp pháp cần thiết.</p>\n\n    <h2>11. Nghiên cứu, chẩn đoán và sửa lỗi bảo mật</h2>\n    <p>Để duy trì và cải tiến GPS-LIO, thông tin phiên bản ứng dụng/Android, trạng thái đồng bộ, lỗi kỹ thuật, sự kiện bảo mật, metadata kết nối do hạ tầng xử lý và nội dung người dùng tự nguyện gửi khi báo lỗi có thể được dùng để chẩn đoán, kiểm thử quyền truy cập, nghiên cứu lỗ hổng và xác minh bản vá. Hạ tầng Cloudflare có thể xử lý log/traces kỹ thuật theo cấu hình dịch vụ và chính sách của nhà cung cấp. Thông tin vị trí chỉ được dùng cho kiểm tra sự cố khi thật sự cần thiết để tái hiện vấn đề; ưu tiên tọa độ giả lập, mẫu rút gọn hoặc dữ liệu đã che nhận dạng.</p>\n    <p>Quyền xem dữ liệu được giới hạn theo nhiệm vụ và quyền truy cập hệ thống. Không dùng dữ liệu vị trí, hồ sơ hoặc lịch sử để quảng cáo hay bán cho bên thứ ba. Không chia sẻ báo cáo chứa token, mật khẩu, tọa độ thực, ảnh hồ sơ hoặc dữ liệu tài khoản lên nơi công khai; hãy gửi báo cáo riêng qua <a href=\"https://github.com/HUY-HOA/GPS-LIO/security/advisories/new\">kênh báo cáo bảo mật của GPS-LIO</a>.</p>\n    <p>Nếu xảy ra sự cố, AILIO sẽ đánh giá dữ liệu và người dùng bị ảnh hưởng, giới hạn quyền truy cập, thu hồi phiên/chia sẻ cần thiết, khắc phục và thông báo theo quy định áp dụng. HTTPS, mã hóa cục bộ, kiểm tra quyền phía máy chủ và các biện pháp vận hành giúp giảm nguy cơ nhưng không bảo đảm rủi ro bằng không.</p>\n<h2>12. Thay đổi chính sách</h2>\n    <p>Nếu chức năng hoặc cách xử lý dữ liệu thay đổi, AILIO sẽ cập nhật chính sách tại địa chỉ này và ghi ngày cập nhật mới. Bạn nên xem lại chính sách khi cập nhật hoặc tiếp tục sử dụng phiên bản mới của GPS-LIO.</p>\n    <p><a href=\"/gps-lio/\">Quay lại trang GPS-LIO</a></p>\n  </main>\n  <footer><div class=\"wrap\">© 2026 AILIO · GPS-LIO · <a href=\"/gps-lio/terms\">Điều khoản sử dụng</a></div></footer>\n</body>\n</html>\n";
const GPS_LIO_TERMS_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"google-site-verification\" content=\"4jtwj1In32b-ZMtsAzAkqz5oGxIgURd_PkiDtRGV-4Y\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"Điều khoản sử dụng GPS-LIO của AILIO.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/gps-lio/terms\">\n  <title>Điều khoản sử dụng — GPS-LIO | AILIO</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--line:#263b55;--text:#eef5ff;--muted:#b4c3d7;--cyan:#48e8e8}\n    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.75 system-ui,-apple-system,\"Segoe UI\",sans-serif}.wrap{width:min(900px,calc(100% - 32px));margin:auto}\n    header{padding:22px 0;border-bottom:1px solid var(--line)}header a,a{color:var(--cyan);text-decoration:none}a:hover{text-decoration:underline}.brand{font-weight:850;letter-spacing:.12em}\n    main{padding:38px 0 56px}h1{font-size:clamp(1.9rem,5vw,2.7rem);line-height:1.2;margin:14px 0}h2{font-size:1.2rem;margin:30px 0 8px;color:#bdefff}p,li{color:var(--muted)}ul{padding-left:24px}.meta{color:#8fa8c5;font-size:.92rem}footer{border-top:1px solid var(--line);padding:20px 0 32px;color:var(--muted);font-size:.9rem}\n  </style>\n</head>\n<body>\n  <header><div class=\"wrap\"><a class=\"brand\" href=\"/gps-lio/\">AILIO · GPS-LIO</a> · <a href=\"/\">Trang chủ AILIO</a> · <a href=\"/gps-lio/privacy\">Quyền riêng tư</a></div></header>\n  <main class=\"wrap\">\n    <p class=\"meta\">Có hiệu lực từ ngày 24 tháng 11 năm 2026 · Cập nhật lần cuối: 24 tháng 11 năm 2026</p>\n    <h1>Điều khoản sử dụng GPS-LIO</h1>\n    <p>Điều khoản này áp dụng cho ứng dụng Android GPS-LIO do AILIO phát triển và vận hành. Khi đăng nhập hoặc sử dụng GPS-LIO, bạn cần đọc và tuân thủ các điều khoản dưới đây cùng Chính sách quyền riêng tư.</p>\n\n    <h2>1. Mục đích ứng dụng</h2>\n    <p>GPS-LIO cung cấp chức năng đăng nhập, đăng ký thiết bị, theo dõi vị trí do chủ thiết bị chủ động bật, xem lịch sử, chia sẻ vị trí có chấp thuận, quản lý nhóm và thiết lập vùng địa lý. Ứng dụng không phải công cụ theo dõi bí mật, định vị khẩn cấp hoặc dịch vụ bảo đảm an toàn cá nhân.</p>\n\n    <h2>2. Quyền vị trí và quyền kiểm soát thiết bị</h2>\n    <ul>\n      <li>Chủ thiết bị phải tự cấp quyền vị trí cần thiết trong Android và chủ động bật chức năng theo dõi trên chính thiết bị đó.</li>\n      <li>GPS-LIO không cho phép quản trị viên hoặc người dùng khác bí mật bật theo dõi từ xa trên thiết bị của bạn.</li>\n      <li>Bạn có thể dừng theo dõi trong ứng dụng hoặc qua thông báo dịch vụ đang hoạt động; bạn cũng có thể thu hồi quyền vị trí trong cài đặt Android.</li>\n      <li>Chỉ bật theo dõi khi bạn hiểu dữ liệu nào được ghi nhận và mục đích sử dụng.</li>\n    </ul>\n\n    <h2>3. Chia sẻ vị trí</h2>\n    <p>Chủ thiết bị chịu trách nhiệm chọn tài khoản nhận, phạm vi quyền xem vị trí trực tiếp/lịch sử và thời điểm gửi lời mời. Người nhận cần chấp nhận trước khi truy cập. Người dùng không được mạo danh, ép buộc hoặc dùng ứng dụng để theo dõi người khác trái phép. Việc thu hồi chặn quyền truy cập tiếp theo trong GPS-LIO nhưng không thể thu hồi thông tin mà người nhận đã xem hoặc tự lưu trước đó.</p>\n    <p>Tham gia nhóm không tự động cấp quyền xem vị trí. Quyền chia sẻ thiết bị phải được thiết lập và chấp nhận riêng.</p>\n\n    <h2>4. Tài khoản và bảo mật</h2>\n    <p>Đăng nhập sử dụng Google. Bạn chịu trách nhiệm bảo vệ tài khoản Google, thiết bị và thông tin truy cập của mình. Không chia sẻ mã xác thực, phiên đăng nhập hoặc cho người khác sử dụng tài khoản trái phép. AILIO có thể giới hạn truy cập khi phát hiện dấu hiệu lạm dụng hoặc khi pháp luật yêu cầu.</p>\n\n    <h2>5. Độ chính xác và giới hạn kỹ thuật</h2>\n    <p>Vị trí có thể sai lệch do thiết bị, tín hiệu GPS, môi trường, quyền Android, kết nối mạng hoặc cơ chế tiết kiệm pin. Việc đồng bộ và hiển thị có thể bị trễ; Android có thể giới hạn tác vụ nền hoặc dừng dịch vụ. Thông báo có thể không đến ngay và ứng dụng không thể tự đánh thức sau khi bị hệ điều hành buộc dừng. Không sử dụng GPS-LIO làm nguồn định vị duy nhất cho tình huống nguy hiểm hoặc khẩn cấp.</p>\n\n    <h2>6. Sử dụng hợp pháp</h2>\n    <ul>\n      <li>Tuân thủ pháp luật, quyền riêng tư và quyền lợi hợp pháp của người khác.</li>\n      <li>Chỉ theo dõi thiết bị của bạn hoặc thiết bị mà bạn có sự đồng ý/thẩm quyền hợp pháp để quản lý.</li>\n      <li>Không can thiệp, phá hoại, dò quét trái phép, vượt cơ chế xác thực hoặc truy cập dữ liệu ngoài quyền được cấp.</li>\n      <li>Không dùng GPS-LIO cho quấy rối, đe dọa, stalking, giám sát bí mật hoặc mục đích trái pháp luật.</li>\n    </ul>\n\n    <h2>7. Dịch vụ bên thứ ba</h2>\n    <p>GPS-LIO sử dụng Google cho đăng nhập, Cloudflare Workers/D1 cho API và dữ liệu, WorkManager cùng Android Local Notification để đồng bộ/hiển thị thông báo, và các dịch vụ bản đồ OpenFreeMap/OpenStreetMap. Không sử dụng Firebase Cloud Messaging (FCM). Các dịch vụ này có điều khoản và chính sách riêng. Việc sử dụng GPS-LIO cũng chịu sự điều chỉnh của <a href=\"/gps-lio/privacy\">Chính sách quyền riêng tư</a>.</p>\n\n    <h2>8. Tính sẵn sàng và trách nhiệm</h2>\n    <p>Ứng dụng được cung cấp theo hiện trạng. AILIO không bảo đảm dịch vụ luôn liên tục, không có lỗi, dữ liệu luôn chính xác hoặc định vị theo thời gian thực tuyệt đối. Người dùng cần tự đánh giá tính phù hợp của ứng dụng và duy trì phương án liên lạc/định vị thay thế khi cần thiết. Trong phạm vi pháp luật cho phép, AILIO không chịu trách nhiệm đối với thiệt hại phát sinh từ việc sử dụng sai mục đích, chia sẻ sai đối tượng hoặc phụ thuộc vào dữ liệu vị trí không chính xác.</p>\n\n    <h2>9. Thay đổi điều khoản</h2>\n    <p>Điều khoản có thể được cập nhật khi ứng dụng hoặc yêu cầu pháp luật thay đổi. Phiên bản mới sẽ được đăng tại trang này cùng ngày cập nhật. Việc tiếp tục sử dụng sau khi cập nhật có hiệu lực được xem là chấp nhận điều khoản mới trong phạm vi pháp luật cho phép.</p>\n\n    <h2>10. Nghiên cứu, phát triển và kiểm thử bảo mật</h2>\n    <p>AILIO có thể thực hiện nghiên cứu kỹ thuật, kiểm thử nội bộ, phân tích lỗi và kiểm tra bảo mật để cải thiện độ ổn định, bảo vệ quyền truy cập, phát hiện lỗ hổng và sửa lỗi GPS-LIO. Ưu tiên môi trường thử nghiệm và dữ liệu vị trí giả lập. Nếu cần kiểm tra trên môi trường thật, chỉ sử dụng dữ liệu/phạm vi tối thiểu, có quyền truy cập hợp lệ và hạn chế người được xem; dữ liệu nhận dạng sẽ được che hoặc giả danh khi phù hợp.</p>\n    <p>Không kiểm thử trên thiết bị, tài khoản hoặc vị trí của người khác khi chưa có sự đồng ý/thẩm quyền hợp pháp; không dò quét trái phép, lấy dữ liệu, thử vượt quyền hoặc gây gián đoạn dịch vụ. Gửi báo cáo riêng qua <a href=\"https://github.com/HUY-HOA/GPS-LIO/security/advisories/new\">GitHub Security Advisory của GPS-LIO</a>. Không đăng tọa độ, email, token, ảnh chụp màn hình chứa dữ liệu riêng tư hoặc chi tiết khai thác chưa khắc phục lên nơi công khai.</p>\n    <p>Khi phát hiện sự cố có nguy cơ ảnh hưởng dữ liệu, AILIO sẽ đánh giá phạm vi, hạn chế quyền truy cập/rủi ro, thu hồi phiên hoặc quyền chia sẻ liên quan khi cần, sửa lỗi và thông báo theo pháp luật áp dụng. Biện pháp bảo vệ giúp giảm rủi ro nhưng không thể cam kết tuyệt đối rằng sẽ không có sự cố hoặc rò rỉ.</p>\n<h2>11. Liên hệ</h2>\n    <p>Hỗ trợ và yêu cầu liên quan đến dữ liệu: <a href=\"mailto:phunghuyhoahkb@gmail.com\">phunghuyhoahkb@gmail.com</a>.</p>\n    <p><a href=\"/gps-lio/\">Quay lại trang GPS-LIO</a></p>\n  </main>\n  <footer><div class=\"wrap\">© 2026 AILIO · GPS-LIO · <a href=\"/gps-lio/privacy\">Chính sách quyền riêng tư</a></div></footer>\n</body>\n</html>\n";

const HOME_HTML = "<!doctype html>\n<html lang=\"vi\">\n<head>\n  <meta charset=\"utf-8\">\n  <meta name=\"google-site-verification\" content=\"4jtwj1In32b-ZMtsAzAkqz5oGxIgURd_PkiDtRGV-4Y\" />\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <meta name=\"description\" content=\"AILIO là thương hiệu phát triển dự án ứng dụng Android COC-LIO, giúp theo dõi tiến trình làng Clash of Clans từ dữ liệu JSON do người chơi tự xuất.\">\n  <meta name=\"theme-color\" content=\"#101827\">\n  <link rel=\"canonical\" href=\"https://coc-lio-auth-api.coc-lio-huyhoahaikba.workers.dev/\">\n  <title>AILIO — COC-LIO | Theo dõi tiến trình Clash of Clans</title>\n  <style>\n    :root{color-scheme:dark;--bg:#0b1220;--panel:#121e30;--line:#263b55;--text:#eef5ff;--muted:#a9bbd2;--cyan:#48e8e8;--blue:#76a9ff}\n    *{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 85% 0,#173b52 0,transparent 38%),var(--bg);color:var(--text);font:16px/1.7 system-ui,-apple-system,\"Segoe UI\",sans-serif}\n    .wrap{width:min(920px,calc(100% - 32px));margin:auto}.top{padding:26px 0;border-bottom:1px solid var(--line)}.brand{font-weight:850;letter-spacing:.12em;color:var(--cyan);font-size:1.1rem}.nav{float:right;display:flex;gap:18px;flex-wrap:wrap}.nav a,.links a{color:var(--cyan);text-decoration:none}.nav a:hover,.links a:hover{text-decoration:underline}\n    main{padding:62px 0 46px}.eyebrow{color:var(--cyan);font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:.78rem}.hero h1{font-size:clamp(2rem,6vw,3.5rem);line-height:1.15;margin:14px 0}.hero p{font-size:1.12rem;color:var(--muted);max-width:760px}\n    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin:34px 0}.card{background:linear-gradient(145deg,#17263b,#101a2a);border:1px solid var(--line);border-radius:18px;padding:22px}.card h2{font-size:1.05rem;margin:0 0 8px}.card p{color:var(--muted);margin:0}\n    .note{border-left:3px solid var(--cyan);background:#102238;padding:16px 18px;border-radius:8px;color:var(--muted);margin:28px 0}.links{display:flex;gap:20px;flex-wrap:wrap;margin:24px 0}.links a{border:1px solid var(--line);border-radius:10px;padding:10px 14px}\n    footer{border-top:1px solid var(--line);padding:22px 0 36px;color:var(--muted);font-size:.9rem}footer p{margin:5px 0}\n    @media(max-width:560px){.nav{float:none;margin-top:12px}.top{padding:20px 0}.nav{gap:14px}main{padding-top:40px}}\n  </style>\n</head>\n<body>\n  <header class=\"top\"><div class=\"wrap\"><span class=\"brand\">AILIO</span><nav class=\"nav\" aria-label=\"Điều hướng\"><a href=\"/\">Trang chủ</a><a href=\"/privacy\">Bảo mật</a><a href=\"/terms\">Điều khoản COC-LIO</a><a href=\"/gps-lio/\">GPS-LIO</a></nav></div></header>\n  <main class=\"wrap\">\n    <section class=\"hero\">\n      <div class=\"eyebrow\">Ứng dụng Android cộng đồng</div>\n      <h1>Theo dõi tiến trình làng Clash of Clans</h1>\n      <p>AILIO phát triển dự án COC-LIO, giúp người chơi xem lại dữ liệu làng, công trình, quân đội và thời gian nâng cấp từ tệp JSON do chính người chơi xuất trong trò chơi. Đây là ứng dụng độc lập, không phải sản phẩm chính thức của Supercell.</p>\n      <div class=\"links\"><a href=\"/privacy\">Đọc Chính sách quyền riêng tư</a><a href=\"/terms\">Đọc Điều khoản sử dụng</a></div>\n    </section>\n    <section class=\"grid\" aria-label=\"Chức năng\">\n      <article class=\"card\"><h2>Nhập dữ liệu do bạn xuất</h2><p>Người chơi tự sao chép hoặc cung cấp JSON từ Clash of Clans. COC-LIO không yêu cầu mật khẩu hay Supercell ID.</p></article>\n      <article class=\"card\"><h2>Theo dõi nâng cấp</h2><p>Xem thông tin làng chính, căn cứ thợ xây, công trình và các mốc thời gian từ bản JSON đã nhập.</p></article>\n      <article class=\"card\"><h2>Lưu trên thiết bị</h2><p>JSON làng và lịch sử so sánh được xử lý, lưu cục bộ trên điện thoại. Phiên bản hiện tại không tải JSON lên máy chủ hoặc đồng bộ JSON đám mây.</p></article>\n      <article class=\"card\"><h2>Đăng nhập Google tùy chọn</h2><p>Đăng nhập giúp sử dụng hồ sơ tài khoản và các tính năng trực tuyến. Khi bạn đăng nhập Google, COC-LIO xử lý hồ sơ tài khoản và thông tin thiết bị/phiên cần thiết để duy trì quyền truy cập. Bạn có thể xem các nhóm dữ liệu được xử lý trong ứng dụng bằng biểu tượng thông tin cạnh hồ sơ tài khoản.</p></article>\n    </section>\n    <article class=\"card\"><h2>GPS-LIO</h2><p>Ứng dụng Android theo dõi vị trí do chủ thiết bị chủ động bật, xem lịch sử và chia sẻ vị trí có chấp thuận.</p><p><a href=\"/gps-lio/\">Trang chủ GPS-LIO</a> · <a href=\"/gps-lio/privacy\">Chính sách quyền riêng tư</a> · <a href=\"/gps-lio/terms\">Điều khoản</a></p></article><div class=\"note\">COC-LIO không liên kết, không được tài trợ và không được Supercell chứng thực. Clash of Clans, tên gọi và tài sản trong trò chơi thuộc về chủ sở hữu tương ứng.</div>\n    <p>Hỗ trợ: <a href=\"mailto:phunghuyhoahaikba@gmail.com\" style=\"color:var(--cyan)\">phunghuyhoahaikba@gmail.com</a></p>\n  </main>\n  <footer><div class=\"wrap\"><p>© 2026 AILIO · Dự án Android COC-LIO độc lập.</p><p><a href=\"/privacy\" style=\"color:var(--cyan)\">Chính sách quyền riêng tư</a> · <a href=\"/terms\" style=\"color:var(--cyan)\">Điều khoản sử dụng</a></p></div></footer>\n</body>\n</html>\n";

class HttpError extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

function htmlResponse(html) {
  return new Response(html, {
    status: 200,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "X-Frame-Options": "DENY",
      "Referrer-Policy": "strict-origin-when-cross-origin",
      "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    }
  });
}

function jsonResponse(request, body, status, env) {
  const origin = request.headers.get("Origin");
  const allowed = String(env.ALLOWED_ORIGINS || "")
    .split(",").map(value => value.trim()).filter(Boolean);
  const headers = {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Strict-Transport-Security": "max-age=31536000",
    "Vary": "Origin"
  };
  if (origin && allowed.includes(origin)) {
    headers["Access-Control-Allow-Origin"] = origin;
    headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type";
    headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS";
    headers["Access-Control-Max-Age"] = "600";
  }
  return new Response(JSON.stringify(body), { status, headers });
}

function validateOrigin(request, env) {
  const origin = request.headers.get("Origin");
  if (!origin) return;
  const allowed = String(env.ALLOWED_ORIGINS || "")
    .split(",").map(value => value.trim()).filter(Boolean);
  if (!allowed.includes(origin)) {
    throw new HttpError(403, "origin_not_allowed", "Nguồn truy cập không được phép.");
  }
}

function parseJson(value) {
  try {
    return JSON.parse(value);
  } catch {
    throw new HttpError(400, "invalid_json", "Dữ liệu JSON không hợp lệ.");
  }
}

async function readBody(request, maxChars = 24000) {
  const text = await request.text();
  if (text.length > maxChars) throw new HttpError(413, "body_too_large", "Dữ liệu gửi lên quá lớn.");
  return text ? parseJson(text) : {};
}

async function enforceRateLimit(request, env, bindingName) {
  const limiter = env[bindingName];
  if (!limiter || typeof limiter.limit !== "function") {
    if (env.RUNTIME_ENV === "production") {
      throw new HttpError(503, "rate_limit_not_configured", "Bộ giới hạn đăng nhập chưa được cấu hình.");
    }
    return;
  }

  const clientIp = (request.headers.get("CF-Connecting-IP") || "").trim();
  if (!clientIp) {
    throw new HttpError(503, "rate_limit_client_unavailable", "Không xác định được kết nối để bảo vệ đăng nhập.");
  }

  let result;
  try {
    result = await limiter.limit({ key: `ip:${clientIp}` });
  } catch {
    throw new HttpError(503, "rate_limit_unavailable", "Bộ giới hạn đăng nhập tạm thời không khả dụng.");
  }
  if (!result?.success) {
    throw new HttpError(429, "rate_limited", "Quá nhiều yêu cầu đăng nhập. Vui lòng thử lại sau.");
  }
}

function base64UrlEncode(bytes) {
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/=/g, "").replace(/\+/g, "-").replace(/\//g, "_");
}

function base64UrlDecode(value) {
  const normalized = value.replace(/-/g, "+").replace(/_/g, "/");
  const padded = normalized + "=".repeat((4 - normalized.length % 4) % 4);
  const binary = atob(padded);
  return Uint8Array.from(binary, character => character.charCodeAt(0));
}

function randomToken(size = 48) {
  const bytes = new Uint8Array(size);
  crypto.getRandomValues(bytes);
  return base64UrlEncode(bytes);
}

async function sha256(value) {
  const digest = await crypto.subtle.digest("SHA-256", encoder.encode(value));
  return Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, "0")).join("");
}

export function normalizeEmail(value) {
  return String(value || "").trim().toLowerCase();
}

function textField(value, maxLength) {
  return typeof value === "string" ? value.trim().slice(0, maxLength) : "";
}

function integerField(value, maxValue) {
  const number = Number(value);
  return Number.isSafeInteger(number) && number >= 0 && number <= maxValue ? number : 0;
}

export function sanitizeDeviceInfo(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) return {};
  return {
    deviceManufacturer: textField(value.deviceManufacturer, 80),
    deviceModel: textField(value.deviceModel, 100),
    deviceBrand: textField(value.deviceBrand, 80),
    deviceProduct: textField(value.deviceProduct, 100),
    deviceCodeName: textField(value.deviceCodeName, 100),
    supportedAbis: textField(value.supportedAbis, 300),
    androidVersion: textField(value.androidVersion, 40),
    sdkInt: integerField(value.sdkInt, 1000),
    appVersionName: textField(value.appVersionName, 40),
    appVersionCode: integerField(value.appVersionCode, 2147483647),
    localeTag: textField(value.localeTag, 40),
    timeZoneId: textField(value.timeZoneId, 80),
    screenWidthPx: integerField(value.screenWidthPx, 20000),
    screenHeightPx: integerField(value.screenHeightPx, 20000),
    densityDpi: integerField(value.densityDpi, 2000)
  };
}

async function verifyGoogleIdToken(idToken, expectedNonce, env) {
  if (!env.GOOGLE_CLIENT_ID) {
    throw new HttpError(503, "google_auth_not_configured", "Google OAuth chưa được cấu hình trên máy chủ.");
  }
  if (typeof idToken !== "string" || idToken.length > 16000) {
    throw new HttpError(400, "invalid_id_token", "Thiếu Google ID token hợp lệ.");
  }

  const parts = idToken.split(".");
  if (parts.length !== 3) throw new HttpError(401, "invalid_id_token", "Google ID token không hợp lệ.");
  let header;
  let claims;
  try {
    header = JSON.parse(new TextDecoder().decode(base64UrlDecode(parts[0])));
    claims = JSON.parse(new TextDecoder().decode(base64UrlDecode(parts[1])));
  } catch {
    throw new HttpError(401, "invalid_id_token", "Không đọc được Google ID token.");
  }
  if (header.alg !== "RS256" || typeof header.kid !== "string") {
    throw new HttpError(401, "invalid_id_token", "Chữ ký Google ID token không được hỗ trợ.");
  }

  const keyResponse = await fetch("https://www.googleapis.com/oauth2/v3/certs", {
    headers: { Accept: "application/json" },
    cf: { cacheTtl: 300, cacheEverything: true }
  });
  if (!keyResponse.ok) throw new HttpError(503, "google_keys_unavailable", "Không thể xác minh khóa ký của Google lúc này.");
  const keySet = await keyResponse.json();
  const jwk = (keySet.keys || []).find(key => key.kid === header.kid && key.kty === "RSA" && key.use === "sig");
  if (!jwk) throw new HttpError(401, "unknown_signing_key", "Không nhận diện được khóa ký Google.");

  const publicKey = await crypto.subtle.importKey(
    "jwk", jwk,
    { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
    false, ["verify"]
  );
  const validSignature = await crypto.subtle.verify(
    { name: "RSASSA-PKCS1-v1_5" },
    publicKey,
    base64UrlDecode(parts[2]),
    encoder.encode(parts[0] + "." + parts[1])
  );
  if (!validSignature) throw new HttpError(401, "invalid_signature", "Chữ ký Google ID token không hợp lệ.");

  const now = Math.floor(Date.now() / 1000);
  const audiences = Array.isArray(claims.aud) ? claims.aud : [claims.aud];
  const issuerValid = claims.iss === "https://accounts.google.com" || claims.iss === "accounts.google.com";
  if (!issuerValid || !audiences.includes(env.GOOGLE_CLIENT_ID)) {
    throw new HttpError(401, "invalid_token_audience", "Google ID token không thuộc OAuth Client của COC-LIO.");
  }
  if (claims.azp && env.GOOGLE_ALLOWED_AZP) {
    const allowedParties = new Set(
      String(env.GOOGLE_ALLOWED_AZP).split(",").map(value => value.trim()).filter(Boolean)
    );
    if (!allowedParties.has(claims.azp)) {
      throw new HttpError(401, "invalid_authorized_party", "Nguồn gửi Google ID token không hợp lệ.");
    }
  }
  if (!Number.isFinite(claims.exp) || claims.exp <= now ||
      !Number.isFinite(claims.iat) || claims.iat > now + 60) {
    throw new HttpError(401, "expired_id_token", "Google ID token đã hết hạn.");
  }
  if (!expectedNonce || claims.nonce !== expectedNonce) {
    throw new HttpError(401, "nonce_mismatch", "Mã xác thực đăng nhập không khớp.");
  }
  if (typeof claims.sub !== "string" || !claims.sub ||
      typeof claims.email !== "string" ||
      !(claims.email_verified === true || claims.email_verified === "true")) {
    throw new HttpError(401, "unverified_google_account", "Tài khoản Google phải có email đã xác minh.");
  }

  const optional = (key, maxLength) =>
    typeof claims[key] === "string" ? claims[key].trim().slice(0, maxLength) || null : null;
  const httpsUrl = key => {
    const value = optional(key, 2048);
    if (!value) return null;
    try {
      const url = new URL(value);
      return url.protocol === "https:" ? url.toString() : null;
    } catch {
      return null;
    }
  };
  return {
    sub: claims.sub,
    email: normalizeEmail(claims.email),
    emailVerified: true,
    displayName: optional("name", 120),
    givenName: optional("given_name", 120),
    familyName: optional("family_name", 120),
    photoUrl: httpsUrl("picture")
  };
}

async function requireSession(request, env) {
  const authorization = request.headers.get("Authorization") || "";
  const match = authorization.match(/^Bearer ([A-Za-z0-9_-]{40,100})$/);
  if (!match) throw new HttpError(401, "authentication_required", "Vui lòng đăng nhập Google.");
  const tokenHash = await sha256(match[1]);
  const now = Math.floor(Date.now() / 1000);
  const session = await env.DB.prepare(
    "SELECT s.id AS session_id, s.user_id, u.email, u.display_name, u.preferred_name, " +
    "u.role, u.status, u.email_verified, u.required_consent_version, u.monitoring_consent_version " +
    "FROM sessions s JOIN users u ON u.id = s.user_id " +
    "WHERE s.token_hash = ? AND s.revoked_at IS NULL AND s.expires_at > ? AND s.last_seen_at > ?"
  ).bind(tokenHash, now, now - 30 * 24 * 60 * 60).first();
  if (!session || session.status !== "ACTIVE" || session.email_verified !== 1) {
    throw new HttpError(401, "invalid_session", "Phiên đăng nhập không hợp lệ hoặc tài khoản đã bị khóa.");
  }
  await env.DB.prepare("UPDATE sessions SET last_seen_at = ? WHERE id = ?")
    .bind(now, session.session_id).run();
  return session;
}


const COC_API_BASE = "https://cocproxy.royaleapi.dev/v1";
const COC_API_TIMEOUT_MS = 12000;
const COC_API_MAX_RESPONSE_BYTES = 8 * 1024 * 1024;

function normalizeCocTag(value, label = "Mã Clash of Clans") {
  const raw = String(value || "").trim().replace(/^#+/, "").toUpperCase();
  if (!/^[0289PYLQGRJCUV]{3,15}$/.test(raw)) {
    throw new HttpError(400, "invalid_coc_tag", label + " không hợp lệ.");
  }
  return encodeURIComponent("#" + raw);
}

function numericQuery(url, name, fallback, min, max) {
  const raw = url.searchParams.get(name);
  if (raw === null || raw === "") return fallback;
  if (!/^\d+$/.test(raw)) throw new HttpError(400, "invalid_coc_parameter", "Tham số " + name + " không hợp lệ.");
  const value = Number(raw);
  if (!Number.isSafeInteger(value) || value < min || value > max) {
    throw new HttpError(400, "invalid_coc_parameter", "Tham số " + name + " nằm ngoài giới hạn.");
  }
  return value;
}

function optionalCursor(url, name) {
  const value = String(url.searchParams.get(name) || "").trim();
  if (!value) return "";
  if (value.length > 100 || /[\r\n]/.test(value)) {
    throw new HttpError(400, "invalid_coc_cursor", "Con trỏ phân trang không hợp lệ.");
  }
  return value;
}

function appendCocPaging(params, url, defaultLimit = 25, maxLimit = 50) {
  params.set("limit", String(numericQuery(url, "limit", defaultLimit, 1, maxLimit)));
  const after = optionalCursor(url, "after");
  const before = optionalCursor(url, "before");
  if (after && before) throw new HttpError(400, "invalid_coc_cursor", "Chỉ được dùng một chiều phân trang mỗi lần.");
  if (after) params.set("after", after);
  if (before) params.set("before", before);
}

function buildCocApiPath(url) {
  const type = String(url.searchParams.get("type") || "").trim();
  const tag = () => normalizeCocTag(url.searchParams.get("tag"));
  const warTag = () => normalizeCocTag(url.searchParams.get("warTag"), "War Tag");
  const leagueId = () => numericQuery(url, "leagueId", 0, 1, 1000000);
  const params = new URLSearchParams();

  switch (type) {
    case "player":
      return "/players/" + tag();
    case "player_battlelog":
      return "/players/" + tag() + "/battlelog";
    case "player_leaguehistory":
      return "/players/" + tag() + "/leaguehistory";
    case "clan":
      return "/clans/" + tag();
    case "clan_members":
      params.set("limit", String(numericQuery(url, "limit", 50, 1, 50)));
      return "/clans/" + tag() + "/members?" + params.toString();
    case "clan_currentwar":
      return "/clans/" + tag() + "/currentwar";
    case "clan_warlog":
      appendCocPaging(params, url, 25, 50);
      return "/clans/" + tag() + "/warlog?" + params.toString();
    case "clan_cwl_group":
      return "/clans/" + tag() + "/currentwar/leaguegroup";
    case "clan_raid":
      appendCocPaging(params, url, 10, 10);
      return "/clans/" + tag() + "/capitalraidseasons?" + params.toString();
    case "cwl_war":
      return "/clanwarleagues/wars/" + warTag();
    case "clan_search": {
      const name = String(url.searchParams.get("name") || "").trim();
      if (name.length < 3 || name.length > 100 || /[\r\n]/.test(name)) {
        throw new HttpError(400, "invalid_clan_search", "Tên bang hội phải có từ 3 đến 100 ký tự.");
      }
      params.set("name", name);
      appendCocPaging(params, url, 25, 50);
      const locationId = String(url.searchParams.get("locationId") || "").trim();
      if (locationId) {
        if (!/^\d{1,12}$/.test(locationId)) throw new HttpError(400, "invalid_location_id", "Location ID không hợp lệ.");
        params.set("locationId", locationId);
      }
      for (const [key, min, max] of [
        ["minMembers", 0, 50], ["maxMembers", 0, 50],
        ["minClanPoints", 0, 1000000], ["minClanLevel", 1, 100]
      ]) {
        const value = url.searchParams.get(key);
        if (value !== null && value !== "") params.set(key, String(numericQuery(url, key, min, min, max)));
      }
      const warFrequency = String(url.searchParams.get("warFrequency") || "").trim();
      if (warFrequency) {
        const allowed = new Set(["always", "moreThanOncePerWeek", "oncePerWeek", "lessThanOncePerWeek", "never", "unknown"]);
        if (!allowed.has(warFrequency)) throw new HttpError(400, "invalid_war_frequency", "War Frequency không hợp lệ.");
        params.set("warFrequency", warFrequency);
      }
      const labels = String(url.searchParams.get("labels") || "").trim();
      if (labels) {
        if (!/^\d+(,\d+)*$/.test(labels) || labels.length > 100) throw new HttpError(400, "invalid_clan_labels", "Danh sách nhãn bang hội không hợp lệ.");
        params.set("labels", labels);
      }
      return "/clans?" + params.toString();
    }
    case "locations":
      appendCocPaging(params, url, 50, 50);
      return "/locations?" + params.toString();
    case "location": {
      const id = String(url.searchParams.get("locationId") || "").trim();
      if (!/^\d{1,12}$/.test(id)) throw new HttpError(400, "invalid_location_id", "Location ID không hợp lệ.");
      return "/locations/" + id;
    }
    case "ranking_players":
    case "ranking_clans":
    case "ranking_builder_players":
    case "ranking_builder_clans":
    case "ranking_capitals": {
      const id = String(url.searchParams.get("locationId") || "").trim();
      if (!/^\d{1,12}$/.test(id)) throw new HttpError(400, "invalid_location_id", "Location ID không hợp lệ.");
      const endpoint = {
        ranking_players: "players",
        ranking_clans: "clans",
        ranking_builder_players: "players-builder-base",
        ranking_builder_clans: "clans-builder-base",
        ranking_capitals: "capitals"
      }[type];
      appendCocPaging(params, url, 25, 25);
      return "/locations/" + id + "/rankings/" + endpoint + "?" + params.toString();
    }
    case "leagues":
      return "/leagues";
    case "warleagues":
      return "/warleagues";
    case "builderbaseleagues":
      return "/builderbaseleagues";
    case "capitalleagues":
      return "/capitalleagues";
    case "league_tiers":
      return "/leaguetiers";
    case "league_seasons":
      return "/leagues/" + leagueId() + "/seasons";
    case "league_season_rankings": {
      const seasonId = String(url.searchParams.get("seasonId") || "").trim();
      if (!/^\d{4}-\d{2}$/.test(seasonId)) throw new HttpError(400, "invalid_season_id", "Mã mùa League phải theo dạng YYYY-MM.");
      appendCocPaging(params, url, 25, 50);
      return "/leagues/" + leagueId() + "/seasons/" + seasonId + "?" + params.toString();
    }
    case "goldpass_current":
      return "/goldpass/seasons/current";
    case "clan_labels":
      return "/labels/clans";
    case "player_labels":
      return "/labels/players";
    default:
      throw new HttpError(400, "unsupported_coc_resource", "Loại tra cứu Clash of Clans chưa được hỗ trợ.");
  }
}

async function enforceCocLookupRateLimit(env, userId) {
  const limiter = env.COC_LOOKUP_LIMITER;
  if (!limiter || typeof limiter.limit !== "function") {
    if (env.RUNTIME_ENV === "production") {
      throw new HttpError(503, "coc_rate_limit_not_configured", "Giới hạn tra cứu Clash of Clans chưa được cấu hình.");
    }
    return;
  }
  let result;
  try {
    result = await limiter.limit({ key: "account:" + String(userId || "").slice(0, 120) });
  } catch {
    throw new HttpError(503, "coc_rate_limit_unavailable", "Bộ giới hạn tra cứu tạm thời không khả dụng.");
  }
  if (!result?.success) {
    throw new HttpError(429, "coc_rate_limited", "Bạn đã tra cứu quá nhiều lần. Vui lòng chờ rồi thử lại.");
  }
}

async function readCocApiResponseBounded(response) {
  const contentLength = Number(response.headers.get("content-length") || 0);
  if (contentLength > COC_API_MAX_RESPONSE_BYTES) {
    throw new HttpError(502, "coc_response_too_large", "Dữ liệu API Clash of Clans vượt quá giới hạn an toàn.");
  }
  if (!response.body) return "";
  const reader = response.body.getReader();
  const chunks = [];
  let total = 0;
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      total += value.byteLength;
      if (total > COC_API_MAX_RESPONSE_BYTES) {
        try { await reader.cancel(); } catch {}
        throw new HttpError(502, "coc_response_too_large", "Dữ liệu API Clash of Clans vượt quá giới hạn an toàn.");
      }
      chunks.push(value);
    }
  } finally {
    try { reader.releaseLock(); } catch {}
  }
  const bytes = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    bytes.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return new TextDecoder().decode(bytes);
}

async function lookupCocApi(request, env, session) {
  if (session.required_consent_version !== REQUIRED_CONSENT_VERSION) {
    throw new HttpError(403, "account_data_consent_required", "Vui lòng hoàn tất xác nhận Điều khoản và Quyền riêng tư trước khi tra cứu.");
  }
  await enforceCocLookupRateLimit(env, session.user_id);
  if (!env.COC_API_TOKEN) {
    throw new HttpError(503, "coc_api_not_configured", "API Clash of Clans của COC-LIO chưa được cấu hình khóa riêng.");
  }

  const url = new URL(request.url);
  const path = buildCocApiPath(url);
  const token = String(env.COC_API_TOKEN || "")
    .replace(/^\uFEFF/, "")
    .trim()
    .replace(/^Bearer\s+/i, "")
    .replace(/^["']|["']$/g, "")
    .trim();
  if (!token) throw new HttpError(503, "coc_api_not_configured", "Khóa API Clash of Clans của COC-LIO đang trống.");

  let response;
  let raw;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), COC_API_TIMEOUT_MS);
  try {
    response = await fetch(COC_API_BASE + path, {
      method: "GET",
      headers: { Authorization: "Bearer " + token, Accept: "application/json" },
      signal: controller.signal
    });
    raw = await readCocApiResponseBounded(response);
  } catch (error) {
    if (error instanceof HttpError) throw error;
    if (controller.signal.aborted || error?.name === "AbortError") {
      throw new HttpError(504, "coc_api_timeout", "API Clash of Clans phản hồi quá thời gian chờ. Vui lòng thử lại.");
    }
    throw new HttpError(502, "coc_api_connection_failed", "Không kết nối được máy chủ dữ liệu Clash of Clans.");
  } finally {
    clearTimeout(timeout);
  }

  let data;
  try { data = raw ? JSON.parse(raw) : null; } catch {
    throw new HttpError(502, "coc_api_invalid_response", "API Clash of Clans trả về dữ liệu không hợp lệ.");
  }
  if (!response.ok) {
    if (response.status === 404) throw new HttpError(404, "coc_data_not_found", "Không tìm thấy dữ liệu hoặc dữ liệu không được công khai.");
    if (response.status === 429) throw new HttpError(429, "coc_upstream_rate_limited", "API Clash of Clans đang giới hạn yêu cầu. Hãy thử lại sau.");
    if (response.status === 401 || response.status === 403) throw new HttpError(502, "coc_api_credentials_rejected", "Máy chủ dữ liệu Clash of Clans từ chối khóa API riêng của COC-LIO.");
    if (response.status >= 500) throw new HttpError(503, "coc_api_temporarily_unavailable", "Máy chủ dữ liệu Clash of Clans đang tạm thời gặp sự cố.");
    throw new HttpError(400, "coc_api_request_rejected", "Yêu cầu tra cứu Clash of Clans không hợp lệ.");
  }
  if (!data || (typeof data !== "object")) {
    throw new HttpError(502, "coc_api_invalid_response", "API Clash of Clans trả về dữ liệu không đúng định dạng.");
  }
  return { ok: true, resource: url.searchParams.get("type"), data };
}


let fcmAccessTokenCache = null;

function requireMonitoringConsent(session) {
  if (session.required_consent_version !== REQUIRED_CONSENT_VERSION) {
    throw new HttpError(403, "account_data_consent_required", "Vui lòng hoàn tất xác nhận dữ liệu tài khoản trước.");
  }
  if (Number(session.monitoring_consent_version || 0) !== REQUIRED_MONITORING_CONSENT_VERSION) {
    throw new HttpError(403, "clan_monitoring_consent_required", "Bạn cần xác nhận riêng việc lưu Clan Tag, dữ liệu bang hội công khai và mã thiết bị để bật theo dõi máy chủ.");
  }
}

async function fetchCocClanUpstream(env, tag) {
  if (!env.COC_API_TOKEN) {
    throw new HttpError(503, "coc_api_not_configured", "API Clash of Clans của COC-LIO chưa được cấu hình.");
  }
  const encodedTag = normalizeCocTag(tag, "Clan Tag");
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), COC_API_TIMEOUT_MS);
  let response;
  let raw;
  try {
    response = await fetch(COC_API_BASE + "/clans/" + encodedTag, {
      method: "GET",
      headers: {
        Authorization: "Bearer " + String(env.COC_API_TOKEN).trim().replace(/^Bearer\s+/i, ""),
        Accept: "application/json"
      },
      signal: controller.signal
    });
    raw = await readCocApiResponseBounded(response);
  } catch (error) {
    if (controller.signal.aborted || error?.name === "AbortError") {
      throw new HttpError(504, "coc_api_timeout", "API Clash of Clans phản hồi quá thời gian chờ.");
    }
    throw error;
  } finally {
    clearTimeout(timeout);
  }
  if (!response.ok) {
    const retryAfterSeconds = Number(response.headers.get("retry-after") || 0);
    const retryAfterMicros = Number(response.headers.get("x-ratelimit-retry-after") || 0);
    const error = new HttpError(
      response.status === 429 ? 429 : response.status >= 500 ? 503 : response.status,
      response.status === 429 ? "coc_upstream_rate_limited" : "coc_upstream_error",
      response.status === 404
        ? "Không tìm thấy Clan hoặc dữ liệu không được công khai."
        : response.status === 429
          ? "API Clash of Clans đang giới hạn yêu cầu."
          : "Không thể lấy dữ liệu Clan từ API Clash of Clans."
    );
    error.retryAfterSeconds = retryAfterSeconds > 0 ? Math.ceil(retryAfterSeconds) : retryAfterMicros > 0 ? Math.ceil(retryAfterMicros / 1000000) : 60;
    throw error;
  }
  let data;
  try {
    data = raw ? JSON.parse(raw) : null;
  } catch {
    throw new HttpError(502, "coc_api_invalid_response", "API Clash of Clans trả về dữ liệu Clan không hợp lệ.");
  }
  if (!data || typeof data !== "object" || !data.tag) {
    throw new HttpError(502, "coc_api_invalid_response", "API Clash of Clans không trả về hồ sơ Clan hợp lệ.");
  }
  return { data, headers: response.headers };
}

function clanSnapshotProjection(clan) {
  const memberList = Array.isArray(clan.memberList)
    ? clan.memberList.map(member => ({
        tag: String(member?.tag || ""),
        name: String(member?.name || ""),
        role: String(member?.role || ""),
        townHallLevel: Number(member?.townHallLevel || 0)
      })).sort((a, b) => a.tag.localeCompare(b.tag))
    : [];
  return {
    name: String(clan.name || ""),
    clanLevel: Number(clan.clanLevel || 0),
    clanPoints: Number(clan.clanPoints || 0),
    clanVersusPoints: Number(clan.clanVersusPoints || 0),
    members: Number(clan.members || 0),
    warWins: Number(clan.warWins || 0),
    warLosses: Number(clan.warLosses || 0),
    warTies: Number(clan.warTies || 0),
    warFrequency: String(clan.warFrequency || ""),
    isWarLogPublic: Boolean(clan.isWarLogPublic),
    requiredTrophies: Number(clan.requiredTrophies || 0),
    requiredTownhallLevel: Number(clan.requiredTownhallLevel || 0),
    type: String(clan.type || ""),
    description: String(clan.description || ""),
    location: clan.location?.id ? {
      id: Number(clan.location.id),
      name: String(clan.location.name || "")
    } : null,
    warLeague: typeof clan.warLeague === "string" ? clan.warLeague : String(clan.warLeague?.name || ""),
    capitalLeague: typeof clan.capitalLeague === "string" ? clan.capitalLeague : String(clan.capitalLeague?.name || ""),
    clanCapital: clan.clanCapital || null,
    memberList
  };
}

function clanSnapshotChanges(previous, current) {
  const before = clanSnapshotProjection(previous || {});
  const after = clanSnapshotProjection(current || {});
  const labels = {
    name: "Tên bang hội",
    clanLevel: "Cấp bang hội",
    clanPoints: "Điểm bang hội",
    clanVersusPoints: "Điểm Builder Base",
    members: "Số thành viên",
    warWins: "Số trận War thắng",
    warLosses: "Số trận War thua",
    warTies: "Số trận War hòa",
    warFrequency: "Tần suất War",
    isWarLogPublic: "Trạng thái War Log",
    requiredTrophies: "Cúp yêu cầu",
    requiredTownhallLevel: "Nhà chính yêu cầu",
    type: "Loại bang hội",
    description: "Mô tả bang hội",
    location: "Địa điểm",
    warLeague: "War League",
    capitalLeague: "Capital League",
    clanCapital: "Tiến trình Clan Capital",
    memberList: "Danh sách thành viên"
  };
  return Object.keys(after).filter(key =>
    JSON.stringify(before[key]) !== JSON.stringify(after[key])
  ).map(key => {
    if (key === "memberList") {
      const oldMembers = new Map(before.memberList.map(member => [member.tag, member]));
      const newMembers = new Map(after.memberList.map(member => [member.tag, member]));
      const joined = [...newMembers.values()].filter(member => !oldMembers.has(member.tag));
      const left = [...oldMembers.values()].filter(member => !newMembers.has(member.tag));
      const upgraded = [...newMembers.values()].filter(member =>
        oldMembers.has(member.tag) &&
        oldMembers.get(member.tag).townHallLevel !== member.townHallLevel
      );
      const details = [];
      if (joined.length) details.push("vào: " + joined.slice(0, 4).map(item => item.name).join(", "));
      if (left.length) details.push("rời: " + left.slice(0, 4).map(item => item.name).join(", "));
      if (upgraded.length) details.push("đổi Nhà chính: " + upgraded.slice(0, 4).map(item => item.name).join(", "));
      return "Thành viên: " + (details.join("; ") || "danh sách thay đổi");
    }
    const oldValue = JSON.stringify(before[key]);
    const newValue = JSON.stringify(after[key]);
    return labels[key] + ": " + (oldValue === "null" ? "—" : oldValue) + " → " + (newValue === "null" ? "—" : newValue);
  });
}

async function registerPushToken(request, env, session) {
  requireMonitoringConsent(session);
  const body = await readBody(request, 8000);
  const token = typeof body.token === "string" ? body.token.trim() : "";
  if (token.length < 40 || token.length > 4096 || /[\r\n]/.test(token)) {
    throw new HttpError(400, "invalid_push_token", "Mã đăng ký thông báo của thiết bị không hợp lệ.");
  }
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "INSERT INTO push_tokens (token, user_id, created_at, updated_at) VALUES (?, ?, ?, ?) " +
    "ON CONFLICT(token) DO UPDATE SET user_id = excluded.user_id, updated_at = excluded.updated_at"
  ).bind(token, session.user_id, now, now).run();
  return { registered: true };
}

async function unregisterPushToken(request, env, session) {
  const body = await readBody(request, 8000);
  const token = typeof body.token === "string" ? body.token.trim() : "";
  if (token.length < 40 || token.length > 4096) {
    throw new HttpError(400, "invalid_push_token", "Mã đăng ký thông báo của thiết bị không hợp lệ.");
  }
  const result = await env.DB.prepare(
    "DELETE FROM push_tokens WHERE token = ? AND user_id = ?"
  ).bind(token, session.user_id).run();
  return { unregistered: Number(result?.meta?.changes || 0) > 0 };
}

async function listTrackedClans(env, session) {
  requireMonitoringConsent(session);
  const result = await env.DB.prepare(
    "SELECT char(35) || w.clan_tag AS tag, w.clan_name AS name, w.created_at AS createdAt, " +
    "s.last_checked_at AS lastCheckedAt, s.next_check_at AS nextCheckAt " +
    "FROM clan_watchlist w LEFT JOIN clan_monitor_state s ON s.clan_tag = w.clan_tag " +
    "WHERE w.user_id = ? ORDER BY w.created_at DESC LIMIT 10"
  ).bind(session.user_id).all();
  return { clans: result.results || [] };
}

async function addTrackedClan(request, env, session) {
  requireMonitoringConsent(session);
  if (!env.FCM_SERVICE_ACCOUNT_JSON) {
    throw new HttpError(503, "fcm_not_configured", "Thông báo đẩy COC-LIO chưa được cấu hình. Vui lòng thử lại sau.");
  }
  await enforceCocLookupRateLimit(env, session.user_id);
  const body = await readBody(request, 4000);
  const rawTag = typeof body.tag === "string" ? body.tag.trim() : "";
  const normalizedTag = decodeURIComponent(normalizeCocTag(rawTag, "Clan Tag")).replace(/^#/, "");
  const existing = await env.DB.prepare(
    "SELECT clan_tag FROM clan_watchlist WHERE user_id = ? AND clan_tag = ?"
  ).bind(session.user_id, normalizedTag).first();
  if (existing) return { added: true, alreadyTracked: true, tag: "#" + normalizedTag };

  const count = await env.DB.prepare(
    "SELECT COUNT(*) AS total FROM clan_watchlist WHERE user_id = ?"
  ).bind(session.user_id).first();
  if (Number(count?.total || 0) >= 10) {
    throw new HttpError(409, "watchlist_limit_reached", "Mỗi tài khoản được theo dõi tối đa 10 bang hội.");
  }

  const state = await env.DB.prepare(
    "SELECT clan_tag FROM clan_monitor_state WHERE clan_tag = ?"
  ).bind(normalizedTag).first();
  let clanData = null;
  if (!state) clanData = (await fetchCocClanUpstream(env, normalizedTag)).data;
  const now = Math.floor(Date.now() / 1000);
  if (clanData) {
    const snapshot = clanSnapshotProjection(clanData);
    await env.DB.prepare(
      "INSERT INTO clan_monitor_state (clan_tag, clan_name, snapshot_json, last_checked_at, next_check_at, failure_count) " +
      "VALUES (?, ?, ?, ?, ?, 0) ON CONFLICT(clan_tag) DO NOTHING"
    ).bind(
      normalizedTag,
      String(clanData.name || ""),
      JSON.stringify(snapshot),
      now,
      now + 1
    ).run();
  } else {
    await env.DB.prepare(
      "UPDATE clan_monitor_state SET next_check_at = MIN(next_check_at, ?) WHERE clan_tag = ?"
    ).bind(now + 1, normalizedTag).run();
  }
  await env.DB.prepare(
    "INSERT INTO clan_watchlist (user_id, clan_tag, clan_name, created_at) VALUES (?, ?, ?, ?) " +
    "ON CONFLICT(user_id, clan_tag) DO UPDATE SET clan_name = excluded.clan_name"
  ).bind(session.user_id, normalizedTag, String(body.name || clanData?.name || "#" + normalizedTag).slice(0, 100), now).run();
  return { added: true, alreadyTracked: false, tag: "#" + normalizedTag, name: String(clanData?.name || body.name || "") };
}

async function requestClanMonitorCheck(request, env, session) {
  requireMonitoringConsent(session);
  await enforceCocLookupRateLimit(env, session.user_id);
  const body = await readBody(request, 2000);
  const rawTag = typeof body.tag === "string" ? body.tag.trim() : "";
  const now = Math.floor(Date.now() / 1000);
  let result;
  if (rawTag) {
    const tag = decodeURIComponent(normalizeCocTag(rawTag, "Clan Tag")).replace(/^#/, "");
    result = await env.DB.prepare(
      "UPDATE clan_monitor_state SET next_check_at = ? WHERE clan_tag = ? " +
      "AND EXISTS (SELECT 1 FROM clan_watchlist WHERE clan_tag = ? AND user_id = ?)"
    ).bind(now, tag, tag, session.user_id).run();
  } else {
    result = await env.DB.prepare(
      "UPDATE clan_monitor_state SET next_check_at = ? WHERE EXISTS (" +
      "SELECT 1 FROM clan_watchlist WHERE clan_watchlist.clan_tag = clan_monitor_state.clan_tag AND user_id = ?)"
    ).bind(now, session.user_id).run();
  }
  return { queued: Number(result?.meta?.changes || 0) };
}

async function removeTrackedClan(request, env, session) {
  requireMonitoringConsent(session);
  const body = await readBody(request, 4000);
  const rawTag = typeof body.tag === "string" ? body.tag.trim() : "";
  const normalizedTag = decodeURIComponent(normalizeCocTag(rawTag, "Clan Tag")).replace(/^#/, "");
  await env.DB.prepare(
    "DELETE FROM clan_watchlist WHERE user_id = ? AND clan_tag = ?"
  ).bind(session.user_id, normalizedTag).run();
  const remaining = await env.DB.prepare(
    "SELECT COUNT(*) AS total FROM clan_watchlist WHERE clan_tag = ?"
  ).bind(normalizedTag).first();
  if (Number(remaining?.total || 0) === 0) {
    await env.DB.prepare("DELETE FROM clan_monitor_state WHERE clan_tag = ? AND NOT EXISTS (SELECT 1 FROM clan_watchlist WHERE clan_tag = ?)").bind(normalizedTag, normalizedTag).run();
  }
  return { removed: true, tag: "#" + normalizedTag };
}

async function acquireMonitorLock(env, name, now, leaseSeconds) {
  const result = await env.DB.prepare(
    "INSERT INTO monitor_locks (name, lease_until, updated_at) VALUES (?, ?, ?) " +
    "ON CONFLICT(name) DO UPDATE SET lease_until = excluded.lease_until, updated_at = excluded.updated_at " +
    "WHERE monitor_locks.lease_until < ?"
  ).bind(name, now + leaseSeconds, now, now).run();
  return Number(result?.meta?.changes || 0) > 0;
}

async function releaseMonitorLock(env, name) {
  await env.DB.prepare(
    "UPDATE monitor_locks SET lease_until = 0, updated_at = ? WHERE name = ?"
  ).bind(Math.floor(Date.now() / 1000), name).run();
}

async function runClanMonitor(env) {
  if (!env.DB || !env.COC_API_TOKEN) return;
  const now = Math.floor(Date.now() / 1000);
  const lockName = "clan-monitor";
  if (!await acquireMonitorLock(env, lockName, now, 300)) return;
  try {
    const due = await env.DB.prepare(
      "SELECT s.clan_tag, s.clan_name, s.snapshot_json, s.failure_count " +
      "FROM clan_monitor_state s WHERE s.next_check_at <= ? " +
      "AND EXISTS (SELECT 1 FROM clan_watchlist w INNER JOIN users u ON u.id = w.user_id " +
      "WHERE w.clan_tag = s.clan_tag AND u.status = 'ACTIVE') " +
      "ORDER BY s.last_checked_at ASC, s.next_check_at ASC LIMIT 5"
    ).bind(now).all();

    const statements = [];
    let upstreamQuotaExhausted = false;
    for (const item of due.results || []) {
      try {
        const { data, headers } = await fetchCocClanUpstream(env, item.clan_tag);
        const previous = JSON.parse(item.snapshot_json || "{}");
        const current = clanSnapshotProjection(data);
        const changes = clanSnapshotChanges(previous, data);
        const checkedAt = Math.floor(Date.now() / 1000);

        if (changes.length > 0) {
          const eventId = crypto.randomUUID();
          const clanName = String(data.name || item.clan_name || item.clan_tag).slice(0, 100);
          const title = "Bang hội có thay đổi: " + clanName;
          const body = changes.slice(0, 6).join("\n").slice(0, 1000);
          const dataJson = JSON.stringify({ type: "clan_change", clanTag: "#" + item.clan_tag, eventId });
          statements.push(
            env.DB.prepare(
              "INSERT INTO clan_change_events (id, clan_tag, clan_name, changes_json, snapshot_json, created_at) " +
              "VALUES (?, ?, ?, ?, ?, ?)"
            ).bind(eventId, item.clan_tag, clanName, JSON.stringify(changes), JSON.stringify(current), checkedAt),
            env.DB.prepare(
              "INSERT INTO notifications (id, user_id, type, title, body, payload_json, created_at) " +
              "SELECT ? || '-' || w.user_id, w.user_id, 'system', ?, ?, ?, ? " +
              "FROM clan_watchlist w INNER JOIN users u ON u.id = w.user_id " +
              "WHERE w.clan_tag = ? AND u.status = 'ACTIVE'"
            ).bind(eventId, title, body, dataJson, checkedAt, item.clan_tag),
            env.DB.prepare(
              "INSERT INTO push_outbox (id, notification_id, user_id, token, title, body, data_json, attempts, next_attempt_at, created_at) " +
              "SELECT lower(hex(randomblob(16))), ? || '-' || p.user_id, p.user_id, p.token, ?, ?, ?, 0, ?, ? " +
              "FROM push_tokens p INNER JOIN clan_watchlist w ON w.user_id = p.user_id " +
              "INNER JOIN users u ON u.id = p.user_id WHERE w.clan_tag = ? AND u.status = 'ACTIVE'"
            ).bind(eventId, title, body, dataJson, checkedAt, checkedAt, item.clan_tag)
          );
        }

        statements.push(
          env.DB.prepare(
            "UPDATE clan_monitor_state SET clan_name = ?, snapshot_json = ?, last_checked_at = ?, " +
            "next_check_at = ?, failure_count = 0 WHERE clan_tag = ?"
          ).bind(String(data.name || item.clan_name || ""), JSON.stringify(current), checkedAt, checkedAt + 1, item.clan_tag)
        );
        const remaining = Number(headers.get("x-ratelimit-remaining"));
        if (Number.isFinite(remaining) && remaining <= 0) upstreamQuotaExhausted = true;
      } catch (error) {
        const status = Number(error?.status || 0);
        const failures = Math.min(Number(item.failure_count || 0) + 1, 8);
        const retryDelay = status === 429
          ? Math.max(60, Math.min(Number(error?.retryAfterSeconds || 60), 900))
          : status === 404 ? 300 : Math.min(60 * (2 ** failures), 900);
        statements.push(
          env.DB.prepare(
            "UPDATE clan_monitor_state SET next_check_at = ?, failure_count = ? WHERE clan_tag = ?"
          ).bind(Math.floor(Date.now() / 1000) + retryDelay, failures, item.clan_tag)
        );
        if (status === 429) upstreamQuotaExhausted = true;
      }
      if (upstreamQuotaExhausted) break;
    }
    if (statements.length) await env.DB.batch(statements);
  } finally {
    await releaseMonitorLock(env, lockName);
  }
}

function base64UrlBytes(bytes) {
  let binary = "";
  for (let index = 0; index < bytes.length; index++) binary += String.fromCharCode(bytes[index]);
  return btoa(binary).replace(/=/g, "").replace(/\+/g, "-").replace(/\//g, "_");
}

function base64UrlText(value) {
  return base64UrlBytes(encoder.encode(value));
}

async function getFcmAccessToken(env) {
  const now = Math.floor(Date.now() / 1000);
  if (fcmAccessTokenCache && fcmAccessTokenCache.expiresAt > now + 60) {
    return { token: fcmAccessTokenCache.token, projectId: fcmAccessTokenCache.projectId };
  }
  if (!env.FCM_SERVICE_ACCOUNT_JSON) throw new Error("FCM is not configured.");
  let serviceAccount;
  try {
    serviceAccount = JSON.parse(env.FCM_SERVICE_ACCOUNT_JSON);
  } catch {
    throw new Error("FCM service-account JSON is invalid.");
  }
  const email = String(serviceAccount.client_email || "");
  const projectId = String(serviceAccount.project_id || "");
  const privateKeyPem = String(serviceAccount.private_key || "");
  if (!email || !projectId || !privateKeyPem) throw new Error("FCM service-account fields are incomplete.");

  const unsigned = base64UrlText(JSON.stringify({ alg: "RS256", typ: "JWT" })) + "." +
    base64UrlText(JSON.stringify({
      iss: email,
      scope: "https://www.googleapis.com/auth/firebase.messaging",
      aud: "https://oauth2.googleapis.com/token",
      iat: now,
      exp: now + 3600
    }));
  const pem = privateKeyPem.replace(/-----BEGIN PRIVATE KEY-----|-----END PRIVATE KEY-----|\s/g, "");
  const binary = atob(pem);
  const keyBytes = Uint8Array.from(binary, char => char.charCodeAt(0));
  const signingKey = await crypto.subtle.importKey(
    "pkcs8",
    keyBytes,
    { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const signature = new Uint8Array(await crypto.subtle.sign(
    "RSASSA-PKCS1-v1_5",
    signingKey,
    encoder.encode(unsigned)
  ));
  const assertion = unsigned + "." + base64UrlBytes(signature);
  const response = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer",
      assertion
    })
  });
  const result = await response.json().catch(() => ({}));
  if (!response.ok || !result.access_token) {
    throw new Error("Google OAuth token exchange failed (" + response.status + ").");
  }
  fcmAccessTokenCache = {
    token: result.access_token,
    projectId,
    expiresAt: now + Number(result.expires_in || 3600)
  };
  return { token: result.access_token, projectId };
}

async function dispatchPushOutbox(env) {
  if (!env.DB || !env.FCM_SERVICE_ACCOUNT_JSON) return;
  const now = Math.floor(Date.now() / 1000);
  const lockName = "push-dispatch";
  if (!await acquireMonitorLock(env, lockName, now, 300)) return;
  try {
    const due = await env.DB.prepare(
      "SELECT p.id, p.notification_id, p.user_id, p.token, p.title, p.body, p.data_json, p.attempts " +
      "FROM push_outbox p INNER JOIN users u ON u.id = p.user_id " +
      "WHERE p.next_attempt_at <= ? AND u.status = 'ACTIVE' ORDER BY p.created_at ASC LIMIT 15"
    ).bind(now).all();
    if (!due.results?.length) return;

    let auth;
    try {
      auth = await getFcmAccessToken(env);
    } catch {
      const retryStatements = due.results.map(item => env.DB.prepare(
        "UPDATE push_outbox SET attempts = attempts + 1, next_attempt_at = ? WHERE id = ?"
      ).bind(now + 300, item.id));
      if (retryStatements.length) await env.DB.batch(retryStatements);
      return;
    }

    const writes = [];
    for (const item of due.results) {
      try {
        const data = JSON.parse(item.data_json || "{}");
        const response = await fetch(
          "https://fcm.googleapis.com/v1/projects/" + encodeURIComponent(auth.projectId) + "/messages:send",
          {
            method: "POST",
            headers: {
              Authorization: "Bearer " + auth.token,
              "Content-Type": "application/json"
            },
            body: JSON.stringify({
              message: {
                token: item.token,
                data: {
                  notificationId: String(item.notification_id),
                  title: String(item.title).slice(0, 120),
                  body: String(item.body).slice(0, 1000),
                  type: String(data.type || "system"),
                  clanTag: String(data.clanTag || ""),
                  eventId: String(data.eventId || "")
                },
                android: { priority: "HIGH", ttl: "3600s" }
              }
            })
          }
        );
        if (response.ok) {
          writes.push(env.DB.prepare("DELETE FROM push_outbox WHERE id = ?").bind(item.id));
          continue;
        }
        const responseText = await response.text();
        if (response.status === 404 || /UNREGISTERED|INVALID_ARGUMENT/.test(responseText)) {
          writes.push(
            env.DB.prepare("DELETE FROM push_tokens WHERE token = ?").bind(item.token),
            env.DB.prepare("DELETE FROM push_outbox WHERE id = ?").bind(item.id)
          );
          continue;
        }
        const nextAttempts = Number(item.attempts || 0) + 1;
        if (nextAttempts >= 8) {
          writes.push(env.DB.prepare("DELETE FROM push_outbox WHERE id = ?").bind(item.id));
        } else {
          const delay = response.status === 429 ? 300 : Math.min(30 * (2 ** nextAttempts), 3600);
          writes.push(
            env.DB.prepare(
              "UPDATE push_outbox SET attempts = ?, next_attempt_at = ? WHERE id = ?"
            ).bind(nextAttempts, now + delay, item.id)
          );
        }
      } catch {
        const nextAttempts = Number(item.attempts || 0) + 1;
        writes.push(
          env.DB.prepare(
            "UPDATE push_outbox SET attempts = ?, next_attempt_at = ? WHERE id = ?"
          ).bind(nextAttempts, now + Math.min(30 * (2 ** nextAttempts), 3600), item.id)
        );
      }
    }
    if (writes.length) await env.DB.batch(writes);
  } finally {
    await releaseMonitorLock(env, lockName);
  }
}

async function runScheduledMonitoring(env) {
  if (!env.DB) return;
  await runClanMonitor(env);
  await dispatchPushOutbox(env);
  const cutoff = Math.floor(Date.now() / 1000) - 30 * 24 * 60 * 60;
  await env.DB.batch([
    env.DB.prepare("DELETE FROM clan_change_events WHERE created_at < ?").bind(cutoff),
    env.DB.prepare(
      "DELETE FROM clan_monitor_state WHERE NOT EXISTS (" +
      "SELECT 1 FROM clan_watchlist WHERE clan_watchlist.clan_tag = clan_monitor_state.clan_tag)"
    ),
    env.DB.prepare(
      "DELETE FROM push_outbox WHERE NOT EXISTS (" +
      "SELECT 1 FROM users WHERE users.id = push_outbox.user_id AND users.status = 'ACTIVE')"
    )
  ]);
}

function requireOwner(session) {
  if (session.role !== "OWNER") {
    throw new HttpError(403, "insufficient_permissions", "Chỉ chủ sở hữu COC-LIO được thực hiện thao tác này.");
  }
}

function publicUser(user) {
  return {
    id: user.id,
    email: user.email,
    displayName: user.display_name || "",
    preferredName: user.preferred_name || "",
    role: user.role,
    emailVerified: user.email_verified === 1,
    requiredAccountDataConsentVersion: Number(user.required_consent_version || 0),
    monitoringConsentVersion: Number(user.monitoring_consent_version || 0)
  };
}

async function createChallenge(request, env) {
  if (!env.GOOGLE_CLIENT_ID) {
    throw new HttpError(503, "google_auth_not_configured", "Google OAuth chưa được cấu hình trên máy chủ.");
  }
  await enforceRateLimit(request, env, "AUTH_CHALLENGE_LIMITER");
  const id = crypto.randomUUID();
  const nonce = randomToken(32);
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "INSERT INTO auth_challenges (id, nonce_hash, expires_at, created_at) VALUES (?, ?, ?, ?)"
  ).bind(id, await sha256(nonce), now + 300, now).run();
  await env.DB.prepare("DELETE FROM auth_challenges WHERE expires_at < ? OR consumed_at IS NOT NULL")
    .bind(now - 300).run();
  return { challengeId: id, nonce, expiresInSeconds: 300 };
}

async function googleLogin(request, env) {
  await enforceRateLimit(request, env, "AUTH_LOGIN_LIMITER");
  const body = await readBody(request);
  if (typeof body.challengeId !== "string" || typeof body.idToken !== "string") {
    throw new HttpError(400, "missing_sign_in_fields", "Thiếu thông tin đăng nhập Google.");
  }
  const now = Math.floor(Date.now() / 1000);
  const challenge = await env.DB.prepare(
    "SELECT id, nonce_hash, expires_at, consumed_at FROM auth_challenges WHERE id = ?"
  ).bind(body.challengeId).first();
  if (!challenge || challenge.consumed_at || challenge.expires_at <= now) {
    throw new HttpError(401, "invalid_challenge", "Yêu cầu đăng nhập đã hết hạn. Hãy thử lại.");
  }
  const nonce = typeof body.nonce === "string" ? body.nonce : "";
  if (!nonce || await sha256(nonce) !== challenge.nonce_hash) {
    throw new HttpError(401, "invalid_challenge_nonce", "Mã xác thực đăng nhập không hợp lệ.");
  }
  const identity = await verifyGoogleIdToken(body.idToken, nonce, env);
  const consumed = await env.DB.prepare(
    "UPDATE auth_challenges SET consumed_at = ? WHERE id = ? AND nonce_hash = ? AND consumed_at IS NULL AND expires_at > ?"
  ).bind(now, challenge.id, challenge.nonce_hash, now).run();
  if (consumed.meta?.changes !== 1) {
    throw new HttpError(409, "challenge_already_used", "Yêu cầu đăng nhập này đã được sử dụng.");
  }

  const ownerGoogleSub = typeof env.OWNER_GOOGLE_SUB === "string" ? env.OWNER_GOOGLE_SUB.trim() : "";
  const ownerCandidate = ownerGoogleSub.length > 0 && identity.sub === ownerGoogleSub;
  let user = await env.DB.prepare(
    "SELECT id, email, display_name, preferred_name, role, status, email_verified, required_consent_version, sign_in_count, app_open_count, monitoring_consent_version " +
    "FROM users WHERE google_sub = ?"
  ).bind(identity.sub).first();

  if (!user) {
    const conflict = await env.DB.prepare("SELECT id FROM users WHERE lower(email) = ?")
      .bind(identity.email).first();
    if (conflict) throw new HttpError(409, "google_identity_conflict", "Email này đã liên kết với một Google ID khác.");
    const existingOwner = ownerCandidate
      ? await env.DB.prepare("SELECT id FROM users WHERE role = 'OWNER' LIMIT 1").first()
      : null;
    if (ownerCandidate && existingOwner) {
      throw new HttpError(409, "owner_already_configured", "Tài khoản chủ sở hữu đã được cấu hình trước đó.");
    }
    const role = ownerCandidate ? "OWNER" : "CUSTOMER";
    await env.DB.prepare(
      "INSERT INTO users (id, google_sub, email, email_verified, display_name, role, status, created_at, updated_at, " +
      "last_login_at, first_opened_at, last_opened_at, sign_in_count, app_open_count, photo_url) " +
      "VALUES (?, ?, ?, 1, ?, ?, 'ACTIVE', ?, ?, ?, ?, ?, 1, 1, ?)"
    ).bind(identity.sub, identity.sub, identity.email, identity.displayName, role, now, now, now, now, now, identity.photoUrl).run();
    user = {
      id: identity.sub, email: identity.email, display_name: identity.displayName,
      preferred_name: "", role, status: "ACTIVE", email_verified: 1,
      sign_in_count: 1, app_open_count: 1, monitoring_consent_version: 0
    };
  } else {
    if (user.status !== "ACTIVE") {
      throw new HttpError(403, "account_disabled", "Tài khoản COC-LIO đã bị chủ sở hữu vô hiệu hóa. Vui lòng liên hệ nhà phát triển.");
    }
    if (ownerCandidate && user.role !== "OWNER") {
      const existingOwner = await env.DB.prepare("SELECT id FROM users WHERE role = 'OWNER' LIMIT 1").first();
      if (existingOwner && existingOwner.id !== user.id) {
        throw new HttpError(409, "owner_identity_conflict", "Đã tồn tại một tài khoản chủ sở hữu khác.");
      }
      await env.DB.prepare("UPDATE users SET role = 'OWNER' WHERE id = ?").bind(user.id).run();
      user.role = "OWNER";
    }
    await env.DB.prepare(
      "UPDATE users SET email = ?, email_verified = 1, display_name = ?, photo_url = ?, " +
      "updated_at = ?, last_login_at = ?, last_opened_at = ?, sign_in_count = sign_in_count + 1, " +
      "app_open_count = app_open_count + 1 WHERE id = ?"
    ).bind(identity.email, identity.displayName, identity.photoUrl, now, now, now, user.id).run();
  }

  const deviceInfo = sanitizeDeviceInfo(body.deviceInfo);
  const deviceLabel = textField(body.deviceLabel, 100);
  await env.DB.prepare(
    "UPDATE users SET device_info_json = ?, last_sign_in_details_json = ? WHERE id = ?"
  ).bind(
    JSON.stringify(deviceInfo),
    JSON.stringify({ deviceLabel, signedInAt: now }),
    user.id
  ).run();

  const rawToken = randomToken(48);
  const sessionId = crypto.randomUUID();
  const expiresAt = now + 90 * 24 * 60 * 60; // Absolute session lifetime: 90 days; idle lifetime: 30 days.
  await env.DB.prepare(
    "INSERT INTO sessions (id, user_id, token_hash, created_at, expires_at, last_seen_at, device_label) VALUES (?, ?, ?, ?, ?, ?, ?)"
  ).bind(sessionId, user.id, await sha256(rawToken), now, expiresAt, now, deviceLabel).run();

  const fresh = await env.DB.prepare(
    "SELECT id, email, display_name, preferred_name, role, email_verified, required_consent_version, monitoring_consent_version FROM users WHERE id = ?"
  ).bind(user.id).first();
  return {
    accessToken: rawToken,
    tokenType: "Bearer",
    expiresAt,
    user: publicUser(fresh)
  };
}

async function getMe(request, env, session) {
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "UPDATE users SET last_opened_at = ?, app_open_count = app_open_count + 1 WHERE id = ?"
  ).bind(now, session.user_id).run();
  const user = await env.DB.prepare(
    "SELECT id, email, display_name, preferred_name, role, email_verified, required_consent_version, monitoring_consent_version " +
    "FROM users WHERE id = ?"
  ).bind(session.user_id).first();
  return { user: publicUser(user) };
}

async function saveConsent(request, env, session) {
  const body = await readBody(request, 4000);
  const version = Number(body.version);
  if (version !== REQUIRED_CONSENT_VERSION) {
    throw new HttpError(400, "invalid_consent_version", "Phiên bản xác nhận dữ liệu không hợp lệ.");
  }
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "UPDATE users SET required_consent_version = ?, required_consent_at = ?, updated_at = ? WHERE id = ?"
  ).bind(version, now, now, session.user_id).run();
  return { saved: true, version, acceptedAt: now };
}

async function saveMonitoringConsent(request, env, session) {
  if (session.required_consent_version !== REQUIRED_CONSENT_VERSION) {
    throw new HttpError(403, "account_data_consent_required", "Vui lòng hoàn tất xác nhận dữ liệu tài khoản trước.");
  }
  const body = await readBody(request, 4000);
  const version = Number(body.version);
  if (version !== REQUIRED_MONITORING_CONSENT_VERSION) {
    throw new HttpError(400, "invalid_monitoring_consent_version", "Phiên bản xác nhận theo dõi không hợp lệ.");
  }
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "UPDATE users SET monitoring_consent_version = ?, monitoring_consent_at = ?, updated_at = ? WHERE id = ?"
  ).bind(version, now, now, session.user_id).run();
  return { saved: true, monitoringConsentVersion: version, acceptedAt: now };
}

async function savePreferredName(request, env, session) {
  const body = await readBody(request, 4000);
  const name = textField(body.preferredName, 40);
  if (!name) throw new HttpError(400, "invalid_preferred_name", "Tên hiển thị phải có từ 1 đến 40 ký tự.");
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "UPDATE users SET preferred_name = ?, updated_at = ? WHERE id = ?"
  ).bind(name, now, session.user_id).run();
  return { saved: true, preferredName: name };
}

function mapAdminAccount(row) {
  let device = {};
  let signIn = {};
  try { device = JSON.parse(row.device_info_json || "{}"); } catch {}
  try { signIn = JSON.parse(row.last_sign_in_details_json || "{}"); } catch {}
  return {
    uid: row.id,
    email: row.email,
    preferredName: row.preferred_name || "",
    displayName: row.display_name || "",
    givenName: "",
    familyName: "",
    photoUrl: row.photo_url || "",
    emailVerified: row.email_verified === 1,
    providerId: "google.com",
    signInCount: Number(row.sign_in_count || 0),
    createdAt: Number(row.created_at || 0) * 1000,
    lastSignInAt: Number(row.last_login_at || 0) * 1000,
    updatedAt: Number(row.updated_at || 0) * 1000,
    isAdmin: row.role === "OWNER",
    isOnline: row.is_online === 1 || row.is_online === true,
    firstOpenedAt: Number(row.first_opened_at || 0) * 1000,
    lastOpenedAt: Number(row.last_opened_at || 0) * 1000,
    appOpenCount: Number(row.app_open_count || 0),
    deviceManufacturer: device.deviceManufacturer || "",
    deviceModel: device.deviceModel || "",
    deviceBrand: device.deviceBrand || "",
    deviceProduct: device.deviceProduct || "",
    deviceCodeName: device.deviceCodeName || "",
    supportedAbis: device.supportedAbis || "",
    androidVersion: device.androidVersion || "",
    sdkInt: Number(device.sdkInt || 0),
    appVersionName: device.appVersionName || "",
    appVersionCode: Number(device.appVersionCode || 0),
    localeTag: device.localeTag || "",
    timeZoneId: device.timeZoneId || "",
    screenWidthPx: Number(device.screenWidthPx || 0),
    screenHeightPx: Number(device.screenHeightPx || 0),
    densityDpi: Number(device.densityDpi || 0),
    accountDisabled: row.status !== "ACTIVE",
    signedInAt: Number(signIn.signedInAt || 0) * 1000,
    deviceLabel: signIn.deviceLabel || ""
  };
}

async function listAdminAccounts(request, env, session) {
  requireOwner(session);
  const result = await env.DB.prepare(
    "SELECT users.id, users.email, users.preferred_name, users.display_name, users.photo_url, users.email_verified, users.role, users.status, " +
    "users.sign_in_count, users.created_at, users.updated_at, users.last_login_at, users.first_opened_at, users.last_opened_at, users.app_open_count, " +
    "users.device_info_json, users.last_sign_in_details_json, " +
    "EXISTS(SELECT 1 FROM sessions s WHERE s.user_id = users.id AND s.revoked_at IS NULL AND s.last_seen_at >= ?) AS is_online " +
    "FROM users ORDER BY users.role DESC, users.last_login_at DESC"
  ).bind(now - 600).all();
  return { accounts: (result.results || []).map(mapAdminAccount) };
}

async function updateAdminAccount(request, env, session, userId) {
  requireOwner(session);
  if (!userId || userId === session.user_id) {
    throw new HttpError(400, "invalid_target_account", "Không thể thay đổi trạng thái tài khoản chủ sở hữu đang đăng nhập.");
  }
  const body = await readBody(request, 4000);
  const disabled = body.accountDisabled === true;
  const exists = await env.DB.prepare("SELECT id FROM users WHERE id = ?").bind(userId).first();
  if (!exists) throw new HttpError(404, "account_not_found", "Không tìm thấy hồ sơ tài khoản.");
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare("UPDATE users SET status = ?, updated_at = ? WHERE id = ?")
    .bind(disabled ? "DISABLED" : "ACTIVE", now, userId).run();
  if (disabled) {
    await env.DB.prepare("UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL")
      .bind(now, userId).run();
  }
  return { updated: true, accountDisabled: disabled };
}

async function deleteAdminAccount(request, env, session, userId) {
  requireOwner(session);
  if (!userId || userId === session.user_id) {
    throw new HttpError(400, "invalid_target_account", "Không thể xóa hồ sơ chủ sở hữu đang đăng nhập.");
  }
  const existing = await env.DB.prepare("SELECT id FROM users WHERE id = ?").bind(userId).first();
  if (!existing) throw new HttpError(404, "account_not_found", "Không tìm thấy hồ sơ tài khoản.");
  await env.DB.prepare("DELETE FROM sessions WHERE user_id = ?").bind(userId).run();
  await env.DB.prepare("DELETE FROM users WHERE id = ?").bind(userId).run();
  return { deleted: true, userId };
}

async function logout(request, env, session) {
  await env.DB.prepare("UPDATE sessions SET revoked_at = ? WHERE id = ?")
    .bind(Math.floor(Date.now() / 1000), session.session_id).run();
  return { signedOut: true };
}

async function readAppUpdatePolicy(env) {
  const row = await env.DB.prepare(
    "SELECT mandatory, required_version, announced_manifest_json, updated_at FROM app_update_policy WHERE id = 1"
  ).first();
  let announcedManifest = null;
  if (typeof row?.announced_manifest_json === "string" && row.announced_manifest_json.trim()) {
    try {
      const parsed = JSON.parse(row.announced_manifest_json);
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) announcedManifest = parsed;
    } catch { announcedManifest = null; }
  }
  return {
    mandatory: false,
    requiredVersion: typeof row?.required_version === "string" ? row.required_version : null,
    announcedManifest,
    updatedAt: Number(row?.updated_at || 0)
  };
}

async function normalizeAnnouncedUpdateManifest(value, expectedVersion) {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new HttpError(400, "update_manifest_required", "Manifest bản cập nhật được công bố không hợp lệ.");
  }
  const applicationId = typeof value.applicationId === "string" ? value.applicationId.trim() : "";
  const versionName = typeof value.versionName === "string" ? value.versionName.trim() : "";
  const downloadUrl = typeof value.downloadUrl === "string" ? value.downloadUrl.trim() : "";
  const sha256 = typeof value.sha256 === "string" ? value.sha256.trim().toLowerCase() : "";
  let parsedUrl;
  try { parsedUrl = new URL(downloadUrl); } catch {}
  if (applicationId !== "com.coc.lio" ||
      !/^[0-9A-Za-z._+-]{1,40}$/.test(versionName) || versionName !== expectedVersion ||
      !parsedUrl || parsedUrl.protocol !== "https:" || parsedUrl.hostname !== "coc-lio-updates.coc-lio-huyhoahaikba.workers.dev" ||
      !/^\/v1\/download\/[A-Za-z0-9._%+-]{1,180}$/.test(parsedUrl.pathname) ||
      !/^[a-f0-9]{64}$/.test(sha256)) {
    throw new HttpError(400, "update_manifest_invalid", "Manifest không khớp ứng dụng, phiên bản, đường tải hoặc SHA-256 hợp lệ.");
  }
  return {
    applicationId, versionName,
    tag: typeof value.tag === "string" ? value.tag.slice(0, 180) : "",
    downloadUrl: parsedUrl.toString(), sha256,
    releaseNotes: typeof value.releaseNotes === "string" ? value.releaseNotes.slice(0, 1200) : ""
  };
}

async function publishUserNotifications(env, { type, title, body, payload = {}, targetUserId = null }) {
  const createdAt = Math.floor(Date.now() / 1000);
  const payloadJson = JSON.stringify(payload);
  const sql = targetUserId
    ? "INSERT INTO notifications (id, user_id, type, title, body, payload_json, created_at) " +
      "SELECT lower(hex(randomblob(16))), id, ?, ?, ?, ?, ? FROM users " +
      "WHERE id = ? AND status = 'ACTIVE' AND role = 'CUSTOMER'"
    : "INSERT INTO notifications (id, user_id, type, title, body, payload_json, created_at) " +
      "SELECT lower(hex(randomblob(16))), id, ?, ?, ?, ?, ? FROM users " +
      "WHERE status = 'ACTIVE' AND role = 'CUSTOMER'";
  const statement = env.DB.prepare(sql);
  const result = targetUserId
    ? await statement.bind(type, title, body, payloadJson, createdAt, targetUserId).run()
    : await statement.bind(type, title, body, payloadJson, createdAt).run();
  return Number(result?.meta?.changes || 0);
}

async function adminPublishNotification(request, env, session) {
  requireOwner(session);
  const body = await readBody(request, 8000);
  const type = typeof body.type === "string" ? body.type.trim().toLowerCase() : "announcement";
  const title = typeof body.title === "string" ? body.title.trim() : "";
  const message = typeof body.body === "string" ? body.body.trim() : "";
  const targetUserId = typeof body.targetUserId === "string" ? body.targetUserId.trim() : "";
  const allowedTypes = new Set(["announcement", "community", "update", "account", "system"]);
  if (!allowedTypes.has(type) || !title || title.length > 120 || !message || message.length > 1000) {
    throw new HttpError(400, "invalid_notification", "Loại, tiêu đề hoặc nội dung thông báo không hợp lệ.");
  }
  if (targetUserId && !/^[0-9a-f-]{36}$/i.test(targetUserId)) {
    throw new HttpError(400, "invalid_notification_target", "Mã tài khoản nhận thông báo không hợp lệ.");
  }
  const sent = await publishUserNotifications(env, {
    type,
    title,
    body: message,
    payload: {},
    targetUserId: targetUserId || null
  });
  return { sent, targetUserId: targetUserId || null };
}

async function updateAppUpdatePolicy(request, env, session) {
  requireOwner(session);
  const body = await readBody(request, 12000);
  if (body.announcement !== true) {
    throw new HttpError(400, "update_announcement_required", "Chỉ chấp nhận lệnh thông báo cập nhật không bắt buộc.");
  }
  const version = typeof body.version === "string" ? body.version.trim() : "";
  if (!/^[0-9A-Za-z._+-]{1,40}$/.test(version)) {
    throw new HttpError(400, "update_version_invalid", "Phiên bản công bố không hợp lệ.");
  }
  const announcedManifest = await normalizeAnnouncedUpdateManifest(body.manifest, version);

  // Publish to D1 first. Push delivery is optional and must never block activation.
  const previous = await env.DB.prepare("SELECT updated_at FROM app_update_policy WHERE id = 1").bind().first();
  const now = Math.max(Math.floor(Date.now() / 1000), Number(previous?.updated_at || 0) + 1);
  await env.DB.prepare(
    "INSERT INTO app_update_policy (id, mandatory, required_version, announced_manifest_json, updated_at, updated_by_user_id) " +
    "VALUES (1, 0, ?, ?, ?, ?) " +
    "ON CONFLICT(id) DO UPDATE SET mandatory = 0, required_version = excluded.required_version, " +
    "announced_manifest_json = excluded.announced_manifest_json, updated_at = excluded.updated_at, " +
    "updated_by_user_id = excluded.updated_by_user_id"
  ).bind(version, JSON.stringify(announcedManifest), now, session.user_id).run();

  const notificationsCreated = await publishUserNotifications(env, {
    type: "update",
    title: "Có bản cập nhật COC-LIO",
    body: "Phiên bản " + version + " đã được công bố. Mở COC-LIO để kiểm tra cập nhật.",
    payload: { version }
  });

  return {
    updated: true,
    announcementSent: true,
    notificationsCreated,
    version,
    mandatory: false,
    requiredVersion: version,
    announcedManifest,
    updatedAt: now
  };
}
export default {
  async fetch(request, env) {
    try {
      const url = new URL(request.url);
      const path = url.pathname.replace(/\/+$/, "") || "/";
      if (path === "/health" && request.method === "GET") {
        return jsonResponse(request, {
          ok: true,
          service: "coc-lio-auth-api",
          googleAuthConfigured: Boolean(env.GOOGLE_CLIENT_ID),
          databaseConfigured: Boolean(env.DB),
          cocApiConfigured: Boolean(env.COC_API_TOKEN),
          fcmConfigured: Boolean(env.FCM_SERVICE_ACCOUNT_JSON)
        }, 200, env);
      }
      validateOrigin(request, env);
      if (request.method === "OPTIONS") return jsonResponse(request, {}, 204, env);
      if (request.method === "GET" && path === "/api/coc/lookup") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await lookupCocApi(request, env, session), 200, env);
      }
      if (path === "/api/push/register" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await registerPushToken(request, env, session), 200, env);
      }
      if (path === "/api/push/unregister" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await unregisterPushToken(request, env, session), 200, env);
      }
      if (path === "/api/tracking/clans" && request.method === "GET") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await listTrackedClans(env, session), 200, env);
      }
      if (path === "/api/tracking/clans" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await addTrackedClan(request, env, session), 201, env);
      }
      if (path === "/api/tracking/clans/check" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await requestClanMonitorCheck(request, env, session), 200, env);
      }
      if (path === "/api/tracking/clans/remove" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await removeTrackedClan(request, env, session), 200, env);
      }
      if (request.method === "GET" && path === "/api/app-update-policy") {
        return jsonResponse(request, await readAppUpdatePolicy(env), 200, env);
      }
      if (request.method === "GET" && path === "/gps-lio") {
        return htmlResponse(GPS_LIO_HOME_HTML);
      }
      if (request.method === "GET" && path === "/gps-lio/privacy") {
        return htmlResponse(GPS_LIO_PRIVACY_HTML);
      }
      if (request.method === "GET" && path === "/gps-lio/terms") {
        return htmlResponse(GPS_LIO_TERMS_HTML);
      }
      if (request.method === "GET" && path === "/") {
        return htmlResponse(HOME_HTML);
      }
      if (request.method === "GET" && path === "/terms") {
        return htmlResponse(TERMS_HTML);
      }
      if (request.method === "GET" && path === "/privacy") {
        return htmlResponse(PRIVACY_HTML);
      }
      if (path === "/api/auth/challenge" && request.method === "POST") {
        return jsonResponse(request, await createChallenge(request, env), 200, env);
      }
      if (path === "/api/auth/google" && request.method === "POST") {
        return jsonResponse(request, await googleLogin(request, env), 200, env);
      }
      if (path === "/api/notifications" && request.method === "GET") {
        const session = await requireSession(request, env);
        const result = await env.DB.prepare(
          "SELECT id, type, title, body, payload_json, created_at FROM notifications " +
          "WHERE user_id = ? AND read_at IS NULL ORDER BY created_at ASC LIMIT 100"
        ).bind(session.user_id).all();
        return jsonResponse(request, { notifications: result.results || [] }, 200, env);
      }
      const notificationReadMatch = path.match(/^\/api\/notifications\/([A-Za-z0-9_-]{1,80})\/read$/);
      if (notificationReadMatch && request.method === "POST") {
        const session = await requireSession(request, env);
        const result = await env.DB.prepare(
          "UPDATE notifications SET read_at = ? WHERE id = ? AND user_id = ? AND read_at IS NULL"
        ).bind(Math.floor(Date.now() / 1000), notificationReadMatch[1], session.user_id).run();
        return jsonResponse(request, { read: Number(result?.meta?.changes || 0) > 0 }, 200, env);
      }
      if (path === "/api/auth/me" && request.method === "GET") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await getMe(request, env, session), 200, env);
      }
      if (path === "/api/auth/ping" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, {
          active: true,
          lastSeenAt: Math.floor(Date.now() / 1000)
        }, 200, env);
      }
      if (path === "/api/auth/logout" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await logout(request, env, session), 200, env);
      }
      if (path === "/api/account/consent" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await saveConsent(request, env, session), 200, env);
      }
      if (path === "/api/account/monitoring-consent" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await saveMonitoringConsent(request, env, session), 200, env);
      }
      if (path === "/api/account/profile" && (request.method === "POST" || request.method === "PATCH")) {
        const session = await requireSession(request, env);
        return jsonResponse(request, await savePreferredName(request, env, session), 200, env);
      }
      if (path === "/api/admin/notifications" && request.method === "POST") {
        const session = await requireSession(request, env);
        const result = await adminPublishNotification(request, env, session);
        return jsonResponse(request, result, 201, env);
      }
      if (path === "/api/admin/app-update-policy" && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await updateAppUpdatePolicy(request, env, session), 200, env);
      }
      if (path === "/api/admin/accounts" && request.method === "GET") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await listAdminAccounts(request, env, session), 200, env);
      }
      const adminStatusMatch = path.match(/^\/api\/admin\/accounts\/([^/]+)\/status$/);
      if (adminStatusMatch && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await updateAdminAccount(request, env, session, decodeURIComponent(adminStatusMatch[1])), 200, env);
      }
      const adminDeleteMatch = path.match(/^\/api\/admin\/accounts\/([^/]+)\/delete$/);
      if (adminDeleteMatch && request.method === "POST") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await deleteAdminAccount(request, env, session, decodeURIComponent(adminDeleteMatch[1])), 200, env);
      }
      const adminMatch = path.match(/^\/api\/admin\/accounts\/([^/]+)$/);
      if (adminMatch && request.method === "PATCH") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await updateAdminAccount(request, env, session, decodeURIComponent(adminMatch[1])), 200, env);
      }
      if (adminMatch && request.method === "DELETE") {
        const session = await requireSession(request, env);
        return jsonResponse(request, await deleteAdminAccount(request, env, session, decodeURIComponent(adminMatch[1])), 200, env);
      }
      return jsonResponse(request, { error: "not_found", message: "Không tìm thấy API." }, 404, env);
    } catch (error) {
      const status = error instanceof HttpError ? error.status : 500;
      const code = error instanceof HttpError ? error.code : "internal_error";
      const message = error instanceof HttpError ? error.message : "Máy chủ đang gặp lỗi. Vui lòng thử lại.";
      return jsonResponse(request, { error: code, message }, status, env);
    }
  },
  async scheduled(controller, env, ctx) {
    ctx.waitUntil(runScheduledMonitoring(env));
  }
};

export { clanSnapshotProjection, clanSnapshotChanges };
