# Sổ yêu cầu người dùng — COC-LIO

**Ngày rà soát:** 26/11/2026  
**Repository:** HUY-HOA/COC-LIO  
**Mục đích:** Ghi lại yêu cầu sản phẩm và quy tắc làm việc đã được thống nhất. Đây là sổ kiểm soát yêu cầu, không thay thế tài liệu kỹ thuật chi tiết trong thư mục docs.

## 1. Quy tắc bắt buộc khi phát triển

1. Đọc sổ này và các tài liệu được liên kết trước khi sửa mã, giao diện, backend hoặc workflow.
2. Không tự ý bỏ tính năng, đổi luồng sử dụng, đổi cấu trúc dữ liệu, đổi package, đổi khóa ký hoặc thay đổi chính sách quyền riêng tư.
3. Ưu tiên sửa đúng phạm vi được yêu cầu; không nhân tiện tái cấu trúc các phần không liên quan.
4. Tính năng phải có logic hoạt động thật, xử lý lỗi/trạng thái rỗng/loading và có kiểm thử phù hợp; không coi giao diện hoặc nút bấm là đã hoàn thành.
5. Khi yêu cầu mới mâu thuẫn với tài liệu hoặc hành vi đang có, ghi nhận xung đột và xác minh trước khi thay đổi hành vi quan trọng.
6. Giữ giao diện gọn, dễ dùng trên điện thoại; trả lời cho chủ dự án ngắn gọn, nêu việc cần làm và trạng thái thực tế.
7. Chỉ build APK khi nhận đúng lệnh viết hoa chính xác: BUILD APK. Không tự kích hoạt build vì sửa tài liệu, commit thường hoặc source check.

## 2. Sản phẩm và nguyên tắc dữ liệu

- COC-LIO là ứng dụng Android theo dõi tiến trình làng Clash of Clans bằng JSON do chính game xuất ra.
- Không yêu cầu Supercell ID và không yêu cầu Clash of Clans API token/key.
- JSON là ảnh chụp dữ liệu tại thời điểm xuất, không phải kết nối trực tiếp/live với game.
- Phân tích JSON, dữ liệu làng và lịch sử nhập phải được xử lý/lưu cục bộ trên điện thoại. Không tải JSON, Player Tag, tên làng hoặc lịch sử nhập lên Cloudflare.
- Đăng nhập Google, hồ sơ tài khoản, quyền OWNER/CUSTOMER, phiên và các API trực tuyến dùng Cloudflare Worker + D1. Không dùng Firebase Auth, Firestore, Storage, Functions hoặc Hosting.
- Chức năng phân tích dữ liệu đã lưu phải dùng được ngoại tuyến; phần cần Internet phải thể hiện rõ khi không có mạng.
- Mỗi tài khoản lưu tối đa 50 bản JSON trên thiết bị theo quy tắc hiện hành; vượt giới hạn thì xóa bản cũ nhất. Các bản trong mục Đã xóa vẫn tính vào giới hạn.
- Lần nhập đầu tạo mốc ban đầu; các lần sau cùng Player Tag so sánh với snapshot mới nhất trước đó.
- Hết timer chỉ là hết thời gian ước tính; cần nhập JSON mới để xác nhận nâng cấp thực sự hoàn thành.

## 3. Đăng nhập, đồng ý và quyền riêng tư

- Trước khi đăng nhập lần đầu, hiển thị một checkbox đồng ý duy nhất; không dàn một danh sách dài các checkbox trên màn hình đăng nhập.
- Nội dung chi tiết chính sách/điều khoản nằm ở trang, liên kết hoặc hộp thoại riêng để người dùng mở đọc.
- Không tích checkbox thì không cho đăng nhập.
- Khi người dùng đã đồng ý, không thêm công tắc trong ứng dụng để tùy ý đảo trạng thái đồng ý; không giữ một mục cài đặt dữ liệu/quyền riêng tư dư thừa sau khi hoàn tất đồng ý. Việc thay đổi chính sách trong tương lai phải xử lý theo phiên bản đồng ý và quy định pháp lý phù hợp.
- Chỉ thu thập thông tin tài khoản và thiết bị thật sự cần thiết cho đăng nhập, phân quyền, bảo vệ phiên và vận hành. Thông tin hồ sơ Cloudflare được giới hạn theo tài liệu bảo mật hiện hành.
- Không thu thập IP, GPS, IMEI, số sê-ri, MAC, Android ID, danh bạ, SMS, lịch sử cuộc gọi hoặc thông tin riêng tư không cần thiết.
- Ứng dụng không được yêu cầu quyền/dữ liệu nhạy cảm không phục vụ chức năng đã giải thích.
- Không hiển thị từ ngữ nội bộ như Firebase hoặc GitHub cho người dùng ứng dụng thông thường. Không mô tả dữ liệu là “xem/quản lý mọi thứ”; cần liệt kê đúng dữ liệu cần thiết và mục đích.
- Google ID token được Worker xác minh; quyền và trạng thái tài khoản phải được kiểm tra phía máy chủ, không chỉ dựa vào client.

## 4. Yêu cầu giao diện và thao tác đã nêu

### Bố cục và điều hướng
- Phân biệt rõ Nhà chính và Làng đêm/Căn cứ thợ xây.
- Thứ tự tổng quan: Nhà chính trước, Builder Base sau; trong danh sách tiện ích/công trình giữ nhóm và thứ tự dễ hiểu.
- Trong nhóm tiện ích nâng cấp, sắp xếp công trình theo thứ tự hợp lý; nhãn “Hoàn thành” hiển thị một dòng khi có thể.
- Loại bỏ chuỗi “# ID:” khỏi vị trí hiển thị ID làng; dùng nhãn chuẩn cho làng chính và làng đêm.
- Loại bỏ dấu “&” khỏi tên mục “Công trình & quân đội”.
- Không để nội dung bị cắt ở trang Defense hoặc khi cuộn cuối trang; sửa lỗi crash trang Defense và kiểm thử cuộn trên màn hình thấp.
- Nút/trang đang chọn phải có trạng thái sáng rõ; bổ sung icon phù hợp, giữ giao diện gọn và cài đặt không chiếm nhiều diện tích.
- Có tùy chọn giao diện sáng/tối.

### RGB/LED và hiệu ứng
- Thanh RGB phải giữ lại track/thanh nền và có vạch chia/tick dọc giúp xác định giá trị.
- Các animation RGB LED phải chạy cùng chiều kim đồng hồ.
- Thay đổi tốc độ chỉ thay đổi tốc độ, không đảo chiều chạy LED.
- Viền RGB màn hình đăng nhập chỉ hiển thị gần checkbox trước khi đồng ý; sau khi đồng ý chuyển hiệu ứng sang khu vực nút đăng nhập. Không tạo khung RGB bao quanh toàn màn hình.
- Hiệu ứng neon/ánh sáng chỉ tác động lên giao diện hoặc viền thẻ; không chỉnh màu, phủ hiệu ứng hoặc biến đổi ảnh artwork gốc.
- Có tùy chọn Ánh sáng lan tỏa như tài liệu hiện tại.

### Artwork Clash of Clans

- Theo chỉ thị ngày 09/12/2026, COC-LIO ưu tiên ảnh từ kho cộng đồng đã chuẩn bị sẵn (hiện tại là ClashKingAssets), sau đó mới kiểm tra repository cộng đồng/wiki khác.
- Nếu đối tượng chỉ có ảnh từ Supercell sau khi đã kiểm tra kho cộng đồng/wiki, không tự động sử dụng; báo chủ dự án ID/tên và nguồn đã kiểm tra.
- Ánh xạ phải đúng dataId, Home/Builder Base, tên và cấp độ. Không gắn ảnh gần giống hoặc tạo ảnh game giả.
- Không đóng gói hàng loạt ảnh game vào APK; dùng manifest có source path và provenance. Giữ icon ứng dụng và vector điều hướng vì chúng không phải artwork đối tượng trong game.
- Khi ảnh không tải được hoặc chưa có, không để việc đó ảnh hưởng cấp độ/huy hiệu hoặc phân tích JSON.

### JSON, làng và tiến trình
- Giữ khả năng nhập JSON qua màn hình hoặc cửa sổ nổi; cửa sổ nổi kéo được, thu nhỏ thành nút nổi và đổi kích thước.
- Nút Mở game mở Clash of Clans cùng cửa sổ nhập JSON nổi; phải xử lý trường hợp game chưa cài đặt.
- Phân biệt dữ liệu Nhà chính và Builder Base; giữ ID chưa nhận dạng thay vì âm thầm bỏ dữ liệu hoặc tự bịa tên/ảnh.
- Tên, cấp độ, Supercharge, Squad, Heroic Spell, trang bị, quân đội, anh hùng, thần chú, thú cưng, trợ thủ, máy công thành và dữ liệu phụ phải dựa vào JSON/catalogue đã kiểm chứng.
- Supercharge là nhánh tiến trình riêng, không cộng lẫn vào tổng nâng cấp thông thường.
- Không tuyên bố JSON có số dư tài nguyên, trạng thái online/offline trực tiếp hoặc dữ liệu mà game export không cung cấp.
- Giữ quy tắc phát hiện bắt đầu/hoàn thành nâng cấp theo DATA_FORMAT.md; không kết luận hoàn thành chỉ vì timer biến mất.
- Chồng một huy hiệu số cấp dùng chung lên góc icon của mọi nhóm đối tượng có `lvl` trong JSON Nhà chính và Builder Base; hiển thị nhất quán ở thẻ danh sách, trang chi tiết và widget nâng cấp. Chỉ dùng cấp thực tế từ JSON; thiếu/không hợp lệ thì ẩn huy hiệu.
- Việc tải ảnh hoặc ánh xạ artwork không được quyết định việc hiển thị huy hiệu: nếu có `lvl` hợp lệ thì vẫn hiện số cấp khi ảnh chưa có, chưa tải được hoặc đang ngoại tuyến. Không tạo ảnh game giả, không gọi Clash of Clans API và không sửa JSON gốc để làm huy hiệu.
- Không tự tạo huy hiệu Clan/cấp Clan từ Player Tag; chỉ hiển thị khi một trường cấp Clan thực sự có trong JSON và được xác minh. Định dạng export hiện được kiểm chứng không khai báo nhóm Clan.

### Tra cứu Clash of Clans qua API
- COC-LIO và BOT-COC-LIO là hai sản phẩm độc lập; không gọi API, backend, Worker hoặc khóa bí mật của nhau.
- COC-LIO có proxy API riêng trên Worker COC-LIO, rate limit riêng và secret riêng. Có thể cùng dùng nguồn API dữ liệu Clash of Clans nhưng không phụ thuộc BOT Discord.
- Chỉ gửi tag/từ khóa/bộ lọc do người dùng chủ động nhập; riêng Clan Tag trong danh sách theo dõi được gửi lại theo chu kỳ nền sau khi người dùng chủ động thêm hội vào danh sách. Không tự trích tag từ JSON đã lưu; không gửi JSON làng, lịch sử JSON hoặc hồ sơ Google cho nhà cung cấp API.
- Lịch sử tra cứu tối đa 25 mục và danh sách theo dõi tối đa 10 bang hội được lưu cục bộ trên thiết bị, phân tách theo tài khoản COC-LIO; không đồng bộ tag/lịch sử tìm kiếm lên máy chủ.
- Theo dõi bang hội hỗ trợ kiểm tra thủ công và WorkManager nền khoảng 6 giờ/lần khi có mạng; đây là tác vụ best-effort, không cam kết thông báo tức thời. Có thể tắt/bỏ theo dõi bằng cách xóa hội khỏi danh sách.
- Không nhúng khóa API vào APK. Chức năng API trực tuyến yêu cầu phiên COC-LIO hợp lệ và quyền truy cập ở phía Worker.

### Cộng đồng và JSON chia sẻ
- Chat cộng đồng có nút gửi JSON rõ ràng.
- Tab JSON chia sẻ chỉ lưu các JSON nhận từ người dùng khác, không trộn lẫn với JSON làng tự nhập của chính người dùng.
- Khu JSON chia sẻ cần phân biệt các trạng thái đã lưu/lịch sử và mục đã xóa/đã gỡ; thao tác xóa phải phản ánh đúng nơi lưu.
- Bong bóng chat phải thể hiện phân biệt tin nhắn gửi/nhận và nội dung dễ đọc.
- Có thông báo cộng đồng/cập nhật khi tính năng tương ứng được triển khai; tự dịch tin nhắn/bài cập nhật chỉ khi có cơ chế dịch đáng tin cậy và không làm thay đổi dữ liệu gốc.

### Cập nhật, nội dung và giọng đọc
- Thông báo/cập nhật do app tạo ra phải dễ đọc và có thể phân biệt loại thông báo.
- Yêu cầu nội dung đã nêu: ảnh dịch/chuyển ngữ có nhãn AI LIO; bài cập nhật Clash có lựa chọn giọng đọc tiếng Việt miền Nam thay vì phụ thuộc TTS mặc định. Đây là hạng mục nội dung/giọng đọc cần xác minh phạm vi triển khai, không được coi là đã có chỉ vì được ghi ở đây.

## 5. Ngôn ngữ — điểm cần đối chiếu

- Tài liệu hiện hành docs/NGON_NGU_MAC_DINH_VI.md quy định giao diện do COC-LIO tạo ra luôn bằng tiếng Việt.
- Yêu cầu đã nêu trong trao đổi trước có phương án ngôn ngữ theo hệ thống: tiếng Việt nếu hệ thống là tiếng Việt, tiếng Anh nếu hệ thống là tiếng Anh/khác.
- Hai quy tắc này không hoàn toàn giống nhau. Giữ hành vi hiện tại theo tài liệu trong repository cho đến khi chủ dự án xác nhận chọn quy tắc cuối cùng; không tự ý đổi.

## 6. Phát hành và bảo mật

- Giữ package Android và chữ ký phát hành hiện có.
- COC-LIO, AUTU-LIO và GPS-LIO dùng chung keystore AILIO đã thống nhất. Không tạo keystore mới, không thay alias/mật khẩu/khóa, không đưa keystore hoặc secret vào repository/chat/log.
- Bốn secret ký APK phải có trong repository tương ứng: AILIO_KEYSTORE_BASE64, AILIO_KEYSTORE_PASSWORD, AILIO_KEY_ALIAS, AILIO_KEY_PASSWORD.
- APK Release phải được ký bằng đúng keystore AILIO để có thể cập nhật đè bản cũ. Xác minh chữ ký và fingerprint trước phát hành.
- Không phân phối APK Debug như bản cập nhật chính thức.
- Bản cập nhật cần tăng versionCode; giữ cơ chế kiểm tra cập nhật khi khởi động hoặc do người dùng chủ động kiểm tra.
- Giữ tuyên bố đây là ứng dụng không chính thức, không liên kết/chứng thực bởi Supercell; tuân thủ Fan Content Policy và không quảng bá cheat, hack, exploit, bot, mod hoặc công cụ trái phép.
- Không khẳng định mọi thiết bị Android đều tương thích khi chưa kiểm thử thực tế; ghi rõ quyền, Notification Channels, giới hạn nền và khác biệt OEM.

## 7. Kiểm thử và điều kiện nghiệm thu

- Kiểm thử phân tích JSON với snapshot cũ/mới, timestamp giây/mili-giây, timer, số lượng, ID chưa biết, Home/Builder Base, Supercharge và dữ liệu phụ.
- Kiểm thử trang Defense, cuộn cuối trang, cửa sổ nổi, quyền overlay, widget, thông báo và hành vi khi ngoại tuyến.
- Kiểm thử đồng ý đăng nhập, OWNER/CUSTOMER, khóa/mở tài khoản, phiên và quyền ở Worker.
- Kiểm thử API tra cứu Player/Clan, bộ lọc Clan, phân trang, các nhóm ranking/league/war, lịch sử 25 mục, giới hạn 10 hội theo dõi, so sánh thay đổi và thông báo nền.
- Kiểm thử giao diện trên màn hình nhỏ/lớn và Android đại diện; không coi CI là kiểm thử điện thoại thật.
- Chỉ đánh dấu hoàn thành khi logic thật chạy được, lỗi/trạng thái biên được xử lý, CI phù hợp thành công và các luồng phụ thuộc Android đã được thử trên thiết bị khi cần.

## 8. Tài liệu tham chiếu phải đọc

- README.md
- SECURITY.md
- docs/DATA_FORMAT.md
- docs/DEVICE_COMPATIBILITY.md
- docs/GOOGLE_SIGN_IN_SETUP.md
- docs/APP_SIGNING_SETUP.md
- docs/NGON_NGU_MAC_DINH_VI.md
- docs/AUTOMATION-TOOLKIT.md

**Quy tắc cập nhật sổ:** Khi chủ dự án đưa ra yêu cầu mới hoặc thay đổi quyết định, cập nhật tài liệu này cùng tài liệu kỹ thuật liên quan trong cùng đợt công việc. Không đánh dấu yêu cầu là hoàn thành chỉ vì đã thêm giao diện hoặc đã ghi chú.

## 9. Quyết định hiện hành — tắt thông báo hệ thống trong COC-LIO

Quyết định ngày 02/12/2026: COC-LIO không gửi thông báo sự kiện, cộng đồng, cập nhật, nhắc nâng cấp hoặc bong bóng thông báo ra Android.

- Android không khai báo/yêu cầu quyền POST_NOTIFICATIONS; không có FCM.
- Worker đồng bộ hộp thư thông báo không còn gọi API; worker nhắc nâng cấp là no-op. WorkManager chỉ còn các tác vụ làm mới widget và tác vụ nền không phải thông báo.
- Mục cài đặt nhắc nâng cấp/bong bóng và NotificationBubbleService đã được gỡ khỏi ứng dụng.
- DownloadManager ẩn thông báo hoàn tất tải APK.
- Các endpoint/inbox thông báo cũ trên Cloudflare được giữ lại để tránh thay đổi backend ngoài phạm vi; Android không đọc hoặc hiển thị các bản ghi này.
- Thông báo foreground-service bắt buộc của cửa sổ nhập JSON nổi chỉ tồn tại khi người dùng chủ động mở dịch vụ; đây là trạng thái vận hành Android, không phải thông báo đẩy sự kiện.

## 10. Baseline bảo mật cho repository Public

Quyết định bảo mật ngày 26/11/2026:

- GitHub là nguồn mã chính; Cloudflare là môi trường chạy Worker và lưu dữ liệu/bí mật. Không sửa nóng mã Worker trên Production rồi để mã nguồn GitHub lệch phiên bản.
- Pull Request và workflow kiểm tra PR chỉ có quyền tối thiểu (contents: read), không nhận Cloudflare deployment token, OWNER secret, khóa mã hóa hoặc bốn signing secrets AILIO.
- Workflow PR không được giải mã keystore, build APK Release đã ký hoặc xuất artifact có chữ ký. Build Release có ký chỉ chạy trên nhánh main đã được chủ dự án chấp thuận và khi có đúng lệnh BUILD APK.
- Secret triển khai Cloudflare lưu trong GitHub Actions Secrets; secret lúc chạy Worker lưu trong Cloudflare Worker Secrets. Không đưa secret vào vars, JSON config, APK, mã nguồn, commit, issue hoặc log.
- Cloudflare API Token riêng cho COC-LIO, giới hạn đúng Account và quyền Workers/D1 cần triển khai. Không dùng token quản trị toàn tài khoản hoặc dùng chung với ứng dụng khác.
- GitHub token dùng bởi Worker cập nhật APK phải là fine-grained token chỉ có quyền đọc Contents/Metadata của đúng repository cần tải release; không cấp workflow, administration, write hoặc quyền repository khác nếu không cần.
- Bắt buộc cấu hình branch protection/ruleset cho main tại GitHub: chỉ chủ dự án/người được tin cậy được ghi; bắt buộc kiểm tra PR trước merge; không cho force-push hoặc xóa nhánh; yêu cầu status checks thích hợp. Kết nối công cụ hiện tại không có quyền đọc/chỉnh branch protection, vì vậy phải xác nhận trong GitHub Settings.
- Bật Secret scanning và Push protection nếu tính năng được cung cấp cho repository; bật Dependabot alerts/security updates. Nếu secret từng bị commit, phải thu hồi/rotate trước, sau đó mới xử lý lịch sử Git.
- Không coi ID Worker, D1 Database ID, URL API hay OAuth Client ID là mật khẩu; vẫn phải bảo vệ API bằng xác thực, phân quyền, rate limit và kiểm tra input phía Worker.
- Không bao giờ in giá trị secret hoặc nội dung private key trong log. Tránh dump environment, set -x, echo token hoặc thêm debug endpoint trả secret.
- Không tự đổi/xóa Cloudflare hoặc GitHub secret đang vận hành trong một đợt hardening nếu chưa kiểm tra tác động và có kế hoạch rollback.


## 11. Kho ID Clash of Clans — bổ sung theo yêu cầu ngày 10/12/2026

- COC-LIO có tab riêng để tra cứu dữ liệu từ repository HUY-HOA/Clash-of-Clans-ID.
- Hỗ trợ GlobalID, ShortID, UUID và đường dẫn asset; giữ riêng namespace và không tự ghép nhầm ID.
- Kết quả cần thể hiện nguồn bảng/dòng, TID/tên nội bộ, export/container reference, asset key, trạng thái match, tình trạng file thật, storage path và SHA-256 khi có.
- Client tự đọc data/latest.json; không hard-code fingerprint game-data. Sử dụng index theo chunk để không tải toàn bộ asset catalog cho mỗi truy vấn.
- Kho ID không được đọc hoặc tải JSON làng của người dùng; không gửi tag/lịch sử JSON lên repository.
- Metadata/asset path từ APK không tự động cấp quyền dùng artwork. COC-LIO vẫn chỉ được hiển thị ảnh từ nguồn Supercell chính thức có quyền sử dụng phù hợp; không nối trực tiếp binary APK vào UI artwork.
- Không nhúng GitHub token, Cloudflare token hoặc API secret vào APK.
- Không build APK cho thay đổi này cho đến khi chủ dự án gửi đúng lệnh viết hoa BUILD APK. Cần kiểm tra CI và thử trên thiết bị trước khi đánh dấu hoàn thành.
- Tài liệu kỹ thuật: docs/ID_ARCHIVE_INTEGRATION.md.
