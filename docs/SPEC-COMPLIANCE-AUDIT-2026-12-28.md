# Kiểm toán tuân thủ đặc tả COC-LIO — 28/12/2026

**Nhánh kiểm toán:** `fix/spec-consent-device-privacy-2026-12-28`  
**Repository:** `HUY-HOA/COC-LIO`  
**Phạm vi:** Đối chiếu `docs/USER-REQUIREMENTS.md`, tài liệu kỹ thuật liên quan và mã nguồn Android/Worker hiện có.  
**Lưu ý:** Đây là trạng thái trên nhánh làm việc; chưa merge vào `main`, chưa triển khai Worker/D1 và chưa phải xác nhận nghiệm thu cuối cùng.

## 1. Các phần đã có trong mã nguồn

| Hạng mục | Trạng thái quan sát |
|---|---|
| Nhập và phân tích JSON làng, lưu lịch sử cục bộ, so sánh snapshot | Đã có parser/store, các kiểm thử parser và tiến trình |
| Nhà chính / Builder Base, ID chưa nhận dạng, Supercharge, Squad, Heroic Spell | Đã có mô hình dữ liệu/catalogue và validator; giá trị cũ có ghi chú giới hạn nguồn |
| Huy hiệu cấp từ `lvl` | Đã có component dùng chung; thiếu cấp hợp lệ thì không hiển thị |
| Cửa sổ nhập JSON nổi và mở Clash of Clans | Đã có service/controller; quyền overlay và game chưa cài đặt được xử lý |
| Widget nâng cấp | Đã có provider và worker làm mới widget |
| Tra cứu Player/Clan, lịch sử 25 mục, theo dõi tối đa 10 Clan | Đã có màn hình, proxy Worker và lưu cục bộ |
| Kho ID | Đã có client đọc catalog theo phiên bản/chunk, tra cứu GlobalID/ShortID/UUID/path; không tải artwork APK vào giao diện |
| Chính sách tắt thông báo Android | Manifest không yêu cầu `POST_NOTIFICATIONS`; notification scheduler/worker là no-op; giữ thông báo foreground-service bắt buộc khi người dùng tự mở cửa sổ nổi |

## 2. Thay đổi đang chờ kiểm thử trên nhánh này

1. Màn hình đăng nhập yêu cầu đúng một checkbox đồng ý Điều khoản và Chính sách quyền riêng tư. Phiên cũ có consent version cũ được giữ phiên để người dùng xác nhận lại, nhưng không được dùng API trực tuyến trước khi xác nhận.
2. Worker thực thi consent ở phía máy chủ cho các API đã xác thực; chỉ cho phép đọc trạng thái phiên, gửi xác nhận và đăng xuất trước khi đồng ý.
3. Giới hạn dữ liệu kỹ thuật lưu/gửi lên đúng bốn trường: hãng sản xuất, model, phiên bản Android và phiên bản COC-LIO. Migration `0010_minimize_account_device_metadata.sql` xóa các trường fingerprint cũ đã lưu.
4. Gỡ các trường thiết bị thừa khỏi parser hồ sơ quản trị.
5. Thêm kiểm tra phiên bản Release do người dùng chủ động bấm trong Cài đặt. Chỉ mở trang GitHub Release khi có phiên bản mới; không tự tải/cài APK và không dùng GitHub token.
6. Workflow Release kiểm tra chữ ký APK, package `com.coc.lio` và SHA-256 trước khi tạo artifact/Release.
7. Đồng bộ README, Điều khoản, Chính sách quyền riêng tư, DATA_FORMAT và DEVICE_COMPATIBILITY với quyết định tắt thông báo.

Các thay đổi trên chỉ được coi là đạt khi GitHub Actions chạy thành công; Worker/D1 chỉ được coi là áp dụng khi workflow triển khai trên `main` hoàn tất và kiểm tra endpoint thành công.

## 3. Các phần chưa thể đánh dấu hoàn thành

### 3.1 Cộng đồng và JSON chia sẻ — xung đột đặc tả

- Mục 2 quy định JSON, Player Tag, tên làng và lịch sử JSON phải được xử lý/lưu cục bộ, không tải nội dung JSON lên Cloudflare.
- Mục 4 lại yêu cầu chat cộng đồng có nút gửi JSON và tab lưu JSON nhận từ người dùng khác.
- Hai yêu cầu này xung đột nếu JSON chia sẻ đi qua backend Cloudflare/D1. Repository hiện không có màn hình chat cộng đồng hay luồng lưu JSON chia sẻ hoàn chỉnh.
- Vì chưa có cơ chế truyền/lưu khác được đặc tả và phê duyệt, không tự ý gửi JSON làng lên Worker/D1 hoặc dịch vụ bên ngoài. Hạng mục này được giữ là **BLOCKED — cần thống nhất cách xử lý dữ liệu**, không giả vờ hoàn thành.

### 3.2 Dịch ảnh AI LIO và giọng đọc tiếng Việt miền Nam

Sổ yêu cầu ghi rõ đây là hạng mục cần xác minh phạm vi. Chưa có quy định về nguồn nội dung, quy trình dịch/kiểm duyệt, dịch vụ xử lý, quyền sử dụng hình ảnh, hình thức lưu ảnh, cách phát giọng, khả năng ngoại tuyến hoặc chi phí. Mã nguồn hiện tại không có module AI LIO image translation hay giọng đọc miền Nam chuyên biệt. Trạng thái: **NOT IMPLEMENTED — yêu cầu chưa đủ tiêu chí nghiệm thu**.

### 3.3 Artwork chính thức còn thiếu

`docs/COC-LIO-ASSET-MANIFEST.md` ghi nhận 22 ID chưa có artwork Supercell khớp chính xác. Các mục đó phải tiếp tục hiển thị không ảnh/placeholder; không dùng ảnh gần giống, ảnh cộng đồng hoặc ảnh tự tạo để lấp chỗ trống. Không được tuyên bố mọi ID đã có ảnh.

### 3.4 Kiểm thử thiết bị thật

GitHub CI có thể kiểm tra catalog, nguồn artwork, lint, unit tests và biên dịch Release resources. Chưa có xác nhận kiểm thử trên điện thoại thật cho các luồng đăng nhập lại/consent, overlay, widget, cài APK, mạng yếu và các phiên bản Android/OEM đại diện. Trạng thái: **DEVICE QA PENDING**.

## 4. Quy trình phát hành

- Pull Request phải chạy kiểm thử Android, kiểm thử Worker, migration checks và secret scanning.
- Khi PR được merge vào `main`, workflow triển khai hiện có sẽ áp dụng D1 migrations và deploy Worker/website. Sau đó phải kiểm tra `/health`, `/terms`, `/privacy` và trạng thái D1.
- Chỉ sau khi phần thay đổi được merge, kiểm thử/deploy bắt buộc đạt và các blocker đặc tả đã được xử lý hoặc chủ dự án chấp thuận giới hạn rõ ràng mới chạy BUILD APK Release ký bằng keystore AILIO đã có.
- Không tạo keystore mới, không đưa keystore/mật khẩu vào repository/log/chat; không phát hành Debug APK.

## 5. Kết luận hiện tại

**Chưa đủ điều kiện tuyên bố toàn bộ đặc tả đã hoàn thành.** Nhánh này xử lý một số lỗi bảo mật/quyền riêng tư và thiếu sót vận hành có thể xác minh, nhưng cộng đồng/JSON chia sẻ đang có xung đột chính sách dữ liệu; dịch ảnh AI/giọng đọc miền Nam chưa có tiêu chí; 22 mapping artwork còn thiếu; kiểm thử thiết bị thật chưa thực hiện. Không dùng một bản BUILD thành công làm bằng chứng thay thế cho các điều kiện nghiệm thu này.

## 6. Kết quả kiểm thử PR #56 (28/12/2026)

Trên head commit `3a7beca600fc47e785eab35cbf3e5d2760d9a4c4`, GitHub Actions hoàn tất **PASS**:

- [Validate Android sources](https://github.com/HUY-HOA/COC-LIO/actions/runs/52207866538): catalog/ID validator, official-only artwork validator, OAuth consistency, `lintDebug`, `testDebugUnitTest`, `compileReleaseKotlin`, `processReleaseResources`.
- [Backend checks](https://github.com/HUY-HOA/COC-LIO/actions/runs/52207866497): `npm run check`, D1 migration checks, Worker tests và Wrangler dry-run.
- [ID archive Kotlin compile](https://github.com/HUY-HOA/COC-LIO/actions/runs/52207866496): PASS.
- [PR verification without release secrets](https://github.com/HUY-HOA/COC-LIO/actions/runs/52207866478): source, unit tests và release resources PASS; không đóng gói APK.
- [Secret scanning](https://github.com/HUY-HOA/COC-LIO/actions/runs/52207866479): PASS.
- [Release build on PR](https://github.com/HUY-HOA/COC-LIO/actions/runs/52207866489): **skipped** theo baseline bảo mật; PR không được dùng signing secrets.

Kết quả trên xác nhận source/CI ở PR đạt các bước tự động, không xác nhận thử nghiệm trên điện thoại thật và không xác nhận deployment Worker/D1.

## 7. Phân biệt APK đã phát hành với nhánh đang sửa

- GitHub Release `v1.0.2` đã được tạo từ commit main `9ed80eca2cc24803de14831eba706253c7f6f6ad`, trước các thay đổi trong PR #56. Đây là APK Release ký AILIO của mã cũ, không chứa các sửa đổi consent/device-metadata/manual-update trong PR #56.
- PR #56 vẫn mở, chưa merge; không có APK mới nào được tạo từ head của PR.
- Không triển khai migration 0010 hoặc Worker consent gate ra production cho đến khi có kế hoạch rollout đồng bộ với Android Release tương ứng.
- Bản phát hành tiếp theo theo workflow hiện có dự kiến là `v1.0.3`, sau khi PR được chấp thuận/merge, deployment được xác minh và chủ dự án ra lệnh BUILD APK trên main.
