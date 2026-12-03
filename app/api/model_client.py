"""Forwards validated requests to the ML team's Azure ML online endpoints (URLs and key come from .env)."""
import json
import os
import urllib.error
import urllib.request

from fastapi import HTTPException

URLS = {"forecast": "AZURE_ML_FORECAST_URL", "promo": "AZURE_ML_PROMO_URL", "procurement": "AZURE_ML_PROCUREMENT_URL"}


def status():
    return {name: bool(os.getenv(var)) for name, var in URLS.items()}


def call(model, payload):
    url = os.getenv(URLS[model])
    if not url:
        raise HTTPException(503, {"message": f"The {model} model is not connected yet. Set {URLS[model]} in .env.",
                                  "payload": payload})
    req = urllib.request.Request(url, json.dumps(payload).encode(), {
        "Content-Type": "application/json", "Authorization": f"Bearer {os.getenv('AZURE_ML_API_KEY', '')}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise HTTPException(502, f"The {model} model returned an error ({e.code}).")
    except Exception:
        raise HTTPException(502, f"Could not reach the {model} model.")
