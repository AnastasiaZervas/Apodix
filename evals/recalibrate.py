"""Auto-approval of stored runs under the confidence rules of today, beside the rules they ran with.

    python evals/recalibrate.py EXP-001c-p1-2b-order-gr_synth_dev EXP-001c-p1-2b-order-gr_synth_test

The confidence rules decide which receipts skip the person's check. When they change, the saved predictions
(raw/predictions.jsonl) are scored again, no model needed: what was read stays the same, only the decision
on it changes. "before" is the rule set up to 2026-12-24 (an OCR transcript always counted as evidence,
no mixed-script check); "now" is app.pipeline.confidence as it is.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from app.pipeline.confidence import DEFAULT_WEIGHTS, Weights, assess  # noqa: E402
from app.schemas import ReceiptExtraction  # noqa: E402

from evals import metrics as m  # noqa: E402
from evals.datasets.common import load  # noqa: E402
from evals.runner import REPORTS_ROOT, _cluster, dataset_info  # noqa: E402

BEFORE = Weights(mixed_script=0.0)


def confidence(pred: dict[str, Any], reference_date: str | None, *, before: bool) -> dict[str, float] | None:
    if pred.get("extraction") is None:
        return None
    independent = pred.get("evidence_text") is not None
    report = assess(
        ReceiptExtraction.model_validate(pred["extraction"]),
        ocr_text=pred["evidence_text"] if independent else pred.get("text"),
        ocr_independent=True if before else independent,
        second_pass=pred.get("second_pass"),
        today=date.fromisoformat(reference_date) if reference_date else None,
        check_date_range=reference_date is not None,
        weights=BEFORE if before else DEFAULT_WEIGHTS,
    )
    return {name: fc.score for name, fc in report.fields.items()}


def recalibrate(run_id: str, root: Path = REPORTS_ROOT) -> dict[str, Any]:
    run = root / run_id
    cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
    dataset = cfg["dataset"]["name"] if isinstance(cfg["dataset"], dict) else cfg["dataset"]
    info = dataset_info(dataset)
    preds = [json.loads(line) for line in (run / "raw" / "predictions.jsonl").read_text(encoding="utf-8").splitlines()]
    by_id = {s.id: s for s in load(dataset)}
    scores = [m.score_sample(p["sample_id"], by_id[p["sample_id"]].gold, p.get("extraction"), info["scored_fields"],
                             cluster=_cluster(by_id[p["sample_id"]])) for p in preds]
    returned = {p["sample_id"]: {k for k, v in (p.get("extraction") or {}).items() if v not in (None, "", [])}
                for p in preds}
    out: dict[str, Any] = {"run": run_id, "receipts": len(preds)}
    for label, before in (("before", True), ("now", False)):
        conf = {p["sample_id"]: c for p in preds if (c := confidence(p, info.get("reference_date"), before=before))}
        cal = m.calibration(scores, conf, returned=returned)
        out[label] = None if cal is None else {k: cal["auto_approve"][k] for k in ("precision", "coverage",
                                                                                   "missed_errors")}
    return out


def _pct(e: Any) -> str:
    if e is None or e.value != e.value:  # NaN: nothing approved
        return "–"
    return f"{100 * e.value:.1f} % [{100 * e.low:.1f}, {100 * e.high:.1f}]"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("runs", nargs="+")
    args = ap.parse_args(argv)
    print("| Run | Rules | Approved on its own (coverage) | Of those fully right (precision) "
          "| Wrong receipts approved (missed) |")
    print("|---|---|---:|---:|---:|")
    for run_id in args.runs:
        r = recalibrate(run_id)
        for label in ("before", "now"):
            a = r[label]
            if a is None:
                continue
            print(f"| {run_id} | {label} | {_pct(a['coverage'])} | {_pct(a['precision'])} | "
                  f"{_pct(a['missed_errors'])} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
