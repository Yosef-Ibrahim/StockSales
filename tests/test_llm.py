import sys
import types

from stocksense.rag import llm


def test_no_key_means_no_llm(monkeypatch):
    monkeypatch.setattr(llm, "_load_env", lambda: None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    assert llm.get_llm() is None


def test_gemini_call_sends_system_prompt_and_no_sampling_params(monkeypatch):
    seen = {}

    class FakeModels:
        def generate_content(self, model, contents, config):
            seen.update(model=model, contents=contents, config=config)
            return types.SimpleNamespace(text="  hello  ")

    class FakeConfig:
        def __init__(self, **kw):
            self.__dict__.update(kw)

    genai = types.ModuleType("google.genai")
    genai.Client = lambda api_key: types.SimpleNamespace(models=FakeModels())
    genai.types = types.SimpleNamespace(GenerateContentConfig=FakeConfig)
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setattr(llm, "_load_env", lambda: None)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    chat = llm.get_llm()
    assert chat("be brief", "question", 0.1) == "hello"
    assert seen["model"] == llm.DEFAULT_MODEL and seen["contents"] == "question"
    assert vars(seen["config"]) == {"system_instruction": "be brief"}  # no temperature/top_p/top_k
