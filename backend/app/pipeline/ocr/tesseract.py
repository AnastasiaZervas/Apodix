"""Tesseract OCR engine (the `tesseract` command line program, 5.x).

Defaults reproduce Apodix v1 (ocr/TesseractManager.kt): languages ell+eng,
LSTM engine only (--oem 1), automatic page segmentation (--psm 3), 300 dpi,
interword spaces preserved. The Greek and English models are the ones v1
bundled (v1-android/app/src/main/assets/tessdata), unless APODIX_TESSDATA_DIR
points elsewhere.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[4]
V1_TESSDATA = REPO_ROOT / "v1-android" / "app" / "src" / "main" / "assets" / "tessdata"


def default_tessdata_dir() -> Path | None:
    env = os.environ.get("APODIX_TESSDATA_DIR")
    if env:
        return Path(env)
    return V1_TESSDATA if V1_TESSDATA.is_dir() else None


@cache
def tesseract_version() -> str:
    exe = shutil.which("tesseract")
    if exe is None:
        raise RuntimeError("tesseract is not installed (Debian/Ubuntu: apt install tesseract-ocr)")
    out = subprocess.run([exe, "--version"], capture_output=True, text=True, check=True)
    return (out.stdout or out.stderr).splitlines()[0].strip()


@dataclass
class TesseractEngine:
    name: str = "tesseract"
    langs: str = "ell+eng"
    psm: int = 3
    oem: int = 1
    dpi: int = 300
    tessdata_dir: Path | None = field(default_factory=default_tessdata_dir)
    timeout_s: float = 120.0

    def _args(self) -> list[str]:
        args = ["tesseract", "stdin", "stdout", "-l", self.langs, "--oem", str(self.oem), "--psm", str(self.psm),
                "--dpi", str(self.dpi), "-c", "preserve_interword_spaces=1"]
        if self.tessdata_dir is not None:
            args += ["--tessdata-dir", str(self.tessdata_dir)]
        return args

    def read_array(self, img: np.ndarray) -> str:
        ok, png = cv2.imencode(".png", img)
        if not ok:
            raise ValueError("could not encode image for tesseract")
        return self.read(png.tobytes())

    def read(self, image: bytes) -> str:
        tesseract_version()  # clear error if the program is missing
        # One thread per call: the evaluation runs several calls in parallel instead.
        env = {**os.environ, "OMP_THREAD_LIMIT": "1"}
        proc = subprocess.run(self._args(), input=image, capture_output=True, timeout=self.timeout_s, env=env)
        if proc.returncode != 0:
            raise RuntimeError(f"tesseract failed: {proc.stderr.decode(errors='replace').strip()[:300]}")
        return proc.stdout.decode("utf-8", errors="replace")

    def describe(self) -> dict[str, Any]:
        models = {}
        if self.tessdata_dir is not None:
            for lang in self.langs.split("+"):
                f = self.tessdata_dir / f"{lang}.traineddata"
                if f.exists():
                    models[f.name] = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
        return {"name": self.name, "engine": tesseract_version(), "langs": self.langs, "psm": self.psm,
                "oem": self.oem, "dpi": self.dpi, "tessdata": _portable(self.tessdata_dir), "models": models}


def _portable(path: Path | None) -> str | None:
    """Repo-relative path when possible: reports are published and must not leak local paths."""
    if path is None:
        return None
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return path.name
