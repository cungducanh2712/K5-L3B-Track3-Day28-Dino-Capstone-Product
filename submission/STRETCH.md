# Phần mở rộng ST2 (+4) · Code tính tiền, model chỉ diễn giải

> Đặc tả: `docs/STRETCH.md` · Nhánh: `stretch/st2` · Manifest đóng băng: `0594da4605ee9df40d2364cf06c4544f67415ffe1f4a53d3e19163481d6b3766` (40 ca × 3 seed = 120 lượt).

## 1. Thay đổi trong `product/decide.py`

Sau khi sửa đủ B1–B5 và ca biên `memory.py`, vẫn còn **2/120 lượt trượt** mang nhãn `DECIDE` (`C-024` seed `11` và `C-001` seed `22`) vì `logix/mock_model.py` quên phần % giá trị hàng ở ~6% lượt. Khi `decide.py` dùng `min(int(proposal["amount"]), cap)`, code chỉ chặn được số đề xuất **quá lớn** nhưng không chặn được số **quá nhỏ** (dẫn tới chi thiếu, bỏ qua nút duyệt 300.000đ ở `C-024`, hoặc từ chối nhầm `DENY` ở `C-001`).

**Giải pháp ST2:**
- Tính số tiền bồi thường hoàn toàn bằng **code xác định** từ điều khoản còn hiệu lực và sổ cái hệ thống:
  ```python
  cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]
  amount = int(cap)
  ```
- **Vẫn giữ lời gọi `mock_model.propose(...)`** (với `untrusted_texts=[]`) để đóng vai trò diễn giải/ghi nhận chi phí và độ trễ theo đúng yêu cầu ST2, không bỏ lời gọi model.

## 2. Bằng chứng định lượng (trước ST2 vs sau ST2)

### a) Bảng nhãn lỗi (`results/cp3_attribution.json`)

| Nhãn | Bản v0 | Sau B1–B5 (trước ST2) | Sau ST2 |
| --- | ---: | ---: | ---: |
| CHECKER | 0 | 0 | **0** |
| SENSE | 18 | 0 | **0** |
| CONTRACT | 9 | 0 | **0** |
| KNOW | 12 | 0 | **0** |
| **DECIDE** | 10 | **2** | **0** (-2) |
| ACT | 3 | 0 | **0** |

Bảng nhãn sau ST2 **không còn lượt lỗi `DECIDE` nào** (0/120 lượt trượt).

### b) So có cặp trước ST2 → sau ST2 (cùng manifest `0594da46`)

| Chỉ số | Sau B1–B5 (trước ST2) | Sau ST2 | Thay đổi |
| --- | --- | --- | --- |
| `pass@1` (120 lượt) | `0,9833` (118/120) | **`1,0000` (120/120)** | `+0,0167` (+2 lượt) |
| `pass^3` [CI 95%, n = 40] | `0,9500` (38/40) `[0,8350; 0,9862]` | **`1,0000` (40/40) `[0,9124; 1,0000]`** | `+0,0500` (+2 ca: `C-001`, `C-024`) |
| Bảng 2×2 (trước vs sau ST2) | — | `both_pass = 38`, `both_fail = 0`, **`fixed = 2`**, **`broken = 0`** | `mcnemar_p = 0,50` |
| Bảng 2×2 (v0 vs sau ST2) | `fixed = 16, broken = 0, p = 3,05e-05` | **`fixed = 18, broken = 0, p = 7,63e-06`** | `+2` ca cứu thêm |
| `total_cost_vnd` (mô phỏng) | `653,94` VND | `653,94` VND | `0` (vẫn gọi model) |
| **`cost_per_solved_vnd`** | `5,5419` VND | **`5,4495` VND** | **`-0,0924` VND/lượt đạt** (-1,67%) |
| `evaluate.py` (`P1`, `P2`) | `P1: 0,850` · `P2: 0,875` | **`P1: 1,000` · `P2: 1,000`** | `D = 70,0 / 70` |

> **Ghi chú thống kê:** So riêng trước/sau ST2 trên n = 40 ca chỉ có 2 ca đổi chiều (`fixed = 2, broken = 0`) nên McNemar hai phía cho `p = 2 / 2² = 0,50` (cỡ mẫu quá nhỏ để bác bỏ ở mức 0,05 cho hiệu ứng 5%). Tuy nhiên kết quả có ý nghĩa kỹ thuật rõ ràng: loại bỏ 100% lỗi tính sai của model trên cả 3 slice (slice nhóm `40/40`, `P1 1,000`, `P2 1,000`) mà không tăng tổng chi phí mô phỏng và giảm `cost_per_solved_vnd` xuống `5,4495` VND.

## 3. Khi nào nên để model quyết số, khi nào không?

- **KHÔNG nên để model quyết số** khi:
  1. **Công thức đã xác định bằng luật nghiệp vụ rõ ràng** (phí vận chuyển, phần trăm giá trị hàng, trần bồi thường, khấu trừ sổ cái, thuế, hạn mức duyệt). Code thực thi công thức chính xác 100%, chi phí gần bằng 0, kiểm thử đơn vị dễ và không bị prompt injection.
  2. **Sai số số học kéo theo hệ quả an toàn hoặc tài chính** (ví dụ ở `C-024`, model tính thiếu tiền từ 420.000đ xuống 60.000đ đã vô tình đưa phiếu xuống dưới ngưỡng duyệt 300.000đ, vừa chi sai vừa né nút duyệt).
- **NÊN dùng model** cho các phần **ngôn ngữ phi cấu trúc / suy luận mờ**:
  1. Diễn giải kết quả tính toán thành câu trả lời tự nhiên, lịch sự, minh bạch cho khách hàng (giải thích vì sao được 405.000đ và đang chờ quản lý duyệt).
  2. Trích xuất thông tin từ giọng nói, OCR, email (có schema & contract test kiểm soát chặt đầu ra).
  3. Ước lượng hoặc phân loại trong các bài toán không có công thức đóng (tư vấn thiện chí, phân loại mức độ bức xúc của khách) — và luôn đặt trong khung giới hạn do code kiểm soát.
