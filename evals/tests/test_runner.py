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
    assert r.summary["errors"] == 6 and r.summary["crashes"] == 6  # raised: a fault, not an answer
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


class PrintedTextOcr:
    """An OCR engine that 'reads' the receipt perfectly, by looking up the printed text."""

    name = "perfect_ocr"

    def __init__(self, texts: dict[int, str]):
        self.texts = texts

    def read(self, image: bytes) -> str:
        return self.texts[len(image)]

    def describe(self):
        return {"name": self.name}


def test_ocr_engine_on_receipts_is_scored_against_printed_text(data_root, monkeypatch, tmp_path):
    from evals.datasets.common import load

    samples = load("gr_synth_dev", data_root=data_root)
    texts = {len(s.image.read_bytes()): s.meta["text"] for s in samples}
    monkeypatch.setitem(runner.OCR_ENGINES, "perfect_ocr", lambda: PrintedTextOcr(texts))
    r = runner.run(runner.make_predictor("perfect_ocr", "receipt_kie"), "gr_synth_dev", data_root=data_root,
                   reports_root=tmp_path, run_id="ocr", resamples=50)
    assert r.task == "ocr_page"
    assert r.summary["cer"]["all"].value == 0.0 and set(r.summary["groups"]) == {"0", "1", "2", "3"}
    assert "| Severity | Receipts | CER | CER, content |" in (tmp_path / "ocr" / "summary.md").read_text("utf-8")


def test_content_view_ignores_lookalikes_rulers_and_spacing():
    from evals.metrics import content_page, normalize_page

    gold = "ΑΡ. 036229   10/03/26\n=====\n\nΣΥΝΟΛΟ   12,50"
    read = "AP. 036229 10/03/26\nΣύνολο 12,50"
    assert normalize_page(gold) == "ΑΡ. 036229 10/03/26\n=====\nΣΥΝΟΛΟ 12,50"
    assert content_page(gold) == content_page(read)


def test_runner_reports_confidence_for_extractions(data_root, tmp_path):
    r = runner.run(runner.make_predictor("oracle", "receipt_kie"), "gr_synth_dev", data_root=data_root,
                   reports_root=tmp_path, run_id="cal", resamples=50)
    cal = r.summary["calibration"]
    assert cal["receipts"] == 12
    assert all(p.confidence is not None for p in r.predictions)
    # Gold receipts pass every validator, so all fields backed by a check reach full confidence.
    assert all(p.confidence["total"] == 0.9 for p in r.predictions)
    assert "## Confidence" in (tmp_path / "cal" / "summary.md").read_text("utf-8")
    row = json.loads((tmp_path / "cal" / "raw" / "predictions.jsonl").read_text("utf-8").splitlines()[0])
    assert set(row["confidence"]) == {"merchant_name", "merchant_vat_id", "issue_date", "total"}


class CountingStrategy:
    """Counts calls, so warm-up calls can be told from measured ones."""

    name = "counting"
    calls = 0

    def extract(self, image: bytes) -> ExtractionResult:
        CountingStrategy.calls += 1
        return ExtractionResult(ReceiptExtraction(total=1.0))

    def describe(self):
        return {"name": self.name}


def test_warm_up_calls_are_made_but_not_measured_and_ids_fix_the_subset(data_root, monkeypatch):
    monkeypatch.setitem(STRATEGIES, "counting", CountingStrategy)
    CountingStrategy.calls = 0
    all_ids = [s.id for s in runner.load("gr_synth_dev", data_root=data_root)]
    pick = [all_ids[5], all_ids[2]]
    r = runner.run(runner.make_predictor("counting", "receipt_kie"), "gr_synth_dev", data_root=data_root,
                   reports_root=None, resamples=50, ids=pick, warmup=2)
    assert [p.sample_id for p in r.predictions] == pick  # the given receipts, in the given order
    assert CountingStrategy.calls == 2 + 2  # two warm-up calls, two measured
    assert r.summary["latency_s"]["concurrency"] == 1 and r.summary["latency_s"]["warmup"] == 2


def test_latency_stats_report_percentiles_with_intervals():
    stats = runner.latency_stats([1.0] * 40 + [2.0] * 55 + [10.0] * 5)
    assert stats["n"] == 100 and stats["p50"] == 2.0 and stats["p95"] >= 2.0
    lo, hi = stats["p50_ci"]
    assert lo <= stats["p50"] <= hi
    assert runner.latency_stats([]) == {"n": 0}


def test_hardware_fingerprint_never_raises():
    hw = runner.hardware()
    assert set(hw) == {"cpu", "cpu_count", "ram_gb", "gpu"}


def test_progress_lines_are_throttled_and_end_with_a_summary(data_root, monkeypatch, capsys):
    monkeypatch.setitem(STRATEGIES, "flaky", FlakyStrategy)
    runner.run(runner.make_predictor("flaky", "receipt_kie"), "gr_synth_dev", data_root=data_root,
               reports_root=None, resamples=100, workers=3, progress_every_s=3600)
    lines = [ln for ln in capsys.readouterr().err.splitlines() if "…" in ln]
    assert len(lines) == 1  # nothing in between at this interval, one line at the end
    assert "12/12" in lines[0] and "6 errors" in lines[0] and "done in" in lines[0]

    runner.run(runner.make_predictor("oracle", "receipt_kie"), "gr_synth_dev", data_root=data_root,
               reports_root=None, resamples=100)
    assert "…" not in capsys.readouterr().err  # off unless asked for


def test_progress_line_shows_rate_time_left_and_memory():
    import io

    p = runner.Progress("x · y", total=4, every_s=0, out=io.StringIO())
    p.t0 = 0.0
    p.done, p.errors = 1, 0
    line = p.line(now=10.0)
    assert "1/4" in line and "10.0 s/receipt" in line and "~30 s left" in line
    p.done = 2
    assert "~10 min left" in p.line(now=600.0)
    assert ("RAM" in line) == (runner.resident_mb() is not None)
