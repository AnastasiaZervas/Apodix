import pytest
from app.pipeline.normalize import find_amounts, fold, mask_card_numbers, normalize_vat_id, parse_amount


@pytest.mark.parametrize(
    "raw,expected",
    [("23,45", 23.45), ("23.45", 23.45), ("1.234,56", 1234.56), ("1,234.56", 1234.56),
     ("€ 7,00", 7.0), ("12", 12.0), ("-1,50", -1.5), ("", None), ("abc", None)],
)
def test_parse_amount(raw, expected):
    assert parse_amount(raw) == expected


def test_find_amounts_ignores_integers():
    text = "ΑΦΜ 094014201\nΓΑΛΑ 2 x 1,45   2,90\nΣΥΝΟΛΟ 11,20"
    assert find_amounts(text) == [1.45, 2.90, 11.20]


def test_fold_removes_accents_and_case():
    assert fold("Σύνολο") == fold("ΣΥΝΟΛΟ") == "ΣΥΝΟΛΟ"


@pytest.mark.parametrize("raw", ["ΑΦΜ: 094014201", "EL094014201", "Α.Φ.Μ. 094 014 201"])
def test_normalize_vat_id(raw):
    assert normalize_vat_id(raw) == "094014201"


def test_normalize_vat_id_rejects_wrong_length():
    assert normalize_vat_id("ΑΦΜ 12345") is None


def test_mask_card_numbers_keeps_last_four():
    masked = mask_card_numbers("VISA 4111 1111 1111 1234  ΕΓΚΡΙΣΗ 004512")
    assert "4111" not in masked
    assert masked.startswith("VISA ************1234")
    assert "004512" in masked  # short approval codes are not card numbers


def test_the_mark_after_its_label_is_not_masked_as_a_card_number():
    # As the OCR engines read it: Greek or Latin letters, with or without dots and a colon.
    for label in ("ΜΑΡΚ", "MAPK:", "Μ.Α.Ρ.Κ.:", "mark:"):
        assert mask_card_numbers(f"{label} 400084955213422") == f"{label} 400084955213422"
    assert mask_card_numbers("ΚΑΡΤΑ 400084955213422") == "ΚΑΡΤΑ ***********3422"  # no label: masked
