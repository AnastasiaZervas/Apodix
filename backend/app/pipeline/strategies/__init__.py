"""Extraction strategies and OCR engines, looked up by name.

Each entry is a factory so that importing this module never loads a model or
opens a connection: a strategy is only built when it is actually used.
"""

from __future__ import annotations

from collections.abc import Callable

from app.pipeline.strategies.base import ExtractionResult, OcrEngine, Strategy

STRATEGIES: dict[str, Callable[..., Strategy]] = {}
OCR_ENGINES: dict[str, Callable[..., OcrEngine]] = {}


def register_strategy(name: str):
    def deco(factory: Callable[..., Strategy]) -> Callable[..., Strategy]:
        STRATEGIES[name] = factory
        return factory

    return deco


def register_ocr(name: str):
    def deco(factory: Callable[..., OcrEngine]) -> Callable[..., OcrEngine]:
        OCR_ENGINES[name] = factory
        return factory

    return deco


__all__ = ["ExtractionResult", "OcrEngine", "Strategy", "STRATEGIES", "OCR_ENGINES", "register_strategy",
           "register_ocr"]

from app.pipeline.strategies import catalog as _catalog  # noqa: E402,F401  (registers the names)
