from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

DEFAULT_API_BASE = "https://api.tokenfactory.nebius.com/v1/"
DEFAULT_MODEL = "meta-llama/Meta-Llama-3.1-70B-Instruct"


@dataclass(frozen=True)
class AgentSettings:
    """Runtime settings for the DSPy starter agent."""

    nebius_api_key: str
    api_base: str = DEFAULT_API_BASE
    model: str = DEFAULT_MODEL
    temperature: float = 0.2
    max_tokens: int = 1200
    max_iters: int = 6

    @property
    def dspy_model(self) -> str:
        """Return a LiteLLM-compatible model string for DSPy."""
        if self.model.startswith("openai/"):
            return self.model
        return f"openai/{self.model}"


def load_settings(env_file: str | None = ".env") -> AgentSettings:
    """Load runtime settings from environment variables and an optional .env file."""
    if env_file:
        load_dotenv(env_file, override=False)

    api_key = os.getenv("NEBIUS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Missing NEBIUS_API_KEY. Copy .env.example to .env and add your Nebius API key."
        )

    api_base = os.getenv("NEBIUS_API_BASE") or os.getenv("OPENAI_BASE_URL") or DEFAULT_API_BASE
    api_base = _ensure_trailing_slash(api_base.strip())

    return AgentSettings(
        nebius_api_key=api_key,
        api_base=api_base,
        model=os.getenv("NEBIUS_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL,
        temperature=_read_float("DSPY_TEMPERATURE", 0.2),
        max_tokens=_read_int("DSPY_MAX_TOKENS", 1200),
        max_iters=_read_int("DSPY_MAX_ITERS", 6),
    )


def _ensure_trailing_slash(value: str) -> str:
    return value if value.endswith("/") else f"{value}/"


def _read_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise RuntimeError(f"{name} must be a number, got {raw!r}.") from exc


def _read_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise RuntimeError(f"{name} must be an integer, got {raw!r}.") from exc

