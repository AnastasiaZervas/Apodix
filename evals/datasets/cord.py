"""CORD v2: 100 phone photos of Indonesian receipts, with line items and totals.

Merchant name and date are anonymised in the source, so the scored fields are:
    total.total_price      -> total
    sub_total.tax_price    -> vat_total
    menu[*].{nm,cnt,price} -> items (name, quantity, line total)
Amounts are Indonesian rupiah with no minor unit, printed as "60.000",
"1,565,938", "156000" or "365000.00": all integers. A field missing from the
source is left out of gold, so it is not scored, rather than guessed.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pyarrow.parquet as pq

from evals.datasets.common import RawRecord, write_processed

if TYPE_CHECKING:
    from evals.datasets.fetch import DatasetSpec

_THOUSANDS = re.compile(r"\d{1,3}(?:[.,]\d{3})+")
_THOUSANDS_WITH_CENTS = re.compile(r"(\d{1,3}(?:[.,]\d{3})+)[.,]\d{2}")
_PLAIN_WITH_CENTS = re.compile(r"\d+[.,]\d{1,2}")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")


def parse_idr(raw: Any) -> float | None:
    """Rupiah string -> number: '60.000' -> 60000, '1,565,938' -> 1565938, '365000.00' -> 365000."""
    if not isinstance(raw, str):
        return None
    s = re.sub(r"(?i)rp\.?|\s", "", raw)
    sign = -1 if s.startswith("-") else 1
    s = s.lstrip("-+")
    if _THOUSANDS.fullmatch(s):
        value = float(re.sub(r"[.,]", "", s))
    elif m := _THOUSANDS_WITH_CENTS.fullmatch(s):
        value = float(re.sub(r"[.,]", "", m.group(1)))
    elif _PLAIN_WITH_CENTS.fullmatch(s):
        value = float(s.replace(",", "."))
    elif s.isdigit():
        value = float(s)
    else:
        return None
    return sign * value


def parse_count(raw: Any) -> float | None:
    """Quantity strings such as '2', '1 x', 'x2', '2.00'."""
    if not isinstance(raw, str):
        return None
    m = _NUMBER.search(raw)
    return float(m.group(0).replace(",", ".")) if m else None


def _as_list(value: Any) -> list[dict]:
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return [v for v in value if isinstance(v, dict)]
    return []


def to_gold(gt_parse: dict[str, Any]) -> tuple[dict, dict]:
    gold: dict[str, Any] = {}
    meta: dict[str, Any] = {"currency": "IDR"}
    total = gt_parse.get("total") if isinstance(gt_parse.get("total"), dict) else {}
    sub = gt_parse.get("sub_total") if isinstance(gt_parse.get("sub_total"), dict) else {}

    if (t := parse_idr(total.get("total_price"))) is not None:
        gold["total"] = t
    if (v := parse_idr(sub.get("tax_price"))) is not None:
        gold["vat_total"] = v

    items = []
    for it in _as_list(gt_parse.get("menu")):
        name = it.get("nm")
        price = parse_idr(it.get("price"))
        if not isinstance(name, str) or price is None:
            continue
        item: dict[str, Any] = {"name": name.strip(), "total": price}
        if (q := parse_count(it.get("cnt"))) is not None:
            item["quantity"] = q
        if (u := parse_idr(it.get("unitprice"))) is not None:
            item["unit_price"] = u
        items.append(item)
    if items:
        gold["items"] = items

    for key, src in (("subtotal", sub.get("subtotal_price")), ("service", sub.get("service_price")),
                     ("discount", sub.get("discount_price")), ("cash", total.get("cashprice")),
                     ("change", total.get("changeprice"))):
        if (value := parse_idr(src)) is not None:
            meta[key] = value
    return gold, meta


def records(paths: list[Path]) -> Iterator[RawRecord]:
    index = 0
    for path in paths:
        for batch in pq.ParquetFile(path).iter_batches(batch_size=16, columns=["image", "ground_truth"]):
            for row in batch.to_pylist():
                gold, meta = to_gold(json.loads(row["ground_truth"])["gt_parse"])
                yield RawRecord(id=f"cord-{index:03d}", image_bytes=row["image"]["bytes"], gold=gold, meta=meta)
                index += 1


def prepare(paths: list[Path], out_dir: Path, spec: DatasetSpec) -> int:
    info = {
        "name": spec.name,
        "repo": spec.repo,
        "revision": spec.revision,
        "split": spec.split,
        "license": spec.license,
        "task": "receipt_kie",
        "scored_fields": ["total", "vat_total", "items"],
        "currency": "IDR",
    }
    return write_processed(out_dir, records(paths), info)
