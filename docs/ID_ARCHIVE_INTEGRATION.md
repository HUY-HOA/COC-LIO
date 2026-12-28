# Tích hợp kho ID Clash of Clans trong COC-LIO

## Mục đích

Tab Kho ID là lớp tra cứu metadata APK-derived tách biệt khỏi artwork chính thức. Nó dùng repo công khai:

- Repository: https://github.com/HUY-HOA/Clash-of-Clans-ID
- Stable pointer: https://raw.githubusercontent.com/HUY-HOA/Clash-of-Clans-ID/main/data/latest.json
- Asset catalog: data/generated/<game-data-version>/asset-map/

## Tính năng hiện có trong mã nguồn

- Tab Kho ID trong thanh điều hướng sau khi đăng nhập.
- Tra cứu chính xác theo GlobalID, ShortID, UUID hoặc đường dẫn asset.
- Kết quả hiển thị tên nội bộ, TID, bảng/dòng dữ liệu nguồn và các tham chiếu ảnh/container/export.
- Hiển thị asset key, path, filename, loại 2D/3D, ShortID/UUID, trạng thái có trong APK/đã lưu kho, storage path và SHA-256 khi có.
- Phân biệt GlobalID, ShortID và UUID; không thay thế namespace này cho nhau.
- Dùng data/latest.json để tự chọn game-data version mới nhất; không hard-code phiên bản trong client.
- Dùng asset-key-index.json để chỉ tải các chunk có chứa asset được truy vấn; hỗ trợ manifest phiên bản cũ bằng fallback scan.
- Cache JSON trong bộ nhớ của tiến trình app, không lưu token hay dữ liệu tài khoản vào kho ID.

## Thành phần mã nguồn

- app/src/main/java/com/coc/lio/data/CocIdArchiveClient.kt: HTTP client và mô hình dữ liệu.
- app/src/main/java/com/coc/lio/CocIdArchiveScreen.kt: giao diện tra cứu.
- app/src/main/java/com/coc/lio/MainActivity.kt: mục điều hướng Kho ID.
- app/build.gradle.kts: BuildConfig COC_ID_ARCHIVE_BASE_URL.

Mặc định, URL trỏ tới raw GitHub của HUY-HOA/Clash-of-Clans-ID. Có thể override khi chạy Gradle bằng biến môi trường COC_ID_ARCHIVE_BASE_URL; URL phải dùng HTTPS. Không cần API key hoặc token cho kho công khai.

## Phạm vi hiển thị — quy tắc artwork

Tab Kho ID chỉ hiển thị metadata và trạng thái lưu file. Nó **không tải, giải mã hoặc hiển thị** ảnh/model được trích từ APK.

COC-LIO có quy chuẩn riêng về nguồn hình ảnh: artwork trong giao diện phát hành chỉ lấy từ nguồn Supercell chính thức có quyền sử dụng phù hợp, theo Fan Content Policy và docs/QUY_CHUAN_NGUON_TAI_SAN_HINH_ANH.md. OfficialCocArtwork.kt vẫn là bộ phân giải artwork chính thức. Không nối storage_path của kho APK trực tiếp vào AsyncImage, không thay thế hình ảnh Supercell trong app bằng tệp trích từ APK và không dùng mô hình 3D APK để hiển thị trong sản phẩm nếu chưa xác nhận quyền.

Kho ID có thể lưu asset binaries để nghiên cứu, tra cứu metadata hoặc môi trường riêng được phép sử dụng. Quyền truy cập kho và quyền dùng artwork trong bản phát hành là hai việc riêng biệt.

## Quy trình đồng bộ

1. App lấy data/latest.json.
2. Đọc game_data_version và asset_map_manifest.
3. Đọc asset-map/manifest.json.
4. Dựa vào kiểu truy vấn để tải các chunk tương ứng trong by_global_id, by_short_id, by_uuid hoặc by_path.
5. Lấy asset_keys từ kết quả đã khớp chính xác.
6. Dùng asset-key-index.json để xác định chunk asset và record index; chỉ tải chunk cần thiết.
7. Hiển thị metadata và trạng thái mapping. Nếu chưa khớp hoặc chưa có file, thể hiện đúng trạng thái, không đoán tài nguyên thay thế.

Nếu người dùng đổi repo sang private, URL raw công khai sẽ không còn hoạt động. Không nhúng GitHub PAT vào APK. Khi chuyển riêng tư, phải chuyển qua backend có xác thực hoặc storage delivery có kiểm soát; hiện chưa triển khai R2 cho repo này.

## Trạng thái kiểm thử

- Kotlin source-only compile của client/screen: **passed** (GitHub Actions run 48384745578).
- Kiểm định Android tổng thể: **passed** (GitHub Actions run 48385051746). JSON/ID, nguồn artwork chính thức, fingerprint, OAuth client ID, lint, unit tests và biên dịch release đều qua.
- Tệp fingerprint.json gốc được phục hồi từ APK 19.32.4 và khớp fingerprint artwork 19.32.2.
- GitHub Release `v1.0.2` đã được build/ký từ main commit `9ed80eca2cc24803de14831eba706253c7f6f6ad`; APK đó không gồm các thay đổi đang chờ trong PR #56. PR #56 chưa merge và chưa build APK. Chưa có kiểm thử giao diện trên điện thoại thật. Chỉ build Release mới sau khi hoàn tất/duyệt phạm vi đặc tả, merge và nhận đúng lệnh BUILD APK.

Runs:
- https://github.com/HUY-HOA/COC-LIO/actions/runs/48384745578
- https://github.com/HUY-HOA/COC-LIO/actions/runs/48385051746
