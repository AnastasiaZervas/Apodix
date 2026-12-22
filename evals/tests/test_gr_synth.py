"""GR-SynthReceipts generator: ground truth is valid, consistent with what is printed, and deterministic."""

from __future__ import annotations

import random

import numpy as np
import pytest
from app.pipeline.normalize import fold
from app.pipeline.validate import is_valid_afm, validate
from app.schemas import ReceiptExtraction

from evals.datasets.common import load
from evals.gr_synth.content import ISLAND_RATES, make_afm
from evals.gr_synth.degrade import LEVELS, degrade
from evals.gr_synth.generate import REFERENCE_DATE, generate, generate_one
from evals.gr_synth.layout import money

N = 60  # receipts checked per property test; covers every category and layout


@pytest.fixture(scope="module")
def receipts():
    return [generate_one(seed=7, index=i) for i in range(N)]


def test_generated_afm_always_valid():
    rng = random.Random(0)
    assert all(is_valid_afm(make_afm(rng)) for _ in range(2000))


def test_ground_truth_matches_schema_and_passes_every_validator(receipts):
    for g in receipts:
        r = ReceiptExtraction.model_validate(g.gold)
        report = validate(r, today=REFERENCE_DATE)
        assert not report.failed, report.failed


def test_variety(receipts):
    categories = {g.gold["category"] for g in receipts}
    layouts = {g.meta["layout"] for g in receipts}
    assert len(categories) >= 5
    assert layouts == {"classic", "columns", "twoline"}
    assert any(g.meta["island_vat"] for g in receipts)
    assert any(g.gold["mydata_mark"] is None for g in receipts)  # absence tests hallucination


def test_every_gold_value_is_printed(receipts):
    """A reader can only be scored on values that appear on the receipt."""
    for g in receipts:
        text = g.text
        gold = g.gold
        assert gold["merchant_vat_id"] in text
        assert money(gold["total"]) in text
        assert fold(gold["merchant_name"].split()[0]) in fold(text)
        if gold["mydata_mark"]:
            assert gold["mydata_mark"] in text
        if gold["issue_time"]:
            assert gold["issue_time"] in text
        for item in gold["items"]:
            assert item["name"] in text
            assert money(item["total"]) in text
        for v in gold["vat_breakdown"]:
            assert money(v["net"]) in text and money(v["vat"]) in text


def test_island_receipts_use_reduced_rates(receipts):
    for g in receipts:
        rates = {v["rate"] for v in g.gold["vat_breakdown"]}
        if g.meta["island_vat"]:
            assert rates <= set(map(float, ISLAND_RATES.values()))
        else:
            assert rates <= set(map(float, ISLAND_RATES))


def test_deterministic():
    a, b = generate_one(seed=3, index=5), generate_one(seed=3, index=5)
    assert a.gold == b.gold and a.text == b.text
    assert np.array_equal(a.clean, b.clean)
    jpeg_a, ops_a = degrade(a.clean, a.paper, 3, np.random.default_rng([3, 5, 3]))
    jpeg_b, ops_b = degrade(b.clean, b.paper, 3, np.random.default_rng([3, 5, 3]))
    assert jpeg_a == jpeg_b and ops_a == ops_b


def test_different_seeds_differ():
    assert generate_one(seed=1, index=0).gold != generate_one(seed=2, index=0).gold


@pytest.mark.parametrize("severity", sorted(LEVELS))
def test_degrade_produces_a_valid_jpeg(severity):
    g = generate_one(seed=11, index=0)
    jpeg, ops = degrade(g.clean, g.paper, severity, np.random.default_rng(0))
    assert jpeg[:3] == b"\xff\xd8\xff"
    assert ops["severity"] == severity and ops["jpeg"] == LEVELS[severity]["jpeg"]


def test_degradation_increases_with_severity():
    """Mean absolute difference from the clean image grows from level 1 to level 3."""
    import cv2

    g = generate_one(seed=11, index=1)
    diffs = []
    for s in (1, 2, 3):
        jpeg, _ = degrade(g.clean, g.paper, s, np.random.default_rng(s))
        img = cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_GRAYSCALE)
        img = cv2.resize(img, (g.clean.shape[1], g.clean.shape[0]))
        diffs.append(float(np.abs(img.astype(np.int16) - g.clean.astype(np.int16)).mean()))
    assert diffs[0] < diffs[1] < diffs[2]


def test_generate_writes_paired_severities(tmp_path):
    out_dir, n = generate("dev", data_root=tmp_path, receipts=2)
    assert n == 2 * len(LEVELS)
    samples = load("gr_synth_dev", data_root=tmp_path)
    assert [s.id for s in samples[:4]] == [f"grs-dev-0000-s{s}" for s in range(4)]
    assert len({str(s.gold) for s in samples[:4]}) == 1  # same receipt, four degradations
    assert all(s.image.exists() for s in samples)
