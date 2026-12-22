from app.pipeline.confidence import appears_in_text, score_fields
from app.pipeline.validate import validate

from .conftest import TODAY

OCR = """ΣΚΛΑΒΕΝΙΤΗΣ Α.Ε.Ε.
ΑΦΜ: 094014201  ΔΟΥ: ΦΑΕ ΑΘΗΝΩΝ
18/12/2026 18:42
ΓΑΛΑ ΦΡΕΣΚΟ 1L  2 x 1,45   2,90
ΨΩΜΙ ΤΟΣΤ                  2,10
ΑΠΟΡΡΥΠΑΝΤΙΚΟ              6,20
ΣΥΝΟΛΟ                    11,20
"""


def test_consistent_receipt_is_auto_approved(good_receipt):
    report = score_fields(good_receipt, validate(good_receipt, today=TODAY), ocr_text=OCR)
    assert not report.needs_review
    # Fields backed by arithmetic/checksum reach full confidence; the merchant name has
    # no validator, so it can only be corroborated by OCR and stays lower.
    assert report.fields["total"].score == 1.0
    assert report.fields["merchant_vat_id"].score == 1.0
    assert 0.75 <= report.fields["merchant_name"].score < 1.0


def test_wrong_total_goes_to_review_with_reasons(good_receipt):
    bad = good_receipt.model_copy(update={"total": 11.70})
    report = score_fields(bad, validate(bad, today=TODAY), ocr_text=OCR)
    assert report.needs_review
    assert report.review_fields == ["total"]
    reasons = " ".join(report.fields["total"].reasons)
    assert "totals_math failed" in reasons and "not found in OCR" in reasons


def test_missing_critical_field_scores_zero(good_receipt):
    r = good_receipt.model_copy(update={"merchant_vat_id": None})
    report = score_fields(r, validate(r, today=TODAY))
    assert report.fields["merchant_vat_id"].score == 0.0
    assert "merchant_vat_id" in report.review_fields


def test_second_pass_disagreement_lowers_confidence(good_receipt):
    v = validate(good_receipt, today=TODAY)
    agree = score_fields(good_receipt, v, second_pass={"total": 11.20}).fields["total"].score
    disagree = score_fields(good_receipt, v, second_pass={"total": 11.70}).fields["total"].score
    assert disagree < agree


def test_appears_in_text_variants(good_receipt):
    assert appears_in_text("issue_date", good_receipt.issue_date, OCR) is True
    assert appears_in_text("merchant_vat_id", "094014201", OCR) is True
    assert appears_in_text("merchant_name", "Σκλαβενίτης", OCR) is True
    assert appears_in_text("total", 11.2, OCR) is True
    assert appears_in_text("total", 12.2, OCR) is False


def test_vat_id_digits_are_not_glued_across_lines():
    text = "ΤΗΛ 0940\n14201 ΤΕΜ"
    assert appears_in_text("merchant_vat_id", "094014201", text) is False
