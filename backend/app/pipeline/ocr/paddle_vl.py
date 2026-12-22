"""PaddleOCR-VL-1.8 as a plain OCR engine: the whole receipt image with the "OCR:" task prompt.

The model is a 0.9B vision-language model served by vLLM like the extraction models.
PaddlePaddle's full pipeline runs a layout model first and sends each text block
separately; a receipt is one block of text, so the layout stage is skipped and the
page goes in whole. That choice is recorded in `describe()`.
"""

from __future__ import annotations

from typing import Any

from app.llm.client import LlmClient, make_client
from app.llm.images import prepare_image

TASK_PROMPT = "OCR:"  # from the model card; the model was trained on these task prompts
MAX_SIDE = 1600  # ≈ 0.85 Mpx for a 1:3 receipt, inside the model's 1280×28×28 pixel budget


class PaddleVlOcrEngine:
    name = "paddle_vl"

    def __init__(self, client: LlmClient | None = None, *, max_side: int = MAX_SIDE, **llm: Any):
        if client is None:
            # Its chat template has no thinking switch; send no template arguments at all.
            llm.setdefault("chat_template_kwargs", {})
            llm.setdefault("max_tokens", 3000)
            client = make_client(**llm)
        self.client = client
        self.max_side = max_side

    def read(self, image: bytes) -> str:
        url, _ = prepare_image(image, self.max_side)
        messages = [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": url}},
                                                 {"type": "text", "text": TASK_PROMPT}]}]
        return self.client.chat(messages).text.strip()

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "task_prompt": TASK_PROMPT, "layout_stage": False, "max_side": self.max_side,
                "llm": self.client.describe()}
