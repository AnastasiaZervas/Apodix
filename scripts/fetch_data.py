#!/usr/bin/env python3
"""Download, verify and prepare the evaluation datasets listed in data/MANIFEST.yaml.

    python scripts/fetch_data.py                  # every dataset
    python scripts/fetch_data.py --only cord      # one dataset (repeatable)
    python scripts/fetch_data.py --no-prepare     # download and verify only
    python scripts/fetch_data.py --list           # show what the manifest pins

Safe to re-run: verified files are not downloaded again, interrupted downloads
resume, and prepared data is replaced atomically.
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals.datasets.common import DATA_ROOT  # noqa: E402
from evals.datasets.fetch import fetch, load_manifest  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", action="append", metavar="NAME", help="dataset name from the manifest")
    ap.add_argument("--no-prepare", action="store_true", help="skip converting raw files into data/processed/")
    ap.add_argument("--list", action="store_true", help="print the manifest and exit")
    args = ap.parse_args(argv)

    specs = load_manifest()
    names = args.only or list(specs)
    unknown = sorted(set(names) - set(specs))
    if unknown:
        ap.error(f"unknown dataset(s) {unknown}; known: {sorted(specs)}")

    if args.list:
        for s in specs.values():
            total = sum(f.size for f in s.files) / 1e6
            print(f"{s.name:12s} {s.repo}@{s.revision[:12]}  split={s.split}  {total:.0f} MB  [{s.license}]")
        return 0

    for name in names:
        spec = specs[name]
        print(f"[{name}] {spec.repo}@{spec.revision[:12]} ({spec.split})", file=sys.stderr)
        paths = fetch(spec)
        if args.no_prepare:
            continue
        converter = importlib.import_module(f"evals.datasets.{name}")
        out_dir = DATA_ROOT / "processed" / name
        n = converter.prepare(paths, out_dir, spec)
        print(f"  prepared {n} samples -> {out_dir.relative_to(ROOT)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
