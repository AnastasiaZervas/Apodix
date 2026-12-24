"""P3: an extraction strategy (normally the best VLM) cross-checked by an independent OCR read.

The VLM decides the values; the OCR engine only supplies evidence. Each critical field
gets a confidence from checks the model cannot talk its way through: the validators
(ΑΦΜ checksum, VAT and total arithmetic) and whether the value is actually visible in
an OCR transcript that was made without the model. Optionally a second VLM pass at a
different image size votes on the critical fields.

The OCR runs on the CPU while the model works on the GPU, so the check costs little
wall time. The evaluation measures whether the confidence is worth having: AUROC, and
precision and coverage of auto-approval (evals/metrics.py, calibration).
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from app.pipeline.strategies.base import ExtractionResult, OcrEngine, Strategy
from app.schemas import CRITICAL_FIELDS


class CrossCheckStrategy:
    name = "vlm_crosscheck"

    def __init__(
        self,
        primary: Strategy | str = "vlm",
        ocr: OcrEngine | str = "tesseract_lines",
        *,
        ocr_settings: dict[str, Any] | None = None,
        second_pass_max_side: int | None = None,
        **primary_settings: Any,
    ):
        from app.pipeline.strategies import OCR_ENGINES, STRATEGIES

        self.primary = STRATEGIES[primary](**primary_settings) if isinstance(primary, str) else primary
        self.ocr = OCR_ENGINES[ocr](**(ocr_settings or {})) if isinstance(ocr, str) else ocr
        self.second: Strategy | None = None
        if second_pass_max_side:
            if not isinstance(primary, str):
                raise ValueError("a second pass needs the primary strategy given by name")
            self.second = STRATEGIES[primary](**{**primary_settings, "max_side": second_pass_max_side})
        self.name = f"crosscheck[{self.primary.name}+{self.ocr.name}{'+2pass' if self.second else ''}]"

    def extract(self, image: bytes) -> ExtractionResult:
        def timed_ocr() -> tuple[str, float]:
            t0 = time.perf_counter()
            return self.ocr.read(image), time.perf_counter() - t0

        with ThreadPoolExecutor(max_workers=3) as pool:
            ocr_job = pool.submit(timed_ocr)  # runs on the CPU while the model works on the GPU
            second_job = pool.submit(self.second.extract, image) if self.second else None
            result = self.primary.extract(image)
            try:
                evidence, ocr_s = ocr_job.result()
                result.usage["ocr_s"] = round(ocr_s, 4)
            except Exception as exc:  # no evidence lowers confidence; it must not lose the extraction
                evidence = None
                result.usage["evidence_error"] = f"{type(exc).__name__}: {exc}"[:300]
            second = second_job.result() if second_job else None
        result.evidence_text = evidence
        if second is not None and second.extraction is not None:
            values = second.extraction.model_dump(mode="json")
            result.second_pass = {f: values[f] for f in CRITICAL_FIELDS}
        return result

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "primary": self.primary.describe(), "evidence_ocr": self.ocr.describe(),
                "second_pass": self.second.describe() if self.second else None}
