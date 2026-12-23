"""P1: an OCR engine reads the image, then a text-only model structures the transcript.

The OCR engine is chosen by name (tesseract, tesseract_lines, greek_ocr, paddle_vl), so the
experiment matrix can cross every OCR engine with every text model without new code.
"""

from __future__ import annotations

import time
from typing import Any

from app.llm.client import LlmClient
from app.llm.prompts import PROMPT_VERSION, ocr_messages, system_prompt
from app.pipeline.strategies.base import ExtractionResult, OcrEngine
from app.pipeline.strategies.llm import _client, run_extraction


class OcrLlmStrategy:
    """P1: OCR first, then a text-only model structures the transcript."""

    name = "ocr_llm"

    def __init__(self, ocr: OcrEngine | str = "tesseract", client: LlmClient | None = None, *,
                 ocr_settings: dict[str, Any] | None = None, guided: bool = True,
                 prompt: str = PROMPT_VERSION, salvage: bool = False, **llm: Any):
        if isinstance(ocr, str):
            from app.pipeline.strategies import OCR_ENGINES

            ocr = OCR_ENGINES[ocr](**(ocr_settings or {}))
        self.ocr = ocr
        self.client = _client(client, llm)
        self.guided = guided
        system_prompt(prompt)  # an unknown version fails here, not on the first receipt
        self.prompt, self.salvage = prompt, salvage
        self.name = f"ocr_llm[{self.ocr.name}]"

    def extract(self, image: bytes) -> ExtractionResult:
        t0 = time.perf_counter()
        text = self.ocr.read(image)
        ocr_s = round(time.perf_counter() - t0, 4)  # near zero for cached transcripts: see the latency probe
        if not text.strip():
            return ExtractionResult(extraction=None, ocr_text=text, error="OCR returned no text",
                                    usage={"ocr_s": ocr_s})
        return run_extraction(self.client, ocr_messages(text, self.prompt), guided=self.guided, ocr_text=text,
                              usage={"ocr_chars": len(text), "ocr_s": ocr_s}, prompt=self.prompt,
                              salvage=self.salvage)

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "prompt_version": self.prompt, "salvage": self.salvage, "guided_json": self.guided,
                "ocr": self.ocr.describe(), "llm": self.client.describe()}
