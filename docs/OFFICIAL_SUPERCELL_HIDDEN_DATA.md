# Trích xuất thông số kỹ thuật từ nguồn Supercell — COC-LIO

## Nguồn dữ liệu

Pipeline tải trực tiếp tài nguyên công khai từ CDN game của Supercell:

- https://game-assets.clashofclans.com/{fingerprint}/fingerprint.json
- https://game-assets.clashofclans.com/{fingerprint}/logic/*.csv
- https://game-assets.clashofclans.com/{fingerprint}/csv/*.csv

GitHub Actions chỉ là môi trường chạy công cụ và đóng gói Artifact. Dữ liệu đầu vào không lấy từ Wiki, GoblinsFarm, ClashKing, Null's Clash hoặc private server.

Mỗi CSV được đối chiếu SHA-1 với manifest cùng fingerprint do CDN Supercell trả về. File sai hash, lỗi giải nén hoặc lỗi đọc sẽ bị báo lỗi, không được coi là dữ liệu đã xác minh.

## Snapshot đã kiểm chứng — 06/12/2026

- Phiên bản dữ liệu trong manifest Supercell: **19.32.5**.
- Fingerprint / `fingerprint.json.sha`: `0f8af5ebc59dc7b88f884643c1fb8b57928113d6` (đã kiểm tra trùng khớp).
- SHA-256 của manifest: `2d8fdac99ff650710dbbaefeb5f623eac4bc8933bcf5788d1d3a6f4a8fcda1d6`.
- Manifest ghi nhận 10.899 tài nguyên; pipeline chọn CSV thuộc `logic/` và `csv/`.
- Tải và giải nén: 121/121 CSV.
- Xác minh SHA-1: 121/121.
- Tệp lỗi: 0.
- Thời điểm lấy snapshot: `2026-12-06T19:43:37.840259+00:00`.
- Metadata máy đọc được: [COC_CURRENT_VERIFIED_SUPERCELL_SNAPSHOT.json](COC_CURRENT_VERIFIED_SUPERCELL_SNAPSHOT.json).

`version` trong fingerprint manifest là phiên bản dữ liệu/client nội bộ do Supercell ghi trong manifest. Workflow so sánh giá trị này với `expected_version`; nếu trường `sha` không trùng fingerprint URL hoặc version không đúng, quá trình dừng trước khi tải CSV.
- Bảng được chuẩn hóa: 23 bảng chiến đấu và thành phần liên quan.
- Atlas chiến đấu mở rộng: 23 bảng, 9.525 bản ghi theo thực thể/cấp, 885 cặp bảng/trường và 102.640 giá trị trường.
- Atlas toàn bộ cấu hình: cả 121 bảng, 51.876 bản ghi hàng hiệu lực và 3.886 định nghĩa trường theo bảng; 120 bảng có dữ liệu hàng.
- Chỉ mục chi phí/nâng cấp/tài nguyên: 30.222 giá trị trường.
- Chỉ mục chiến đấu/sức khỏe/DPS/đạn/hiệu ứng: 62.710 giá trị trường.
- Tham chiếu kỹ năng, đạn, quân triệu hồi, vũ khí, phép, module và archetype còn thiếu sau khi nối: 0 trong các nhóm liên kết đã triển khai.
- Chỉ mục AttackSpeed/AltAttackSpeed: 3.559 dòng theo chế độ và cấp độ.
- Chỉ mục tốc độ đạn: 609 dòng; giữ nguyên đơn vị nội bộ, không tự quy đổi.
- Chỉ mục sát thương mở rộng: 11.982 dòng, gồm Damage/DPS, bán kính và falloff, sát thương theo điều kiện, hệ số tăng/giảm, phản sát thương và các trường liên quan.

## Phạm vi toàn bộ CSV

Ngoài 23 bảng chiến đấu được nối quan hệ, pipeline lập chỉ mục toàn bộ 121 CSV từ hai nhóm logic/ và csv/. Các bảng bổ sung gồm dữ liệu nâng cấp/chi phí, Town Hall, biến toàn cục, luật chiến tranh, phần thưởng/nhiệm vụ, thiết lập Builder Base, tài nguyên, mùa/sự kiện, animation, hiệu ứng hình ảnh và cấu hình client. Đây là cấu hình gốc để tra cứu; không phải mọi trường đều là thông số chiến đấu.

Với mỗi hàng, bộ chỉ mục lưu cả các ô được khai báo tại chính hàng đó và snapshot hiệu lực sau khi kế thừa các ô trống trong cùng nhóm thực thể. Cách lưu này giúp đọc chuỗi cấp độ không bị mất giá trị lặp lại, đồng thời giữ source_row để truy ngược CSV nguồn. Những bảng không có hàng dữ liệu vẫn được giữ trong schema inventory.

## Những loại dữ liệu được trích xuất

- Chu kỳ tấn công: AttackSpeed, AltAttackSpeed, CoolDownOverride, AltCoolDownOverride, NewTargetAttackDelay, AlternatePickNewTargetDelay.
- Bắn loạt và nhiều mục tiêu: BurstCount, BurstDelay, AltBurstCount, AltBurstDelay, AttackCount, NumMultiTargets, ChainAttackDepth, ChainAttackDelay, ProjectileBounces.
- Đạn: Projectile, AltProjectile, Speed, FixedTravelTime, MaxTravelTime, DamageDelay, StopToTargetTime, RetargetRadius, RetargetTimer, MaxBounceDistance.
- Di chuyển/đẩy lùi: Speed, SpeedBoost/SpeedMod, MovementOffset, MovementOverride, Pushback, Jump/Leap, Tornado, RadialThrow và WallMovementCost.
- Sát thương và điều chỉnh: Damage/Damage2, DamageRadius, falloff, DamagePermilHp, DamageTHPercent, BuildingDamagePermil, TroopDamagePermil, ExtraDamage, DamageMultiplier, DamageReduction, ExecuteHealthPermil, SpikeDamagePermilHp, ReflectedDamage và SelfDamage.
- Triệu hồi/đơn vị phòng thủ: SummonTroop, SummonTroopCount, SummonTime, SummonCooldown, SummonDelay, SummonLimit, SecondaryTroop, DefenceTroopCharacter, BunkerTroops, SpawnedCharAir/Ground, DefensiveTroop, GraveyardUnit và EvolveToCharacter.
- Kỹ năng và điều kiện: SpecialAbilities, SpecialAbilitiesLevel, ActivationCooldown, PreActivationDelayTime, PreDeactivationDelayTime, ActiveAfterNumBuildingsDestroyed, DeactivateAfterNumBuildingsDestroyed, MaxActivations.
- Trạng thái và miễn nhiễm: Stun/Freeze/Frost/Poison, SlowdownDefencePercent, ShieldTime/ShieldProtectionPercent, HealOnReflect, ImmuneToHealing, ImmuneToFriendlySpells, Immunity* và Untargetable.
- Nhắm mục tiêu và điều kiện: PreferredTarget, PreferedTargetDamageMod, SecondaryTargetingClass, TargetingImmunity*, ProximityRadius, AlertRadius, CanAttackWhileMoving, AttackMultipleBuildings, MaxHitBuildings và TargetPosRandomRadius.
- Thành phần đội hình: Characters, Counts, Distances, SpawnPatterns, SpawnDelays, Guardian CharacterDatas, CharacterLevels, SpawnAmounts, DefenceTroopCount và AmmoCount.
- Quan hệ liên bảng: công trình/quân → kỹ năng → đạn; công trình → vũ khí; kỹ năng/đạn → phép; Guardian/Squad → quân thành phần; công trình phòng thủ → quân đồn trú; đơn vị → mục tiêu tiến hóa; seasonal defense → archetype → module → kỹ năng.


## Phạm vi atlas cơ chế mở rộng

Atlas giữ nguyên raw value và source_row; dữ liệu kế thừa ô trống được xử lý theo từng thực thể/cấp như trước. Bộ lọc mở rộng bao phủ thêm bán kính sát thương, giảm sát thương theo nhóm mục tiêu, miễn nhiễm/không thể bị nhắm, tăng tốc/giảm tốc, cơ chế đạn quay lại/không bám mục tiêu, sát thương theo khoảng cách, đạn xuyên, bắn nhiều lần, ammo, quân phòng thủ trong bunker, quân tiến hóa, tornado, jump/leap, reflect/shield/heal và nhiều điều kiện kích hoạt. Các liên kết mới chỉ được thêm cho trường tham chiếu đã phân giải được; những giá trị số như UnitsToSpawn không bị hiểu nhầm là tên quân.



Atlas cơ chế mở rộng áp dụng bộ lọc ứng viên rộng hơn trên 23 bảng gameplay, đồng thời loại các trường cosmetic/UI và một số trường chỉ phục vụ tiến trình nâng cấp. Do đó, 885 là số cặp bảng/trường trong phạm vi cơ chế đã chọn, không phải số lượng mọi cột của game. Các trường còn lại vẫn có trong full-catalog 121 CSV. Không được coi tên trường có chữ Attack/Damage/Target là bằng chứng tự thân rằng trường đó đang hiển thị cho người chơi hoặc đang được dùng trong mọi mode.
## Đối chiếu AttackSpeed với tài liệu Supercell

Bài viết chính thức [State of Gameplay – Part 2, ngày 22/05/2026](https://supercell.com/en/games/clashofclans/blog/news/state-of-gameplay-part-2/) có bảng cân bằng ghi Attack Speed của Air Bombs và Roaster. Ví dụ Air Bombs cấp 1 đổi 3.800 → 3.400; cấp 10 đổi 2.000 → 1.600; Roaster đổi 1.800 → 1.500.

Các giá trị sau cập nhật khớp với dữ liệu gốc Supercell ở các kỹ năng tương ứng:
- Air Bombs: AirBombsEffectAbility có AttackSpeed 3.400 ở cấp 1 và giảm dần đến 1.600 ở cấp 10.
- Roaster: RoasterAttackAbility có AttackSpeed 1.500; RoasterEffectAbility chứa BurstCount và BurstDelay.

Bảng cân bằng Supercell không ghi đơn vị ngay cạnh cột Attack Speed. Việc quy đổi các giá trị AttackSpeed sang mili giây/giây được ghi nhận là cách diễn giải theo trường dữ liệu và đối chiếu số liệu game, không phải đơn vị được nêu rõ trong bài viết.

### Ví dụ AttackSpeed thô từ CSV Supercell

| Đối tượng | Bảng | AttackSpeed thô | Diễn giải khi giả định ms |
|---|---|---:|---:|
| Cannon cấp 1 | logic/buildings.csv | 800 | 0,8 giây |
| Archer Tower cấp 1 | logic/buildings.csv | 500 | 0,5 giây |
| Mortar cấp 1 | logic/buildings.csv | 5.000 | 5 giây |
| Air Defense cấp 1 | logic/buildings.csv | 1.000 | 1 giây |
| Wizard Tower cấp 1 | logic/buildings.csv | 1.300 | 1,3 giây |
| Hidden Tesla cấp 1 | logic/buildings.csv | 600 | 0,6 giây |
| Multi Archer Tower cấp 1 | logic/buildings.csv | 600 | 0,6 giây |
| Archer cấp 1 | logic/characters.csv | 1.000 | 1 giây |
| Giant cấp 1 | logic/characters.csv | 2.000 | 2 giây |

AttackSpeed và AltAttackSpeed được lưu riêng. Không gộp chế độ thường, Gear Up hoặc chế độ phụ thành một con số duy nhất.

### Ví dụ nối Revenge Tower qua nhiều bảng

Dòng Revenge Tower trong buildings.csv chứa danh sách bốn SpecialAbilities. Khi nối với special_abilities.csv, kỹ năng giai đoạn 3 và 4 cho thấy:
- DebrisTowerTier3: AttackSpeed 600, Damage 225, ProjectileBounces 1; kích hoạt sau 25 công trình bị phá hủy và ngừng ở mốc 50.
- DebrisTowerTier4: AttackSpeed 350, Damage 225, ProjectileBounces 2; kích hoạt sau 50 và ngừng ở mốc 100.
- Các projectile tương ứng có Speed thô 1.800 và 2.200 trong projectiles.csv.

Đây là dữ liệu cấu hình trong tài nguyên game; không nhầm lẫn nó với một bảng thông số đã được Supercell công bố đầy đủ trên website.

## Công thức và quy tắc diễn giải

- Chu kỳ đánh (giây) = AttackSpeed thô / 1.000, với giả định trường AttackSpeed dùng mili giây.
- Số lần đánh trung bình mỗi giây = 1.000 / AttackSpeed thô.
- Ước lượng sát thương mỗi lần đánh đơn giản = DPS × AttackSpeed / 1.000. Atlas chỉ tính gợi ý này khi không có Damage trực tiếp, không có Burst, CoolDownOverride hoặc AttackCount nhiều hit.
- Các giá trị Damage, projectile Speed, CoolDownOverride, ChainAttackDelay, SummonTime và nhiều trường khác được giữ nguyên dạng thô nếu đơn vị chưa được xác nhận.
- Speed của quân và Speed của projectile là trường nội bộ khác ngữ cảnh; không tự chuyển thành ô/giây hoặc mét/giây.

## Cách chạy

1. Mở Actions trong repository HUY-HOA/COC-LIO.
2. Chọn workflow Extract official Supercell hidden game data.
3. Chọn Run workflow. Mặc định workflow dùng snapshot đã xác minh ở trên và bắt buộc `fingerprint.json.version = 19.32.5`. Khi chuyển sang snapshot mới, cập nhật fingerprint và `expected_version` từ cùng một gói client; không ghép fingerprint của bản này với version của bản khác.
4. Tải Artifact coc-lio-official-supercell-data.
5. Mở thư mục normalized để xem atlas đã nối bảng và dữ liệu CSV phẳng.

## Kiểm tra đúng phiên bản

Workflow kiểm tra ba điều kiện trước khi xử lý CSV: fingerprint URL hợp lệ 40 ký tự hex; trường `sha` trong manifest phải trùng fingerprint; trường `version` phải khớp `expected_version`. Mỗi CSV tiếp tục được xác minh SHA-1 theo manifest Supercell. Snapshot cũ hoặc fingerprint nhập nhầm sẽ bị chặn thay vì được báo là đúng phiên bản.

## Nội dung Artifact

- fingerprint.json: manifest gốc từ CDN Supercell.
- raw/: byte CSV tải trực tiếp.
- decoded/: CSV sau giải nén.
- hidden-field-inventory.json, combat-values.json, provenance.json: kiểm kê trường, bản ghi thô và nguồn/hash.
- normalized/mechanics-atlas.json: bản ghi theo thực thể/cấp, có liên kết kỹ năng, đạn, quân, vũ khí và phép.
- normalized/mechanics-fields.csv: bảng phẳng để lọc/tìm kiếm bằng Excel hoặc Google Sheets.
- normalized/attack-speed-index.csv: tốc độ đánh thường/phụ theo thực thể và cấp, kèm quy đổi giây với giả định ms được ghi rõ.
- normalized/projectile-speed-index.csv: tốc độ đạn và thông số hành trình ở dạng thô.
- normalized/damage-mechanics-index.csv: chỉ mục sát thương mở rộng, gồm giá trị gốc, nhóm cơ chế, cấp, AttackSpeed/DPS ngữ cảnh và source_row.
- normalized/mechanics-fields.json: cùng dữ liệu phẳng ở dạng JSON.
- normalized/REPORT_MECHANICS.md: báo cáo số lượng bảng, trường và tham chiếu.
- normalized/full-catalog/all-table-schema.json: schema và thông tin xác minh cho toàn bộ 121 CSV.
- normalized/full-catalog/all-config-records.jsonl: 51.876 hàng cấu hình sau khi khôi phục giá trị kế thừa; mỗi hàng vẫn giữ source_row và các ô được khai báo trực tiếp.
- normalized/full-catalog/economy-progression-index.csv: chi phí xây/nâng cấp, tài nguyên, thời gian, cấp Nhà Chính và điều kiện mở khóa.
- normalized/full-catalog/combat-config-index.csv: HP, DPS, sát thương, mục tiêu, tầm đánh, tốc độ, đạn và hiệu ứng.
- normalized/full-catalog/table-summary.csv và REPORT_ALL_TABLES.md: tổng quan từng bảng, số dòng, số trường và SHA-1.

## Giới hạn và an toàn dữ liệu

Tệp tài nguyên có thể chứa đơn vị đang hoạt động, nội dung sự kiện, thử nghiệm, placeholder hoặc nội dung không còn dùng. Có trường tồn tại không đồng nghĩa trường đó được áp dụng trong mọi trận hoặc không xuất hiện trên mọi màn hình.

Atlas không tự động ghi đè app/src/main/assets/coc_upgrade và không đưa số ước lượng thành dữ liệu chính thức. Dữ liệu RAW, dữ liệu DERIVED và dữ liệu chưa xác minh cần được phân biệt rõ khi tích hợp vào UI COC-LIO. Một số logic có thể nằm trong mã thực thi hoặc phía máy chủ và không có trong CSV.

## Kiểm toán độ tin cậy và trạng thái hiện hành

Pipeline còn tạo thư mục `normalized/data-confidence/` để phân biệt dữ liệu nguồn đã xác minh, cách diễn giải trường và các bản ghi cần rà soát:

- `field-semantics-index.csv`: định nghĩa thận trọng cho từng cặp bảng/trường, kèm loại dữ liệu, đơn vị, mức độ tin cậy và quy tắc hiển thị an toàn.
- `lifecycle-review-candidates.csv`: đánh dấu ngữ cảnh mùa/sự kiện, chế độ riêng, từ khóa test/debug/deprecated và trường thời gian. Đây chỉ là danh sách cần rà soát, không kết luận dữ liệu đã bị xóa hoặc ngừng dùng.
- `data-quality-summary.json` và `REPORT_DATA_CONFIDENCE.md`: tổng kết nguồn và chính sách diễn giải.

**Quan trọng:** một hàng xuất hiện trong CDN CSV chính thức không chứng minh hàng đó đang hoạt động trong trận hoặc hiện khả dụng cho người chơi. Pipeline không tự gán trạng thái active/inactive/removed. Muốn xác nhận cần đối chiếu fingerprint/build client hiện tại, giao diện game, ghi chú phát hành chính thức hoặc quan sát có kiểm soát trong trận.

`AttackSpeed` được đối chiếu với ghi chú Supercell ngày 28/01/2026 (Multi Archer Tower 500 → 600 ms; Revenge Tower 300 → 350 ms) và bài State of Gameplay ngày 22/05/2026 (Air Bombs/Roaster). Bằng chứng này chỉ hỗ trợ các trường hợp được đối chiếu, không tự động xác nhận tất cả trường AttackSpeed ở mọi bảng và chế độ.

Speed đạn, tốc độ di chuyển, tầm đánh, bán kính, thời gian không có hậu tố đơn vị và cách áp dụng Damage tiếp tục giữ nguyên giá trị thô cho đến khi có bằng chứng riêng. Không tự quy đổi sang tiles/second hoặc kết luận Damage là sát thương mỗi hit.

## Đối chiếu giá trị từ ghi chú cân bằng chính thức

Pipeline tạo thêm `normalized/data-confidence/official-balance-crosscheck.csv`, gồm nguồn Supercell, ngày công bố, tên cơ chế, bảng/đối tượng/cấp, trường dữ liệu, giá trị cũ/mới công bố, giá trị trích xuất và kết quả so sánh.

Đối chiếu được cấu hình theo các thay đổi chính thức ngày 28/01/2026 và 22/05/2026. Với Revenge Tower, tốc độ 350 ms chỉ được đối chiếu ở ability giai đoạn 4; các ngưỡng kích hoạt giai đoạn 3/4 được kiểm tra riêng. Với Air Bombs, tốc độ nằm trong `AirBombsEffectAbility`, được nối qua `AirBombsEffectModule`; không lấy nhầm `BB Air Bombs` của Builder Base. Roaster cũng được tách khỏi `BB Roaster`.

Kết quả khớp với giá trị mới công bố chỉ xác nhận sự tương ứng giữa snapshot CSV và bài cân bằng đã dẫn. Nó không tự chứng minh phiên bản client hiện tại còn dùng đúng cấu hình đó trong trận.
## Đối chiếu bản cập nhật Clash of Titans / Town Hall 19 (16/11/2026)

Pipeline tạo normalized/data-confidence/official-clash-of-titans-crosscheck.csv và đối chiếu cấu hình với bài phát hành Supercell ngày 16/11/2026:
https://supercell.com/en/games/clashofclans/blog/release-notes/the-clash-of-titans-update-is-rolling-out/

Nhóm kiểm tra gồm Spiky Tower, Firecracker Tower, Heroic Spell, 12 cấp Squad Barracks, thành phần 12 Squads, các giá trị cấu hình Squad abilities và 10 hàng tiến trình Smasher.

Firecracker Tower có AttackSpeed=1792 ở cả hai cấp; đây xấp xỉ 1,8 giây nếu áp dụng quy ước mili giây. DPS × AttackSpeed / 1000, lấy phần nguyên, cho 483 và 501 sát thương mỗi rocket; Hit Spell mà projectile tham chiếu có Damage 365 và 385 tương ứng với spark spray. Phép tính này là kiểm tra nhất quán, không phải trường Damage gốc.

Spiky Tower lưu 60/90 ở SpikeDamagePermilHp, tương ứng 6%/9% max HP theo hậu tố per-mille. Heroic Spell giữ nguyên các trường thô; không tự quy đổi bán kính hoặc suy ra thời lượng nếu chưa có công thức xác nhận.

**Lưu ý Smasher:** trong CSV, VisualLevel dừng ở 5 nhưng block thực thể có 10 dòng, HP tăng 1.000 và DPS tăng 50 mỗi dòng. Pipeline lưu entity_row_ordinal riêng, không ghi đè VisualLevel hoặc tự tuyên bố ordinal là cấp độ. Ghi chú Supercell xác nhận Smasher có thể nâng tới cấp 10 tại TH19.

Đối chiếu snapshot với bài phát hành không chứng minh fingerprint này vẫn là bản client mới nhất đang cài trên thiết bị.
## So sánh hai fingerprint chính thức

Trong Run workflow có thể nhập thêm baseline_fingerprint (fingerprint cũ). Nếu có giá trị này, pipeline tải và xác minh cả hai snapshot Supercell, sau đó xuất:

- snapshot-source-file-changes.csv: CSV gốc đổi SHA-1, được thêm hoặc không còn trong snapshot mới.
- snapshot-field-changes.csv: từng trường raw thay đổi theo thực thể.
- snapshot-added-records.csv / snapshot-removed-records.csv: bản ghi xuất hiện hoặc biến mất giữa hai asset snapshot.
- snapshot-diff-summary.json và REPORT_SNAPSHOT_DIFF.md: thống kê hai bản.

Nếu không nhập baseline_fingerprint, pipeline vẫn chạy self-test của công cụ so sánh. So sánh asset không đồng nghĩa so sánh trạng thái máy chủ; một bản ghi không còn trong CDN snapshot mới không tự chứng minh entity đã bị xóa khỏi gameplay.

## Tích hợp tra cứu cơ chế trong ứng dụng COC-LIO

Ứng dụng bổ sung mục **Cơ chế** trên thanh điều hướng. Màn hình đọc dữ liệu ngoại tuyến từ `app/src/main/assets/supercell-mechanics/`, cho phép tìm theo tên nội bộ, tên bản địa hóa, GlobalID, TID, tên bảng, trường, giá trị gốc, nội dung liên kết liên bảng và giá trị suy dẫn; có bộ lọc Công trình, Quân, Anh hùng, Kỹ năng, Đạn và Thần chú. Chọn một bản ghi sẽ hiển thị các trường gốc, loại bảng, trường/cấp độ dùng trong CSV, GlobalID/TID và source_row. Với kỹ năng có tham chiếu cấp dự phòng, giao diện phân biệt rõ khớp đúng cấp và khớp bằng cấp dự phòng, kèm phương pháp ánh xạ. Nếu phần liên kết có hơn 100 dòng, giao diện ghi rõ số dòng còn lại thay vì cắt im lặng.

- Gói Android được tạo trực tiếp từ `normalized/mechanics-atlas.json` sau khi pipeline đã xác minh fingerprint và CSV SHA-1.
- Dữ liệu JSON được nén GZIP, mã hóa Base64 và chia thành các tệp asset nhỏ; màn hình ghép, giải nén và đọc trực tiếp trên thiết bị, không cần gọi API mạng.
- Mỗi gói có version và fingerprint; bộ đóng gói kiểm tra hai giá trị này phải khớp manifest chính thức, đồng thời kiểm tra tối thiểu 9.000 bản ghi và 800 cặp bảng/trường trước khi phát hành asset.
- Gói hiện tại: 19.32.5; 9.525 bản ghi; 102.640 giá trị cơ chế; 32 phần asset Base64, tổng kích thước blob 380.388 byte.
- Dữ liệu hiển thị là raw config candidate. Màn hình giữ nguyên giá trị gốc và source_row, không khẳng định mọi trường đang hoạt động trong trận hoặc có cùng đơn vị giữa các bảng.

Thao tác **Package offline Android mechanics catalogue** trong workflow tự sinh asset và chỉ cập nhật nhánh PR sau khi các bước kiểm tra dữ liệu hoàn tất. Điều này giúp các asset trong ứng dụng luôn khớp atlas đã kiểm chứng; không tự tạo APK và không thay đổi catalog nâng cấp hiện có.
