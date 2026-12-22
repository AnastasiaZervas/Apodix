"""The one on-disk format every evaluation dataset is converted into.

data/processed/<name>/
    annotations.jsonl   one JSON object per sample: {"id", "image", "gold", "meta"}
    images/<id>.<ext>   the original image bytes, never re-encoded
    INFO.json           dataset name, source revision, sample count, scored fields

`gold` uses the field names of `app.schemas.ReceiptExtraction` (plus "text" for
OCR line datasets), so a prediction and its ground truth can be compared field by
field without any per-dataset glue in the metrics code.
"""

from __future__ import annotations

import json
import shutil
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = REPO_ROOT / "data"
MANIFEST_PATH = DATA_ROOT / "MANIFEST.yaml"


@dataclass(frozen=True)
class Sample:
    """One evaluation example: an image and the values a perfect reader would return."""

    id: str
    image: Path
    gold: dict[str, Any]
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RawRecord:
    """What a dataset converter yields before anything is written to disk."""

    id: str
    image_bytes: bytes
    gold: dict[str, Any]
    meta: dict[str, Any] = field(default_factory=dict)


def image_extension(data: bytes) -> str:
    """Pick the file extension from the image's magic bytes."""
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:4] in (b"II*\x00", b"MM\x00*"):
        return "tif"
    raise ValueError("unknown image format")


def write_processed(
    out_dir: Path,
    records: Iterable[RawRecord],
    info: dict[str, Any],
) -> int:
    """Write records into `out_dir`, replacing any previous version atomically.

    Everything is written to a sibling temporary directory first and swapped in
    at the end, so an interrupted run never leaves a half-written dataset behind.
    """
    tmp = out_dir.with_name(out_dir.name + ".tmp")
    if tmp.exists():
        shutil.rmtree(tmp)
    (tmp / "images").mkdir(parents=True)

    count = 0
    seen: set[str] = set()
    with (tmp / "annotations.jsonl").open("w", encoding="utf-8") as ann:
        for rec in records:
            if rec.id in seen:
                raise ValueError(f"duplicate sample id {rec.id!r}")
            seen.add(rec.id)
            rel = f"images/{rec.id}.{image_extension(rec.image_bytes)}"
            (tmp / rel).write_bytes(rec.image_bytes)
            row = {"id": rec.id, "image": rel, "gold": rec.gold, "meta": rec.meta}
            ann.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            count += 1

    (tmp / "INFO.json").write_text(
        json.dumps({**info, "samples": count}, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    if out_dir.exists():
        shutil.rmtree(out_dir)
    tmp.rename(out_dir)
    return count


def iter_processed(out_dir: Path) -> Iterator[Sample]:
    with (out_dir / "annotations.jsonl").open(encoding="utf-8") as ann:
        for line in ann:
            row = json.loads(line)
            yield Sample(id=row["id"], image=out_dir / row["image"], gold=row["gold"], meta=row.get("meta", {}))


def load(name: str, data_root: Path = DATA_ROOT, limit: int | None = None) -> list[Sample]:
    """Load a prepared (data/processed/) or generated (data/synthetic/) dataset.

    `limit` takes the first N samples, in stable order, for quick runs.
    """
    candidates = [data_root / "processed" / name, data_root / "synthetic" / name]
    out_dir = next((d for d in candidates if (d / "annotations.jsonl").exists()), None)
    if out_dir is None:
        hint = (
            "python scripts/generate_gr_synth.py"
            if name.startswith("gr_synth")
            else f"python scripts/fetch_data.py --only {name}"
        )
        raise FileNotFoundError(f"dataset {name!r} is not prepared under {data_root}. Run: {hint}")
    samples: list[Sample] = []
    for sample in iter_processed(out_dir):
        samples.append(sample)
        if limit is not None and len(samples) >= limit:
            break
    return samples
