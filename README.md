# AILIO · COC-LIO

AILIO là thương hiệu phát triển dự án Android COC-LIO, ứng dụng theo dõi tiến trình làng Clash of Clans từ JSON do chính game xuất ra.

## Quy chuẩn tài sản dùng chung

Mọi ứng dụng AILIO phải tuân thủ [Quy chuẩn nguồn tài sản hình ảnh và thương hiệu](https://github.com/HUY-HOA/COC-LIO/blob/main/docs/QUY_CHUAN_NGUON_TAI_SAN_HINH_ANH.md). Đối với COC-LIO, hình ảnh Clash of Clans chỉ được dùng từ nguồn Supercell chính thức và trong phạm vi Fan Content Policy cho phép. Không lấy artwork từ kho cộng đồng, wiki, fandom, Pinterest hoặc nguồn re-upload. Tài liệu này là nguồn quy chuẩn chuẩn dùng chung cho cả hệ sinh thái.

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

- Tra cứu chạy khi bạn chủ động nhập tag/từ khóa hoặc chọn loại dữ liệu; nếu bạn thêm Clan vào danh sách theo dõi, ứng dụng có thể gửi lại Clan Tag đã lưu để kiểm tra hồ sơ nền khoảng 6 giờ/lần khi có mạng. App không tự gửi Player Tag lấy từ JSON đã lưu.
- Cung cấp hồ sơ Player/Clan, quân đội, anh hùng, trang bị, thú cưng, thần chú, thành tựu, Battle Log, lịch sử League, thành viên, War, War Log, CWL và Raid Weekend; dữ liệu lồng nhau được trình bày thành các thẻ/nhóm dễ đọc.
- Có tìm bang hội theo tên với bộ lọc địa điểm, số thành viên, cấp hội, điểm hội, tần suất War và nhãn; có bảng xếp hạng Nhà chính, Builder Base và Clan Capital, danh sách League/mùa, Gold Pass, location và labels.
- Có phân trang API, lịch sử tối đa 25 mục và danh sách theo dõi tối đa 10 bang hội. Lịch sử và danh sách theo dõi chỉ lưu cục bộ trên thiết bị, được tách theo tài khoản COC-LIO; không đồng bộ lịch sử tìm kiếm/tag lên máy chủ.
- Theo dõi bang hội có thể kiểm tra thủ công và chạy nền khoảng 6 giờ/lần khi có mạng; Android/OEM có thể trì hoãn WorkManager và thông báo. Đây không phải cảnh báo tức thời.
- JSON làng, dữ liệu phân tích và lịch sử JSON không được gửi tới API tra cứu.
- Worker COC-LIO giữ khóa API riêng bằng secret máy chủ; khóa không nằm trong APK.
- BOT-COC-LIO là dự án Discord độc lập, không phải dịch vụ trung gian của ứng dụng. Hai dự án không gọi Worker, backend hoặc secret của nhau; chỉ có thể cùng dùng nguồn dữ liệu Clash of Clans.

## Kho ID Clash of Clans

COC-LIO có tab **Kho ID** riêng để tra cứu GlobalID, ShortID, UUID và đường dẫn asset từ repository [Clash-of-Clans-ID](https://github.com/HUY-HOA/Clash-of-Clans-ID). Tab hiển thị tên nội bộ, TID, bảng/dòng nguồn, export/container reference và trạng thái file thực trong kho. Client đọc catalog versioned qua HTTPS, không cần API key.

Tab Kho ID chỉ tra cứu metadata và đường dẫn lưu trữ; không tải hoặc hiển thị artwork trích từ APK. Artwork trong giao diện vẫn phải đi qua bộ phân giải nguồn Supercell chính thức OfficialCocArtwork.kt và tuân thủ Fan Content Policy. Xem [hướng dẫn tích hợp kho ID](docs/ID_ARCHIVE_INTEGRATION.md).

## Build APK

GitHub Actions tạo APK Release có chữ ký khi quy trình build được kích hoạt theo yêu cầu. APK được lưu dưới dạng artifact của lần chạy trong 1 ngày. Dùng cùng khóa ký Release cho các bản cập nhật để có thể cài đè phiên bản cũ.

## Nguồn dữ liệu và giới hạn

- Quy tắc đọc JSON tham khảo hướng dẫn nhập/xuất làng và tài liệu dữ liệu cộng đồng; các tham chiếu cộng đồng về ID/tên chỉ là dữ liệu đối chiếu, không phải nguồn được phép cho artwork.
- Tên theo ID hiện dùng bảng đối chiếu; ID chưa biết vẫn được giữ lại và hiển thị dưới dạng mã số.
- Cấp độ, tên và dữ liệu có thể thay đổi khi Supercell cập nhật game; bảng đối chiếu cần được rà soát sau các bản cập nhật.
- **Tình trạng tài sản cũ:** repository hiện có ghi nhận một số hình ảnh được tải từ kho dữ liệu cộng đồng trong [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Các ảnh này chưa được xác nhận là tài sản Supercell chính thức và chưa đáp ứng quy chuẩn mới. Phải kiểm kê, gỡ hoặc thay bằng ảnh từ nguồn Supercell chính thức có quyền sử dụng phù hợp trước khi coi bản phát hành là đạt chuẩn; không được mô tả chúng là ảnh chính thức.
- Hình ảnh Supercell phải tuân thủ [Fan Content Policy](https://supercell.com/en/fan-content-policy/). Không sử dụng tài sản ngoài phạm vi chính sách hoặc khi chưa xác định được quyền sử dụng. Ảnh gốc không bị chỉnh sửa nếu chưa được cho phép.
- Việc sử dụng hình ảnh Supercell phải tuân thủ giới hạn thương mại hóa, nội dung bị cấm và yêu cầu tuyên bố không chính thức của chính sách hiện hành. Kiểm tra lại chính sách trước mỗi đợt phát hành.

COC-LIO là ứng dụng không chính thức, không liên kết hoặc được Supercell chứng thực. Clash of Clans và tài sản trong game thuộc về chủ sở hữu tương ứng.

## Cài đặt, nhắc nâng cấp và tiện ích

- Có tab **Cài đặt** để chọn hồ sơ Google, quyền thông báo và kiểu nhắc tin nhắn hoặc báo thức.
- Đăng nhập Google được xác thực bằng Cloudflare Worker; hồ sơ tài khoản và phiên được lưu trên Cloudflare D1. Chủ sở hữu có thể xem, khóa/mở khóa hoặc xóa hồ sơ tài khoản. Người dùng phải chấp thuận thông báo dữ liệu trước khi sử dụng chức năng trực tuyến. JSON làng, tên làng và lịch sử JSON chỉ lưu trên thiết bị; tag/từ khóa dùng trong tab Tra cứu chỉ được gửi khi người dùng chủ động bấm tra cứu và không lưu thành lịch sử.
- Nhắc nâng cấp được lập lịch từ timer trong JSON. Android có thể trì hoãn tác vụ do chế độ tiết kiệm pin hoặc chính sách hệ thống.
- Có tiện ích màn hình chính theo từng hồ sơ và từng làng; bố cục dọc mặc định 2 × 4 ô, danh sách tất cả công trình đang nâng cấp có thể cuộn, mỗi mục có đồng hồ đếm ngược và thanh tiến trình riêng.
- Trong app, các thẻ công trình có dải LED neon chuyển động quanh viền, có tùy chọn **Ánh sáng lan tỏa**; ảnh công trình giữ nguyên, không phủ hiệu ứng lên artwork. Các thẻ đang nâng có thanh tiến trình cập nhật theo đồng hồ.
- Thông báo nâng cấp được đặt thời hạn tự đóng 25 giây; thời gian banner nổi và âm thanh thực tế vẫn do Android, kênh thông báo và thiết bị quyết định.

Đăng nhập Google dùng Web Client ID công khai được cấu hình trực tiếp trong Android resource `default_web_client_id` và Cloudflare Worker `vars.GOOGLE_CLIENT_ID`; xem [hướng dẫn cấu hình Google Sign-In](docs/GOOGLE_SIGN_IN_SETUP.md). GitHub Secrets chỉ giữ thông tin triển khai Cloudflare và khóa ký APK.

## Google và giấy phép

Google Sign-In, hồ sơ tài khoản, quyền OWNER/CUSTOMER, trạng thái truy cập và phiên do Cloudflare Worker/D1 xử lý. COC-LIO không sử dụng Firebase SDK hoặc dịch vụ Firebase. Ứng dụng không tự kiểm tra, tải hoặc cài đặt bản cập nhật; người dùng tự tải APK Release đầy đủ từ GitHub Releases và chủ động cài đặt. JSON và lịch sử làng chỉ lưu cục bộ trên điện thoại.

## Dữ liệu tài khoản và quyền riêng tư

- Trước khi đăng nhập, người dùng xác nhận một lần rằng đã đọc và đồng ý Điều khoản sử dụng và Chính sách quyền riêng tư.
- Hồ sơ Cloudflare D1 gồm mã tài khoản Google, email xác minh, tên/ảnh hồ sơ, vai trò, trạng thái truy cập, thời điểm/số lần đăng nhập và thông tin phiên cần thiết.
- Thông tin thiết bị được giới hạn ở hãng/model và phiên bản Android/ứng dụng. Không lưu IP, GPS, IMEI, số sê-ri, MAC, Android ID, kiến trúc CPU, múi giờ, độ phân giải, danh bạ, SMS hoặc lịch sử cuộc gọi.
- JSON làng, Player Tag trích từ JSON, tên làng và lịch sử được xử lý, lưu cục bộ; không tải JSON lên Cloudflare. Tag/từ khóa nhập riêng ở tab Tra cứu được chuyển tiếp tới API dữ liệu Clash of Clans chỉ để trả kết quả và không ghi vào hồ sơ tài khoản.
- Người dùng xác nhận một lần trước khi đăng nhập; phiên bản đồng ý được ghi vào hồ sơ máy chủ.

## Yêu cầu chủ dự án

Các yêu cầu đã thống nhất, nguyên tắc phát triển và tiêu chí nghiệm thu được theo dõi tại [docs/USER-REQUIREMENTS.md](docs/USER-REQUIREMENTS.md). Đọc tài liệu này trước khi sửa mã nguồn hoặc phát hành.

## Catalog, artwork và nguồn tài nguyên game

Trên nhánh kiểm toán artwork `fix/coc-data-artwork-audit` (PR #54), catalog có 246 ID và audit giữ 921 candidate artwork: 783 mapping `VERIFIED`, 135 `NEEDS_REVIEW`, 2 `UNRESOLVED`, 1 `REJECTED`; 156/246 ID có ít nhất một mapping đủ điều kiện hiển thị. Có 751 URL ảnh duy nhất thuộc các mapping `VERIFIED` và 9 URL icon tài nguyên (760 URL runtime duy nhất). CI của PR đã được bổ sung bước tải từng URL và kiểm tra HTTP, MIME so với định dạng giải mã, kích thước byte, Content-Length, kích thước ảnh và SHA-256; kèm contact sheet để review. Kết quả sẽ nằm trong artifact `official-coc-artwork-binary-qa` của lần chạy CI. `VERIFIED` vẫn là trạng thái mapping, không phải chứng nhận rằng thiết bị đã kiểm tra cache/offline. Candidate thiếu bằng chứng Base, title cấp mơ hồ và dạng biến hình không được render. Fingerprint artwork là 19.32.2; inventory 3.759 GLB và 1.602 SCTX chưa được coi là đã giải mã/render hoàn chỉnh. Xem [manifest và báo cáo kiểm toán](docs/COC-LIO-ASSET-MANIFEST.md).

PR #53 về trích xuất mechanics từ fingerprint Supercell là nhánh riêng, chưa merge; snapshot mechanics 19.32.5 của PR không được đánh đồng với fingerprint artwork 19.32.2 đang có trong `main`.
