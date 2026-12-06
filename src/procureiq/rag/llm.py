"""Google Gemini chat wrapper. Returns None when no API key is set (the assistant then answers extractively).

Settings (environment or .env in the project root):
    GEMINI_API_KEY   required (GOOGLE_API_KEY is also accepted)
    GEMINI_MODEL     optional, default "gemini-3.5-flash-lite"

Note: gemini-2.5-flash is deprecated (it is routed to gemini-3.5-flash-lite since 2026-12-01), and Gemini 3.x
models deprecate temperature/top_p/top_k, so no sampling parameters are sent. Determinism comes from the prompts.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def _load_env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def get_llm():
    _load_env()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)

    def chat(system, user, temperature=None):  # temperature is accepted for compatibility but not sent
        r = client.models.generate_content(
            model=model, contents=user, config=types.GenerateContentConfig(system_instruction=system))
        if not r.text:  # blocked or empty reply: let the assistant fall back to the extractive answer
            raise RuntimeError("Gemini returned no text")
        return r.text.strip()

    return chat
