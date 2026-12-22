"""P1: an OCR engine reads the image, then a text-only model structures the transcript.

The OCR engine is chosen by name (tesseract, tesseract_lines, greek_ocr, paddle_vl), so the
experiment matrix can cross every OCR engine with every text model without new code.
"""

from __future__ import annotations

from typing import Any

from app.llm.client import LlmClient
from app.llm.prompts import PROMPT_VERSION, ocr_messages
from app.pipeline.strategies.base import ExtractionResult, OcrEngine
from app.pipeline.strategies.llm import _client, run_extraction


class OcrLlmStrategy:
    """P1: OCR first, then a text-only model structures the transcript."""

    name = "ocr_llm"

    def __init__(self, ocr: OcrEngine | str = "tesseract", client: LlmClient | None = None, *,
                 ocr_settings: dict[str, Any] | None = None, guided: bool = True, **llm: Any):
        if isinstance(ocr, str):
            from app.pipeline.strategies import OCR_ENGINES

            ocr = OCR_ENGINES[ocr](**(ocr_settings or {}))
        self.ocr = ocr
        self.client = _client(client, llm)
        self.guided = guided
        self.name = f"ocr_llm[{self.ocr.name}]"

    def extract(self, image: bytes) -> ExtractionResult:
        text = self.ocr.read(image)
        if not text.strip():
            return ExtractionResult(extraction=None, ocr_text=text, error="OCR returned no text")
        return run_extraction(self.client, ocr_messages(text), guided=self.guided, ocr_text=text,
                              usage={"ocr_chars": len(text)})

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "prompt_version": PROMPT_VERSION, "guided_json": self.guided,
                "ocr": self.ocr.describe(), "llm": self.client.describe()}
