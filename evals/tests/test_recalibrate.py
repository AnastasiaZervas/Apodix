"""The re-scoring of stored runs: the old rules trust the model's own transcript, the new ones do not."""

from __future__ import annotations

from evals.recalibrate import confidence

TEXT = "CAFE BAR AIANI\nΑΦΜ 094014201\n18/12/2026 18:42\nΚΑΦΕΣ 2,50\nΣΥΝΟΛΟ 2,50\n"
PRED = {"sample_id": "r0", "text": TEXT, "extraction": {
    "merchant_name": "CAFE BAR AIANI", "merchant_vat_id": "094014201", "issue_date": "2026-12-18",
    "total": 2.5, "items": [{"name": "ΚΑΦΕΣ", "quantity": 1, "unit_price": 2.5, "total": 2.5}]}}


def test_the_old_rules_approved_a_name_copied_from_the_models_input():
    assert confidence(PRED, "2026-12-24", before=True)["merchant_name"] >= 0.75
    assert confidence(PRED, "2026-12-24", before=False)["merchant_name"] < 0.75


def test_an_independent_transcript_still_confirms_the_name():
    p3 = {**PRED, "evidence_text": TEXT}
    assert confidence(p3, "2026-12-24", before=False)["merchant_name"] >= 0.75
