import math

import pytest

from evals.metrics import FieldResult, SampleScore, auroc, calibration


def test_auroc_extremes_and_ties():
    assert auroc([0.9, 0.8, 0.2, 0.1], [True, True, False, False]) == 1.0
    assert auroc([0.1, 0.2, 0.8, 0.9], [True, True, False, False]) == 0.0
    assert auroc([0.5, 0.5, 0.5, 0.5], [True, False, True, False]) == 0.5
    assert math.isnan(auroc([0.3, 0.4], [True, True]))


def test_auroc_matches_pairwise_definition():
    scores = [0.1, 0.4, 0.4, 0.6, 0.8, 0.8, 0.95]
    labels = [False, True, False, True, False, True, True]
    pos = [s for s, ok in zip(scores, labels, strict=True) if ok]
    neg = [s for s, ok in zip(scores, labels, strict=True) if not ok]
    pairwise = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))
    assert auroc(scores, labels) == pytest.approx(pairwise)


def _sample(i, correct):
    fields = {f: FieldResult(score=float(correct), correct=correct)
              for f in ("merchant_name", "merchant_vat_id", "issue_date", "total")}
    return SampleScore(id=f"s{i}", cluster=f"r{i // 2}", valid=True, fields=fields)


def test_perfect_confidence_approves_exactly_the_correct_receipts():
    scores = [_sample(i, i % 3 != 0) for i in range(30)]
    conf = {s.id: {f: (1.0 if s.all_critical_correct else 0.4) for f in s.fields} for s in scores}
    cal = calibration(scores, conf, resamples=200)
    assert cal["field_auroc"].value == 1.0
    aa = cal["auto_approve"]
    assert aa["precision"].value == 1.0 and aa["coverage"].value == pytest.approx(20 / 30)
    assert aa["missed_errors"].value == 0.0
    assert cal["sweep"]["0.5"]["coverage"] == pytest.approx(20 / 30)


def test_useless_confidence_approves_everything():
    scores = [_sample(i, i % 2 == 0) for i in range(20)]
    cal = calibration(scores, {s.id: {f: 0.9 for f in s.fields} for s in scores}, resamples=200)
    assert cal["field_auroc"].value == 0.5
    assert cal["auto_approve"]["coverage"].value == 1.0 and cal["auto_approve"]["missed_errors"].value == 1.0


def test_missing_confidence_means_review():
    scores = [_sample(i, True) for i in range(4)]
    cal = calibration(scores, {"s0": {f: 1.0 for f in scores[0].fields}}, resamples=50)
    assert cal["auto_approve"]["coverage"].value == 0.25


def test_no_confidence_at_all_gives_no_section():
    assert calibration([_sample(0, True)], {}) is None


def test_returned_auroc_ignores_missing_fields():
    scores = [_sample(i, i % 2 == 0) for i in range(20)]
    # Wrong receipts returned nothing for merchant_name (confidence 0): easy to rank.
    conf = {s.id: {f: (0.0 if (f == "merchant_name" and not s.all_critical_correct) else 0.9) for f in s.fields}
            for s in scores}
    returned = {s.id: {f for f in s.fields if conf[s.id][f] > 0} for s in scores}
    cal = calibration(scores, conf, returned=returned, resamples=100)
    assert cal["field_auroc"].value > 0.5
    assert cal["returned_auroc"].value == 0.5  # among returned values the confidence is uninformative
