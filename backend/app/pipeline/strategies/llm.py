"""Strategies that ask a served model to fill in the receipt schema.

P2  VlmStrategy        a vision-language model reads the image directly
P2  NuExtractStrategy  the same for NuExtract, which takes a JSON template instead of a prompt
(P1, OCR then a text model, is in `ocr_llm.py` and reuses `run_extraction`.)

All of them share the prompt version, the guided-decoding schema and the output parser,
so the experiment compares models and pipelines, not prompt wording.
"""

from __future__ import annotations

import json
import time
from typing import Any

from app.llm.client import LlmClient, make_client
from app.llm.images import DEFAULT_MAX_SIDE, prepare_image
from app.llm.parse import parse_extraction
from app.llm.prompts import PROMPT_VERSION, guided_schema, image_messages, system_prompt
from app.pipeline.strategies.base import ExtractionResult
from app.schemas import Category


def run_extraction(
    client: LlmClient,
    messages: list[dict[str, Any]],
    *,
    guided: bool = True,
    chat_template_kwargs: dict[str, Any] | None = None,
    usage: dict[str, Any] | None = None,
    ocr_text: str | None = None,
    prompt: str = PROMPT_VERSION,
    salvage: bool = False,
) -> ExtractionResult:
    """One model call, parsed. Transport errors propagate: the runner records them as failed samples.
    `prompt` names the version whose field order the grammar enforces; `salvage` keeps a receipt whose
    invalid fields can be emptied (see `parse_extraction`)."""
    t0 = time.perf_counter()
    resp = client.chat(messages, json_schema=guided_schema(prompt) if guided else None,
                       chat_template_kwargs=chat_template_kwargs)
    llm_s = time.perf_counter() - t0
    parsed = parse_extraction(resp.text, salvage=salvage)
    error = parsed.error
    if resp.finish_reason == "length":
        error = f"{error or 'output'} (cut off at max_tokens)"
    info = {**(usage or {}), **resp.usage, "finish_reason": resp.finish_reason, "llm_s": round(llm_s, 4)}
    order = _output_keys(resp.text)
    if order:
        info["output_keys"] = order  # the order the model wrote the fields in: checks the grammar's order
    if parsed.repairs:
        info["repairs"] = parsed.repairs
    if parsed.extraction is None:
        info["raw_output"] = resp.text[:2000]  # kept for error analysis
    return ExtractionResult(extraction=parsed.extraction, ocr_text=ocr_text, error=error, usage=info)


def _output_keys(text: str) -> list[str] | None:
    try:
        data = json.loads(text)
    except ValueError:
        return None
    return list(data) if isinstance(data, dict) else None


def _client(client: LlmClient | None, llm: dict[str, Any]) -> LlmClient:
    if client is not None:
        if llm:
            raise TypeError(f"pass either a client or LLM settings, not both: {sorted(llm)}")
        return client
    return make_client(**llm)


class VlmStrategy:
    """P2: the model sees the photo and returns the JSON. No OCR anywhere."""

    name = "vlm"

    def __init__(self, client: LlmClient | None = None, *, max_side: int = DEFAULT_MAX_SIDE, guided: bool = True,
                 prompt: str = PROMPT_VERSION, salvage: bool = False, **llm: Any):
        system_prompt(prompt)  # an unknown version fails here, not on the first receipt
        self.client = _client(client, llm)
        self.max_side = max_side
        self.guided = guided
        self.prompt, self.salvage = prompt, salvage

    def extract(self, image: bytes) -> ExtractionResult:
        url, info = prepare_image(image, self.max_side)
        return run_extraction(self.client, image_messages(url, self.prompt), guided=self.guided, usage=info,
                              prompt=self.prompt, salvage=self.salvage)

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "prompt_version": self.prompt, "salvage": self.salvage,
                "max_side": self.max_side, "guided_json": self.guided, "llm": self.client.describe()}


# NuExtract's template language: leaf values name the type of the value to extract.
# Keys are ours, so its output goes through the same parser as every other model.
NUEXTRACT_TEMPLATE: dict[str, Any] = {
    "merchant_name": "verbatim-string",
    "merchant_vat_id": "verbatim-string",
    "issue_date": "date-time",
    "issue_time": "date-time",
    "items": [{"name": "verbatim-string", "quantity": "number", "unit_price": "number", "total": "number"}],
    "vat_breakdown": [{"rate": "number", "net": "number", "vat": "number"}],
    "net_total": "number",
    "vat_total": "number",
    "total": "number",
    "payment_method": ["card", "cash", "other"],
    "category": [c.value for c in Category],
    "mydata_mark": "verbatim-string",
}


class NuExtractStrategy:
    """P2 for numind/NuExtract3 and NuExtract-2.0: image plus JSON template, as the models were trained.

    It gets no system prompt (its chat template builds the prompt from the template) and no
    guided decoding (the template already fixes the output shape). Both differences from the
    other VLMs are recorded in `describe()`.
    """

    name = "vlm_nuextract"

    def __init__(self, client: LlmClient | None = None, *, max_side: int = DEFAULT_MAX_SIDE, **llm: Any):
        self.client = _client(client, llm)
        self.max_side = max_side

    def extract(self, image: bytes) -> ExtractionResult:
        url, info = prepare_image(image, self.max_side)
        messages = [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": url}}]}]
        return run_extraction(self.client, messages, guided=False, usage=info,
                              chat_template_kwargs={"template": json.dumps(NUEXTRACT_TEMPLATE, indent=4)})

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "prompt": "nuextract-template-v1", "template": NUEXTRACT_TEMPLATE,
                "max_side": self.max_side, "guided_json": False, "llm": self.client.describe()}
