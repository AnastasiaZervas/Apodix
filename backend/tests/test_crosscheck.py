from datetime import date

import pytest
from app.llm import FakeLlmClient
from app.pipeline.confidence import assess
from app.pipeline.strategies import STRATEGIES
from app.pipeline.strategies.base import ExtractionResult
from app.pipeline.strategies.crosscheck import CrossCheckStrategy

from .conftest import TODAY


class FixedStrategy:
    name = "fixed"

    def __init__(self, extraction, max_side=1600):
        self.extraction = extraction
        self.max_side = max_side

    def extract(self, image):
        return ExtractionResult(self.extraction, usage={})

    def describe(self):
        return {"name": self.name}


class FixedOcr:
    name = "fixed_ocr"

    def __init__(self, text="", fail=False):
        self.text, self.fail = text, fail

    def read(self, image):
        if self.fail:
            raise RuntimeError("tesseract crashed")
        return self.text

    def describe(self):
        return {"name": self.name}


def test_crosscheck_keeps_extraction_and_adds_independent_evidence(good_receipt):
    res = CrossCheckStrategy(FixedStrategy(good_receipt), FixedOcr("ΣΥΝΟΛΟ 11,20")).extract(b"img")
    assert res.extraction == good_receipt
    assert res.evidence_text == "ΣΥΝΟΛΟ 11,20" and res.ocr_text is None


def test_crosscheck_survives_a_failing_ocr(good_receipt):
    res = CrossCheckStrategy(FixedStrategy(good_receipt), FixedOcr(fail=True)).extract(b"img")
    assert res.extraction == good_receipt and res.evidence_text is None
    assert "tesseract crashed" in res.usage["evidence_error"]


def test_crosscheck_second_pass_votes_on_critical_fields(good_receipt, monkeypatch):
    sizes = []

    def factory(max_side=1600, **kw):
        sizes.append(max_side)
        changed = good_receipt.model_copy(update={"total": 99.0}) if max_side != 1600 else good_receipt
        return FixedStrategy(changed, max_side)

    monkeypatch.setitem(STRATEGIES, "fixed", factory)
    s = CrossCheckStrategy("fixed", FixedOcr("x"), second_pass_max_side=1024)
    res = s.extract(b"img")
    assert sizes == [1600, 1024] and s.name == "crosscheck[fixed+fixed_ocr+2pass]"
    assert res.second_pass["total"] == 99.0 and res.second_pass["issue_date"] == "2026-12-18"
    report = assess(res.extraction, second_pass=res.second_pass, today=TODAY)
    assert "second pass says 99.0" in report.fields["total"].reasons
    assert "second pass agrees" in report.fields["issue_date"].reasons


def test_second_pass_needs_a_named_strategy(good_receipt):
    with pytest.raises(ValueError, match="by name"):
        CrossCheckStrategy(FixedStrategy(good_receipt), FixedOcr(), second_pass_max_side=1024)


def test_registered_crosscheck_builds_vlm_with_settings():
    s = STRATEGIES["vlm_crosscheck"](client=FakeLlmClient("{}"), ocr="tesseract_lines", max_side=1280)
    assert s.name == "crosscheck[vlm+tesseract_lines]" and s.primary.max_side == 1280
    assert s.describe()["evidence_ocr"]["name"] == "tesseract_lines"


def test_assess_can_skip_date_range_for_old_datasets(good_receipt):
    old = good_receipt.model_copy(update={"issue_date": date(2018, 3, 1)})
    assert "date_plausible failed" in " ".join(assess(old, today=TODAY).fields["issue_date"].reasons)
    assert not any("date_plausible" in r for r in assess(old, check_date_range=False).fields["issue_date"].reasons)
