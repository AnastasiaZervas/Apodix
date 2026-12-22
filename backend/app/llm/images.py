"""Turn an uploaded receipt photo into what a vision model receives.

Every vision strategy uses this one function, so all models see exactly the same
pixels: EXIF rotation applied, RGB, long side capped. The cap bounds the number of
image tokens (Qwen-VL style models spend one token per 28×28 patch), which is what
decides latency and memory on an 8 GB GPU.
"""

from __future__ import annotations

import base64
import io
from typing import Any

from PIL import Image, ImageOps

DEFAULT_MAX_SIDE = 1600


def prepare_image(image: bytes, max_side: int = DEFAULT_MAX_SIDE) -> tuple[str, dict[str, Any]]:
    """Return a PNG data URL and what was done to the image (original and sent size)."""
    with Image.open(io.BytesIO(image)) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        original = im.size
        scale = min(1.0, max_side / max(im.size))
        if scale < 1.0:
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=False)
        sent = im.size
    url = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return url, {"original_px": list(original), "sent_px": list(sent)}


def image_part(data_url: str) -> dict[str, Any]:
    return {"type": "image_url", "image_url": {"url": data_url}}
