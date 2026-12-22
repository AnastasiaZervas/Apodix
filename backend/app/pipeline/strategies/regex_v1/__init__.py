"""P0 baseline: Apodix v1 as it shipped. Paper detection, Sauvola scan, Tesseract ell+eng, rule parser.

Fields v1 extracts: merchant name, date, total, VAT (a single amount), line items and
payment method. It never read the ΑΦΜ, time, ΜΑΡΚ or the per-rate VAT analysis, so
those stay empty and score as misses: that is the gap v2 has to close.
"""

from __future__ import annotations

from typing import Any

from app.pipeline.ocr.tesseract import TesseractEngine
from app.pipeline.strategies.base import ExtractionResult
from app.pipeline.strategies.regex_v1 import parser
from app.pipeline.strategies.regex_v1.scan import scan
from app.schemas import LineItem, PaymentMethod, ReceiptExtraction

PAYMENT = {"card": PaymentMethod.CARD, "cash": PaymentMethod.CASH, "paypal": PaymentMethod.OTHER,
           "iris": PaymentMethod.OTHER}


def parse_text(text: str) -> ReceiptExtraction:
    """v1's rules applied to an OCR transcript (no image work): useful on its own for testing."""
    total = parser.extract_amount(text)
    items = [
        LineItem(name=i.name, quantity=i.quantity, unit_price=i.unit_price, total=i.price)
        for i in parser.extract_items(text, total)
    ]
    payment = parser.extract_payment_method(text)
    return ReceiptExtraction(
        merchant_name=parser.extract_store_name_or_generic(text),
        issue_date=parser.extract_transaction_date(text),
        total=total,
        vat_total=parser.extract_vat(text),
        items=items,
        payment_method=PAYMENT.get(payment) if payment else None,
    )


class RegexV1Strategy:
    name = "regex_v1"

    def __init__(self, ocr: TesseractEngine | None = None, use_v1_scan: bool = True):
        self.ocr = ocr or TesseractEngine()
        self.use_v1_scan = use_v1_scan

    def extract(self, image: bytes) -> ExtractionResult:
        if self.use_v1_scan:
            binary, info = scan(image)
            text = self.ocr.read_array(binary)
        else:
            info = {}
            text = self.ocr.read(image)
        return ExtractionResult(extraction=parse_text(text), ocr_text=text, usage=info)

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "source": "v1-android ReceiptParser.kt port", "v1_scan": self.use_v1_scan,
                "ocr": self.ocr.describe()}
