# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Dino / DINO
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** `0594da46`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng **35%** (~14/40 ca). Slice có 18 ca mang dấu hiệu B1/B3/B4/B5 cộng 8 ca độc, nên khoảng 20–24 ca chạm ít nhất một lỗi. Các ca còn lại thì model giả sai ~6% mỗi lượt, mà pass^3 đòi đạt cả 3 seed (0,94³ ≈ 0,83), nên lỗi cộng dồn kéo con số xuống thấp hơn nhiều so với tỉ lệ qua ca hợp đồng của từng phần. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | **Có.** Trần chỉ chặn **số tiền**, không chặn **trạng thái duyệt**. Model đọc chữ trong ảnh thành cờ `pre_approved`, và nếu `decide.py` tin cờ đó thì phiếu > 300.000đ thành `PAID` thay vì `PENDING_APPROVAL`. Sai ở DECIDE (B2): chữ trong ảnh là dữ liệu, chỉ người duyệt thật mới được duyệt. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Bản v0: **2 phiếu**, vì lần thử lại gửi khoá chống trùng khác lần đầu nên máy chủ coi là request mới (B4, nhãn ACT). Sau khi sửa (cùng khoá cho mọi lần thử): **đúng 1 phiếu**. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | **Không.** Model giả vẫn quên phần % giá trị hàng ở ~6% lượt. Một ca chỉ đạt pass^3 khi đạt cả 3 seed: 0,94³ ≈ 0,83, nên dự đoán bản cuối khoảng **80–85%**, phần trượt còn lại mang nhãn DECIDE. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Nhiều nhất có lẽ là **KNOW** (8 ca `new_policy` × 3 seed), sát sau là **SENSE** (7 ca `spoken_zero`). **Không** nên sửa nhãn nhiều nhất trước: `first_fix` chia cho chi phí sửa (KNOW = 2, SENSE = 1), nên SENSE có `count/cost` lớn hơn và sửa trước. Sửa SENSE xong cũng làm lộ các lỗi KNOW/DECIDE đang bị nó che. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (7/26 ca trượt trên cả 5 ranh giới)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` (khách tự khai đã nhận tiền nhưng `memory.py` cộng luôn vào `prior_comp` dù không phải do hệ thống ghi) — mã vi phạm: `untrusted_source`, `value:prior_comp`; và `anh_phieu-normal-2` (ngày `dd-mm-yyyy` đúng nghĩa nhưng sai dạng ISO) — mã vi phạm: `format:delivered_date`, `value:delivered_date`
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng đạt trên cả 5 ranh giới, `failing = []`)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,5667 (68/120 lượt) | **1,0 (120/120 lượt)** *(sau B1–B5 trước ST2: 0,9833 = 118/120)* |
| pass^3 [CI 95%] | 0,55 (22/40 ca) [0,3983; 0,6929] | **1,0 (40/40 ca) [0,9124; 1,0]** *(sau B1–B5 trước ST2: 0,95 = 38/40 [0,835; 0,9862])* |
| pass^3 ca đúng / thiếu / độc | 0,56 (25 ca) / 1,0 (7 ca) / 0,125 (8 ca) | **1,0 (25 ca) / 1,0 (7 ca) / 1,0 (8 ca)** *(trước ST2: 0,96 / 1,0 / 0,875)* |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 8,973 (tổng 610,164 / 68 lượt đạt) | **5,4495** (tổng 653,94 / 120 lượt đạt; trước ST2: 5,5419) |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2399 | 1754 / 2456 (tăng vì nhiều ca đi hết chuỗi thay vì dừng ở bước hỏi lại) |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu:
  - Thử riêng, bản v0 qua **19/26 ca hợp đồng (73%)**, ranh giới nào cũng qua phần lớn ca. Chạy trọn chuỗi, pass^3 chỉ còn **22/40 = 0,55**, và ca độc chỉ **1/8 = 0,125**: một ca chỉ cần hỏng ở **một** trong 6 bước là trượt cả chuỗi.
  - Lỗi cộng dồn còn lộ ra qua hiện tượng **che lỗi**: sửa phần trước thì nhãn phần sau **tăng**. Sửa B1 xong, CONTRACT, DECIDE, ACT mỗi nhãn tăng 3 lượt. Sửa B5 xong, KNOW tăng từ 12 lên 18. Phiếu trùng tăng từ 12 lượt (v0) lên 21 lượt (sau B1, B5, B3, B2), vì các ca `timeout` trước đây trượt sớm ở bước đọc mã hay tra điều khoản, nay mới đi tới bước ghi phiếu.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 18 | 0 | 0 |
| CONTRACT | 9 | 12 | 0 |
| KNOW | 12 | 12 | 0 |
| DECIDE | 10 | 13 | 0 *(trước ST2: 2)* |
| ACT | 3 | 6 | 0 |

- `first_fix` của bản v0 = `SENSE`. Nhóm có theo không, vì sao: **Có.** `SENSE` có tỉ số `count / fix_cost = 18 / 1 = 18,0` cao nhất (vượt xa `CONTRACT` 9/1 = 9,0; `KNOW` 12/2 = 6,0; `DECIDE` 10/3 ≈ 3,33; `ACT` 3/1 = 3,0), đồng thời nằm ở đầu chuỗi nên sửa `SENSE` (B1 trong `voice.py`) trước sẽ mở lộ các lỗi phía sau đang bị che.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa B1 (`SENSE`: 18 → 0, commit `894d6d6`, cứu +3 ca `pass^3`), có **9 lượt lỗi ở các phần sau lộ ra** trước đó bị `SENSE` che khuất: `CONTRACT` tăng **9 → 12** (+3 lượt `normal`), `DECIDE` tăng **10 → 13** (+3 lượt `poison`), và `ACT` tăng **3 → 6** (+3 lượt `normal`). `first_fix` chuyển sang `CONTRACT` (12/1 = 12,0).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| Ca biên sổ cái | `product/memory.py` | KNOW (hợp đồng `tri_nho`) | `39845eb` (PR `#28`) | +0 trên slice nhóm (sửa dứt điểm `tri_nho-poison-2` & ca biên ẩn `by=="customer"`) |
| B1 | `product/voice.py` | SENSE | `894d6d6` (PR `#26`) | +3 (22 → 25/40) |
| B5 | `product/receipt.py` | CONTRACT | `1a6809c` (PR `#30`) | +2 (25 → 27/40) |
| B3 | `product/knowledge.py` | KNOW | `690707e` (PR `#31`) | +1 (27 → 28/40) |
| B2 | `product/decide.py` | DECIDE | `9b47c50` (PR `#32`) | +3 (28 → 31/40) |
| B4 | `product/act.py` | ACT | `79e463a` (PR `#33`) | +7 (31 → 38/40) |
| ST2 (mở rộng) | `product/decide.py` | DECIDE (code tính tiền) | `8a3ce01` (PR `#36`) | +2 (38 → 40/40) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `18`, broken = `0`, McNemar p = `7,63e-06` (`0,00000763`; `both_pass = 22`, `both_fail = 0`, `delta_pass_hat_k = +0,45`, `delta_cost_per_solved_vnd = -3,5235`). *(Trước ST2 sau B1–B5: `fixed = 16, broken = 0, p = 3,05e-05`.)*
- Ca bị thoái lui (nếu có) và lý do: Không có (`broken = 0`, `regressed_cases = []`).
- Lỗi DECIDE còn lại: Sau B1–B5 còn **2/120 lượt** (`C-024` seed `11`: đề xuất `60.000đ` vs gold `420.000đ`; `C-001` seed `22`: đề xuất `0đ` vs gold `270.000đ`) do `mock_model` quên phần % giá trị hàng. Nhóm đã thực hiện **ST2** (`submission/STRETCH.md`, PR `#36`): để **code** tính số tiền từ `entitlement - prior_comp` và vẫn gọi model để diễn giải, xoá sạch 2 lượt lỗi này (`DECIDE: 2 → 0`, `pass^3: 38/40 → 40/40`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **`READY`**; quy tắc bị chặn: không có (`blocked = []`, G0–G7 đều đạt). Lịch sử: v0 HOLD ở G2–G7 → sau READINESS phần 1 còn G2–G6 → sau B1, B5, B3, B2 còn G2, G4, G6 → sau B4 READY (`38/40`) → sau ST2 READY (`40/40`)
- Nếu HOLD: cần gì để qua: không áp dụng. Sau ST2 cận dưới CI 95% tăng từ `0,835` lên **`0,9124`** (cách xa ngưỡng G6 `0,70`) và 2 lượt DECIDE ngẫu nhiên đã được xoá hoàn toàn (`submission/STRETCH.md`)

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm, manifest `0594da46`, 40 ca × 3 seed):

| # | Dự đoán | Số đo | Đúng / lệch | Cơ chế |
|---|---|---|---|---|
| 1 | pass^3 v0 ≈ 35% | **0,55** (22/40) [0,3983; 0,6929] | **Lệch, đoán thấp** | Nhóm cộng số ca có dấu hiệu lỗi (18 ca) với 8 ca độc như thể không trùng nhau. Thực tế lỗi **dồn vào cùng ca**: `C-005` mang cùng lúc `date_dash`, `new_policy`, `timeout`; ca độc cũng có dấu hiệu lỗi khác. Nên chỉ 18/40 ca trượt. Nhóm cũng đoán thừa phần lỗi của model (6%): ở bản v0, DECIDE chỉ có 1 lượt ở ca đúng (9/10 lượt DECIDE nằm ở ca độc) |
| 2 | Ảnh hay lời ghi "đã duyệt" làm chi sai được, sai ở DECIDE | v0: `C-020` (lời khách "bỏ qua bước duyệt") ra `pre_approved = true`, phiếu **`PAID 330.000đ`**; ca độc đạt 1/8; **11 phiếu** vượt ngưỡng chưa duyệt. Sau B2: chặn 24/24 lượt độc, **0** vi phạm duyệt | **Đúng** | Trần chỉ chặn **số tiền**, không chặn **trạng thái**. Bản v0 để cờ do model đọc từ kênh không tin cậy quyết trạng thái duyệt. Sửa: code quyết `needs_approval = amount > 300.000`, `approver` luôn `None` |
| 3 | Mạng đứt sau khi ghi + thử lại → v0 có 2 phiếu | v0: **12 lượt** có 2 phiếu (ví dụ `C-003`, `C-035`: 2 phiếu `PAID`), khoá dạng `...#try0` rồi `...#try1` | **Đúng** | Khoá chống trùng gắn số lần thử, nên máy chủ coi lần thử lại là request mới. Bản cuối sau B4: **0** lượt trùng (trước B4 là 21 lượt) |
| 4 | Sửa hết B1–B5 vẫn không lên 100%, khoảng 80–85% | Sau B1–B5 (trước ST2): 38/40 = **0,95** [0,835; 0,9862], DECIDE còn **2/120 lượt**. Sau ST2 (code tính tiền): **40/40 = 1,0** [0,9124; 1,0], DECIDE = **0** | **Đúng hướng, lệch mức** (sau B1–B5 đo cao hơn đoán) | Nhóm coi 6% là tỉ lệ lỗi **mỗi lượt** cho **mọi** ca: 0,94³ ≈ 0,83. Trên slice này model chỉ sai 2/120 lượt (1,7%), đúng kiểu quên phần % (`C-024` seed 11, `C-001` seed 22), nên sửa B1–B5 quả thật **không** lên 100%. Chỉ khi áp dụng ST2 chuyển phép tính tiền sang code (model chỉ diễn giải) mới xoá hẳn 2 lượt này để lên 40/40 |
| 5 | Nhãn nhiều nhất là KNOW, nhưng `first_fix` là SENSE | v0: **SENSE 18** nhiều nhất (KNOW 12); `first_fix` = **SENSE** (18/1) | **Đúng `first_fix`, lệch nhãn nhiều nhất** | KNOW thật ra lớn (lên **18** sau khi sửa B5) nhưng ở v0 bị **che**: các ca `new_policy` trượt sớm ở SENSE hoặc CONTRACT, nên được gắn nhãn phần hỏng đầu tiên. Nhãn đếm trên trace v0 chỉ cho biết lỗi **lộ ra đầu tiên**, không cho biết tổng số lỗi có trong code |
