"""The confirmation run's scoring and report, on canned API answers (the run itself needs the GPU)."""

from __future__ import annotations

from pathlib import Path

from evals import confirm_system as cs
from evals.datasets.common import Sample

GOLD = {"merchant_name": "ΑΒ ΒΑΣΙΛΟΠΟΥΛΟΣ", "merchant_vat_id": "094014201", "issue_date": "2026-09-13", "total": 17.43}
FIELDS = ["merchant_name", "merchant_vat_id", "issue_date", "total"]


def answer(status: str, **read):
    return {"status": status, "read": {**GOLD, **read}}


def test_approved_but_wrong_is_counted_apart():
    """The number that matters: a receipt the user never checks, with a wrong critical field."""
    samples = [Sample(f"r{i}", Path("x.png"), GOLD) for i in range(3)]
    answers = [answer("approved"), answer("needs_review", total=12.02), answer("approved", total=12.02)]
    s = cs.score(samples, answers, FIELDS)
    assert (s["all_critical_correct"], s["of"], s["auto_approved"], s["approved_and_wrong"]) == (1, 3, 2, 1)


def test_an_approved_but_wrong_receipt_is_traced_to_its_field():
    """The first full run counted 3 approved-but-wrong receipts and kept nothing to tell which field failed."""
    samples = [Sample(f"r{i}", Path("x.png"), GOLD) for i in range(2)]
    answers = [answer("approved"), {**answer("approved", total=12.02),
                                    "confidence": {"total": {"score": 0.9, "reasons": ["seen in OCR"]}}}]
    s = cs.score(samples, answers, FIELDS)
    ok, bad = s["per_receipt"]
    assert ok["wrong_critical"] == {} and ok["all_critical_correct"]
    assert bad["wrong_critical"] == {"total": {"gold": 17.43, "read": 12.02,
                                               "confidence": {"score": 0.9, "reasons": ["seen in OCR"]}}}
    lat = {"n": 2, "p50": 2.4, "p50_ci": [2.1, 2.7], "p95": 4.5, "p95_ci": [4.0, 5.0], "mean": 2.6}
    res = {"label": "CONFIRM-x", "pipeline": "p", "ballast_gb": 2.1, "server_startup_s": 85.0,
           "api_process_ram_peak_gb": 2.0, "server_resources": {},
           "gpu": {"total": 8.0, "before": 0.0, "with_ballast": 2.4, "with_server": 6.6, "peak_under_load": 7.4},
           "levels": [{"users": 1, "latency_s": lat, "throughput_per_s": 0.4, "score": s}]}
    assert "- 1: r1: total 17.43 → 12.02" in cs.summary_md(res)


def test_summary_lists_every_concurrency_level():
    lat = {"n": 40, "p50": 2.4, "p50_ci": [2.1, 2.7], "p95": 4.5, "p95_ci": [4.0, 5.0], "mean": 2.6}
    sc = {"receipts": 40, "valid": 40, "all_critical_correct": 9, "of": 40, "auto_approved": 3,
          "approved_and_wrong": 0}
    res = {"label": "CONFIRM-x", "pipeline": "ppocr_el -> qwen35-2b-text", "ballast_gb": 2.1,
           "server_startup_s": 85.0, "api_process_ram_peak_gb": 2.0, "server_resources": {},
           "gpu": {"total": 8.0, "before": 0.0, "with_ballast": 2.4, "with_server": 6.6, "peak_under_load": 7.4},
           "levels": [{"users": n, "latency_s": lat, "throughput_per_s": 0.4 * n, "score": sc} for n in (1, 2, 3)]}
    text = cs.summary_md(res)
    assert all(f"\n| {n} | 2.40 [2.10, 2.70] |" in text for n in (1, 2, 3))
    assert "peak under load 7.4 of 8.0" in text


def test_the_gpu_sampler_stops_and_keeps_the_peak(monkeypatch):
    """Regression: an Event named `_stop` shadowed threading.Thread._stop, so join() crashed after the run."""
    from evals import confirm_system

    readings = iter([1.0, 3.5, 2.0])
    monkeypatch.setattr(confirm_system, "gpu_used_gb", lambda: next(readings, 2.0))
    sampler = confirm_system.GpuSampler()
    sampler.start()
    import time
    time.sleep(1.2)
    assert sampler.stop() == 3.5
    assert not sampler.is_alive()
