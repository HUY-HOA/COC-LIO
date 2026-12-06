# Trích xuất thông số kỹ thuật từ nguồn Supercell — COC-LIO

## Nguồn được phép

Quy trình tải dữ liệu trực tiếp từ máy chủ tài nguyên game của Supercell:

- https://game-assets.clashofclans.com/{fingerprint}/fingerprint.json
- https://game-assets.clashofclans.com/{fingerprint}/logic/*.csv
- https://game-assets.clashofclans.com/{fingerprint}/csv/*.csv

GitHub Actions chỉ dùng để chạy mã và lưu Artifact. Không dùng JSON đã chuyển đổi từ Wiki, GoblinsFarm, ClashKing, Null's Clash hoặc máy chủ riêng làm nguồn đầu vào.

## Snapshot mặc định

- Fingerprint: 0f8af5ebc59dc7b88f884643c1fb8b57928113d6
- Đây là fingerprint mẫu dùng làm bộ chọn phiên bản; manifest tải về từ CDN Supercell mới là bằng chứng xác định bộ tài nguyên.
- Fingerprint chỉ là mã định danh bộ tài nguyên, không phải nguồn dữ liệu. Khi chạy, script tải manifest và CSV trực tiếp từ Supercell; mỗi tệp phải khớp SHA-1 trong manifest chính thức.
- Khi game có phiên bản mới, nhập fingerprint mới vào workflow. Fingerprint mới cần lấy từ gói Clash of Clans chính thức đang cài hoặc nguồn phân phối chính thức; không lấy từ private server.

## Cách chạy

1. Mở tab Actions trong repository HUY-HOA/COC-LIO.
2. Chọn workflow Extract official Supercell hidden game data.
3. Chọn Run workflow; mặc định là snapshot 19.32.5.
4. Mở lần chạy và tải Artifact coc-lio-official-supercell-data.
5. Xem REPORT.md, hidden-field-inventory.json, combat-values.json và provenance.json.

## Nội dung Artifact

- fingerprint.json: manifest được tải trực tiếp từ Supercell.
- raw/: byte gốc nhận từ CDN.
- decoded/: CSV sau giải nén.
- hidden-field-inventory.json: tên trường kỹ thuật, kiểu dữ liệu, số dòng có giá trị và ví dụ.
- combat-values.json: các giá trị kỹ thuật theo thực thể/cấp độ nếu bảng có thể nhận diện.
- provenance.json: URL nguồn, fingerprint, SHA-1/SHA-256 và trạng thái xác minh.
- REPORT.md: báo cáo tổng hợp.

## Giới hạn phải giữ

Script tìm các tên trường kỹ thuật liên quan đến tốc độ đánh, độ trễ tấn công, bắn loạt, hồi chiêu, đạn, tốc độ di chuyển, sát thương mỗi phát, triệu hồi, kích hoạt, đẩy lùi, chuỗi nảy, sát thương theo nhịp và cơ chế tương tự.

Việc một trường có trong CSV chưa tự chứng minh đơn vị, cách áp dụng trong trận hoặc việc trường đó không được hiển thị ở mọi màn hình. Cần đọc type row, đối chiếu ghi chú cân bằng chính thức và thử nghiệm trước khi diễn giải hoặc đưa lên UI COC-LIO.

Không tự động ghi đè app/src/main/assets/coc_upgrade bằng các giá trị suy luận. Nếu CSV sai SHA-1, không giải nén được hoặc schema không hợp lệ, workflow báo lỗi; bản trích xuất một phần không được coi là hoàn chỉnh.
