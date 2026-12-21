"""Normalisation helpers for values that appear on Greek receipts."""

from __future__ import annotations

import re
import unicodedata

_AMOUNT_RE = re.compile(r"-?\d{1,3}(?:[.\s]\d{3})*(?:[.,]\d{1,2})|-?\d+(?:[.,]\d{1,2})?")


def strip_accents(text: str) -> str:
    """Remove Greek tonos/dialytika so 'ΣΎΝΟΛΟ' and 'ΣΥΝΟΛΟ' compare equal."""
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def fold(text: str) -> str:
    """Case- and accent-insensitive form used for matching."""
    return strip_accents(text).upper().strip()


def parse_amount(raw: str) -> float | None:
    """Parse a Greek/EU or US formatted amount: '1.234,56' -> 1234.56, '23,45' -> 23.45, '23.45' -> 23.45."""
    s = raw.strip().replace("€", "").replace("EUR", "").replace(" ", "")
    if not s:
        return None
    if "," in s and "." in s:
        # The right-most separator is the decimal one.
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return round(float(s), 2)
    except ValueError:
        return None


def find_amounts(text: str) -> list[float]:
    """All amount-looking numbers with a decimal part in a block of OCR text."""
    out: list[float] = []
    for m in _AMOUNT_RE.finditer(text):
        token = m.group(0)
        if "," not in token and "." not in token:
            continue
        value = parse_amount(token)
        if value is not None:
            out.append(value)
    return out


def normalize_vat_id(raw: str | None) -> str | None:
    """'ΑΦΜ: EL 094014201' -> '094014201'. Returns None when no 9-digit run is present."""
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 9:
        return digits
    return None


_CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")


def mask_card_numbers(text: str) -> str:
    """Mask payment card numbers (PAN) in free text, keeping only the last four digits.

    Receipts sometimes print the full or partially masked card number; raw OCR text is
    stored for audit, so PANs are masked before anything is persisted or logged.
    """

    def _mask(m: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", m.group(0))
        return "*" * (len(digits) - 4) + digits[-4:]

    return _CARD_RE.sub(_mask, text)
