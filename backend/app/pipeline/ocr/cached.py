"""Replay OCR transcripts from earlier evaluation runs instead of reading the image again.

Every OCR run records each transcript with the SHA-256 of the image it read
(evals/reports/runs/<run>/raw/predictions.jsonl). This engine looks transcripts up by
the same hash. It is how the experiment matrix keeps one model on the GPU at a time:
PaddleOCR-VL transcribes everything first, then the text model is served alone and
structures the cached transcripts. It also saves re-running a slow CPU OCR for every
text model. An image with no cached transcript is an error, never a silent empty read.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

RUNS_ROOT = Path(__file__).resolve().parents[4] / "evals" / "reports" / "runs"


class CachedOcrEngine:
    def __init__(self, runs: list[str] | str, *, root: Path | str = RUNS_ROOT, name: str | None = None):
        self.runs = [runs] if isinstance(runs, str) else list(runs)
        self.root = Path(root)
        self.texts: dict[str, str] = {}
        engines: set[str] = set()
        for run in self.runs:
            run_dir = self.root / run
            rows = (run_dir / "raw" / "predictions.jsonl").read_text(encoding="utf-8").splitlines()
            for row in map(json.loads, rows):
                sha = (row.get("usage") or {}).get("image_sha256")
                if sha and row.get("error") is None:
                    self.texts[sha] = row.get("text") or ""
            config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
            engines.add(config["predictor"].get("name", "?"))
            self._source = config["predictor"]
        if len(engines) != 1:
            raise ValueError(f"cached runs must come from one OCR engine, got {sorted(engines)}")
        self.engine = engines.pop()
        self.name = name or self.engine  # reports show the engine that actually read the image

    def read(self, image: bytes) -> str:
        sha = hashlib.sha256(image).hexdigest()
        if sha not in self.texts:
            raise KeyError(f"no cached {self.engine} transcript for image {sha[:12]} in runs {self.runs}")
        return self.texts[sha]

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "cached_from_runs": self.runs, "engine": self._source}
