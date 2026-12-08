from fastapi.testclient import TestClient

from app.api.main import app, assistant

c = TestClient(app)
GOOD = {"store_nbr": 25, "family": "BEVERAGES", "start_date": "2017-08-16", "horizon_days": 16}


def test_reference_data():
    d = c.get("/api/reference").json()
    assert len(d["stores"]) == 54 and len(d["families"]) == 33


def test_forecast_needs_item_or_family():
    assert c.post("/api/forecast", json={**GOOD, "family": None}).status_code == 422


def test_horizon_limit():
    assert c.post("/api/forecast", json={**GOOD, "horizon_days": 30}).status_code == 422


def test_promo_dates_ordered():
    body = {"family": "BEVERAGES", "start_date": "2017-08-20", "end_date": "2017-08-16"}
    assert c.post("/api/promo-impact", json=body).status_code == 422


def test_unknown_store_rejected():
    body = {"store_nbr": 99, "item_nbr": 103665, "order_date": "2017-08-16", "stock_on_hand": 5, "lead_time_days": 3}
    assert c.post("/api/procurement", json=body).status_code == 422


def test_model_not_connected(monkeypatch):
    monkeypatch.delenv("AZURE_ML_FORECAST_URL", raising=False)
    r = c.post("/api/forecast", json=GOOD)
    assert r.status_code == 503 and r.json()["detail"]["payload"]["store_nbr"] == 25


def test_pdf_text_has_no_page_footers():
    assert not any("Knowledge Base" in ch["text"] or "Page " in ch["text"] for ch in assistant.chunks)


def test_answers_have_no_references():
    r = c.post("/api/ask", json={"question": "How is promotion lift defined?"}).json()
    assert "[p." not in r["answer"] and "sources" not in r


def test_typed_questions_get_related_answers():
    cases = [("what is stocksense ?", "supermarkets"), ("how many days can i forecast", "16"), ("explain safety stock", "extra stock"),
             ("how do i see old chats", "clock"), ("what is promo lift", "extra sales"), ("hello", "what would you like"),
             ("what do i enter to forecast demand", "days to forecast"), ("what is the capital of France?", "don't have information")]
    for q, word in cases:
        a = c.post("/api/ask", json={"question": q}).json()["answer"].lower()
        assert word in a, (q, a)
