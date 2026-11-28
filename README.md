# AILIO · COC-LIO

AILIO là thương hiệu phát triển dự án Android COC-LIO, ứng dụng theo dõi tiến trình làng Clash of Clans từ JSON do chính game xuất ra.

## Ngôn ngữ giao diện

Tiếng Việt là ngôn ngữ mặc định của toàn bộ giao diện, hộp thoại, cửa sổ nổi, tiện ích và thông báo do COC-LIO tạo ra. Xem [quy tắc ngôn ngữ](docs/NGON_NGU_MAC_DINH_VI.md).

## Nguyên tắc hoạt động

- Không đăng nhập Supercell ID. Phân tích JSON cục bộ không cần API key; tab tra cứu dữ liệu công khai (tùy chọn) dùng khóa API riêng ở máy chủ COC-LIO, không nhúng vào APK.
- Phân tích JSON, lưu lịch sử nhập và theo dõi tiến trình cơ bản được thực hiện cục bộ trên điện thoại.
- Đăng nhập Google, hồ sơ tài khoản và tab Tra cứu cần Internet; JSON làng và lịch sử nhập được xử lý, lưu cục bộ trên điện thoại. Phiên bản hiện tại không đồng bộ JSON lên đám mây.
- Không cần kết nối mạng để phân tích JSON đã có và xem dữ liệu đã lưu cục bộ; những nội dung cần tải từ Internet có thể chưa hiển thị khi ngoại tuyến.
- Mỗi lần nhập là một ảnh chụp dữ liệu tại thời điểm game xuất JSON.
- Lần nhập đầu tạo mốc ban đầu; lần nhập kế tiếp cùng Player Tag được so sánh để tìm thay đổi.
- Mỗi tài khoản COC-LIO lưu tối đa 50 bản JSON trên thiết bị. Khi lưu vượt giới hạn, bản JSON cũ nhất tự động bị xóa; các bản trong mục Đã xóa vẫn được tính vào giới hạn.
- Nút **Mở game** mở Clash of Clans đồng thời bật cửa sổ nhập JSON nổi. Có thể kéo cửa sổ, thu nhỏ thành nút nổi hoặc kéo góc để thay đổi kích thước; Android cần cấp quyền Hiển thị trên ứng dụng khác.

## Cách xuất JSON trong game

1. Mở Clash of Clans.
2. Mở Cài đặt.
3. Chọn Cài đặt khác.
4. Kéo xuống mục xuất dữ liệu làng (JSON).
5. Chọn Sao chép.
6. Trong COC-LIO, nhấn **Mở game** để mở Clash of Clans cùng cửa sổ nổi.
7. Dán JSON vào cửa sổ nổi, nhập tên tài khoản nếu muốn rồi nhấn **Phân tích và lưu JSON**. Bạn cũng có thể thu nhỏ cửa sổ thành nút nổi để không che game.

## Dữ liệu đang được đọc

Nhà chính: công trình, bẫy, quân đội, máy công thành, anh hùng, thần chú, thú cưng, trang bị và trợ thủ.

Builder Base: công trình, bẫy, quân đội và anh hùng.

Dữ liệu phụ: trang trí, chướng ngại, bộ phận nhà, trang phục, cảnh quan và thông tin tăng tốc được đếm riêng.

Trường timer được tính theo timestamp của bản xuất cộng số giây còn lại. Khi timer về 0, app chỉ báo hết giờ; cần nhập JSON mới để xác nhận nâng cấp đã hoàn thành.

## Tra cứu Clash of Clans

COC-LIO có tab **Tra cứu** riêng trong Android, sử dụng API công khai để lấy hồ sơ người chơi, hồ sơ/tìm kiếm bang hội, thành viên, War hiện tại, War Log, CWL, Raid Weekend, Battle Log, lịch sử League, bảng xếp hạng, danh mục League, Gold Pass, địa điểm và nhãn.

- Tra cứu thường chạy khi bạn chủ động nhập tag/từ khóa hoặc chọn loại dữ liệu. Nếu bạn chủ động thêm Player Tag hoặc Clan Tag vào danh sách theo dõi, máy chủ COC-LIO lưu tag và snapshot dữ liệu công khai trong D1, tự kiểm tra theo Cron khoảng mỗi phút. App không tự gửi Player Tag lấy từ JSON đã lưu.
- Cung cấp hồ sơ Player/Clan, quân đội, anh hùng, trang bị, thú cưng, thần chú, thành tựu, Battle Log, lịch sử League, thành viên, War, War Log, CWL và Raid Weekend; dữ liệu lồng nhau được trình bày thành các thẻ/nhóm dễ đọc.
- Có tìm bang hội theo tên với bộ lọc địa điểm, số thành viên, cấp hội, điểm hội, tần suất War và nhãn; có bảng xếp hạng Nhà chính, Builder Base và Clan Capital, danh sách League/mùa, Gold Pass, location và labels.
- Có phân trang API, lịch sử tối đa 25 mục và danh sách theo dõi tối đa 10 hồ sơ cho mỗi tài khoản. Lịch sử tìm kiếm lưu cục bộ; tag và snapshot hồ sơ được đồng bộ lên D1 để máy chủ theo dõi.
- Cloudflare Cron chạy mỗi phút; trên Workers Free, mỗi lượt xử lý tối đa 1 hồ sơ để phù hợp giới hạn CPU 10 ms. Đây là hàng đợi chung toàn Worker: nếu có N hồ sơ đang theo dõi trên tất cả tài khoản, một vòng tối thiểu mất khoảng N phút; hàng đợi đông, lỗi API và retry sẽ kéo dài thêm. Worker so sánh snapshot và gửi FCM khi phát hiện thay đổi; điện thoại không cần chạy nền để kiểm tra API. Đây là polling, không phải webhook từ game, nên không bảo đảm phát hiện theo từng giây hoặc thông báo tức thời tuyệt đối.
- JSON làng, dữ liệu phân tích và lịch sử JSON không được gửi tới API tra cứu.
- Worker COC-LIO giữ khóa API riêng bằng secret máy chủ; khóa không nằm trong APK.
- BOT-COC-LIO là dự án Discord độc lập, không phải dịch vụ trung gian của ứng dụng. Hai dự án không gọi Worker, backend hoặc secret của nhau; chỉ có thể cùng dùng nguồn dữ liệu Clash of Clans.

## Build APK

GitHub Actions tạo APK Release có chữ ký khi quy trình build được kích hoạt theo yêu cầu. APK được lưu dưới dạng artifact của lần chạy trong 1 ngày. Dùng cùng khóa ký Release cho các bản cập nhật để có thể cài đè phiên bản cũ.

## Nguồn dữ liệu và giới hạn

- Quy tắc đọc JSON tham khảo hướng dẫn nhập/xuất làng của ClashClock và tài liệu theo dõi nâng cấp cộng đồng.
- Tên theo ID hiện dùng bảng đối chiếu cộng đồng cho JSON export. ID chưa biết vẫn được giữ lại và hiển thị dưới dạng mã số.
- Cấp độ, tên và dữ liệu có thể thay đổi khi Supercell cập nhật game; bảng đối chiếu cần được rà soát sau các bản cập nhật.
- Dữ liệu game và hình ảnh được đóng gói/đọc từ các nguồn cộng đồng và nguồn đối chiếu được nêu tại [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Tab Tra cứu có thể lấy hồ sơ Player/Clan và dữ liệu công khai qua API Clash of Clans khi người dùng chủ động nhập tag hoặc từ khóa.
- Viền neon, ánh sáng nền và hiệu ứng chuyển ảnh chỉ áp dụng lên giao diện xung quanh; ảnh game gốc không bị chỉnh màu hay biến đổi.
- Việc sử dụng hình ảnh Supercell phải tuân thủ Fan Content Policy: không thu phí cho nội dung hoặc tính năng nếu chưa được chấp thuận; chính sách có các ngoại lệ chung cho quảng cáo, quyên góp và huấn luyện theo điều kiện riêng. Không được quảng bá cheat, hack, exploit, automation, bot, mod hoặc công cụ trái phép; phải hiển thị tuyên bố rõ ràng rằng đây là nội dung không chính thức.

COC-LIO là ứng dụng không chính thức, không liên kết hoặc được Supercell chứng thực. Clash of Clans và tài sản trong game thuộc về chủ sở hữu tương ứng.

## Cài đặt, nhắc nâng cấp và tiện ích

- Có tab **Cài đặt** để chọn hồ sơ Google, quyền thông báo và kiểu nhắc tin nhắn hoặc báo thức.
- Đăng nhập Google được xác thực bằng Cloudflare Worker; hồ sơ tài khoản và phiên được lưu trên Cloudflare D1. Chủ sở hữu có thể xem, khóa/mở khóa hoặc xóa hồ sơ tài khoản. Người dùng phải chấp thuận thông báo dữ liệu trước khi sử dụng chức năng trực tuyến. JSON làng, tên làng và lịch sử JSON chỉ lưu trên thiết bị; tag/từ khóa dùng trong tab Tra cứu chỉ được gửi khi người dùng chủ động bấm tra cứu và không lưu thành lịch sử.
- Nhắc nâng cấp được lập lịch từ timer trong JSON. Android có thể trì hoãn tác vụ do chế độ tiết kiệm pin hoặc chính sách hệ thống.
- Có tiện ích màn hình chính theo từng hồ sơ và từng làng; bố cục dọc mặc định 2 × 4 ô, danh sách tất cả công trình đang nâng cấp có thể cuộn, mỗi mục có đồng hồ đếm ngược và thanh tiến trình riêng.
- Trong app, các thẻ công trình có dải LED neon chuyển động quanh viền, có tùy chọn **Ánh sáng lan tỏa**; ảnh công trình giữ nguyên, không phủ hiệu ứng lên artwork. Các thẻ đang nâng có thanh tiến trình cập nhật theo đồng hồ.
- Thông báo nâng cấp được đặt thời hạn tự đóng 25 giây; thời gian banner nổi và âm thanh thực tế vẫn do Android, kênh thông báo và thiết bị quyết định.

Đăng nhập Google dùng Web Client ID công khai được cấu hình trực tiếp trong Android resource `default_web_client_id` và Cloudflare Worker `vars.GOOGLE_CLIENT_ID`; xem [hướng dẫn cấu hình Google Sign-In](docs/GOOGLE_SIGN_IN_SETUP.md). GitHub Secrets chỉ giữ thông tin triển khai Cloudflare và khóa ký APK.

## Cập nhật giao diện và nhập JSON

- Biểu tượng ứng dụng dùng ảnh minh họa do người dùng cung cấp.
- Tổng quan chia riêng Làng chính và Làng đêm (Căn cứ thợ xây).
- Khi nhấn Mở game, COC-LIO khởi chạy Clash of Clans và cửa sổ nhập JSON nổi. Người chơi có thể dán JSON ngay trên game, đặt tên riêng cho từng tài khoản game, di chuyển/thu phóng/thu nhỏ cửa sổ; dữ liệu được phân biệt bằng Player Tag.
- Thời gian được chuẩn hóa về giây khi JSON dùng timestamp mili-giây hoặc timer mili-giây rõ ràng.
- Thẻ nâng cấp và tiện ích màn hình chính được thu gọn; đồng hồ trong tiện ích không có nền nhãn riêng.

## Google và giấy phép

Google Sign-In, hồ sơ tài khoản, quyền OWNER/CUSTOMER, trạng thái truy cập, phiên và công bố cập nhật đều do Cloudflare Worker/D1 xử lý. COC-LIO giữ Cloudflare cho đăng nhập, hồ sơ và dữ liệu; ứng dụng không sử dụng Firebase SDK hoặc dịch vụ Firebase. Ứng dụng kiểm tra bản cập nhật khi khởi động hoặc khi người dùng chủ động chọn kiểm tra. JSON và lịch sử làng chỉ lưu cục bộ trên điện thoại.

## Dữ liệu tài khoản và quyền riêng tư

- Trước khi đăng nhập, người dùng xác nhận một lần rằng đã đọc và đồng ý Điều khoản sử dụng và Chính sách quyền riêng tư.
- Hồ sơ Cloudflare D1 gồm mã tài khoản Google, email xác minh, tên/ảnh hồ sơ, vai trò, trạng thái truy cập, thời điểm/số lần đăng nhập và thông tin phiên cần thiết.
- Thông tin thiết bị được giới hạn ở hãng/model và phiên bản Android/ứng dụng. Không lưu IP, GPS, IMEI, số sê-ri, MAC, Android ID, kiến trúc CPU, múi giờ, độ phân giải, danh bạ, SMS hoặc lịch sử cuộc gọi.
- JSON làng, Player Tag trích từ JSON, tên làng và lịch sử được xử lý, lưu cục bộ; không tải JSON lên Cloudflare. Tag/từ khóa nhập riêng ở tab Tra cứu được chuyển tiếp tới API dữ liệu Clash of Clans chỉ để trả kết quả và không ghi vào hồ sơ tài khoản.
- Người dùng xác nhận một lần trước khi đăng nhập; phiên bản đồng ý được ghi vào hồ sơ máy chủ.

## Yêu cầu chủ dự án

Các yêu cầu đã thống nhất, nguyên tắc phát triển và tiêu chí nghiệm thu được theo dõi tại [docs/USER-REQUIREMENTS.md](docs/USER-REQUIREMENTS.md). Đọc tài liệu này trước khi sửa mã nguồn hoặc phát hành.
