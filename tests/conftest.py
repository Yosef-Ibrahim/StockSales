import pytest

from app.api.main import assistant


@pytest.fixture(autouse=True)
def offline_assistant(monkeypatch):
    """Tests never call the real Gemini API: answers stay deterministic and need no key or network."""
    monkeypatch.setattr(assistant, "llm", None)
