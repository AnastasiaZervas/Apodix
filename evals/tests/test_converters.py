"""Gold-value normalisation of the public datasets. Cases are taken from the real files."""

from __future__ import annotations

from datetime import date

import pytest

from evals.datasets import cord, sroie


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("15/01/2019", date(2019, 1, 15)),
        ("08/03/18", date(2018, 3, 8)),  # day first
        ("13-01-16", date(2016, 1, 13)),
        ("27.10.2017", date(2017, 10, 27)),
        ("2018-12-25", date(2018, 12, 25)),
        ("4/22/2018", date(2018, 4, 22)),  # month first, the only valid reading
        ("25 DEC 2018", date(2018, 12, 25)),
        ("25-Dec-18", date(2018, 12, 25)),
        ("DEC 25, 2018", date(2018, 12, 25)),
        ("Date: 01/05/2016 10:21", date(2016, 5, 1)),
        ("", None),
        (None, None),
        ("31/02/2018", None),  # impossible in both readings
        ("no date", None),
    ],
)
def test_sroie_dates(raw, expected):
    assert sroie.parse_date(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [("193.00", 193.0), ("RM9.00", 9.0), ("$8.20", 8.2), ("1,234.50", 1234.5), ("", None), (None, None)],
)
def test_sroie_totals(raw, expected):
    assert sroie.parse_total(raw) == expected


def test_sroie_gold_leaves_out_what_it_cannot_parse():
    gold, meta = sroie.to_gold({"company": " OJC MARKETING ", "date": "31/02/2018", "address": "JOHOR", "total": "RM9"})
    assert gold == {"merchant_name": "OJC MARKETING", "total": 9.0}
    assert meta == {"address": "JOHOR", "raw_date": "31/02/2018"}


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("60.000", 60000),
        ("1,565,938", 1565938),
        ("156000", 156000),
        ("365000.00", 365000),
        ("123.585", 123585),
        ("1.250.000,00", 1250000),
        ("-60.000", -60000),
        ("Rp 25.000", 25000),
        ("12.5", 12.5),
        ("abc", None),
        (None, None),
        (["60.000"], None),
    ],
)
def test_cord_amounts(raw, expected):
    assert cord.parse_idr(raw) == expected


@pytest.mark.parametrize("raw, expected", [("2", 2), ("1 x", 1), ("x2", 2), ("2.00", 2), ("", None)])
def test_cord_counts(raw, expected):
    assert cord.parse_count(raw) == expected


def test_cord_gold_single_item_as_dict():
    gt = {
        "menu": {"nm": "-TICKET CP", "cnt": "2", "price": "60.000"},
        "sub_total": {"subtotal_price": "60.000", "tax_price": "5.455"},
        "total": {"total_price": "60.000", "creditcardprice": "60.000"},
    }
    gold, meta = cord.to_gold(gt)
    assert gold == {
        "total": 60000,
        "vat_total": 5455,
        "items": [{"name": "-TICKET CP", "quantity": 2, "total": 60000}],
    }
    assert meta["subtotal"] == 60000 and meta["currency"] == "IDR"


def test_cord_gold_skips_items_without_price_and_missing_total():
    gt = {
        "menu": [
            {"nm": "NASI GORENG", "cnt": "1", "unitprice": "25,000", "price": "25,000"},
            {"nm": "EXTRA SAMBAL"},  # no price: not scorable
        ],
        "total": {"cashprice": "50,000"},
    }
    gold, _ = cord.to_gold(gt)
    assert "total" not in gold
    assert gold["items"] == [{"name": "NASI GORENG", "quantity": 1, "unit_price": 25000, "total": 25000}]
