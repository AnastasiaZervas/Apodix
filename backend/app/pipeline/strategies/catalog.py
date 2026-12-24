"""Names of every strategy and OCR engine. Imports happen inside the factories, so listing
the catalogue loads no model and needs no optional dependency."""

from __future__ import annotations

from typing import Any

from app.pipeline.strategies import register_ocr, register_strategy


@register_strategy("regex_v1")
def _regex_v1(**kwargs: Any):
    from app.pipeline.strategies.regex_v1 import RegexV1Strategy

    return RegexV1Strategy(**kwargs)


@register_strategy("regex_v1_raw")
def _regex_v1_raw(**kwargs: Any):
    """Ablation: v1 rules and OCR on the unprocessed image (no paper detection, no Sauvola)."""
    from app.pipeline.strategies.regex_v1 import RegexV1Strategy

    strategy = RegexV1Strategy(use_v1_scan=False, **kwargs)
    strategy.name = "regex_v1_raw"
    return strategy


@register_strategy("vlm")
def _vlm(**kwargs: Any):
    """P2: a vision-language model reads the photo and fills the schema (guided JSON)."""
    from app.pipeline.strategies.llm import VlmStrategy

    return VlmStrategy(**kwargs)


@register_strategy("vlm_nuextract")
def _vlm_nuextract(**kwargs: Any):
    """P2 for NuExtract3 / NuExtract-2.0: photo plus JSON template, the models' native interface."""
    from app.pipeline.strategies.llm import NuExtractStrategy

    return NuExtractStrategy(**kwargs)


@register_strategy("ocr_llm")
def _ocr_llm(**kwargs: Any):
    """P1: OCR engine (ocr=<engine name>) then a text model structures the transcript."""
    from app.pipeline.strategies.ocr_llm import OcrLlmStrategy

    return OcrLlmStrategy(**kwargs)


@register_strategy("vlm_crosscheck")
def _vlm_crosscheck(**kwargs: Any):
    """P3: a strategy (default vlm) plus an independent OCR read (default tesseract_lines) as evidence."""
    from app.pipeline.strategies.crosscheck import CrossCheckStrategy

    return CrossCheckStrategy(**kwargs)


@register_ocr("tesseract")
def _tesseract(**kwargs: Any):
    """v1 settings: whole page, automatic layout analysis (--psm 3)."""
    from app.pipeline.ocr.tesseract import TesseractEngine

    return TesseractEngine(**kwargs)


@register_ocr("tesseract_line")
def _tesseract_line(**kwargs: Any):
    """Same models, told the image is one line of text (--psm 7): the fair setting for line crops."""
    from app.pipeline.ocr.tesseract import TesseractEngine

    return TesseractEngine(name="tesseract_line", psm=7, **kwargs)


@register_ocr("tesseract_lines")
def _tesseract_lines(**kwargs: Any):
    """Our line segmenter, then Tesseract on each line (--psm 7)."""
    from app.pipeline.ocr.line_engines import LineTesseractEngine

    return LineTesseractEngine(**kwargs)


@register_ocr("greek_ocr")
def _greek_ocr(**kwargs: Any):
    """Our line segmenter, then the fffoivos/greek-ocr x2 recogniser (CPU)."""
    from app.pipeline.ocr.line_engines import GreekOcrEngine

    return GreekOcrEngine(**kwargs)


@register_ocr("greek_ocr_x1")
def _greek_ocr_x1(**kwargs: Any):
    """The smallest greek-ocr recogniser (3.8 M parameters): the speed end of the trade-off."""
    from app.pipeline.ocr.line_engines import GreekOcrEngine

    return GreekOcrEngine(name="greek_ocr_x1", size="x1", **kwargs)


@register_ocr("paddle_vl")
def _paddle_vl(**kwargs: Any):
    """PaddleOCR-VL-1.8 (0.9B VLM, GPU) served by vLLM, whole receipt with the "OCR:" prompt."""
    from app.pipeline.ocr.paddle_vl import PaddleVlOcrEngine

    return PaddleVlOcrEngine(**kwargs)


@register_ocr("ppocr_el")
def _ppocr_el(**kwargs: Any):
    """PP-OCRv5 with the official Greek recogniser, through RapidOCR on ONNX Runtime (GPU by default)."""
    from app.pipeline.ocr.ppocr import PpOcrEngine

    return PpOcrEngine(**kwargs)


@register_ocr("cached")
def _cached(**kwargs: Any):
    """Transcripts replayed from earlier OCR runs (runs=[run ids]), matched by image hash."""
    from app.pipeline.ocr.cached import CachedOcrEngine

    return CachedOcrEngine(**kwargs)
