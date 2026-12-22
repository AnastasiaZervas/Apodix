from datetime import date

import pytest
from app.schemas import LineItem, ReceiptExtraction, VatLine


@pytest.fixture
def good_receipt() -> ReceiptExtraction:
    """A consistent supermarket receipt: items, VAT lines and totals all agree."""
    return ReceiptExtraction(
        merchant_name="ΣΚΛΑΒΕΝΙΤΗΣ",
        merchant_vat_id="094014201",
        issue_date=date(2026, 12, 18),
        issue_time="18:42",
        items=[
            LineItem(name="ΓΑΛΑ ΦΡΕΣΚΟ 1L", quantity=2, unit_price=1.45, total=2.90),
            LineItem(name="ΨΩΜΙ ΤΟΣΤ", quantity=1, unit_price=2.10, total=2.10),
            LineItem(name="ΑΠΟΡΡΥΠΑΝΤΙΚΟ", quantity=1, unit_price=6.20, total=6.20),
        ],
        vat_breakdown=[
            VatLine(rate=13, net=4.42, vat=0.58),
            VatLine(rate=24, net=5.00, vat=1.20),
        ],
        net_total=9.42,
        vat_total=1.78,
        total=11.20,
        payment_method="card",
        category="supermarket",
    )


TODAY = date(2026, 12, 21)
