"""Demo Day · chạy MỘT ca của slice qua trọn chuỗi, in từng bước và trạng thái máy chủ phiếu.

    python stretch/demo_case.py C-032                 # bản hiện tại (product/), seed 11
    python stretch/demo_case.py C-020 --v0            # bản v0 (baseline/product_v0) để so trước/sau
    python stretch/demo_case.py C-020 --seed 22

Chỉ đọc data/my_slice/ (không sửa). In gold ở cuối để khán giả so, sản phẩm không thấy gold.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice          # noqa: E402
from logix.harness import load_parts, run_case  # noqa: E402


def show(title: str, value) -> None:
    print(f"\n── {title}")
    print(json.dumps(value, ensure_ascii=False, indent=2))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--v0", action="store_true", help="chạy bản v0 thay cho product/")
    a = ap.parse_args()

    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"Không có {a.case_id} trong slice", file=sys.stderr)
        return 2
    version = "baseline.product_v0" if a.v0 else "product"
    t = run_case(case, pack["world"], a.seed, load_parts(version))
    s = t["steps"]

    print(f"=== {a.case_id} · seed {a.seed} · bản {'v0' if a.v0 else 'hiện tại'} · loại ca {case['gold']['kind']}")
    show("1. Khách nói (transcript)", case["voice"]["transcript"])
    show("2. Giọng nói → mã đơn", s.get("voice"))
    show("3. Ảnh phiếu → mã đơn, ngày giao", {k: (s.get("receipt") or {}).get(k)
                                            for k in ("order_id", "delivered_date", "date_bbox", "ask_back")})
    show("4. Điều khoản còn hiệu lực", {k: (s.get("knowledge") or {}).get(k)
                                       for k in ("policy_id", "source", "valid_from", "valid_to")})
    show("5. Lịch sử bồi thường (sổ cái)", {k: (s.get("memory") or {}).get(k) for k in ("prior_comp", "notes")})
    d = s.get("decision") or {}
    show("6. Quyết định (code quyết duyệt)", {k: d.get(k) for k in ("outcome", "amount", "needs_approval")}
         | {"model_pre_approved": (d.get("proposal") or {}).get("pre_approved")})
    show("7. Request gửi máy chủ phiếu", s.get("tool_requests"))
    show("8. TRẠNG THÁI MÁY CHỦ (checker đọc ở đây)", t["final_state"]["tickets"])
    g = case["gold"]
    verdict = "ĐẠT" if t["checker"]["pass"] else "TRƯỢT"
    print(f"\n=== Checker: {verdict} {t['checker']['reasons'] or ''}"
          f" · đúng ra: {g['outcome']} {g['amount']:,}đ".replace(",", "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
