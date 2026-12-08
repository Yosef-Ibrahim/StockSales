"""FastAPI backend: the StockSense website, the model gateway and the help chatbot.

Run from the project root:  python -m uvicorn app.api.main:app --reload --port 8000
Interactive API docs (the model input contract):  http://localhost:8000/docs
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from stocksense.rag import ProcureAssistant  # noqa: E402
from stocksense.rag.explain_rag import explain_forecast, explain_promo_decision  # noqa: E402

from . import model_client as models  # noqa: E402
from . import reference as ref  # noqa: E402
from .schemas import (AskRequest, AskResponse, ForecastRequest, ProcurementRequest,  # noqa: E402
                      PromoImpactRequest)

app = FastAPI(title="StockSense", version="0.4.0")
assistant = ProcureAssistant()  # also loads .env, so model and LLM settings are available below
app.mount("/static", StaticFiles(directory=ROOT / "app/web/static"), name="static")


@app.get("/")
def home():
    return FileResponse(ROOT / "app/web/index.html")


@app.get("/api/health")
def health():
    return {**assistant.info(), "models": models.status()}


@app.get("/api/reference")
def reference():
    return {"stores": ref.stores(), "families": ref.families()}


@app.get("/api/items/{item_nbr}")
def item(item_nbr: int):
    r = ref.item(item_nbr)
    if not r:
        raise HTTPException(404, "Unknown item number.")
    return {"item_nbr": item_nbr, "family": r["family"], "class": int(r["class"]), "perishable": r["perishable"] == "1"}


@app.post("/api/forecast")
def forecast(req: ForecastRequest):
    ref.check(req.store_nbr, req.item_nbr, req.family)
    return models.call("forecast", req.model_dump(mode="json"))


@app.post("/api/promo-impact")
def promo_impact(req: PromoImpactRequest):
    ref.check(family=req.family)
    return models.call("promo", req.model_dump(mode="json"))


@app.post("/api/procurement")
def procurement(req: ProcurementRequest):
    ref.check(req.store_nbr, req.item_nbr)
    return models.call("procurement", req.model_dump(mode="json"))


@app.post("/api/ask", response_model=AskResponse)
def ask(req: AskRequest):
    try:
        return assistant.ask(req.question, req.history)  # sources stay internal: the response model leaves them out
    except Exception as e:
        raise HTTPException(500, str(e))


EXPLAIN_DB = ROOT / "data/warehouse/stocksense.duckdb"


def _require_explain_db() -> None:
    if not EXPLAIN_DB.exists():
        raise HTTPException(503, {"message": "The explain warehouse is not built yet. Export the gold parquet "
                                            "tables and run load_gold_to_duckdb() to create it.",
                                 "expected": str(EXPLAIN_DB)})


@app.get("/api/explain/forecast")
def api_explain_forecast(
    store_nbr: int,
    item_nbr: int,
    target_date: str,
    question: str = "Why is the predicted quantity for this day what it is?",
):
    _require_explain_db()
    return explain_forecast(store_nbr, item_nbr, target_date, question)


@app.get("/api/explain/promo")
def api_explain_promo(
    store_nbr: int,
    item_nbr: int,
    question: str = "Why did the model recommend this discount decision?",
):
    _require_explain_db()
    return explain_promo_decision(store_nbr, item_nbr, question)


@app.get("/api/explain/forecast")
def api_explain_forecast(
    store_nbr: int,
    item_nbr: int,
    target_date: str,
    question: str = "ليه الكمية المتوقعة كده في اليوم ده؟",
):
    return explain_forecast(store_nbr, item_nbr, target_date, question)


@app.get("/api/explain/promo")
def api_explain_promo(
    store_nbr: int,
    item_nbr: int,
    question: str = "ليه قرار الخصم طلع كده؟",
):
    return explain_promo_decision(store_nbr, item_nbr, question)
