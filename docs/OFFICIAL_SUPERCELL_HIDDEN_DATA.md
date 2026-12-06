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

## Kết quả snapshot đã chạy thử — 06/12/2026

Workflow đã tải và giải nén 121/121 CSV từ CDN Supercell; cả 121 tệp đều khớp SHA-1 trong fingerprint manifest. Không có tệp lỗi. Báo cáo tạo được 452 tổ hợp trường/bảng kỹ thuật có giá trị và 7.831 bản ghi hiệu lực sau khi khôi phục các ô trống kế thừa theo cấp trong CSV.

Nhóm trường tìm thấy gồm:

- Tấn công: AttackSpeed, AltAttackSpeed, CoolDownOverride, AltCoolDownOverride, PrepareSpeed, NewTargetAttackDelay, AlternatePickNewTargetDelay.
- Bắn loạt và chuyển mục tiêu: BurstCount, BurstDelay, AltBurstCount, AltBurstDelay, ChainAttackDistance, ChainAttackDepth, ChainAttackDelay, ChainAttackDamageReductionPercent, ProjectileBounces.
- Đạn: Speed trong projectiles.csv, FixedTravelTime, MaxTravelTime, DamageDelay, StopToTargetTime, RetargetRadius, RetargetTimer, MaxBounceDistance, PenetratingHitBoxWidth.
- Di chuyển và đẩy lùi: Speed trong characters/heroes/pets, Pushback, PushbackTime, PushbackSpeed, ShockwavePushStrength, MovementOffsetSpeed.
- Kỹ năng và điều kiện kích hoạt: SpecialAbilities, SpecialAbilitiesLevel, ActivationCooldown, PreActivationDelayTime, PreDeactivationDelayTime, ActiveAfterNumBuildingsDestroyed, DeactivateAfterNumBuildingsDestroyed, MaxActivations.
- Sát thương và hiệu ứng: Damage, Damage2, Damage2Radius, Damage2Delay, Damage2Min, Damage2FalloffStart/End, DamageMultiplierPercent, StunOnHitTime, StunTargetOnActivateTime, FreezeTimeMS, StunTimeMS.
- Phép và bẫy: DeployTimeMS, HitTimeMS, TimeBetweenHitsMS, HitDelayMS, SpawnInitialDelayMs, TimeBetweenSpawnsMs, DurationMS.

### Ví dụ kiểm chứng AttackSpeed

Giá trị gốc trong CSV của Supercell:

| Đối tượng | Bảng | AttackSpeed thô |
|---|---|---:|
| Archer Tower | logic/buildings.csv | 500 |
| Cannon | logic/buildings.csv | 800 |
| Mortar | logic/buildings.csv | 5000 |
| Air Defense | logic/buildings.csv | 1000 |
| Wizard Tower | logic/buildings.csv | 1300 |
| Hidden Tesla | logic/buildings.csv | 600 |
| Multi Archer Tower | logic/buildings.csv | 600 |
| Archer | logic/characters.csv | 1000 |
| Giant | logic/characters.csv | 2000 |

Supercell ghi rõ Multi Archer Tower đổi từ 500 ms lên 600 ms và Revenge Tower từ 300 ms lên 350 ms trong [ghi chú cân bằng chính thức ngày 28/01/2026](https://supercell.com/en/games/clashofclans/blog/news/balance-changes-4/). Các giá trị 600 và 350 cũng xuất hiện trong dữ liệu tài nguyên: Multi Archer Tower có AttackSpeed 600; Revenge Tower giai đoạn 4 (DebrisTowerTier4 trong special_abilities.csv) có AttackSpeed 350. Đây là đối chiếu giúp xác nhận trường AttackSpeed đang dùng mili giây trong những trường hợp này.

Ví dụ Revenge Tower cho thấy cần nối nhiều bảng: buildings.csv chứa danh sách SpecialAbilities của tháp; special_abilities.csv mới chứa AttackSpeed, Damage, ProjectileBounces và điều kiện mở/tắt theo số công trình bị phá hủy cho từng giai đoạn. Đọc riêng dòng công trình sẽ bỏ sót một phần cơ chế.

### Giới hạn diễn giải

Các số nguyên trong CSV được giữ nguyên. Chỉ chuyển AttackSpeed sang giây sau khi xác nhận quy ước của trường; không tự áp đơn vị mili giây cho mọi trường có hậu tố Time hoặc Speed. Speed trong bảng quân và bảng projectile là giá trị nội bộ, chưa tự động quy đổi thành ô/giây hay đơn vị vật lý.

Tệp game còn có hàng cho sự kiện, thử nghiệm và mục không sử dụng. Việc tìm thấy một trường không chứng minh đối tượng đang hoạt động trong mọi phiên bản hoặc trường đó không xuất hiện ở bất kỳ màn hình nào. Trước khi đưa vào UI COC-LIO, cần lọc đối tượng đang hoạt động và kiểm tra từng trường/đơn vị. CSV cũng không đảm bảo chứa toàn bộ logic nằm trong mã thực thi hoặc phía máy chủ.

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
