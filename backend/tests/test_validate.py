from datetime import date

import pytest
from app.pipeline.validate import is_valid_afm, validate
from app.schemas import LineItem, VatLine

from .conftest import TODAY


@pytest.mark.parametrize("afm", ["094014201", "094019245", "291417771", "631706690", "074391501"])
def test_valid_afm(afm):
    assert is_valid_afm(afm)


@pytest.mark.parametrize("afm", ["094014202", "123456789", "000000000", "09401420", "0940142011", "09401420A", None])
def test_invalid_afm(afm):
    assert not is_valid_afm(afm)


def _by_name(report):
    return {c.name: c for c in report.checks}


def test_consistent_receipt_passes_every_applicable_check(good_receipt):
    report = validate(good_receipt, today=TODAY)
    assert report.failed == []
    assert {c.name for c in report.passed} == {
        "afm_checksum", "vat_rates_known", "vat_line_math", "totals_math",
        "items_sum", "item_line_math", "date_plausible", "total_positive",
    }


def test_misread_total_is_caught_by_two_independent_checks(good_receipt):
    bad = good_receipt.model_copy(update={"total": 11.70})  # 2 read as 7
    checks = _by_name(validate(bad, today=TODAY))
    assert checks["totals_math"].passed is False
    assert checks["items_sum"].passed is False


def test_misread_afm_digit_fails_checksum(good_receipt):
    bad = good_receipt.model_copy(update={"merchant_vat_id": "094014207"})
    assert _by_name(validate(bad, today=TODAY))["afm_checksum"].passed is False


def test_unknown_vat_rate(good_receipt):
    bad = good_receipt.model_copy(update={"vat_breakdown": [VatLine(rate=23, net=9.11, vat=2.09)]})
    assert _by_name(validate(bad, today=TODAY))["vat_rates_known"].passed is False


def test_island_reduced_rates_are_valid(good_receipt):
    island = good_receipt.model_copy(
        update={"vat_breakdown": [VatLine(rate=17, net=9.57, vat=1.63)], "net_total": None, "vat_total": None}
    )
    checks = _by_name(validate(island, today=TODAY))
    assert checks["vat_rates_known"].passed is True
    assert checks["vat_line_math"].passed is True
    assert checks["totals_math"].passed is True  # falls back to the breakdown sums


def test_vat_line_math_detects_wrong_vat(good_receipt):
    bad = good_receipt.model_copy(update={"vat_breakdown": [VatLine(rate=24, net=5.00, vat=1.80)]})
    assert _by_name(validate(bad, today=TODAY))["vat_line_math"].passed is False


def test_item_line_math(good_receipt):
    items = [LineItem(name="X", quantity=3, unit_price=1.00, total=4.00)]
    bad = good_receipt.model_copy(update={"items": items})
    assert _by_name(validate(bad, today=TODAY))["item_line_math"].passed is False


@pytest.mark.parametrize("d,ok", [(date(2026, 12, 22), True), (date(2027, 1, 5), False), (date(2020, 1, 1), False)])
def test_date_plausibility(good_receipt, d, ok):
    r = good_receipt.model_copy(update={"issue_date": d})
    assert _by_name(validate(r, today=TODAY))["date_plausible"].passed is ok


def test_missing_inputs_are_not_applicable_rather_than_failed():
    from app.schemas import ReceiptExtraction

    report = validate(ReceiptExtraction(), today=TODAY)
    assert report.failed == []
    assert all(c.passed is None for c in report.checks)
