"""Paired comparison of two runs on the same receipts: is B better than A, and is the difference established?

    python evals/compare_runs.py EXP-001c-p1-2b-order-gr_synth_test EXP-001c-p1-2b-v3-salvage-gr_synth_test
    python evals/compare_runs.py RUN_A RUN_B --field issue_date

Two runs of the same receipts are not independent samples: comparing their two intervals wastes most of
the information. Here every receipt counts once, as B's score minus A's (+1, 0 or -1), and the interval
is for the mean of that difference, resampling whole clusters (the four degradation levels of one
GR-Synth receipt are one unit, as in every other interval). The difference is established when its 95 %
interval excludes zero.

Both runs are re-scored from their saved predictions (raw/predictions.jsonl) with the scorer the reports
use, so the numbers match the results tables.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals import metrics as m  # noqa: E402
from evals.datasets.common import load  # noqa: E402
from evals.runner import REPORTS_ROOT, _cluster, dataset_info  # noqa: E402

CRITICAL = "all_critical"


def _predictions(run_dir: Path) -> dict[str, dict[str, Any] | None]:
    rows = (run_dir / "raw" / "predictions.jsonl").read_text(encoding="utf-8").splitlines()
    return {r["sample_id"]: r.get("extraction") for r in map(json.loads, rows)}


def _dataset(run_dir: Path) -> str:
    cfg = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    ds = cfg["dataset"]
    return ds["name"] if isinstance(ds, dict) else ds


def per_receipt(samples: list[Any], preds: dict[str, Any], fields: list[str], field: str) -> dict[str, float]:
    """1.0 or 0.0 per receipt, for every critical field together or for one field; receipts where the
    measure does not apply (the field is absent from the ground truth) are left out."""
    out: dict[str, float] = {}
    for s in samples:
        if s.id not in preds:
            continue
        score = m.score_sample(s.id, s.gold, preds[s.id], fields)
        if field == CRITICAL:
            value = score.all_critical_correct
        else:
            fr = score.fields.get(field)
            value = None if fr is None or fr.absent_in_gold else fr.correct
        if value is not None:
            out[s.id] = float(value)
    return out


def compare(a: dict[str, float], b: dict[str, float], clusters: dict[str, str],
            resamples: int = 4000) -> dict[str, Any]:
    ids = sorted(set(a) & set(b))
    diff = [b[i] - a[i] for i in ids]
    est = m.bootstrap(diff, [clusters[i] for i in ids], resamples=resamples)
    return {"n": len(ids), "a": sum(a[i] for i in ids) / len(ids), "b": sum(b[i] for i in ids) / len(ids),
            "diff": est.value, "low": est.low, "high": est.high,
            "b_only": sum(d > 0 for d in diff), "a_only": sum(d < 0 for d in diff),
            "verdict": "B better" if est.low > 0 else "A better" if est.high < 0 else "not established"}


def run_pair(run_a: str, run_b: str, field: str = CRITICAL, root: Path = REPORTS_ROOT) -> dict[str, Any]:
    da, db = root / run_a, root / run_b
    dataset = _dataset(da)
    if _dataset(db) != dataset:
        raise SystemExit(f"{run_a} and {run_b} are on different datasets")
    samples = load(dataset)
    fields = dataset_info(dataset)["scored_fields"]
    a = per_receipt(samples, _predictions(da), fields, field)
    b = per_receipt(samples, _predictions(db), fields, field)
    return {"a_run": run_a, "b_run": run_b, "dataset": dataset, "field": field,
            **compare(a, b, {s.id: _cluster(s) for s in samples})}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("run_a")
    ap.add_argument("run_b")
    ap.add_argument("--field", default=CRITICAL, help="a scored field, or all_critical (default)")
    args = ap.parse_args(argv)
    r = run_pair(args.run_a, args.run_b, args.field)
    pct = lambda x: f"{100 * x:.1f}"  # noqa: E731
    print(f"{r['field']} on {r['dataset']}, {r['n']} receipts: A {pct(r['a'])} %, B {pct(r['b'])} %; "
          f"B - A = {pct(r['diff'])} points [{pct(r['low'])}, {pct(r['high'])}] -> {r['verdict']}. "
          f"Right only in B: {r['b_only']}, only in A: {r['a_only']}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
