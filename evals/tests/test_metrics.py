"""The scoring code itself: known answers, sanity bounds (perfect and empty systems), statistics."""

from __future__ import annotations

import copy

import pytest

from evals import metrics as m
from evals.gr_synth.generate import generate_one

GOLD = {
    "merchant_name": "ΚΑΦΕ ΑΙΓΑΙΟ",
    "merchant_vat_id": "094014201",
    "issue_date": "2026-03-10",
    "issue_time": "09:05",
    "items": [
        {"name": "ΦΡΑΠΕ", "quantity": None, "unit_price": None, "total": 2.5},
        {"name": "ΤΟΣΤ ΖΑΜΠΟΝ ΤΥΡΙ", "quantity": 2.0, "unit_price": 3.0, "total": 6.0},
        {"name": "ΝΕΡΟ 1LT", "quantity": None, "unit_price": None, "total": 1.0},
    ],
    "vat_breakdown": [{"rate": 13.0, "net": 8.41, "vat": 1.09}],
    "net_total": 8.41,
    "vat_total": 1.09,
    "total": 9.5,
    "payment_method": "cash",
    "category": "restaurant_cafe",
    "mydata_mark": None,  # not printed on this receipt
}
FIELDS = list(GOLD)


def score(pred, text=None):
    return m.score_sample("r1", GOLD, pred, FIELDS, receipt_text=text)


def test_perfect_prediction_scores_one_everywhere():
    s = score(copy.deepcopy(GOLD))
    assert s.valid and s.all_critical_correct
    assert all(r.correct and r.score == 1.0 and not r.hallucinated for r in s.fields.values())


def test_empty_prediction():
    s = score({})
    assert s.valid  # an empty extraction is valid JSON, just useless
    assert s.all_critical_correct is False
    assert not s.fields["total"].correct
    assert s.fields["mydata_mark"].correct  # null is the right answer for an absent field
    assert not any(r.hallucinated for r in s.fields.values())


def test_invalid_output_is_counted_and_scored_as_empty():
    s = score({"total": 9.5, "unexpected_key": 1})  # schema forbids extra keys
    assert not s.valid
    assert not s.fields["total"].correct


@pytest.mark.parametrize(
    "field, pred, correct",
    [
        ("total", 9.5, True),
        ("total", 9.51, False),  # one cent off is wrong
        ("total", "9.50", True),
        ("merchant_vat_id", "EL094014201", True),
        ("merchant_vat_id", "094014202", False),
        ("issue_time", "9:05", True),
        ("issue_time", "09.05", True),
        ("issue_date", "2026-03-10", True),
        ("issue_date", "2026-10-03", False),  # day and month swapped
        ("merchant_name", "Καφέ Αιγαίο", True),  # accents and case do not matter
        ("merchant_name", "ΚΑΦΕ ΑΙΓΑΟ", True),  # one letter missing: similarity 0.91
        ("merchant_name", "ΤΑΒΕΡΝΑ ΚΥΜΑ", False),
        ("payment_method", "card", False),
    ],
)
def test_field_comparison(field, pred, correct):
    p = copy.deepcopy(GOLD)
    p[field] = pred
    assert score(p).fields[field].correct is correct


def test_anls_threshold():
    assert m.anls("ΚΑΦΕ ΑΙΓΑΙΟ", "ΤΑΒΕΡΝΑ ΚΥΜΑ") == 0.0  # below 0.5 counts as nothing
    assert 0.9 < m.anls("ΚΑΦΕ ΑΙΓΑΙΟ", "ΚΑΦΕ ΑΙΓΑΟ") < 1.0


def test_items_f1():
    p = copy.deepcopy(GOLD)
    p["items"] = p["items"][:2]  # one of three missing: P=1, R=2/3
    assert score(p).fields["items"].score == pytest.approx(0.8)
    p["items"] = GOLD["items"] + [{"name": "ΚΕΙΚ", "total": 3.0}]  # one invented: P=3/4, R=1
    assert score(p).fields["items"].score == pytest.approx(6 / 7)
    p["items"] = copy.deepcopy(GOLD["items"])
    p["items"][0]["total"] = 2.6  # wrong price: that line does not match at all
    assert score(p).fields["items"].score == pytest.approx(2 / 3)
    p["items"] = copy.deepcopy(GOLD["items"])
    p["items"][1]["name"] = "ΤΟΣΤ ΖΑΜΠΟΝ ΤΥΡ"  # small typo: partial credit, not correct
    r = score(p).fields["items"]
    assert 0.95 < r.score < 1.0 and not r.correct


def test_vat_lines():
    p = copy.deepcopy(GOLD)
    p["vat_breakdown"] = [{"rate": 13.0, "net": 8.41, "vat": 1.10}]
    assert score(p).fields["vat_breakdown"].score == 0.0


def test_hallucination_on_absent_field():
    p = copy.deepcopy(GOLD)
    p["mydata_mark"] = "400012345678901"
    r = score(p).fields["mydata_mark"]
    assert r.hallucinated and not r.correct and r.absent_in_gold


def test_unsupported_wrong_values_need_the_receipt_text():
    text = "ΚΑΦΕ ΑΙΓΑΙΟ\nΣΥΝΟΛΟ 9,50\nΜΕΤΡΗΤΑ 20,00\nΡΕΣΤΑ 10,50"
    p = copy.deepcopy(GOLD)
    p["total"] = 20.0  # wrong, but printed (cash given): a confusion, not an invention
    assert score(p, text).fields["total"].unsupported is False
    p["total"] = 19.99  # wrong and printed nowhere: invented
    assert score(p, text).fields["total"].unsupported is True
    assert score(p).fields["total"].unsupported is None  # unknown without the text


def test_bootstrap_constant_and_bounds():
    e = m.bootstrap([1.0] * 50)
    assert (e.value, e.low, e.high) == (1.0, 1.0, 1.0)
    e = m.bootstrap([0.0, 1.0] * 50, seed=1)
    assert e.low < 0.5 < e.high and e.n == 100


def test_cluster_bootstrap_is_wider_for_correlated_samples():
    # 20 receipts x 4 identical copies: really 20 observations, not 80.
    values = [float(i % 2) for i in range(20) for _ in range(4)]
    clusters = [str(i) for i in range(20) for _ in range(4)]
    iid = m.bootstrap(values, seed=3)
    clustered = m.bootstrap(values, clusters, seed=3)
    assert (clustered.high - clustered.low) > (iid.high - iid.low)


def test_paired_difference():
    a = {str(i): 1.0 for i in range(30)}
    b = {str(i): 0.0 for i in range(30)}
    d = m.paired_difference(a, b)
    assert (d.value, d.low, d.high) == (1.0, 1.0, 1.0)


def test_cer():
    assert m.cer_counts("ΣΥΝΟΛΟ", "ΣΥΝ0Λ0") == (2, 6)
    assert m.cer_counts("Σύνολο", "ΣΥΝΟΛΟ", folded=True) == (0, 6)
    assert m.corpus_cer([("ΑΒΓΔ", "ΑΒΓΔ"), ("ΑΒ", "")]) == pytest.approx(2 / 6)
    by = m.cer_by_group([("mono", "ΑΒ", "ΑΒ"), ("poly", "ἐκ", "εκ")])
    assert by["mono"] == 0 and by["poly"] == 0.5 and by["all"] == 0.25


def test_summary_on_generated_receipts_perfect_and_empty():
    """End to end on real generator output: a perfect system gets 100 %, an empty one 0 % and no hallucinations."""
    gens = [generate_one(seed=5, index=i) for i in range(12)]
    fields = list(gens[0].gold)
    perfect = [m.score_sample(f"g{i}", g.gold, g.gold, fields, receipt_text=g.text) for i, g in enumerate(gens)]
    empty = [m.score_sample(f"g{i}", g.gold, {}, fields, receipt_text=g.text) for i, g in enumerate(gens)]

    sp = m.summarize(perfect, fields, resamples=200)
    assert sp["all_critical_correct"].value == 1.0
    assert all(f["accuracy"].value == 1.0 for f in sp["fields"].values())
    h = sp["hallucination_on_absent_fields"]
    assert h.n > 0 and h.value == 0.0  # absent fields exist (e.g. no ΜΑΡΚ) and none were invented

    se = m.summarize(empty, fields, resamples=200)
    assert se["all_critical_correct"].value == 0.0
    assert se["fields"]["total"]["accuracy"].value == 0.0
    assert se["hallucination_on_absent_fields"].value == 0.0
