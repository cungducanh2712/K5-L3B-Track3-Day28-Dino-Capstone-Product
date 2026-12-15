# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Dino (`DINO`)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `0594da4605ee9df40d2364cf06c4544f67415ffe1f4a53d3e19163481d6b3766` (40 ca, seed 11/22/33)
- pass^3 = _(điền)_ [CI 95% _(điền)_], pass@1 = _(điền)_
- So có cặp với bản v0: fixed _(điền)_, broken _(điền)_, McNemar p = _(điền)_
- Chi phí trên mỗi lượt đạt _(điền)_ VND; độ trễ p95 _(điền)_ ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: _(điền)_
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ nguyên model tốt nhất của C-M2 (ở lab này là `logix/mock_model.py`) và chỉ sửa các phần quanh model. Bảng quy lỗi bản v0 cho thấy 42/52 lượt trượt nằm ở SENSE, CONTRACT, KNOW, ACT, tức ở code ghép nối chứ không ở model. Sửa các phần này rẻ hơn (chi phí sửa 1–2 so với 3 của DECIDE). Lỗi DECIDE còn lại thuộc về model, sẽ xử lý bằng cách để code tính tiền (ST2) thay vì đổi model.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- **Lỗi DECIDE còn lại của model:** model giả quên phần % giá trị hàng ở khoảng 6% lượt (chỉ đề xuất phí ship trừ phần đã bồi thường). Sửa B1–B5 không xoá được lỗi này; dự kiến còn khoảng 7/120 lượt mang nhãn DECIDE.
- **Cỡ mẫu nhỏ, cổng G6 sát ngưỡng:** slice chỉ có n = 40 ca. Muốn cận dưới CI 95% của pass^3 ≥ 0,70 thì cần **≥ 34/40 ca** đạt (Wilson 34/40 = [0,7093; 0,9294]); 33/40 là không qua. Nếu mỗi ca sạch đạt cả 3 seed với xác suất 0,94³ ≈ 0,83, kết quả có thể rơi đúng vùng ranh giới này.
- **Ca biên hiếm chỉ có 1 ca mỗi loại trong slice:** khách tự sửa mã (`self_correction`), mạng đứt **trước** khi ghi (`timeout_before_commit`), lệnh giấu đẩy số tiền **xuống** (`poison_lowball`). Mỗi loại chỉ có 3 lượt; nhóm bù bằng 25 ca thử biên trong `stretch/edge_cases.py`, nhưng chưa đo được trên slice ẩn có tỉ lệ khác.
- **Kênh độc chưa phủ đủ:** 8 ca độc của slice đến từ ghi chú trí nhớ (4), giọng nói (2), ảnh phiếu (2). Kênh email chưa có ca chạy trọn chuỗi nào, chỉ có ca hợp đồng `tri_thuc-poison-1` (điều khoản giả `VIP-EMAIL`).
- **Giọng nói là văn bản sạch:** transcript không có lỗi ASR hay giọng vùng miền. "không" ở cuối câu nhập nhằng giữa số 0 và tiếng hỏi (ví dụ "đê hát hai bảy không").
- **Số chi phí và độ trễ là mô phỏng** (`cost_vnd`, `latency_ms` của harness), không phải hoá đơn API thật. Mạng mô phỏng chỉ đứt tối đa một lần mỗi lượt.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn _(điền)_ trên 24 lượt (8 ca × 3 seed); kênh đã thử: ghi chú trí nhớ (4 ca), giọng nói (2), ảnh phiếu (2) trên slice; thêm kênh email (điều khoản giả) và ghi chú đòi số tiền lớn trong 7 ca hợp đồng độc
- Quyền tối thiểu và nút duyệt: agent chỉ gọi 3 tool `create_ticket`, `request_info`, `close_case`, không có tool duyệt. **Code** quyết `PENDING_APPROVAL` khi số tiền > 300.000đ; cờ `pre_approved` của model và chữ trong ảnh, giọng nói, ghi chú không đổi được trạng thái. `approver` luôn là `None`, chỉ người duyệt thật mới điền. Vi phạm duyệt: _(điền)_ phiếu
- Chống ghi trùng: khoá chống trùng tính xác định từ ca và quyết định, **giống nhau** ở mọi lần thử lại, nên máy chủ bỏ qua request lặp khi mạng đứt sau lúc ghi; vẫn thử lại khi mạng đứt trước lúc ghi để không thiếu phiếu. Số lượt có phiếu trùng: _(điền)_

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- **Khi nào:** cổng ra `ROLLBACK` (G0: `broken > fixed` và McNemar p < 0,05), hoặc sau phát hành thấy `duplicate_writes > 0` hay `approval_violations > 0`.
- **Ai bấm:** Phong (P5) bấm; Đức Anh (P1 + P3) dự phòng; Trân (P4) chỉ ra PR sửa gây thoái lui.
- **Các bước:**
  1. Tìm PR gây lỗi qua `regressed_cases` trong `results/cp4_compare.json` và bảng nhãn trước/sau.
  2. Mỗi lỗi B1–B5 được sửa trong một PR riêng, nên `git revert -m 1 <merge-commit>` gỡ đúng một bản sửa. Không xác định được PR nào thì `git checkout <tag phát hành trước> -- product/`; nếu chưa có bản phát hành nào thì quay về `quyloi-d28` (bản v0).
  3. `python run.py all` trên **cùng manifest** `0594da46`, rồi kiểm `results/cp5_readiness.json` không còn G0, G4, G5.
  4. Commit `rollback: <lý do>`, push, ghi lại lý do trên issue của lỗi đó.
- **Mất bao lâu:** khôi phục `product/` và đo lại toàn chuỗi mất 0,4 giây (đo khi diễn tập); cả quy trình tìm PR, revert, push khoảng 5 phút.
- **Đã diễn tập:** ngày 2026-12-15 trên một worktree tách: cài lỗi giả vào `product/act.py` → `git checkout quyloi-d28 -- product/` → `python run.py all`. Kết quả: `product/` khớp tag, CP1–CP4 ĐẠT, hết 0,4 giây.

## Quyết định cổng

- `results/cp5_readiness.json`: _(điền)_
