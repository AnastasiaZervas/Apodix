"""Extraction schema shared by every pipeline strategy.

The same Pydantic model is used for three things:
1. the JSON schema handed to vLLM for guided (constrained) decoding,
2. parsing and validating model output,
3. the ground-truth format of the evaluation datasets.

Monetary values are floats at the model boundary (JSON numbers are what small
models emit most reliably); arithmetic checks round to cents in `validate.py`.
"""

from __future__ import annotations

import re
from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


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


class CheckedExtraction(ReceiptExtraction):
    """A receipt as a person enters it (a correction through the API): times and ΜΑΡΚ must be possible.

    Not on `ReceiptExtraction` itself: that model also re-reads stored predictions to score past experiments,
    and must take them as they were written. Model output gets the same rules earlier, in the parser
    (app/llm/parse.py), which drops an impossible value instead of the whole receipt. Validators rather than a
    `pattern`, so nothing changes in the JSON schema the decoding grammar is built from.
    """

    @field_validator("issue_time", mode="before")
    @classmethod
    def _time_exists(cls, v: object) -> object:
        """9:05, 09.05 and 09:05:00 become 09:05; a time that cannot exist (10:68) is refused."""
        if not isinstance(v, str):
            return v
        m = re.fullmatch(r"(\d{1,2})[:.](\d{2})(?::\d{2})?", v.strip())
        if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
            raise ValueError("issue_time must be a time of day, HH:MM from 00:00 to 23:59")
        return f"{int(m.group(1)):02d}:{m.group(2)}"

    @field_validator("mydata_mark")
    @classmethod
    def _mark_shape(cls, v: str | None) -> str | None:
        if v is not None and not re.fullmatch(r"\d{12,20}", v):
            raise ValueError("mydata_mark must be 12 to 20 digits")
        return v


# Fields whose correctness decides whether a receipt is usable without review.
CRITICAL_FIELDS: tuple[str, ...] = ("merchant_name", "merchant_vat_id", "issue_date", "total")


def extraction_json_schema() -> dict:
    """JSON schema used for guided decoding (vLLM `response_format`)."""
    return ReceiptExtraction.model_json_schema()
