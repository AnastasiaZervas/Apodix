"""Extraction schema shared by every pipeline strategy.

The same Pydantic model is used for three things:
1. the JSON schema handed to vLLM for guided (constrained) decoding,
2. parsing and validating model output,
3. the ground-truth format of the evaluation datasets.

Monetary values are floats at the model boundary (JSON numbers are what small
models emit most reliably); arithmetic checks round to cents in `validate.py`.
"""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Category(StrEnum):
    SUPERMARKET = "supermarket"
    PHARMACY = "pharmacy"
    FUEL = "fuel"
    RESTAURANT_CAFE = "restaurant_cafe"
    HEALTH = "health"
    UTILITIES = "utilities"
    CLOTHING = "clothing"
    ELECTRONICS = "electronics"
    TRANSPORT = "transport"
    OTHER = "other"


class PaymentMethod(StrEnum):
    CARD = "card"
    CASH = "cash"
    OTHER = "other"


class LineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="Item description exactly as printed on the receipt.")
    quantity: float | None = Field(default=None, description="Quantity or weight; null if not printed.")
    unit_price: float | None = Field(default=None, description="Price per unit in EUR; null if not printed.")
    total: float = Field(description="Line total in EUR as printed.")


class VatLine(BaseModel):
    """One row of the VAT analysis block (ΑΝΑΛΥΣΗ ΦΠΑ) printed on Greek receipts."""

    model_config = ConfigDict(extra="forbid")

    rate: float = Field(description="VAT rate in percent, e.g. 24, 13, 6.")
    net: float | None = Field(default=None, description="Net amount (ΚΑΘΑΡΗ ΑΞΙΑ) for this rate.")
    vat: float | None = Field(default=None, description="VAT amount (ΦΠΑ) for this rate.")


class ReceiptExtraction(BaseModel):
    """Structured content of one retail receipt."""

    model_config = ConfigDict(extra="forbid")

    merchant_name: str | None = Field(default=None, description="Business or brand name as printed.")
    merchant_vat_id: str | None = Field(
        default=None, description="Greek tax ID (ΑΦΜ) of the issuer: 9 digits, without the 'EL' prefix."
    )
    issue_date: date | None = Field(default=None, description="Date of issue (ISO 8601).")
    issue_time: str | None = Field(default=None, description="Time of issue as HH:MM, if printed.")
    items: list[LineItem] = Field(default_factory=list)
    vat_breakdown: list[VatLine] = Field(default_factory=list)
    net_total: float | None = Field(default=None, description="Total net amount before VAT.")
    vat_total: float | None = Field(default=None, description="Total VAT amount.")
    total: float | None = Field(default=None, description="Grand total paid (ΣΥΝΟΛΟ / ΠΛΗΡΩΤΕΟ).")
    payment_method: PaymentMethod | None = None
    category: Category | None = Field(default=None, description="Best-fitting spending category.")
    mydata_mark: str | None = Field(
        default=None, description="myDATA registration number (ΜΑΡΚ) if printed; digits only."
    )


# Fields whose correctness decides whether a receipt is usable without review.
CRITICAL_FIELDS: tuple[str, ...] = ("merchant_name", "merchant_vat_id", "issue_date", "total")


def extraction_json_schema() -> dict:
    """JSON schema used for guided decoding (vLLM `response_format`)."""
    return ReceiptExtraction.model_json_schema()
