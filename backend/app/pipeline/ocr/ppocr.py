"""PP-OCRv5 with its official Greek recogniser, run by RapidOCR on ONNX Runtime (GPU or CPU).

Two small models from PaddlePaddle, pinned to Hugging Face commits: a text detector that finds
the text regions on the page (the mobile one by default, see `PpOcrEngine.det`), and the Greek
recogniser (el_PP-OCRv5_mobile_rec, 7.8 MB) that reads each region. PP-OCRv6 has no Greek model,
so v5 is the current one for Greek.

The detector returns regions, not lines: one receipt line such as «ΚΡΑΣΙ ΧΥΜΑ ... 14,64» comes
back as two regions. `group_lines` joins regions that share a line, so the text model downstream
gets one line per printed line, as from every other OCR engine.

On the GPU, ONNX Runtime's defaults grow its memory pool in powers of two and benchmark every
convolution algorithm with large workspaces: 2.6 GB in the first smoke test. The pool is therefore
capped at 2 GB, grown only by what is requested, and algorithms are picked by heuristic; with the
mobile detector at 1,600 px the engine uses about 0.7 GB, so it fits next to the text model and
the embedding model. The models are downloaded as real files to
~/.cache/apodix/ppocr/<repo>/<revision> (APODIX_CACHE).
"""

from __future__ import annotations

import os
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import cv2
import numpy as np

PPOCR_DETECTORS = {  # text detectors: server is larger and more accurate, mobile far lighter on the GPU
    "server": ("PaddlePaddle/PP-OCRv5_server_det_onnx", "dcf248c4dcc064c6d030db241255f9e8fbc6733a"),
    "mobile": ("PaddlePaddle/PP-OCRv5_mobile_det_onnx", "e6f4fa85f00e168c862bc462aebca69eef9b3d3d"),
}
PPOCR_REC_EL = ("PaddlePaddle/el_PP-OCRv5_mobile_rec_onnx", "8152b89d2ee0e1d4c92decab75fe75e5e3d836b6")
PPOCR_CACHE = Path(os.environ.get("APODIX_CACHE", Path.home() / ".cache" / "apodix")) / "ppocr"
SAME_LINE = 0.5  # regions whose vertical centres differ by less than this share of their height share a line
GPU_MEM_LIMIT = 2 << 30  # ONNX Runtime's CUDA arena, in bytes; 1 GB was too small for tall receipts (330 MB tensors)


def group_lines(boxes: Any, texts: Any, scores: Any) -> list[tuple[str, float]]:
    """Join detected regions into printed lines: top to bottom, and left to right within a line.

    `boxes` are quadrilaterals (4 corner points each), as the detector returns them."""
    items = []
    for box, text, score in zip(boxes, texts, scores, strict=True):
        pts = np.asarray(box, dtype=float).reshape(-1, 2)
        top, bottom = pts[:, 1].min(), pts[:, 1].max()
        items.append({"cy": (top + bottom) / 2, "h": max(bottom - top, 1.0), "x": pts[:, 0].min(),
                      "text": str(text).strip(), "score": float(score)})
    lines: list[list[dict]] = []
    for it in sorted(items, key=lambda i: i["cy"]):
        last = lines[-1] if lines else None
        if last and abs(it["cy"] - np.mean([i["cy"] for i in last])) < SAME_LINE * min(
                it["h"], np.mean([i["h"] for i in last])):
            last.append(it)
        else:
            lines.append([it])
    out = []
    for line in lines:
        parts = [i for i in sorted(line, key=lambda i: i["x"]) if i["text"]]
        if parts:
            out.append((" ".join(i["text"] for i in parts), float(np.mean([i["score"] for i in parts]))))
    return out


def write_keys(inference_yml: Path, keys_txt: Path) -> Path:
    """The recogniser's character list is in its official inference.yml; RapidOCR wants a text file."""
    import yaml

    chars = yaml.safe_load(inference_yml.read_text(encoding="utf-8"))["PostProcess"]["character_dict"]
    keys_txt.write_text("".join(f"{c}\n" for c in chars), encoding="utf-8")
    return keys_txt


@dataclass
class PpOcrEngine:
    """Greek PP-OCRv5 through RapidOCR. `device` is "cuda" (default, APODIX_PPOCR_DEVICE) or "cpu"."""

    name: str = "ppocr_el"
    device: str = field(default_factory=lambda: os.environ.get("APODIX_PPOCR_DEVICE", "cuda"))
    # Measured on 5 GR-Synth dev receipts (2026-12-23): mobile at 1,600 px reads as well as server (folded CER
    # 5.1 % vs 5.2 %) on ~0.7 GB of GPU memory instead of ~2.2 GB, and faster (0.40 s vs 0.64 s per receipt).
    det: str = "mobile"
    max_side: int | None = 1600  # detector input, longest side in px (None: RapidOCR default, shortest ≥ 736)
    reader: Any = None
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def _model_dir(self, repo: str, revision: str) -> Path:
        from huggingface_hub import snapshot_download

        root = PPOCR_CACHE / repo.replace("/", "--") / revision
        snapshot_download(repo, revision=revision, allow_patterns=["inference.onnx", "inference.yml"], local_dir=root)
        return root

    def _load(self) -> Any:
        with self._lock:
            if self.reader is None:
                # ONNX Runtime reports usage to Microsoft unless told not to before it loads.
                os.environ.setdefault("ORT_DISABLE_TELEMETRY", "1")
                try:
                    import onnxruntime as ort
                    from rapidocr import RapidOCR
                except ImportError as exc:
                    raise RuntimeError("ppocr_el needs the optional OCR dependencies: "
                                       "pip install -r requirements-ocr.txt") from exc
                if hasattr(ort, "disable_telemetry_events"):
                    ort.disable_telemetry_events()  # and the event switch, for builds that ignore the variable
                if self.device == "cuda":
                    if hasattr(ort, "preload_dlls"):
                        ort.preload_dlls()  # the CUDA and cuDNN libraries that pip installed into the venv
                    if "CUDAExecutionProvider" not in ort.get_available_providers():
                        raise RuntimeError("ppocr_el on the GPU needs onnxruntime-gpu[cuda,cudnn]; "
                                           "set APODIX_PPOCR_DEVICE=cpu to run it on the CPU")
                det = self._model_dir(*PPOCR_DETECTORS[self.det])
                rec = self._model_dir(*PPOCR_REC_EL)
                keys = write_keys(rec / "inference.yml", rec / "keys.txt")
                size = {"Det.limit_type": "max", "Det.limit_side_len": self.max_side} if self.max_side else {}
                self.reader = RapidOCR(params={**size,
                    "Global.use_cls": False,  # receipts are photographed upright; the angle classifier is skipped
                    "Global.log_level": "warning",
                    "Det.model_path": str(det / "inference.onnx"),  # engine: ONNX Runtime, RapidOCR's default
                    "Rec.model_path": str(rec / "inference.onnx"),
                    "Rec.rec_keys_path": str(keys),
                    "EngineConfig.onnxruntime.use_cuda": self.device == "cuda",
                    "EngineConfig.onnxruntime.cuda_ep_cfg.arena_extend_strategy": "kSameAsRequested",
                    "EngineConfig.onnxruntime.cuda_ep_cfg.cudnn_conv_algo_search": "HEURISTIC",
                    "EngineConfig.onnxruntime.cuda_ep_cfg.gpu_mem_limit": GPU_MEM_LIMIT,
                })
        return self.reader

    def read_lines(self, image: bytes) -> list[tuple[str, float]]:
        img = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("not an image")
        reader = self._load()
        with self._lock:  # one GPU session, shared by the evaluation workers
            out = reader(img)
        if out.boxes is None or out.txts is None:
            return []
        return group_lines(out.boxes, out.txts, out.scores)

    def read(self, image: bytes) -> str:
        return "\n".join(text for text, _ in self.read_lines(image))

    def describe(self) -> dict[str, Any]:
        det_repo, det_rev = PPOCR_DETECTORS[self.det]
        return {"name": self.name, "det": {"repo": det_repo, "revision": det_rev, "max_side": self.max_side},
                "rec": {"repo": PPOCR_REC_EL[0], "revision": PPOCR_REC_EL[1]}, "runtime": "rapidocr+onnxruntime",
                "device": self.device, "line_grouping": SAME_LINE, "gpu_mem_limit": GPU_MEM_LIMIT}
