"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_MARKER = re.compile(r"\b(?:dh[\s-]?(?P<written>\d+)\b|đê\s+hát\b)", re.I)


def parse(transcript: str) -> dict:
    """Đọc lần nhắc mã cuối cùng, kể cả khi khách đổi cách đọc."""
    missing = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    matches = list(_MARKER.finditer(transcript))
    if not matches:
        return missing

    marker = matches[-1]
    digits = marker.group("written")
    end = marker.end()
    confidence = 0.95
    if digits is None:
        digits = ""
        confidence = 0.8
        for token in re.finditer(r"[^\s,.!?]+", transcript[marker.end():]):
            word = token.group().lower()
            if word in FILLERS:
                continue
            if not digits and re.fullmatch(r"[0-9]{3}", word):
                digits = word
            elif word in WORD2DIGIT:
                digits += WORD2DIGIT[word]
            else:
                break
            end = marker.end() + token.end()
            if len(digits) == 3:
                break

    if len(digits) != 3:
        return missing
    return {"order_id": f"DH-{digits}", "confidence": confidence,
            "evidence": transcript[marker.start():end], "ask_back": False}
