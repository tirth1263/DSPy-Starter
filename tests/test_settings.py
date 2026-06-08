import pytest

from dspy_starter.settings import DEFAULT_API_BASE, DEFAULT_MODEL, load_settings


def test_load_settings_requires_api_key(monkeypatch):
    monkeypatch.delenv("NEBIUS_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="Missing NEBIUS_API_KEY"):
        load_settings(env_file=None)


def test_load_settings_defaults(monkeypatch):
    monkeypatch.setenv("NEBIUS_API_KEY", "test-key")
    monkeypatch.delenv("NEBIUS_API_BASE", raising=False)
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.delenv("NEBIUS_MODEL", raising=False)

    settings = load_settings(env_file=None)

    assert settings.api_base == DEFAULT_API_BASE
    assert settings.model == DEFAULT_MODEL
    assert settings.dspy_model == f"openai/{DEFAULT_MODEL}"


def test_load_settings_normalizes_base_url(monkeypatch):
    monkeypatch.setenv("NEBIUS_API_KEY", "test-key")
    monkeypatch.setenv("NEBIUS_API_BASE", "https://example.com/v1")

    settings = load_settings(env_file=None)

    assert settings.api_base == "https://example.com/v1/"

