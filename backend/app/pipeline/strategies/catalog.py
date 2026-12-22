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
