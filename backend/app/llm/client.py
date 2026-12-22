"""One client for every served model: vLLM, Ollama or any OpenAI-compatible server.

Strategies never import the `openai` package directly. They talk to `LlmClient`,
so tests can swap in `FakeLlmClient` and the experiment matrix can point the same
strategy at a different model by changing configuration only.

Decoding settings are fixed for extraction and recorded in every report:
temperature 0, a fixed seed, thinking disabled, and (when a JSON schema is
given) guided decoding, so the server can only emit JSON that matches the schema.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any, Protocol, runtime_checkable

import httpx

DEFAULT_BASE_URL = "http://127.0.0.1:8001/v1"


@dataclass
class LlmConfig:
    base_url: str = field(default_factory=lambda: os.environ.get("APODIX_LLM_BASE_URL", DEFAULT_BASE_URL))
    model: str = field(default_factory=lambda: os.environ.get("APODIX_LLM_MODEL", ""))
    revision: str | None = None  # the Hugging Face commit the server loaded, for the report
    api_key: str = field(default_factory=lambda: os.environ.get("APODIX_LLM_API_KEY", "EMPTY"))
    temperature: float = 0.0
    seed: int = 0
    max_tokens: int = 2048
    timeout_s: float = 300.0
    retries: int = 2  # connection errors and 5xx only; a bad answer is a result, not something to retry
    # Sent as chat_template_kwargs: Qwen3.5 thinks by default, which costs tokens and changes the output format.
    chat_template_kwargs: dict[str, Any] = field(default_factory=lambda: {"enable_thinking": False})
    guided_json: bool = True  # constrain the output to the JSON schema when the strategy supplies one

    def public(self) -> dict[str, Any]:
        """Settings for the report: everything except the API key."""
        d = asdict(self)
        d.pop("api_key")
        return d


@dataclass
class ChatResponse:
    text: str
    finish_reason: str | None = None
    usage: dict[str, Any] = field(default_factory=dict)  # prompt_tokens, completion_tokens, latency_s


@runtime_checkable
class LlmClient(Protocol):
    config: LlmConfig

    def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        json_schema: dict[str, Any] | None = None,
        chat_template_kwargs: dict[str, Any] | None = None,
        max_tokens: int | None = None,
    ) -> ChatResponse: ...

    def describe(self) -> dict[str, Any]: ...


class OpenAICompatClient:
    """Chat completions over HTTP. Imports `openai` lazily so the catalogue loads without it."""

    def __init__(self, config: LlmConfig | None = None, *, http_client: httpx.Client | None = None, **overrides: Any):
        self.config = config or LlmConfig()
        for k, v in overrides.items():
            if not hasattr(self.config, k):
                raise TypeError(f"unknown LLM setting {k!r}")
            setattr(self.config, k, v)
        if not self.config.model:
            raise ValueError("no model name: pass model=... or set APODIX_LLM_MODEL")
        from openai import OpenAI

        self._client = OpenAI(base_url=self.config.base_url, api_key=self.config.api_key,
                              timeout=self.config.timeout_s, max_retries=self.config.retries,
                              http_client=http_client)
        self._server: dict[str, Any] | None = None

    def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        json_schema: dict[str, Any] | None = None,
        chat_template_kwargs: dict[str, Any] | None = None,
        max_tokens: int | None = None,
    ) -> ChatResponse:
        c = self.config
        kwargs: dict[str, Any] = {}
        if json_schema is not None and c.guided_json:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "receipt_extraction", "schema": json_schema},
            }
        template = {**c.chat_template_kwargs, **(chat_template_kwargs or {})}
        t0 = time.perf_counter()
        resp = self._client.chat.completions.create(
            model=c.model,
            messages=messages,  # type: ignore[arg-type]
            temperature=c.temperature,
            seed=c.seed,
            max_tokens=max_tokens or c.max_tokens,
            extra_body={"chat_template_kwargs": template} if template else None,
            **kwargs,
        )
        choice = resp.choices[0]
        usage = {"latency_s": round(time.perf_counter() - t0, 4)}
        if resp.usage is not None:
            usage |= {"prompt_tokens": resp.usage.prompt_tokens, "completion_tokens": resp.usage.completion_tokens}
        return ChatResponse(text=choice.message.content or "", finish_reason=choice.finish_reason, usage=usage)

    def server_info(self) -> dict[str, Any]:
        """What the server says it runs (vLLM: /version and /v1/models). Best effort, cached."""
        if self._server is None:
            root = self.config.base_url.rstrip("/").removesuffix("/v1")
            info: dict[str, Any] = {}
            try:
                with httpx.Client(timeout=5) as h:
                    v = h.get(f"{root}/version")
                    if v.status_code == 200:
                        info["version"] = v.json().get("version")
                    models = h.get(f"{root}/v1/models", headers={"Authorization": f"Bearer {self.config.api_key}"})
                    if models.status_code == 200:
                        info["models"] = [{"id": m.get("id"), "max_model_len": m.get("max_model_len")}
                                          for m in models.json().get("data", [])]
            except httpx.HTTPError as exc:
                info["error"] = type(exc).__name__
            self._server = info
        return self._server

    def describe(self) -> dict[str, Any]:
        return {"client": "openai-compatible", **self.config.public(), "server": self.server_info()}


Responder = Callable[[list[dict[str, Any]], dict[str, Any]], str]


class FakeLlmClient:
    """A scripted model for tests: `responder(messages, request)` returns the reply text.

    `request` holds what would be sent besides the messages (json_schema, chat_template_kwargs),
    so tests can check that strategies ask for guided decoding and disable thinking.
    """

    def __init__(self, responder: Responder | str, config: LlmConfig | None = None):
        self.responder = responder
        self.config = config or LlmConfig(model="fake")
        self.calls: list[dict[str, Any]] = []

    def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        json_schema: dict[str, Any] | None = None,
        chat_template_kwargs: dict[str, Any] | None = None,
        max_tokens: int | None = None,
    ) -> ChatResponse:
        request = {"json_schema": json_schema,
                   "chat_template_kwargs": {**self.config.chat_template_kwargs, **(chat_template_kwargs or {})},
                   "max_tokens": max_tokens or self.config.max_tokens}
        self.calls.append({"messages": messages, **request})
        text = self.responder if isinstance(self.responder, str) else self.responder(messages, request)
        return ChatResponse(text=text, finish_reason="stop", usage={"prompt_tokens": 0, "completion_tokens": 0})

    def describe(self) -> dict[str, Any]:
        return {"client": "fake", **self.config.public()}


def make_client(**settings: Any) -> LlmClient:
    """Build a client from flat settings (as given in the experiment matrix or on the command line)."""
    return OpenAICompatClient(LlmConfig(), **settings)
