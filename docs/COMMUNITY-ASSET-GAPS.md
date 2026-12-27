# Báo cáo 132 mục chưa ghép được ảnh cộng đồng

Ngày cập nhật: 09/12/2026  
Nguồn đối chiếu: ID catalog cộng đồng của COC-LIO và cây ảnh ClashKingAssets revision `996a639ec887560bead815f76bc3942d1c931930`.

## Tổng quan

Có 1089/1221 bản ghi chính có đường dẫn ảnh chính xác trong ClashKingAssets. Còn 132 bản ghi chưa có đường dẫn phù hợp. Đây là trạng thái **chưa tìm được trong nguồn đã kiểm tra**, không đồng nghĩa tất cả các mục này chỉ tồn tại ở nguồn Supercell chính thức.

| Nhóm | Chưa ghép |
|---|---:|
| building_variant | 3 |
| buildings | 1 |
| decorations | 51 |
| obstacles | 3 |
| sceneries | 18 |
| skins | 56 |
| **Tổng** | **132** |

## Nhóm cần xác minh theo mức ưu tiên

### Candidate (14)

| ID | Nhóm | Tên từ catalog | Ghi chú |
|---|---|---|---|
| `52000323` | skins | Alexa Queen | TID_SEP26_QUEEN |
| `52000324` | skins | Shroud Queen | TID_COSMIC2_QUEEN |
| `52000335` | skins | Undertaker Warden | TID_SEP26_WARDEN |
| `52000336` | skins | Spider Warden | TID_COSMIC2_WARDEN |
| `52000351` | skins | KANE DUKE | TID_SEP26_DUKE |
| `52000352` | skins | Behemoth Duke | TID_COSMIC2_DUKE |
| `52000355` | skins | Uso Prince | TID_SEP26_MINION_PRINCE |
| `52000356` | skins | Nasty Prince | TID_COSMIC2_MINION_PRINCE |
| `52000368` | skins | King Rhodes | TID_SEP26_KING |
| `52000369` | skins | Savage King | TID_COSMIC2_KING |
| `52000380` | skins | Sky Champion | TID_SEP26_CHAMPION |
| `52000381` | skins | Terror Champion | TID_COSMIC2_CHAMPION |
| `60000094` | sceneries | Money in the Bank Scenery | TID_SCENERY_WWE26 |
| `60000096` | sceneries | Cosmic Portals Scenery | TID_SCENERY_COSMIC26 |

Các skin WWE/Clash-O-Ween trên có trang/ảnh riêng trong các archive cộng đồng: [The Village Vault — Hero Skins 2026](https://clashdorm.com/wiki/hero-skins/2026) và [ClashPerk — Hero Skins](https://wiki.clashperk.com/skins). Archive này xác nhận tên/thời điểm của nhóm skin tháng 9–10/2026; tuy nhiên điều khoản của Village Vault giới hạn việc sử dụng website trong phạm vi cá nhân/phi thương mại/thông tin và cấm scraping tự động khi chưa có chấp thuận. Terms cũng nói hình ảnh game thuộc Supercell. Do chưa có quyền tái sử dụng ảnh rõ ràng, các ảnh ở đó **không được chép hoặc hotlink vào runtime**. Việc một wiki hiển thị ảnh không tạo ra giấy phép sử dụng ảnh trong ứng dụng.

Hai cảnh quan candidate:
- `60000094` Money in the Bank Scenery.
- `60000096` Cosmic Portals Scenery.

Tên hai cảnh quan được liệt kê trên các trang fan/wiki và thông báo Supercell liên quan, nhưng chưa có đường dẫn ảnh cộng đồng nào trong revision ClashKingAssets đã ghim được xác nhận là ảnh đúng của từng cảnh quan. Không dùng ảnh của “Money in the Bank” decoration/obstacle hoặc “Cosmic Scenery” cũ thay thế.

### Unknown (1)

| ID | Nhóm | Tên | Xử lý |
|---|---|---|---|
| `103000033` | buildings | Hot Candle - HP | Chưa có ảnh module chính xác; không dùng ảnh cả công trình thay thế. |

### Legacy cần xác minh (114)

Các ID dưới đây được giữ nguyên để audit. Việc chúng vắng mặt trong kho ảnh đã ghim có thể do đây là đồ trang trí cũ, unused, alias khác, hoặc nguồn ảnh chưa được tìm thấy. Không tự động kết luận là “official-only”.

| ID | Nhóm | Tên |
|---|---|---|
| `8000001` | obstacles | Normal Large Stone |
| `8000015` | obstacles | 2012 Stone |
| `8000130` | obstacles | 2025 ClashaMania Tombstone |
| `18000002` | decorations | Goblin Pole |
| `18000011` | decorations | USA Flag |
| `18000012` | decorations | Canada Flag |
| `18000013` | decorations | Italia Flag |
| `18000014` | decorations | Germany Flag |
| `18000015` | decorations | Finland Flag |
| `18000016` | decorations | Spain Flag |
| `18000017` | decorations | France Flag |
| `18000018` | decorations | GBR Flag |
| `18000019` | decorations | Brazil Flag |
| `18000020` | decorations | Sweden Flag |
| `18000021` | decorations | China Flag |
| `18000022` | decorations | Norway Flag |
| `18000023` | decorations | Thailand Flag |
| `18000024` | decorations | India Flag |
| `18000025` | decorations | Australia Flag |
| `18000026` | decorations | South Korea Flag |
| `18000027` | decorations | Japan Flag |
| `18000028` | decorations | Turkey Flag |
| `18000029` | decorations | Indonesia Flag |
| `18000030` | decorations | Netherlands Flag |
| `18000031` | decorations | Philippines Flag |
| `18000032` | decorations | Singapore Flag |
| `18000034` | decorations | Russia Flag |
| `18000035` | decorations | Denmark Flag |
| `18000036` | decorations | Greece Flag |
| `18000081` | decorations | Goblin Gold Chest |
| `18000082` | decorations | Goblin Gold Cart |
| `18000083` | decorations | Placeholder Flag1 |
| `18000084` | decorations | Placeholder Flag2 |
| `18000085` | decorations | Placeholder Flag3 |
| `18000086` | decorations | Placeholder Flag4 |
| `18000087` | decorations | Placeholder Flag5 |
| `18000088` | decorations | Placeholder Flag6 |
| `18000092` | decorations | CWL hammer |
| `18000093` | decorations | CWL shield |
| `18000094` | decorations | Razer Promo Deco |
| `18000095` | decorations | Barbarian Flexing Statue 2023 |
| `18000102` | decorations | Fountain Rework |
| `18000104` | decorations | Box2 |
| `18000105` | decorations | Beet |
| `18000106` | decorations | Carrot |
| `18000107` | decorations | Corn |
| `18000108` | decorations | Fertilizer |
| `18000110` | decorations | Straw |
| `18000111` | decorations | Tomato |
| `18000112` | decorations | WheelbarrowRock |
| `18000113` | decorations | WoodPile |
| `18000142` | decorations | Unused |
| `18000146` | decorations | SC_Store_beachparasol |
| `18000149` | decorations | SC_Store_haybalechicken |
| `52000081` | skins | PetLassiDefault |
| `52000082` | skins | PetYakDefault |
| `52000083` | skins | PetEowlDefault |
| `52000084` | skins | PetUnicornDefault |
| `52000085` | skins | CapitalFlyingFortressDefault |
| `52000086` | skins | CapitalMountainGolemDefault |
| `52000107` | skins | PetFrostyDefault |
| `52000108` | skins | PetPoisonIguanaDefault |
| `52000109` | skins | PetPhoenixDefault |
| `52000110` | skins | PetDiggyDefault |
| `52000111` | skins | PetPhoenixEggDefault |
| `52000140` | skins | BuilderApprentice |
| `52000154` | skins | Warmachine002 |
| `52000157` | skins | Warmachine005 |
| `52000158` | skins | Warmachine006 |
| `52000159` | skins | Warmachine007 |
| `52000160` | skins | Warmachine008 |
| `52000161` | skins | Warmachine009 |
| `52000162` | skins | Warmachine010 |
| `52000165` | skins | BattleCopter002 |
| `52000167` | skins | BattleCopter004 |
| `52000168` | skins | BattleCopter005 |
| `52000169` | skins | BattleCopter006 |
| `52000170` | skins | BattleCopter007 |
| `52000171` | skins | BattleCopter008 |
| `52000172` | skins | BattleCopter009 |
| `52000173` | skins | BattleCopter010 |
| `52000188` | skins | PetFennecDefault |
| `52000189` | skins | RageJellyDefault |
| `52000190` | skins | BuilderApprenticeMenu |
| `52000271` | skins | LabAssistant |
| `52000272` | skins | LabAssistantMenu |
| `52000273` | skins | Alchemist |
| `52000274` | skins | AlchemistMenu |
| `52000275` | skins | PetBatDefault |
| `52000276` | skins | PetBatBubbleDefault |
| `52000277` | skins | APRIL25_TBRM |
| `52000278` | skins | APRIL25_TBRM_2 |
| `52000279` | skins | APRIL25_BLTM |
| `52000280` | skins | APRIL25_BLTM_DEF |
| `52000281` | skins | APRIL25_RRBL_DEF |
| `52000282` | skins | APRIL25_RRBL |
| `52000283` | skins | APRIL25_RRBL_Alt |
| `52000284` | skins | APRIL25_RRBL_Alt_DEF |
| `60000003` | sceneries | NPCDefault |
| `60000024` | sceneries | CapitalCore |
| `60000025` | sceneries | Capital_layout_2a |
| `60000026` | sceneries | Capital_layout_2b |
| `60000027` | sceneries | Capital_layout_2c |
| `60000028` | sceneries | CapitalCore_Raid |
| `60000029` | sceneries | Capital_layout_2d |
| `60000030` | sceneries | Capital_layout_2a_Raid |
| `60000031` | sceneries | Capital_layout_2b_Raid |
| `60000032` | sceneries | Capital_layout_2c_Raid |
| `60000033` | sceneries | Capital_layout_2d_Raid |
| `60000039` | sceneries | BBVillageBackground |
| `60000044` | sceneries | Capital_layout_2c_1 |
| `60000045` | sceneries | Capital_layout_2c_1_Raid |
| `60000050` | sceneries | NPCDefault2 |
| `60000051` | sceneries | NPCDefault3 |

### Variant ID không thuộc nhóm dataId (3)

| ID | Tên |
|---|---|
| `119000000` | Wizard Hall |
| `119000001` | Archer Hall |
| `119000002` | Barbarian Hall |

Các `variantId` trên mô tả các nhánh bên trong công trình (Wizard Hall, Archer Hall, Barbarian Hall), không phải `dataId` thông thường trong Village Export. Cần một resolver riêng và mẫu JSON có trường variant chính xác trước khi tạo ánh xạ ảnh.

## Những nguồn đã được kiểm tra

1. [ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets), revision `996a639ec887560bead815f76bc3942d1c931930`: nguồn runtime chính đã ghim; path được đối chiếu chính xác.
2. [azurlul/assets](https://github.com/azurlul/assets): bảng ID/tên CSV/JSON cho decorations, obstacles, skins, sceneries; hữu ích cho xác minh tên, không phải nguồn ảnh binary.
3. [Statscell/clash-assets](https://github.com/Statscell/clash-assets): 170 ảnh PNG, chủ yếu hình troop/model và ảnh nhà chính; phần lớn trùng nhóm đã có, không đủ bù danh mục legacy.
4. [Enjoyop2/Clash-of-Clans-data-assets](https://github.com/Enjoyop2/Clash-of-Clans-data-assets): dữ liệu game nén theo phiên bản, có script tạo output; không phải bộ ảnh đã chuẩn hóa để đưa thẳng vào app.
5. [naathael/clashofclans-assets](https://github.com/naathael/clashofclans-assets): bộ PNG tách từ game phiên bản 2024-11-25, chủ yếu sprite/texture không có sẵn ánh xạ tên đối tượng trực tiếp; không dùng để suy đoán.
6. [Enjoyop2/coc-events-assets](https://github.com/Enjoyop2/coc-events-assets): archive event theo phiên bản, gồm một số asset .sc/.ktx/.scp và ảnh quảng bá; không có ảnh đã chuẩn hóa xác nhận cho 14 candidate ở trên.
7. Các archive/wiki fan có ảnh hero skin và cảnh quan. Chỉ dùng để kiểm chứng tên/nhận diện nếu điều khoản cho phép; không đưa ảnh vào runtime khi chưa có quyền sử dụng rõ ràng.

## Quy tắc kết luận

- “Đã tìm thấy và được phép dùng”: chỉ khi có đường dẫn ổn định và quyền sử dụng/điều khoản phù hợp.
- “Có ảnh trên wiki nhưng chưa có quyền tái sử dụng”: giữ ở báo cáo, không đưa vào app.
- “Chưa tìm thấy”: tiếp tục tìm repository/game archive; không thay ảnh tương tự.
- “Chỉ nguồn Supercell”: chỉ kết luận sau khi đã dò các nguồn cộng đồng khả thi và xác định được ảnh tương ứng trong nguồn Supercell mà không có bản cộng đồng phù hợp.

**Tại thời điểm báo cáo này, chưa có bản ghi nào trong danh sách 132 được chứng minh chắc chắn là chỉ có ảnh ở nguồn Supercell chính thức.**
