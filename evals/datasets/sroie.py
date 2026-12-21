"""SROIE 2019 (ICDAR task 3), de-duplicated: scanned Malaysian receipts.

Gold fields mapped onto the extraction schema:
    company -> merchant_name
    date    -> issue_date (ISO yyyy-mm-dd; Malaysian receipts print day first)
    total   -> total
The address has no field in the schema yet, so it is kept in meta. A date that
cannot be parsed unambiguously is left out of gold (and counted in INFO.json)
rather than guessed, so the metric never scores against a wrong answer.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import pyarrow.parquet as pq
from app.pipeline.normalize import parse_amount

from evals.datasets.common import RawRecord, write_processed

if TYPE_CHECKING:
    from evals.datasets.fetch import DatasetSpec

MONTHS = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), start=1)}

_NUMERIC = re.compile(r"(\d{1,4})\s*[/.\-]\s*(\d{1,2})\s*[/.\-]\s*(\d{2,4})")
_DAY_MON_YEAR = re.compile(r"(\d{1,2})\s*[-/ ]?\s*([A-Z]{3})[A-Z]*\.?\s*[-/ ,]?\s*(\d{2,4})")
_MON_DAY_YEAR = re.compile(r"([A-Z]{3})[A-Z]*\.?\s+(\d{1,2})\s*,?\s*(\d{4})")


def _year(y: str) -> int:
    n = int(y)
    return n + 2000 if n < 100 else n


def _safe(y: int, m: int, d: int) -> date | None:
    try:
        return date(y, m, d)
    except ValueError:
        return None


def parse_date(raw: str | None) -> date | None:
    """Parse SROIE date strings, day first: '25/12/2018', '25-12-18', '2018-12-25', '25 DEC 2018', 'DEC 25, 2018'."""
    if not raw:
        return None
    s = raw.upper().strip()
    if m := _NUMERIC.search(s):
        a, b, c = m.groups()
        if len(a) == 4:  # yyyy-mm-dd
            return _safe(int(a), int(b), int(c))
        day_first = _safe(_year(c), int(b), int(a))
        if day_first is None and int(b) > 12:  # '4/22/2018': month first, the only valid reading
            return _safe(_year(c), int(a), int(b))
        return day_first
    if (m := _DAY_MON_YEAR.search(s)) and m.group(2) in MONTHS:
        return _safe(_year(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    if (m := _MON_DAY_YEAR.search(s)) and m.group(1) in MONTHS:
        return _safe(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
    return None


def parse_total(raw: str | None) -> float | None:
    if not raw:
        return None
    s = re.sub(r"(?i)^\s*(RM|MYR|\$)\s*", "", raw.strip())
    return parse_amount(s)


def to_gold(entities: dict[str, str | None]) -> tuple[dict, dict]:
    gold: dict = {}
    meta: dict = {"address": entities.get("address"), "raw_date": entities.get("date")}
    if company := (entities.get("company") or "").strip():
        gold["merchant_name"] = company
    if (d := parse_date(entities.get("date"))) is not None:
        gold["issue_date"] = d.isoformat()
    if (t := parse_total(entities.get("total"))) is not None:
        gold["total"] = t
    return gold, meta


def records(paths: list[Path], stats: dict[str, int]) -> Iterator[RawRecord]:
    index = 0
    for path in paths:
        for batch in pq.ParquetFile(path).iter_batches(batch_size=32, columns=["image", "objects"]):
            for row in batch.to_pylist():
                entities = row["objects"]["entities"]
                gold, meta = to_gold(entities)
                for key, gold_key in (("date", "issue_date"), ("total", "total")):
                    if entities.get(key) and gold_key not in gold:
                        stats[f"unparsed_{key}"] = stats.get(f"unparsed_{key}", 0) + 1
                yield RawRecord(id=f"sroie-{index:04d}", image_bytes=row["image"]["bytes"], gold=gold, meta=meta)
                index += 1


def prepare(paths: list[Path], out_dir: Path, spec: DatasetSpec) -> int:
    stats: dict[str, int] = {}
    info = {
        "name": spec.name,
        "repo": spec.repo,
        "revision": spec.revision,
        "split": spec.split,
        "license": spec.license,
        "task": "receipt_kie",
        "scored_fields": ["merchant_name", "issue_date", "total"],
        "currency": "MYR",
        "conversion_stats": stats,  # filled while records are written
    }
    return write_processed(out_dir, records(paths, stats), info)
