"""The Python port of Apodix v1 (P0 baseline) behaves like the Kotlin original."""

from __future__ import annotations

import re
import shutil
from datetime import date
from pathlib import Path

import cv2
import numpy as np
import pytest
from app.pipeline.strategies import OCR_ENGINES, STRATEGIES
from app.pipeline.strategies.regex_v1 import parse_text, parser
from app.pipeline.strategies.regex_v1.brands import BRANDS, STORE_MAP
from app.pipeline.strategies.regex_v1.scan import clean_scan, detect_document, is_reliable, sauvola, scan
from app.schemas import PaymentMethod

V1_SRC = Path(__file__).resolve().parents[2] / "v1-android/app/src/main/java/com/apodix/scanner"
needs_tesseract = pytest.mark.skipif(shutil.which("tesseract") is None, reason="tesseract not installed")


def test_brand_lists_match_the_kotlin_sources():
    kt = (V1_SRC / "domain/model/GreekBrandDatabase.kt").read_text(encoding="utf-8")
    assert tuple(re.findall(r'"([^"]+)"\s+to\s+BrandInfo\(\s*"([^"]*)"', kt)) == BRANDS
    kt = (V1_SRC / "ocr/ReceiptParser.kt").read_text(encoding="utf-8")
    block = kt[kt.index("storeMap = linkedMapOf("):kt.index("private val amountKeywords")]
    assert tuple(re.findall(r'"([^"]+)"\s+to\s+"([^"]*)"', block)) == STORE_MAP


# ── Amount ──────────────────────────────────────────────────────────────────

def test_amount_on_keyword_line_and_largest_wins():
    text = "ΥΠΟΣΥΝΟΛΟ 10,00\nΣΥΝΟΛΟ 12,40\nΜΕΤΡΗΤΑ 20,00"
    assert parser.extract_amount(text) == 12.40  # ΥΠΟΣΥΝΟΛΟ contains ΣΥΝΟΛΟ too: largest keyword amount wins


def test_amount_on_the_line_below_the_keyword():
    assert parser.extract_amount("ΣΥΝΟΛΟ\n  7,85\nΕΥΧΑΡΙΣΤΟΥΜΕ") == 7.85


def test_ocr_confusions_in_the_keyword_are_repaired():
    assert parser.extract_amount("ΣΥΜ0Λ0  9,90\nΑΛΛΟ 99,90") == 9.90
    assert parser.extract_amount("ΣΥΝ0Λ0 1 2 , 5 0") is None or parser.extract_amount("ΣΥΝ0Λ0 12 , 50") == 12.50


def test_fallback_is_the_largest_plain_amount_but_not_phones_or_dates():
    text = "ΤΗΛ: 210 1234567,89\n12.05.2026\nΚΑΦΕΣ 3,50\nΤΥΡΙ 4,20"
    assert parser.extract_amount(text) == 4.20


def test_v1_latin_keyword_quirk_is_preserved():
    # "TEL" is compared against a line whose Latin letters were folded to Greek, so it never matches:
    # v1 accepts this phone-like decimal as a price. The port keeps the behaviour on purpose.
    assert parser.is_valid_price(12.34, "TEL 12,34", 4, 9) is True
    assert parser.is_valid_price(12.34, "ΤΗΛ 12,34", 4, 9) is False


# ── Merchant ────────────────────────────────────────────────────────────────

def test_known_brand_and_short_key_word_boundary():
    assert parser.extract_store_name("ΑΠΟΔΕΙΞΗ\nΣΚΛΑΒΕΝΙΤΗΣ Ι&Σ Α.Ε.Ε.") == "Σκλαβενίτης"
    assert parser.match_brand("ΚΑΦΕ ΑΙΓΑΙΟ") is None
    # The brand list also holds generic shop words: v1 names any taverna just "Ταβέρνα".
    assert parser.extract_store_name("ΤΑΒΕΡΝΑ ΚΥΜΑ") == "Ταβέρνα"


def test_generic_merchant_skips_header_noise():
    text = "ΑΦΜ: 094014201\nΤΗΛ: 2310 123456\nΚΑΦΕ ΑΙΓΑΙΟ\nΕΡΜΟΥ 12"
    assert parser.extract_generic_merchant_name(text) == "Καφε Αιγαιο"


def test_clean_item_name():
    assert parser.clean_item_name("0012 ΓΑΛΑ ΦΡΕΣΚΟ 1 LT") == "Γαλα Φρεσκο"
    assert parser.clean_item_name("*ΤΥΡΙ ΦΕΤΑ ") == "Τυρι Φετα"


# ── Date, payment, VAT ──────────────────────────────────────────────────────

@pytest.mark.parametrize(
    "text, expected",
    [("ΗΜ/ΝΙΑ 18/12/26 14:05", date(2026, 12, 18)), ("18-12-2026", date(2026, 12, 18)),
     ("18 ΔΕΚ 2026", date(2026, 12, 18)), ("31/02/2026", None), ("χωρίς ημερομηνία", None)],
)
def test_dates(text, expected):
    assert parser.extract_transaction_date(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [("VISA ****1234", "card"), ("Πιστ.Κάρτα", "card"), ("ΜΕΤΡΗΤΑ 20,00", "cash"),
     ("METPHTA 20,00", None), ("IRIS", "iris"), ("τίποτα", None)],
)
def test_payment(text, expected):
    assert parser.extract_payment_method(text) == expected


def test_vat_takes_the_largest_amount_on_the_first_vat_line():
    assert parser.extract_vat("ΦΠΑ 13% 1,09 2,67\nΦΠΑ 24% 9,99") == 2.67


# ── Items ───────────────────────────────────────────────────────────────────

def test_items_with_quantity_on_the_line_above():
    text = "  2 X 1,45\nΓΑΛΑ ΦΡΕΣΚΟ           2,90 Β\nΨΩΜΙ                  1,20 Β\nΣΥΝΟΛΟ 4,10"
    items = parser.extract_items(text, total_amount=4.10)
    assert [(i.name, i.price, i.quantity, i.unit_price) for i in items] == [
        ("Γαλα Φρεσκο", 2.90, 2.0, 1.45), ("Ψωμι", 1.20, 1.0, 1.20)]  # only the line directly above counts


def test_single_item_receipt_loses_its_item():
    # v1 drops any line whose price equals the total (to skip the total line), so a
    # one-item receipt has no items. A real v1 bug, reproduced on purpose.
    assert parser.extract_items("ΦΡΑΠΕ    2,50 Β\nΣΥΝΟΛΟ   2,50", total_amount=2.50) == []


def test_invoice_mode_uses_the_last_decimal_of_vat_rate_rows():
    text = "ΠΟΝΤΙΚΙ USB 1 10,00 24,00% 12,40\nΚΑΛΩΔΙΟ 1 5,00 24,00% 6,20\nΣΥΝΟΛΟ 18,60"
    assert [i.price for i in parser.extract_items(text, 18.60)] == [12.40, 6.20]


def test_parse_text_builds_a_schema_extraction():
    text = "ΚΑΦΕ ΑΙΓΑΙΟ\nΑΡ. 0001   10/03/2026 20:34\nΦΡΑΠΕ    2,50 Β\nΤΟΣΤ     3,00 Β\nΣΥΝΟΛΟ   5,50\nΜΕΤΡΗΤΑ  10,00"
    r = parse_text(text)
    assert r.merchant_name == "Καφε Αιγαιο" and r.issue_date == date(2026, 3, 10) and r.total == 5.50
    assert r.payment_method is PaymentMethod.CASH and [i.name for i in r.items] == ["Φραπε", "Τοστ"]
    assert r.merchant_vat_id is None and r.mydata_mark is None  # v1 never read these


# ── Image pipeline ──────────────────────────────────────────────────────────

def _receipt_on_table() -> np.ndarray:
    img = np.full((800, 600, 3), (60, 90, 120), np.uint8)  # brownish table
    pts = np.int32([[180, 100], [420, 110], [430, 700], [170, 690]])
    cv2.fillPoly(img, [pts], (245, 245, 245))
    for y in range(150, 650, 40):
        cv2.putText(img, "ABC 12,50", (200, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (40, 40, 40), 2)
    return img


def test_detects_paper_on_a_table():
    img = _receipt_on_table()
    pts = detect_document(img)
    assert is_reliable(pts, img.shape)
    assert np.allclose(pts[0], [175, 100], atol=15) and np.allclose(pts[2], [430, 700], atol=15)


def test_whole_frame_paper_is_not_a_reliable_detection():
    img = np.full((800, 600, 3), 245, np.uint8)
    assert not is_reliable(detect_document(img), img.shape)


def test_sauvola_and_clean_scan_produce_a_binary_image():
    binary = clean_scan(_receipt_on_table())
    assert binary.shape[1] == 1600 and set(np.unique(binary)) <= {0, 255}
    assert set(np.unique(sauvola(np.full((50, 50), 200, np.uint8), 41, 0.3))) == {255}


def test_scan_reports_detection():
    ok, jpg = cv2.imencode(".jpg", _receipt_on_table())
    binary, info = scan(jpg.tobytes())
    assert info == {"document_detected": True} and binary.dtype == np.uint8


# ── Registry and the real OCR ───────────────────────────────────────────────

def test_registered_names():
    assert {"regex_v1", "regex_v1_raw"} <= set(STRATEGIES)
    assert {"tesseract", "tesseract_line"} <= set(OCR_ENGINES)


@needs_tesseract
def test_tesseract_reads_rendered_greek():
    img = np.full((80, 700), 255, np.uint8)
    from PIL import Image, ImageDraw, ImageFont

    from evals.gr_synth.render import available_fonts

    pil = Image.fromarray(img)
    ImageDraw.Draw(pil).text((10, 15), "ΣΥΝΟΛΟ 12,50", font=ImageFont.truetype(str(available_fonts()[0]), 40), fill=0)
    text = OCR_ENGINES["tesseract_line"]().read_array(np.asarray(pil))
    assert "12,50" in text and "ΣΥΝ" in text
