"""Azure OpenAI chat wrapper. Returns None when no credentials are set (the assistant then answers extractively)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def _load_env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def get_llm():
    _load_env()
    need = ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT")
    if not all(os.getenv(k) for k in need):
        return None
    from openai import AzureOpenAI
    client = AzureOpenAI(azure_endpoint=os.environ[need[0]], api_key=os.environ[need[1]],
                         api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"))

    def chat(system, user, temperature=0.1):
        r = client.chat.completions.create(model=os.environ[need[2]], temperature=temperature,
                                           messages=[{"role": "system", "content": system},
                                                     {"role": "user", "content": user}])
        return r.choices[0].message.content.strip()

    return chat
