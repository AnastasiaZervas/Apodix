"""The evaluation runner end to end, on a small generated dataset in a temporary folder."""

from __future__ import annotations

import json

import pytest
from app.pipeline.strategies import STRATEGIES, ExtractionResult
from app.schemas import ReceiptExtraction

from evals import runner
from evals.gr_synth.generate import generate


@pytest.fixture(scope="module")
def data_root(tmp_path_factory):
    root = tmp_path_factory.mktemp("data")
    generate("dev", data_root=root, receipts=3)  # 12 images
    return root


def test_oracle_and_empty_bound_the_scores(data_root, tmp_path):
    hi = runner.run(runner.make_predictor("oracle", "receipt_kie"), "gr_synth_dev", data_root=data_root,
                    reports_root=tmp_path, run_id="oracle", resamples=100)
    lo = runner.run(runner.make_predictor("empty", "receipt_kie"), "gr_synth_dev", data_root=data_root,
                    reports_root=None, resamples=100)
    assert hi.summary["all_critical_correct"].value == 1.0
    assert lo.summary["all_critical_correct"].value == 0.0
    assert set(hi.summary["breakdowns"]["severity"]) == {"0", "1", "2", "3"}

    out = tmp_path / "oracle"
    assert {p.name for p in out.iterdir()} == {"summary.md", "metrics.json", "config.json", "raw"}
    config = json.loads((out / "config.json").read_text(encoding="utf-8"))
    assert config["dataset"]["seed"] == 1000 and config["predictor"] == {"name": "oracle"}
    metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    assert metrics["all_critical_correct"]["value"] == 1.0
    rows = (out / "raw" / "predictions.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(rows) == 12 and "fields" in json.loads(rows[0])
    assert "Receipts with every critical field correct" in (out / "summary.md").read_text(encoding="utf-8")


class FlakyStrategy:
    """Crashes on every other call, and otherwise returns only the total."""

    name = "flaky"

    def __init__(self):
        self.calls = 0

    def extract(self, image: bytes) -> ExtractionResult:
        self.calls += 1
        if self.calls % 2 == 0:
            raise RuntimeError("model server timed out")
        return ExtractionResult(ReceiptExtraction(total=1.0))

    def describe(self):
        return {"name": self.name, "version": "test"}


def test_strategy_crash_is_a_scored_failure_not_a_stopped_run(data_root, monkeypatch):
    monkeypatch.setitem(STRATEGIES, "flaky", FlakyStrategy)
    r = runner.run(runner.make_predictor("flaky", "receipt_kie"), "gr_synth_dev", data_root=data_root,
                   reports_root=None, resamples=100)
    assert r.summary["errors"] == 6
    assert r.summary["valid_output"].value == 0.5
    assert all(p.error.startswith("RuntimeError") for p in r.predictions if p.error)


def test_unknown_names_and_task_mismatch(data_root):
    with pytest.raises(KeyError, match="unknown strategy"):
        runner.make_predictor("does-not-exist", "receipt_kie")
    with pytest.raises(ValueError, match="ocr_line predictor"):
        runner.run(runner.make_predictor("oracle", "ocr_line"), "gr_synth_dev", data_root=data_root,
                   reports_root=None)


def test_latency_summary():
    preds = [runner.Prediction(str(i), latency_s=float(i)) for i in range(1, 101)]
    lat = runner.latency(preds, wall=50.0)
    assert lat["p50"] == pytest.approx(50.5) and lat["p95"] == 95.0 and lat["throughput_per_s"] == 2.0


def test_reports_do_not_mark_the_code_dirty():
    """A previous run's report under evals/reports must not flag the next run as uncommitted code."""
    assert ":(exclude)evals/reports" in runner.CODE_PATHS


def test_reports_contain_no_absolute_local_paths(data_root, tmp_path):
    """Reports are committed and published: no home directory or absolute path may leak into them."""
    import os
    from pathlib import Path

    from app.pipeline.ocr.tesseract import _portable

    runner.run(runner.make_predictor("oracle", "receipt_kie"), "gr_synth_dev", data_root=data_root,
               reports_root=tmp_path, run_id="r", resamples=50)
    for name in ("config.json", "metrics.json", "summary.md"):
        text = (tmp_path / "r" / name).read_text(encoding="utf-8")
        assert str(Path.home()) not in text and os.sep + "home" + os.sep not in text
    assert _portable(runner.REPO_ROOT / "v1-android" / "x") == "v1-android/x"
    assert _portable(Path("/somewhere/else/tessdata")) == "tessdata"
