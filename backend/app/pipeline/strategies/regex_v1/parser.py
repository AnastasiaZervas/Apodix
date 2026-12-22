"""Apodix v1 receipt parser, ported from ocr/ReceiptParser.kt.

Function names, keyword lists and regular expressions follow the Kotlin source so
the two can be read side by side. Deviations, all minor:
* `extract_transaction_date` returns a `date`; an impossible day (31/02) yields
  None, where Java's lenient Calendar would roll it into March.
* Category detection (brand category / ReceiptCategory.classify) is not ported:
  v1 categories do not map onto the v2 ones and the field is not scored.

v1 quirks reproduced on purpose (this is a baseline of what v1 did, not a fixed v1):
* Latin keywords ("TEL", "VAT", "FAX", ...) are compared against text whose Latin
  look-alike letters were already folded to Greek, so they never match.
* An item whose price equals the total is dropped as "the total line", so a
  one-item receipt has no items.
* The brand list includes generic shop words ("ΤΑΒΕΡΝΑ" -> "Ταβέρνα"), which then
  replace the real merchant name.
* When no total keyword survives OCR, the largest amount on the receipt is taken,
  which is often the cash handed over rather than the total.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from app.pipeline.strategies.regex_v1.brands import BRANDS, STORE_MAP


@dataclass(frozen=True)
class ReceiptItem:
    name: str
    price: float  # line total
    quantity: float = 1.0
    unit_price: float | None = None


# ── Text normalisation ──────────────────────────────────────────────────────

_ACCENTS = str.maketrans("ΆΈΉΊΌΎΏΪΫ", "ΑΕΗΙΟΥΩΙΥ")
_LATIN_TO_GREEK = str.maketrans("ABEHIKMNOPTXY", "ΑΒΕΗΙΚΜΝΟΡΤΧΥ")


def remove_greek_accents(text: str) -> str:
    """Uppercase, strip Greek accents, fold Latin look-alikes to Greek (for matching)."""
    return text.upper().translate(_ACCENTS).translate(_LATIN_TO_GREEK)


def strip_greek_accents(text: str) -> str:
    return text.translate(_ACCENTS)


def _brand_normalize(text: str) -> str:
    """GreekBrandDatabase.normalize: like remove_greek_accents, plus Z and whitespace collapsing."""
    return re.sub(r"\s+", " ", text.upper()).translate(_ACCENTS).translate(_LATIN_TO_GREEK).replace("Z", "Ζ")


# ── Amounts ─────────────────────────────────────────────────────────────────

AMOUNT_KEYWORDS = [
    "ΣΥΝΟΛΟ", "TOTAL", "ΠΛΗΡΩΤΕΟ", "ΕΞΟΦΛΗΣΗ", "ΣΥΝΟΛΟ EUR",
    "ΣΥΝ EUR", "CASH", "ΣΥΝΟΛΙΚΟ", "ΚΑΘΑΡΟ", "ΕΞΟΦΛΗΘΗΚΕ",
    "AMOUNT", "TOTAL DUE", "GRAND TOTAL", "ΥΠΟΛΟΙΠΟ",
    "ΠΛΗΡΩΘΗΚΕ", "ΑΞΙΑ", "ΠΟΣΟ", "AMOUNT DUE",
]
_AMOUNT_KEYWORDS_N = [remove_greek_accents(k) for k in AMOUNT_KEYWORDS]
_DECIMAL = re.compile(r"(\d{1,4})\s*[.,]\s*(\d{2})(?!\d)")
_DATE_IN_LINE = re.compile(r"\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b")
_PRICE_BLOCKERS = ("ΤΗΛ", "TEL", "PHONE", "ΑΦΜ", "VAT", "ΓΕΜΗ", "FAX", "ΤΚ", "ZIP")


def pre_clean_text(text: str) -> str:
    text = re.sub(r"(\d)\s*([.,])\s*(\d)", r"\1\2\3", text)
    for a, b in (("ΣΥΝ0Λ0", "ΣΥΝΟΛΟ"), ("ΣΥΝOΛO", "ΣΥΝΟΛΟ"), ("ΣYΝOΛΟ", "ΣΥΝΟΛΟ"), ("ΣYΝ0Λ0", "ΣΥΝΟΛΟ")):
        text = text.replace(a, b)
    text = re.sub(r"ΣΥ[ΝΜΗ][ΟΑ0][ΛΔ][ΟΑ0]", "ΣΥΝΟΛΟ", text)
    for a, b in (("T0TAL", "TOTAL"), ("TOT4L", "TOTAL"), ("Φ.Π.Α.", "ΦΠΑ"), ("Α.Φ.Μ.", "ΑΦΜ")):
        text = text.replace(a, b)
    return text


def _has_amount_keyword(line_n: str) -> bool:
    return any(k in line_n for k in _AMOUNT_KEYWORDS_N)


def is_valid_price(value: float, line: str, start: int, end: int) -> bool:
    for dm in _DATE_IN_LINE.finditer(line):
        if start >= dm.start() and end <= dm.end():
            return False
    upper = remove_greek_accents(line)
    # The Latin keywords are compared as written, against a line whose Latin look-alikes
    # were already folded to Greek, so in v1 "TEL", "PHONE", "VAT", "FAX" and "ZIP" can never
    # match. Kept as is: this baseline measures what v1 actually did.
    if not _has_amount_keyword(upper) and any(t in upper for t in _PRICE_BLOCKERS):
        return False
    digits = "".join(c for c in line if c.isdigit())
    if len(digits) >= 9 and digits.startswith(("210", "211", "2310", "69")):
        return False
    return True


def _decimals(line: str) -> list[tuple[float, int, int]]:
    return [(float(f"{m.group(1)}.{m.group(2)}"), m.start(), m.end()) for m in _DECIMAL.finditer(line)]


def extract_amount(ocr_text: str) -> float | None:
    lines = pre_clean_text(ocr_text).split("\n")
    keyword_amounts: list[float] = []
    for idx, line in enumerate(lines):
        if _has_amount_keyword(remove_greek_accents(line)):
            found = False
            for value, s, e in _decimals(line):
                if is_valid_price(value, line, s, e):
                    keyword_amounts.append(value)
                    found = True
            if not found and idx + 1 < len(lines):  # amount printed on the line under "ΣΥΝΟΛΟ"
                nxt = lines[idx + 1]
                keyword_amounts += [v for v, s, e in _decimals(nxt) if is_valid_price(v, nxt, s, e)]
    if keyword_amounts:
        return max(keyword_amounts)
    highest = None
    for line in lines:
        for value, s, e in _decimals(line):
            if value < 9999.0 and is_valid_price(value, line, s, e) and (highest is None or value > highest):
                highest = value
    return highest


# ── Merchant ────────────────────────────────────────────────────────────────

_BRANDS_N = sorted(((_brand_normalize(k), v) for k, v in BRANDS), key=lambda kv: -len(kv[0]))  # stable


def _brand_matches(haystack: str, needle: str) -> bool:
    if len(needle) >= 5:
        return needle in haystack
    start = 0
    while (idx := haystack.find(needle, start)) >= 0:
        before = haystack[idx - 1] if idx > 0 else " "
        after = haystack[idx + len(needle)] if idx + len(needle) < len(haystack) else " "
        if not before.isalnum() and not after.isalnum():
            return True
        start = idx + 1
    return False


def match_brand(ocr_text: str) -> str | None:
    hay = _brand_normalize(ocr_text)
    for key, display in _BRANDS_N:
        if len(key) >= 2 and _brand_matches(hay, key):
            return display
    return None


def extract_store_name(ocr_text: str) -> str | None:
    if brand := match_brand(ocr_text):
        return brand
    clean = remove_greek_accents(ocr_text)
    for key, value in STORE_MAP:
        if remove_greek_accents(key) in clean:
            return value
    return None


HEADER_NOISE = [
    "ΑΦΜ", "Α.Φ.Μ", "ΔΟΥ", "Δ.Ο.Υ", "ΤΗΛ", "TEL", "FAX", "ΓΕΜΗ", "GEMI", "ΤΚ", "Τ.Κ",
    "ΟΔΟΣ", "ΛΕΩΦ", "ΛΕΩΦΟΡΟΣ", "ΠΛΑΤΕΙΑ", "ΑΡΙΘ", "EMAIL", "E-MAIL", "WWW", "HTTP", "@",
    "ΑΠΟΔΕΙΞΗ", "ΤΙΜΟΛΟΓΙΟ", "ΛΙΑΝΙΚΗΣ", "ΠΑΡΑΣΤΑΤΙΚ", "ΣΤΟΙΧΕΙΑ", "ΦΟΡΟΛΟΓΙΚ",
    "ΗΜΕΡΟΜΗΝΙΑ", "ΩΡΑ", "ΑΡ.", "ΚΩΔΙΚΟΣ", "ΠΕΛΑΤ", "ΥΠΟΚΑΤΑΣΤΗΜΑ", "ΑΕ", "ΕΠΕ", "ΙΚΕ", "ΟΕ",
]
_HEADER_NOISE_N = [remove_greek_accents(k) for k in HEADER_NOISE]


def extract_generic_merchant_name(ocr_text: str) -> str | None:
    lines = [ln.strip() for ln in ocr_text.split("\n") if ln.strip()]
    for line in lines[:7]:
        upper = remove_greek_accents(line)
        if any(k in upper for k in _HEADER_NOISE_N):
            continue
        letters = sum(c.isalpha() for c in line)
        digits = sum(c.isdigit() for c in line)
        if letters < 3 or digits > 2 or not 3 <= len(line) <= 34 or letters / len(line) < 0.6:
            continue
        return clean_item_name(line)
    return None


def extract_store_name_or_generic(ocr_text: str) -> str | None:
    return extract_store_name(ocr_text) or extract_generic_merchant_name(ocr_text)


# ── Payment, date, VAT ──────────────────────────────────────────────────────

def extract_payment_method(ocr_text: str) -> str | None:
    """'card', 'cash', 'paypal', 'iris' or None (v1 returned display strings such as 'Κάρτα Visa')."""
    t = ocr_text.upper()
    tg = strip_greek_accents(t)
    card_type = ("DEBIT" in t or "ΧΡΕΩΣΤ" in tg) or (
        "CREDIT" in t or "ΠΙΣΤΩΤ" in tg or "ΠΙΣΤ.ΚΑΡΤΑ" in tg or "ΠΙΣΤ ΚΑΡΤΑ" in tg)
    brand = any(b in t for b in ("VISA", "MASTERCARD", "MASTER ", "MAESTRO", "AMEX", "AMERICAN EXPRESS", "DINERS"))
    if brand or card_type or "ΚΑΡΤΑ" in tg or " CARD" in t or "POS " in t or "Π.Ο.Σ" in t:
        return "card"
    if "ΜΕΤΡΗΤ" in tg or "CASH" in t:
        return "cash"
    if "PAYPAL" in t:
        return "paypal"
    if "IRIS" in t or "ΑΜΕΣΕΣ ΠΛΗΡΩΜΕΣ" in tg:
        return "iris"
    return None


GREEK_MONTHS = ["ΙΑΝ", "ΦΕΒ", "ΜΑΡ", "ΑΠΡ", "ΜΑΙ", "ΙΟΥΝ", "ΙΟΥΛ", "ΑΥΓ", "ΣΕΠ", "ΟΚΤ", "ΝΟΕ", "ΔΕΚ"]
_NUMERIC_DATE = re.compile(r"(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})")
_MONTH_NAME_DATE = re.compile(r"(\d{1,2})\s*([Α-Ω]{3,4})\.?\s*(\d{4})")


def _make_date(y: int, m: int, d: int) -> date | None:
    try:
        return date(y, m, d)
    except ValueError:
        return None


def extract_transaction_date(ocr_text: str) -> date | None:
    clean = remove_greek_accents(ocr_text)
    if m := _MONTH_NAME_DATE.search(clean):
        month = next((i for i, k in enumerate(GREEK_MONTHS) if m.group(2).startswith(k)), None)
        if month is not None:
            return _make_date(int(m.group(3)), month + 1, int(m.group(1)))
    if m := _NUMERIC_DATE.search(ocr_text):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if y < 100:
            y += 2000
        if 1 <= d <= 31 and 1 <= mo <= 12:
            return _make_date(y, mo, d)
    return None


def extract_vat(ocr_text: str) -> float | None:
    for line in pre_clean_text(ocr_text).split("\n"):
        upper = remove_greek_accents(line)
        if "ΦΠΑ" in upper or "VAT" in upper:  # "VAT" never matches a folded line (as in v1)
            values = [v for v, _, _ in _decimals(line) if v < 1000.0]
            if values:
                return max(values)
    return None


# ── Items ───────────────────────────────────────────────────────────────────

NON_ITEM_KEYWORDS = [
    "ΣΥΝΟΛΟ", "TOTAL", "ΣΥΝ.", "ΥΠΟΣΥΝΟΛΟ", "ΦΠΑ", "VAT", "Φ.Π.Α",
    "ΑΛΛΑΓΗ", "CHANGE", "ΡΕΣΤΑ", "ΜΕΤΡΗΤΑ", "CASH", "ΚΑΡΤΑ", "CARD",
    "ΕΞΟΦΛΗΣΗ", "ΑΦΜ", "ΔΟΣΕΙΣ", "ΑΠΟΔΕΙΞΗ", "ΤΗΛ", "TEL", "FAX",
    "ΓΕΜΗ", "GEMI", "ΕΚΠΤΩΣΗ", "DISCOUNT", "LOYALTY", "BONUS", "ΠΟΝΤΟΙ",
    "ΕΥΧΑΡΙΣΤΟΥΜΕ", "ΔΙΕΥΘΥΝΣΗ", "ΥΠΟΛΟΙΠΟ", "ΣΥΝΑΛΛΑΓΗ", "ΠΛΗΡΩΤΕΟ",
    "ΠΛΗΡΩΜΗ", "ΕΙΔΗ", "ΤΕΜΑΧΙΑ", "ΤΕΜ.", "POS", "AUTH", "RRN", "MID",
    "TID", "ΕΓΚΡΙΣΗ", "ΑΡΙΘΜΟΣ", "ΗΜΕΡ", "ΩΡΑ", "ΧΕΙΡ", "ΤΑΜΕΙΟ",
    "MASTERCARD", "VISA", "ΦΟΡΟΛΟΓΙΚΗ", "ΣΗΜΑΝΣΗ", "ΑΞΙΑ", "ΚΑΘΑΡΗ",
    "ΕΥΡΩ", "EURO", "PURCHASE", "ΠΩΛΗΣΗ", "CONTACTLESS", "DEBIT", "CREDIT",
    "ΔΙΑΦΟΡΑ", "ΔΙΕΥΘΥΝΣ", "ΠΕΛΑΤ", "ΠΑΡΑΣΤΑΤΙΚ", "ΠΑΡΑΛΗ", "ΠΑΡΑΔΟΣ",
    "ΣΤΟΙΧΕΙΑ", "ΠΕΡΙΟΧΗ", "ΚΩΔΙΚΟΣ", "ΓΕΝΙΚΑ ΣΥΝΟΛΑ", "ΕΠΑΓΓΕΛΜΑ", "ΔΟΥ",
    "ΠΙΣΤ.ΚΑΡΤΑ", "ΤΥΠΠΛΗΡ", "ΤΡΟΠΟΣ ΠΛΗΡ", "ΕΚΠΤΩΣΗ ΜΟΝ",
]
_NON_ITEM_N = [remove_greek_accents(k) for k in NON_ITEM_KEYWORDS]
_ITEM_PRICE = re.compile(r"(\d{1,4})[.,](\d{2})\s*(?:€|EUR)?\s*[ΑΒΓΔA-D*]?\s*$")
_QTY_TIMES = re.compile(r"(\d{1,3}(?:[.,]\d{1,3})?)\s*[xX×]\s*(\d{1,4})[.,](\d{2})")
_VAT_RATE = re.compile(r"\b\d{1,2}[.,]00\s*%")
_DEC_ANYWHERE = re.compile(r"(\d{1,4})[.,](\d{2})(?!\d)")


def clean_item_name(raw: str) -> str:
    s = re.sub(r"^[\d\s*#.\-/]+", "", raw)
    s = re.sub(r"\s+\d+([.,]\d+)?\s*(ΚΓ|KG|ΓΡ|GR|ML|ΜΛ|LT|ΛΙΤ|L)\.?$", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s{2,}", " ", s).strip().strip("-.*,:")
    return " ".join(w[0].upper() + w[1:].lower() if len(w) > 1 else w for w in s.split(" ")).strip()


def is_plausible_product_name(name: str) -> bool:
    if len(name) < 3:
        return False
    letters = sum(c.isalpha() for c in name)
    return letters >= 3 and letters / len(name) >= 0.5


def _extract_invoice_items(lines: list[str], total_amount: float | None) -> list[ReceiptItem]:
    items: list[ReceiptItem] = []
    for line in lines:
        if not _VAT_RATE.search(line):
            continue
        decs = list(_DEC_ANYWHERE.finditer(line))
        if not decs:
            continue
        total = float(f"{decs[-1].group(1)}.{decs[-1].group(2)}")
        if total <= 0.0 or total >= 5000.0:
            continue
        if total_amount is not None and abs(total - total_amount) < 0.005:
            continue
        first_digit = next((i for i, c in enumerate(line) if c.isdigit()), -1)
        name = clean_item_name(line[:first_digit] if first_digit > 0 else "")
        if not is_plausible_product_name(name):
            name = f"Είδος {len(items) + 1}"
        items.append(ReceiptItem(name=name, price=total, quantity=1.0, unit_price=total))
    return items


def extract_items(ocr_text: str, total_amount: float | None = None) -> list[ReceiptItem]:
    cleaned = pre_clean_text(ocr_text)
    lines = [ln.strip() for ln in cleaned.split("\n")]
    if len(_VAT_RATE.findall(cleaned)) >= 2:
        return _extract_invoice_items(lines, total_amount)

    items: list[ReceiptItem] = []
    for i, line in enumerate(lines):
        if not line:
            continue
        if any(k in remove_greek_accents(line) for k in _NON_ITEM_N):
            continue
        pm = _ITEM_PRICE.search(line)
        if pm is None:
            continue
        price = float(f"{pm.group(1)}.{pm.group(2)}")
        if price <= 0.0 or price >= 2000.0:
            continue
        if total_amount is not None and abs(price - total_amount) < 0.005:
            continue
        name = line[: pm.start()].strip()
        quantity, unit = 1.0, price
        on_line = _QTY_TIMES.search(line)
        above = _QTY_TIMES.search(lines[i - 1]) if i > 0 else None
        qm = on_line or above
        if qm is not None:
            q = float(qm.group(1).replace(",", "."))
            u = float(f"{qm.group(2)}.{qm.group(3)}")
            if q > 0 and u > 0:
                quantity, unit = q, u
            if on_line is not None:
                name = name.replace(on_line.group(0), "").strip()
        name = clean_item_name(name)
        if is_plausible_product_name(name):
            items.append(ReceiptItem(name=name, price=price, quantity=quantity, unit_price=unit))
    return items
