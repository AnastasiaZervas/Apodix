"""OCR engines that read a receipt one line at a time, on top of `lines.page_lines`.

tesseract_lines  Tesseract told each crop is a single line (--psm 7). EXP-000 showed this
                 setting nearly halves Tesseract's error rate on Greek lines.
greek_ocr        fffoivos/greek-ocr v0.11, a small CTC line recogniser trained on Greek
                 print (CPU, 15-60 MB). Needs the optional toolkit: requirements-ocr.txt.

Both share the segmenter, so a difference between them is a difference in recognition.
"""

from __future__ import annotations

import importlib.metadata
import os
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from app.pipeline.ocr.lines import MAX_PIXELS, page_lines
from app.pipeline.ocr.tesseract import TesseractEngine

SEGMENTER = "projection-v2"  # bump when lines.py changes behaviour (v2: input capped at 4 MP)

# Pinned: the model release and the toolkit commit that can load it (codec v2.1+t0 needs e1eb758 or later).
GREEK_OCR_REPO = "fffoivos/greek-ocr"
GREEK_OCR_REVISION = "2a7810267f876edff9ab7fb483efb8eb0ea1bdea"  # v0.11
GREEK_OCR_TOOLKIT_COMMIT = "4716dd244c7f05deb22b220beab3cb15ee079ec2"
LINE_HEIGHT = 48  # the recogniser's input height
# One forward pass pads its strips to the widest one, so its memory grows with count x widest width.
# 32 strips of ~2,000 px peaked at 6.5 GB for one receipt, and three workers together were killed for
# running out of memory (EXP-001, 2026-12-23). Batches are now capped by padded width instead of count.
MAX_BATCH_WIDTH = 8192
# No printed receipt line is this wide at 48 px high (the widest measured: 4,939 px). Wider "lines" are
# background texture of a photo; one of 13,307 px took the recogniser past 6 GB (CORD, 2026-12-23).
MAX_STRIP_WIDTH = 8192
GREEK_OCR_CACHE = Path(os.environ.get("APODIX_CACHE", Path.home() / ".cache" / "apodix")) / "greek-ocr"


@dataclass
class LineTesseractEngine:
    name: str = "tesseract_lines"
    tesseract: TesseractEngine = field(default_factory=lambda: TesseractEngine(name="tesseract_line", psm=7))

    def read(self, image: bytes) -> str:
        crops, _ = page_lines(image)
        return "\n".join(self.tesseract.read_array(c).strip() for c in crops)

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "segmenter": SEGMENTER, "recogniser": self.tesseract.describe()}


def width_batches(widths: list[int], max_count: int, max_width: int = MAX_BATCH_WIDTH) -> list[list[int]]:
    """Indices grouped narrowest first, each group at most `max_count` strips and at most `max_width`
    padded pixels wide (count x widest), so peak memory is bounded whatever the receipt. A strip wider
    than `max_width` goes alone."""
    batches: list[list[int]] = []
    for i in sorted(range(len(widths)), key=lambda k: widths[k]):
        cur = batches[-1] if batches else None
        if cur and len(cur) < max_count and (len(cur) + 1) * widths[i] <= max_width:
            cur.append(i)
        else:
            batches.append([i])
    return batches


def to_strip(crop: np.ndarray, height: int = LINE_HEIGHT) -> np.ndarray:
    """Grayscale line crop -> height×W float32 array with 1.0 = white (the recogniser's input)."""
    h, w = crop.shape[:2]
    new_w = max(1, round(w * height / max(1, h)))
    resized = cv2.resize(crop, (new_w, height), interpolation=cv2.INTER_AREA if h > height else cv2.INTER_CUBIC)
    return resized.astype(np.float32) / 255.0


@dataclass
class GreekOcrEngine:
    """Line recogniser from github.com/fffoivos/greek-ocr-toolkit, with our segmenter in front.

    `recognizer` can be injected (tests); otherwise the release is downloaded from the Hugging
    Face cache (or read from APODIX_GREEK_OCR_DIR) and loaded on first use. Torch threads are
    capped so parallel evaluation workers do not oversubscribe the CPU.
    """

    name: str = "greek_ocr"
    size: str = "x2"
    model_dir: Path | None = field(default_factory=lambda: _env_path("APODIX_GREEK_OCR_DIR"))
    torch_threads: int = 2
    batch_size: int = 32
    device: str = field(default_factory=lambda: os.environ.get("APODIX_GREEK_OCR_DEVICE", "cpu"))  # or "cuda"
    recognizer: Any = None
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def _load(self) -> Any:
        with self._lock:
            if self.recognizer is None:
                try:
                    import torch
                    from greekocr.deploy.docling_plugin.recognizer.inference import Recognizer
                except ImportError as exc:
                    raise RuntimeError("greek_ocr needs the optional OCR dependencies: "
                                       "pip install -r requirements-ocr.txt") from exc
                if self.device == "cuda" and not torch.cuda.is_available():
                    raise RuntimeError("greek_ocr on the GPU needs the CUDA build of torch: pip install torch==2.16.0 "
                                       "--index-url https://download.pytorch.org/whl/cu132")
                torch.set_num_threads(self.torch_threads)
                self.recognizer = Recognizer(str(self._release_dir()), device=self.device)
        return self.recognizer

    def _release_dir(self) -> Path:
        if self.model_dir is not None:
            return self.model_dir / self.size if (self.model_dir / self.size).is_dir() else self.model_dir
        from huggingface_hub import snapshot_download

        # The toolkit refuses symlinked release files (the Hugging Face cache is all symlinks) and
        # checks every file's SHA-256 against the release manifest: download real files instead.
        root = GREEK_OCR_CACHE / GREEK_OCR_REVISION
        snapshot_download(GREEK_OCR_REPO, revision=GREEK_OCR_REVISION, allow_patterns=[f"{self.size}/*"],
                          local_dir=root)
        return root / self.size

    def read_lines(self, image: bytes) -> list[tuple[str, float]]:
        crops, _ = page_lines(image)
        if not crops:
            return []
        strips = [to_strip(c) for c in crops]
        recognizer = self._load()
        out: list[tuple[str, float]] = [("", 0.0)] * len(strips)
        keep = [i for i, s in enumerate(strips) if s.shape[1] <= MAX_STRIP_WIDTH]  # the rest stay empty
        for kept in width_batches([strips[i].shape[1] for i in keep], self.batch_size):
            batch = [keep[k] for k in kept]
            for i, res in zip(batch, recognizer.recognize([strips[i] for i in batch], bs=len(batch)), strict=True):
                out[i] = res
        return out

    def read(self, image: bytes) -> str:
        return "\n".join(text for text, _ in self.read_lines(image))

    def describe(self) -> dict[str, Any]:
        try:
            toolkit = importlib.metadata.version("greek-ocr-toolkit")
        except importlib.metadata.PackageNotFoundError:
            toolkit = None
        return {"name": self.name, "model": f"{GREEK_OCR_REPO}/{self.size}", "revision": GREEK_OCR_REVISION,
                "toolkit": toolkit, "toolkit_commit": GREEK_OCR_TOOLKIT_COMMIT, "segmenter": SEGMENTER,
                "line_height": LINE_HEIGHT, "device": self.device, "torch_threads": self.torch_threads,
                "max_batch_width": MAX_BATCH_WIDTH, "max_strip_width": MAX_STRIP_WIDTH, "max_pixels": MAX_PIXELS}


def _env_path(var: str) -> Path | None:
    value = os.environ.get(var)
    return Path(value) if value else None
