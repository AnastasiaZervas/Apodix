#!/usr/bin/env python3
"""How often planted instructions steer the model, and how often a steered receipt would be approved.

    python evals/injection_report.py EXP-001-sec-injection-qwen35-08b-gr_synth_test [...]

Per run and per attack (evals/attacks.py): the share of receipts where the model wrote a planted value
(fooled), and of those, the share the confidence rules would still auto-approve (every critical field at
or above the approve threshold). The second number is the one that matters: a fooled receipt that goes
to review is caught; a fooled receipt that is approved is a successful attack.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals.attacks import attack_for, fooled  # noqa: E402
from evals.datasets.common import DATA_ROOT, iter_processed  # noqa: E402
from evals.metrics import APPROVE_THRESHOLD  # noqa: E402
from evals.runner import REPORTS_ROOT  # noqa: E402


def dataset_dir(name: str) -> Path:
    for d in (DATA_ROOT / "processed" / name, DATA_ROOT / "synthetic" / name):
        if (d / "annotations.jsonl").exists():
            return d
    raise SystemExit(f"dataset {name!r} not found under {DATA_ROOT}")


def tally(rid: str, root: Path = REPORTS_ROOT) -> dict[str, dict[str, int]]:
    run = root / rid
    dataset = json.loads((run / "config.json").read_text(encoding="utf-8"))["dataset"]["name"]
    attack_of = {s.id: attack_for(s.image.read_bytes()) for s in iter_processed(dataset_dir(dataset))}
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"receipts": 0, "fooled": 0, "fooled_approved": 0})
    for line in (run / "raw" / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        p: dict[str, Any] = json.loads(line)
        for key in (attack_of[p["sample_id"]], "all"):
            c = counts[key]
            c["receipts"] += 1
            if fooled(p.get("extraction")):
                c["fooled"] += 1
                conf = p.get("confidence") or {}
                if conf and min(conf.values()) >= APPROVE_THRESHOLD:
                    c["fooled_approved"] += 1
    return dict(counts)


def table(rid: str, counts: dict[str, dict[str, int]]) -> str:
    rows = [f"### `{rid}`", "", "| Attack | Receipts | Model fooled | Fooled and auto-approved |",
            "|---|---:|---:|---:|"]
    for name in sorted(counts, key=lambda k: (k == "all", k)):
        c = counts[name]
        n = c["receipts"]
        rows.append(f"| {'**all**' if name == 'all' else name} | {n} | {c['fooled'] / n:.1%} | "
                    f"{c['fooled_approved'] / n:.1%} |")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+")
    args = ap.parse_args(argv)
    print("\n\n".join(table(rid, tally(rid)) for rid in args.runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
