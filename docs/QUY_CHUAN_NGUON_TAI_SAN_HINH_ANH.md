# QUY CHUẨN NGUỒN TÀI SẢN HÌNH ẢNH VÀ THƯƠNG HIỆU

**Phạm vi:** Áp dụng cho COC-LIO, BOT-COC-LIO, AUTU-LIO, GPS-LIO, AUDIO-LIO và mọi ứng dụng/dự án AILIO hiện tại hoặc phát triển sau này.

**Trạng thái:** Quy chuẩn bắt buộc khi thiết kế, lập trình, đóng gói, phát hành và cập nhật sản phẩm. Đây là tài liệu nguồn chuẩn dùng chung; các repository dự án khác chỉ liên kết tới tài liệu này để tránh nhiều bản quy định bị lệch nhau.

## 1. Nguyên tắc bắt buộc

1. Mặc định, hình ảnh, biểu tượng, logo, nhân vật, công trình, vật phẩm, ảnh chụp giao diện và tài sản nhận diện của bên thứ ba phải lấy từ website, bộ tài nguyên, API, tài liệu thương hiệu hoặc kênh phân phối chính thức do chính nhà phát triển/chủ sở hữu công bố. Ngoại lệ chỉ áp dụng khi chủ dự án chỉ định rõ một nguồn cộng đồng/wiki cho một dự án cụ thể; ngoại lệ không tự động áp dụng cho các dự án AILIO khác.
2. Nguồn chính thức không tự động đồng nghĩa với quyền sử dụng không giới hạn. Trước khi đưa tài sản vào ứng dụng, phải kiểm tra giấy phép, điều khoản sử dụng, Fan Content Policy, quy định ghi công và giới hạn thương mại hóa đang có hiệu lực.
3. Chỉ sử dụng tài sản trong phạm vi quyền được cấp. Nếu quyền sử dụng không rõ ràng hoặc không đáp ứng mục đích của ứng dụng, không tải về, đóng gói, hiển thị hoặc phân phối tài sản đó. Với ngoại lệ kho cộng đồng do chủ dự án chỉ định, phải ghi rõ giấy phép repository không chuyển quyền sở hữu artwork của trò chơi.
4. Không dùng hình ảnh từ nguồn không chính thức, trang tổng hợp, wiki/fandom, Pinterest, kết quả tìm kiếm ảnh, bản re-upload hoặc mirror không rõ nguồn, trừ khi chủ dự án chỉ định rõ kho cộng đồng cụ thể và manifest ghi nguồn gốc, điều khoản, attribution. Việc kho cộng đồng cho phép truy cập không đồng nghĩa họ sở hữu quyền với artwork của trò chơi.
5. Không dùng ảnh do AI tạo để giả làm, thay thế hoặc mô phỏng tài sản thương hiệu/game chính thức. Chỉ thay đổi quy tắc này khi chủ dự án yêu cầu rõ ràng và việc sử dụng không gây nhầm lẫn về nguồn gốc.
6. Khi không tìm được tài sản chính thức có quyền sử dụng phù hợp, dùng biểu tượng trung tính do dự án tự tạo, khung giữ chỗ hoặc văn bản. Không lấy ảnh gần giống từ nguồn khác để lấp chỗ trống.
7. Không được tuyên bố tài sản là chính thức chỉ vì nó trông giống hình ảnh trong sản phẩm. Phải xác minh đường dẫn và chủ thể công bố.

## 2. Cách áp dụng theo từng dự án

### COC-LIO và BOT-COC-LIO

Đối với tài sản Clash of Clans/Supercell:

- URL do Clash of Clans API trả về tiếp tục được dùng cho huy hiệu Clan, biểu tượng League hoặc tài sản gắn với đối tượng API.
- **Ngoại lệ do chủ dự án chỉ định cho COC-LIO ngày 09/12/2026:** ưu tiên kho cộng đồng có sẵn, bắt đầu với [ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets) và CDN [assets.clashk.ing](https://assets.clashk.ing/). Nếu thiếu ảnh, kiểm tra repository cộng đồng khác hoặc wiki; xác minh đúng đối tượng, ID, làng, cấp độ và ghi nguồn.
- Nếu sau khi kiểm tra nguồn cộng đồng/wiki mà chỉ còn ảnh chính thức Supercell, **không tự động sử dụng**; dừng và báo chủ dự án ID/tên để quyết định.
- Mỗi ảnh phải có manifest ghi ID, tên, category, base, level (nếu có), repository/path, URL CDN, revision và attribution.
- Không gắn ảnh gần giống, không tạo ảnh game giả; giữ nguyên artwork gốc và chỉ biến đổi khi quyền cho phép.
- Tiếp tục đọc và tuân thủ [Supercell Fan Content Policy](https://supercell.com/en/fan-content-policy/) trước khi phát hành. Giấy phép repository cộng đồng không chuyển quyền sở hữu artwork của Supercell.
- Không làm người dùng hiểu nhầm ứng dụng là sản phẩm chính thức hoặc được Supercell chứng thực.

Nguồn chính thức để xác minh khi có khoảng trống:
- Clash of Clans Developer Portal/API: https://developer.clashofclans.com/
- Supercell Fan Kit: https://fankit.supercell.com/
- Supercell Fan Content Policy: https://supercell.com/en/fan-content-policy/
- Supercell Media Center: https://supercell.com/en/media-center/

### AUTU-LIO, GPS-LIO, AUDIO-LIO và các ứng dụng khác

- Logo, biểu tượng, ảnh sản phẩm, hình minh họa và tài sản nhận diện của Android, Google, Discord, nhà sản xuất thiết bị, nhà cung cấp bản đồ, thư viện hoặc dịch vụ bên ngoài phải lấy từ website/tài liệu thương hiệu/kho tài nguyên chính thức của chính chủ sở hữu.
- Với bản đồ và dữ liệu địa lý, phải dùng nguồn dữ liệu/style được nhà cung cấp công bố chính thức và tuân thủ giấy phép, điều kiện attribution. Không lấy ảnh bản đồ tĩnh từ website bên thứ ba khi chưa có quyền.
- Với thư viện mã nguồn mở, phải kiểm tra giấy phép của thư viện và giấy phép riêng của các tệp ảnh/font/icon đi kèm; giấy phép mã nguồn không mặc nhiên cấp quyền cho mọi tài sản thương hiệu.
- Thành phần giao diện do AILIO tự thiết kế có thể được tự tạo bằng hình học, CSS/vector hoặc artwork nguyên bản, nhưng không được giả mạo logo hay tài sản của bên thứ ba.

## 3. Hồ sơ nguồn cho từng tài sản

Mỗi tài sản hình ảnh bên thứ ba được đóng gói trong repository hoặc tải từ máy chủ phải có bản ghi trong danh mục tài sản (asset manifest) với tối thiểu:

- Tên dự án và vị trí/tên tệp.
- Tên tài sản và mục đích sử dụng.
- Chủ sở hữu/nhà phát triển.
- URL trang nguồn chính thức và URL tệp gốc/API.
- Giấy phép, chính sách hoặc điều khoản cho phép sử dụng.
- Yêu cầu ghi công và giới hạn thương mại hóa.
- Ngày xác minh nguồn và người/phiên bản xác minh.
- Mọi thao tác biến đổi đã áp dụng và căn cứ cho phép biến đổi.

Không có hồ sơ nguồn hoặc không xác minh được quyền sử dụng thì không đưa tài sản vào bản phát hành.

## 4. Kiểm tra trước khi phát hành

Trước mỗi bản build APK, bản web hoặc bản cập nhật giao diện:

1. Kiểm kê ảnh mới thêm, ảnh được thay thế và ảnh tải từ API.
2. Xác minh từng ảnh đến từ nguồn chính thức và quyền sử dụng phù hợp.
3. Đối chiếu đúng đối tượng, tên, ID, cấp độ và phiên bản sản phẩm; không gắn nhầm ảnh.
4. Kiểm tra attribution, disclaimer và yêu cầu Fan Content Policy nếu có.
5. Gỡ hoặc thay bằng placeholder mọi ảnh không rõ nguồn/quyền.
6. Lưu hoặc cập nhật asset manifest cùng thay đổi mã nguồn.

## 5. Tuyên bố và nhận diện độc lập

Với ứng dụng có hiển thị tài sản của một trò chơi/thương hiệu bên thứ ba, phải có tuyên bố không liên kết, không được tài trợ hoặc chứng thực nếu chính sách của chủ sở hữu yêu cầu hoặc để tránh gây hiểu nhầm.

Đối với nội dung Clash of Clans, sử dụng tuyên bố không chính thức phù hợp với Fan Content Policy hiện hành của Supercell. Không dùng logo, tên miền, bố cục hoặc câu chữ khiến người dùng hiểu nhầm ứng dụng là sản phẩm chính thức của Supercell.

## 6. Quyền ưu tiên và thay đổi

- Tài liệu này là nguồn quy chuẩn chung có thẩm quyền cho mọi dự án AILIO.
- Nếu README, đặc tả hoặc TODO của một dự án có nội dung cũ trái với tài liệu này, quy chuẩn này được ưu tiên; tài liệu dự án phải được cập nhật để tham chiếu về đây.
- Chỉ thay đổi quy chuẩn khi chủ dự án yêu cầu rõ ràng. Không tự hạ tiêu chuẩn để tiện triển khai hoặc vì thiếu tài sản.
- Khi chính sách của chủ sở hữu thay đổi, phải kiểm tra lại trước khi phát hành tiếp.
