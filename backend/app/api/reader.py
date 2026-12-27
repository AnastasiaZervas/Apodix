"""The bridge between the API and a reading pipeline: photo in, extraction and per-field confidence out.

The same `assess` the evaluation scores is the one the API applies, so the confidence a user sees is the
confidence that was measured.
"""

from __future__ import annotations

import io
import threading
import time
from typing import Any

from PIL import Image, ImageOps

from app.api.settings import Settings
from app.pipeline.confidence import ConfidenceReport, assess
from app.pipeline.strategies import STRATEGIES, ExtractionResult

NEEDS_OCR = {"ocr_llm", "vlm_crosscheck"}
TAKES_PROMPT = {"ocr_llm", "vlm"}  # the strategies measured with a chosen prompt version (EXP-001c, EXP-002)
INDEPENDENT_OCR = {"vlm_crosscheck"}  # the OCR is evidence beside the reading, not the model's input


def ocr_is_independent(pipeline: dict[str, Any] | None) -> bool:
    """Whether a stored receipt's transcript confirms its reading (see app.pipeline.confidence)."""
    return (pipeline or {}).get("strategy") in INDEPENDENT_OCR


def clean_photo(raw: bytes, max_side: int = 2400) -> bytes:
    """Decode, turn upright, drop all metadata, re-encode as JPEG.

    Phone photos carry EXIF (location, device, time); the stored copy keeps none of it. The orientation
    tag is applied first, so a photo taken sideways is read upright. Raises ValueError for non-images."""
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception as exc:  # PIL raises several types for bad input
        raise ValueError("not an image") from exc
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((max_side, max_side))
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=92)  # no exif= argument: no metadata is written
    return out.getvalue()


class Reader:
    """Builds the configured strategy once, on first use, and reads receipts with it."""

    def __init__(self, settings: Settings, strategy: Any = None):
        self.settings = settings
        self._strategy = strategy
        self._lock = threading.Lock()

    def strategy(self) -> Any:
        with self._lock:
            if self._strategy is None:
                s = self.settings
                kwargs: dict[str, Any] = {"model": s.llm_model, "base_url": s.llm_base_url}
                if s.strategy in NEEDS_OCR:
                    kwargs["ocr"] = s.ocr
                if s.strategy in TAKES_PROMPT:
                    kwargs |= {"prompt": s.prompt, "salvage": s.salvage}
                self._strategy = STRATEGIES[s.strategy](**kwargs)
        return self._strategy

    def read(self, photo: bytes) -> tuple[ExtractionResult, ConfidenceReport | None, dict[str, float]]:
        t0 = time.perf_counter()
        result = self.strategy().extract(photo)
        report = None
        if result.extraction is not None:
            independent = result.evidence_text is not None
            evidence = result.evidence_text if independent else result.ocr_text
            report = assess(result.extraction, ocr_text=evidence, ocr_independent=independent,
                            second_pass=result.second_pass)
        timings = {k: result.usage[k] for k in ("ocr_s", "llm_s") if k in result.usage}
        timings["total_s"] = round(time.perf_counter() - t0, 4)
        return result, report, timings

    def describe(self) -> dict[str, Any]:
        s = self.settings
        out = {"strategy": s.strategy, "ocr": s.ocr if s.strategy in NEEDS_OCR else None, "model": s.llm_model}
        if s.strategy in TAKES_PROMPT:
            out |= {"prompt": s.prompt, "salvage": s.salvage}
        return out
