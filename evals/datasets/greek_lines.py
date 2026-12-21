"""Greek OCR lines (seal04 test): printed Greek text lines with exact transcriptions.

Used to measure how well each OCR engine reads Greek, as character error rate.
Each sample is one line image; gold is {"text": <NFC transcription>}. The
script class (modern monotonic Greek, polytonic, mixed Greek-Latin, ...) is kept
in meta so results can be reported per class: modern monotonic Greek is what
receipts are printed in.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING

import pyarrow.parquet as pq

from evals.datasets.common import RawRecord, write_processed

if TYPE_CHECKING:
    from evals.datasets.fetch import DatasetSpec

COLUMNS = ["image", "gt_nfc", "script_class", "line_id", "source_dataset"]


def records(paths: list[Path]) -> Iterator[RawRecord]:
    index = 0
    for path in paths:
        for batch in pq.ParquetFile(path).iter_batches(batch_size=256, columns=COLUMNS):
            for row in batch.to_pylist():
                yield RawRecord(
                    id=f"line-{index:05d}",
                    image_bytes=row["image"]["bytes"],
                    gold={"text": row["gt_nfc"]},
                    meta={
                        "script_class": row["script_class"],
                        "line_id": row["line_id"],
                        "source": row["source_dataset"],
                    },
                )
                index += 1


def prepare(paths: list[Path], out_dir: Path, spec: DatasetSpec) -> int:
    info = {
        "name": spec.name,
        "repo": spec.repo,
        "revision": spec.revision,
        "split": spec.split,
        "license": spec.license,
        "task": "ocr_line",
        "scored_fields": ["text"],
    }
    return write_processed(out_dir, records(paths), info)
