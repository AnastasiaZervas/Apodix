"""The contract every extraction strategy and OCR engine implements.

A strategy turns receipt image bytes into a `ReceiptExtraction`; an OCR engine
turns image bytes into text. The API, the evaluation runner and the experiment
matrix only ever talk to these two interfaces, so pipelines (regex v1,
OCR -> LLM, VLM, VLM + OCR cross-check) are interchangeable and measured the
same way.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from app.schemas import ReceiptExtraction


@dataclass
class ExtractionResult:
    extraction: ReceiptExtraction | None  # None: the strategy failed or produced invalid output
    ocr_text: str | None = None  # transcript the strategy read, if any (kept for audit and confidence)
    error: str | None = None
    usage: dict[str, Any] = field(default_factory=dict)  # tokens, model calls, ...
    # Evidence for per-field confidence (app.pipeline.confidence), kept apart from what the
    # strategy read: an OCR transcript made independently of the extraction (P3), and the
    # critical fields of a second, differently-configured extraction pass.
    evidence_text: str | None = None
    second_pass: dict[str, Any] | None = None


@runtime_checkable
class Strategy(Protocol):
    name: str

    def extract(self, image: bytes) -> ExtractionResult: ...

    def describe(self) -> dict[str, Any]:
        """Everything needed to reproduce a run: model id and revision, prompts version, flags."""
        ...


@runtime_checkable
class OcrEngine(Protocol):
    name: str

    def read(self, image: bytes) -> str: ...

    def describe(self) -> dict[str, Any]: ...
