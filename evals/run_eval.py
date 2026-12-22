#!/usr/bin/env python3
"""Evaluate one strategy (or OCR engine) on one dataset and write a report.

    python evals/run_eval.py --strategy oracle --dataset gr_synth_test    # harness sanity check: must be 100 %
    python evals/run_eval.py --strategy empty  --dataset sroie            # lower bound
    python evals/run_eval.py --strategy regex_v1 --dataset gr_synth_dev --limit 20
    python evals/run_eval.py --strategy tesseract --dataset greek_lines   # OCR engines on OCR datasets
    python evals/run_eval.py --strategy vlm --dataset gr_synth_dev --workers 4 \
        --param model=qwen35-4b --param base_url=http://127.0.0.1:8001/v1    # a served model

Reports go to evals/reports/runs/<run_id>/ (summary.md, metrics.json, config.json, raw/).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals.runner import REPORTS_ROOT, dataset_info, make_predictor, render_summary, run  # noqa: E402


def parse_params(pairs: list[str]) -> dict:
    out = {}
    for pair in pairs:
        key, sep, raw = pair.partition("=")
        if not sep or not key:
            raise SystemExit(f"--param expects KEY=VALUE, got {pair!r}")
        try:
            out[key] = json.loads(raw)
        except json.JSONDecodeError:
            out[key] = raw
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strategy", required=True, help="strategy or OCR engine name (or: oracle, empty)")
    ap.add_argument("--dataset", required=True, help="cord, sroie, greek_lines, gr_synth_dev, gr_synth_test")
    ap.add_argument("--limit", type=int, help="only the first N samples")
    ap.add_argument("--workers", type=int, default=1, help="concurrent requests (for served models)")
    ap.add_argument("--run-id", help="report folder name (default: timestamp-strategy-dataset)")
    ap.add_argument("--param", action="append", default=[], metavar="KEY=VALUE",
                    help="strategy setting, repeatable; VALUE is read as JSON when it parses (8, true, {...})")
    ap.add_argument("--no-report", action="store_true", help="print the summary only")
    args = ap.parse_args(argv)

    task = dataset_info(args.dataset).get("task", "receipt_kie")
    predictor = make_predictor(args.strategy, task, **parse_params(args.param))
    result = run(predictor, args.dataset, limit=args.limit, workers=args.workers, run_id=args.run_id,
                 reports_root=None if args.no_report else REPORTS_ROOT)
    if result.out_dir:
        print((result.out_dir / "summary.md").read_text(encoding="utf-8"))
        print(f"report: {result.out_dir.relative_to(ROOT)}", file=sys.stderr)
    else:
        print(render_summary(result, {"dataset": dataset_info(args.dataset), "git": {"commit": None, "dirty": False},
                                      "created_utc": "-"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
