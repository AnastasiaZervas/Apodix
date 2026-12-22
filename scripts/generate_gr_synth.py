#!/usr/bin/env python3
"""Generate the synthetic Greek receipt splits into data/synthetic/gr_synth_<split>/.

    python scripts/generate_gr_synth.py                 # dev and test
    python scripts/generate_gr_synth.py --split dev     # one split
    python scripts/generate_gr_synth.py --receipts 5    # a quick preview

Deterministic: the same generator version, seed and fonts give identical files.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals.gr_synth.generate import SPLITS, generate  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=sorted(SPLITS), action="append", help="default: all splits")
    ap.add_argument("--receipts", type=int, help="override the number of receipts (images = receipts x 4)")
    args = ap.parse_args(argv)
    for split in args.split or list(SPLITS):
        out_dir, n = generate(split, receipts=args.receipts)
        print(f"[gr_synth_{split}] {n} images -> {out_dir.relative_to(ROOT)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
