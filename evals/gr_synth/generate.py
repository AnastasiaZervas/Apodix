"""Generate GR-SynthReceipts: synthetic Greek receipts with exact ground truth.

Every receipt is rendered at all four degradation levels (paired design), so a
drop in accuracy from level 0 to level 3 is caused by the degradation alone:
the content is identical. Each split has its own fixed seed; `dev` is for
development and prompt tuning, `test` only for the reported numbers.
"""

from __future__ import annotations

import random
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
from app.pipeline.validate import validate

from evals.datasets.common import DATA_ROOT, RawRecord, write_processed
from evals.gr_synth.content import make_receipt, to_extraction
from evals.gr_synth.degrade import LEVELS, degrade
from evals.gr_synth.layout import build_layout
from evals.gr_synth.render import font_fingerprint, render

GENERATOR_VERSION = "1.0"
REFERENCE_DATE = date(2026, 12, 1)  # fixed, so output does not depend on the day it is generated


@dataclass(frozen=True)
class SplitSpec:
    name: str
    seed: int
    receipts: int


SPLITS = {
    "dev": SplitSpec("dev", seed=1000, receipts=25),
    "test": SplitSpec("test", seed=2000, receipts=100),
}


@dataclass
class Generated:
    gold: dict
    text: str
    meta: dict
    clean: np.ndarray
    paper: int


def generate_one(seed: int, index: int, reference_date: date = REFERENCE_DATE) -> Generated:
    """One receipt's content, layout, ground truth and clean image. Deterministic in (seed, index)."""
    rng = random.Random(f"gr-synth:{seed}:{index}")
    content = make_receipt(rng, reference_date)
    lay = build_layout(content, rng)
    extraction = to_extraction(content, lay.printed)

    report = validate(extraction, today=reference_date)
    if report.failed:
        raise AssertionError(f"generator produced an inconsistent receipt {seed}:{index}: {report.failed}")

    clean, drawn = render(lay, rng)
    meta = {
        "layout": lay.style,
        "paper_width_chars": lay.width,
        "date_format": lay.date_format,
        "island_vat": content.merchant.island,
        "items": len(content.lines),
        **drawn,
    }
    return Generated(gold=extraction.model_dump(mode="json"), text=lay.text, meta=meta, clean=clean,
                     paper=drawn["paper"])


def records(spec: SplitSpec) -> Iterator[RawRecord]:
    for i in range(spec.receipts):
        g = generate_one(spec.seed, i)
        for severity in LEVELS:
            img_rng = np.random.default_rng([spec.seed, i, severity])
            jpeg, ops = degrade(g.clean, g.paper, severity, img_rng)
            yield RawRecord(
                id=f"grs-{spec.name}-{i:04d}-s{severity}",
                image_bytes=jpeg,
                gold=g.gold,
                meta={**g.meta, "receipt": i, "severity": severity, "ops": ops, "text": g.text},
            )


def generate(split: str, data_root: Path = DATA_ROOT, receipts: int | None = None) -> tuple[Path, int]:
    spec = SPLITS[split]
    if receipts is not None:
        spec = SplitSpec(spec.name, spec.seed, receipts)
    out_dir = data_root / "synthetic" / f"gr_synth_{split}"
    info = {
        "name": f"gr_synth_{split}",
        "generator_version": GENERATOR_VERSION,
        "seed": spec.seed,
        "receipts": spec.receipts,
        "severities": list(LEVELS),
        "reference_date": REFERENCE_DATE.isoformat(),
        "fonts": font_fingerprint(),
        "task": "receipt_kie",
        "scored_fields": ["merchant_name", "merchant_vat_id", "issue_date", "issue_time", "items",
                          "vat_breakdown", "net_total", "vat_total", "total", "payment_method", "mydata_mark"],
        "currency": "EUR",
    }
    return out_dir, write_processed(out_dir, records(spec), info)
