"""Deterministic checks on an extraction, based on Greek fiscal rules and arithmetic.

A model can be confidently wrong; these checks cannot be talked out of the truth.
Each check reports which fields it vouches for, so confidence can be assigned per field.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from app.schemas import ReceiptExtraction

# Standard (24/13/6) and reduced island rates (17/9/4), plus 0 for exempt lines.
GREEK_VAT_RATES: frozenset[float] = frozenset({24.0, 13.0, 6.0, 17.0, 9.0, 4.0, 0.0})

# Rounding on receipts is per line, so allow a few cents of drift on sums.
CENT_TOLERANCE = 0.02


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool | None  # None = not applicable (inputs missing)
    fields: tuple[str, ...]
    detail: str = ""


@dataclass
class ValidationReport:
    checks: list[Check] = field(default_factory=list)

    @property
    def failed(self) -> list[Check]:
        return [c for c in self.checks if c.passed is False]

    @property
    def passed(self) -> list[Check]:
        return [c for c in self.checks if c.passed is True]

    def for_field(self, name: str) -> list[Check]:
        return [c for c in self.checks if name in c.fields and c.passed is not None]


def is_valid_afm(afm: str | None) -> bool:
    """Greek ΑΦΜ checksum (mod 11 over powers of two).

    For digits d0..d8: sum(d_i * 2^(8-i)) for i in 0..7, mod 11, mod 10 must equal d8.
    """
    if afm is None or len(afm) != 9 or not afm.isdigit() or afm == "000000000":
        return False
    digits = [int(c) for c in afm]
    total = sum(d * 2 ** (8 - i) for i, d in enumerate(digits[:8]))
    return (total % 11) % 10 == digits[8]


def _close(a: float, b: float, tol: float = CENT_TOLERANCE) -> bool:
    return abs(round(a - b, 2)) <= tol


def check_afm(r: ReceiptExtraction) -> Check:
    if r.merchant_vat_id is None:
        return Check("afm_checksum", None, ("merchant_vat_id",), "no ΑΦΜ extracted")
    ok = is_valid_afm(r.merchant_vat_id)
    return Check("afm_checksum", ok, ("merchant_vat_id",), "" if ok else f"invalid ΑΦΜ {r.merchant_vat_id}")


def check_vat_rates(r: ReceiptExtraction) -> Check:
    if not r.vat_breakdown:
        return Check("vat_rates_known", None, ("vat_breakdown",))
    bad = [v.rate for v in r.vat_breakdown if v.rate not in GREEK_VAT_RATES]
    return Check("vat_rates_known", not bad, ("vat_breakdown",), f"unknown rates {bad}" if bad else "")


def check_vat_lines(r: ReceiptExtraction) -> Check:
    """net * rate ≈ vat for every VAT line that has both amounts."""
    lines = [v for v in r.vat_breakdown if v.net is not None and v.vat is not None]
    if not lines:
        return Check("vat_line_math", None, ("vat_breakdown",))
    bad = [v for v in lines if not _close(v.net * v.rate / 100, v.vat, tol=max(CENT_TOLERANCE, 0.005 * v.vat))]
    detail = "; ".join(f"{v.rate}%: {v.net}×{v.rate}% ≠ {v.vat}" for v in bad)
    return Check("vat_line_math", not bad, ("vat_breakdown", "vat_total"), detail)


def check_totals(r: ReceiptExtraction) -> Check:
    """net_total + vat_total ≈ total, falling back to the VAT breakdown sums."""
    if r.total is None:
        return Check("totals_math", None, ("total",))
    net = r.net_total
    vat = r.vat_total
    if net is None and r.vat_breakdown and all(v.net is not None for v in r.vat_breakdown):
        net = sum(v.net for v in r.vat_breakdown)  # type: ignore[misc]
    if vat is None and r.vat_breakdown and all(v.vat is not None for v in r.vat_breakdown):
        vat = sum(v.vat for v in r.vat_breakdown)  # type: ignore[misc]
    if net is None or vat is None:
        return Check("totals_math", None, ("total", "net_total", "vat_total"))
    ok = _close(net + vat, r.total)
    return Check(
        "totals_math", ok, ("total", "net_total", "vat_total"),
        "" if ok else f"net {net:.2f} + vat {vat:.2f} ≠ total {r.total:.2f}",
    )


def check_items_sum(r: ReceiptExtraction) -> Check:
    """Sum of line totals ≈ grand total (discount lines are negative items)."""
    if r.total is None or not r.items:
        return Check("items_sum", None, ("items", "total"))
    s = round(sum(i.total for i in r.items), 2)
    ok = _close(s, r.total, tol=max(CENT_TOLERANCE, 0.01 * len(r.items)))
    return Check("items_sum", ok, ("items", "total"), "" if ok else f"items sum {s:.2f} ≠ total {r.total:.2f}")


def check_item_lines(r: ReceiptExtraction) -> Check:
    """quantity × unit_price ≈ line total, where both are printed."""
    lines = [i for i in r.items if i.quantity is not None and i.unit_price is not None]
    if not lines:
        return Check("item_line_math", None, ("items",))
    bad = [i.name for i in lines if not _close(i.quantity * i.unit_price, i.total, tol=0.02)]  # type: ignore[operator]
    return Check("item_line_math", not bad, ("items",), f"mismatch on {bad}" if bad else "")


def check_date(r: ReceiptExtraction, today: date | None = None) -> Check:
    if r.issue_date is None:
        return Check("date_plausible", None, ("issue_date",))
    today = today or date.today()
    ok = today - timedelta(days=2 * 366) <= r.issue_date <= today + timedelta(days=1)
    return Check("date_plausible", ok, ("issue_date",), "" if ok else f"date {r.issue_date} out of range")


def check_total_positive(r: ReceiptExtraction) -> Check:
    if r.total is None:
        return Check("total_positive", None, ("total",))
    ok = 0 < r.total < 100_000
    return Check("total_positive", ok, ("total",), "" if ok else f"implausible total {r.total}")


def validate(r: ReceiptExtraction, today: date | None = None, *, check_date_range: bool = True) -> ValidationReport:
    """All checks. `check_date_range=False` skips the "issued in the last two years" check, for
    evaluation datasets whose receipts are older than that (SROIE, CORD)."""
    checks = [
        check_afm(r),
        check_vat_rates(r),
        check_vat_lines(r),
        check_totals(r),
        check_items_sum(r),
        check_item_lines(r),
        check_total_positive(r),
    ]
    if check_date_range:
        checks.insert(6, check_date(r, today))
    return ValidationReport(checks=checks)
