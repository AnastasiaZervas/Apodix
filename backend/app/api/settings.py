"""API settings, from environment variables (APODIX_*) or a .env file next to where the server starts.

The pipeline is configuration, not code: swapping the winner of one experiment for the next is a change
of APODIX_STRATEGY / APODIX_OCR / APODIX_LLM_MODEL, recorded in an ADR, not a new branch of the app.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DATA_HOME = Path.home() / ".local" / "share" / "apodix"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APODIX_", env_file=".env", extra="ignore")

    # Access: one shared token, sent as "Authorization: Bearer <token>". The API is reached only through
    # WireGuard; the token is the second lock. Required: the server does not start without one.
    api_token: SecretStr
    host: str = "127.0.0.1"  # set to the machine's WireGuard address to serve the phone
    port: int = 8000

    # Storage: receipts in SQLite, photos as files, both on this machine only.
    db_url: str = f"sqlite:///{DATA_HOME / 'apodix.db'}"
    image_dir: Path = DATA_HOME / "images"
    max_upload_mb: float = 12.0

    # The reading pipeline: EXP-001's winner, with the prompt EXP-001c settled.
    # The LLM server address comes from APODIX_LLM_*.
    strategy: str = "ocr_llm"
    ocr: str = "ppocr_el"
    llm_model: str = Field(default="qwen35-2b-text", description="the vLLM profile name serving the text model")
    llm_base_url: str = "http://127.0.0.1:8001/v1"
    prompt: str = Field(default="extract-v1-order", description="prompt version (backend/app/llm/prompts.py, PROMPTS)")
    salvage: bool = Field(default=False, description="keep a receipt whose invalid fields can be emptied")
