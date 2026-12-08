"""Explainable Interactive RAG ("Why?" Engine) for StockSense Model 1 & Model 2.

Connects Model 1 (Demand Forecasting) and Model 2 (Promotion Uplift & Discount
Decision) outputs in DuckDB with store/item/holiday context and an LLM
(e.g. Gemini) so users can ask "Why?" interactively.
"""

import os
from pathlib import Path
import duckdb


DEFAULT_DB_PATH = "data/warehouse/stocksense.duckdb"


def load_gold_to_duckdb(
    db_path: str = DEFAULT_DB_PATH,
    model1_parquet_glob: str = "data/external/test_predictions/*.parquet",
    model2_parquet_glob: str = "data/external/Testing_Recommendations/*.parquet",
) -> None:
    """Load exported Gold Parquet outputs from Model 1 and Model 2 into DuckDB."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(db_path)
    try:
        if list(Path(".").glob(model1_parquet_glob)):
            con.execute(f"""
                CREATE OR REPLACE TABLE forecasts AS
                SELECT
                    CAST(target_date AS DATE) AS date,
                    CAST(store_nbr AS INTEGER) AS store_nbr,
                    CAST(item_nbr AS INTEGER) AS item_nbr,
                    CAST(predicted_unit_sales_calibrated AS DOUBLE) AS predicted_units
                FROM read_parquet('{model1_parquet_glob}')
            """)
            print("Loaded Model 1 forecasts:", con.execute("SELECT COUNT(*) FROM forecasts").fetchone()[0])

        if list(Path(".").glob(model2_parquet_glob)):
            con.execute(f"""
                CREATE OR REPLACE TABLE promo_decisions AS
                SELECT
                    CAST(store_nbr AS INTEGER) AS store_nbr,
                    CAST(item_nbr AS INTEGER) AS item_nbr,
                    CAST(pred_units_no_promo AS DOUBLE) AS pred_units_no_promo,
                    CAST(pred_units_with_promo AS DOUBLE) AS pred_units_with_promo,
                    CAST(extra_units AS DOUBLE) AS extra_units,
                    CAST(demand_uplift_pct AS DOUBLE) AS demand_uplift_pct,
                    CAST(revenue_change_at_20pct_discount AS DOUBLE) AS revenue_change_at_20pct_discount,
                    CAST(profit_change_at_20pct_discount AS DOUBLE) AS profit_change_at_20pct_discount,
                    CAST(recommendation AS VARCHAR) AS recommendation
                FROM read_parquet('{model2_parquet_glob}')
            """)
            print("Loaded Model 2 promo_decisions:", con.execute("SELECT COUNT(*) FROM promo_decisions").fetchone()[0])
    finally:
        con.close()


def gemini_llm(system_prompt: str, user_prompt: str, model: str = "gemini-2.5-flash") -> str:
    """Call Gemini API if GEMINI_API_KEY is set; otherwise return None for offline fallback."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    from google import genai
    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model=model,
        contents=f"{system_prompt}\n\n{user_prompt}",
    )
    return resp.text


def _safe_query_one(con: duckdb.DuckDBPyConnection, sql: str, params: list) -> dict | None:
    try:
        cur = con.execute(sql, params)
        row = cur.fetchone()
        if not row:
            return None
        cols = [c[0] for c in cur.description]
        return dict(zip(cols, row))
    except Exception:
        return None


def explain_forecast(
    store_nbr: int,
    item_nbr: int,
    target_date: str,
    user_question: str = "ليه الكمية المتوقعة كده في اليوم ده؟",
    db_path: str = DEFAULT_DB_PATH,
    llm_fn=gemini_llm,
) -> dict:
    """Explain Model 1's demand forecast for a specific (store, item, date)."""
    con = duckdb.connect(db_path, read_only=True)
    try:
        forecast = _safe_query_one(
            con,
            "SELECT * FROM forecasts WHERE store_nbr = ? AND item_nbr = ? AND date = CAST(? AS DATE)",
            [store_nbr, item_nbr, target_date],
        )
        store = _safe_query_one(con, "SELECT * FROM stores WHERE store_nbr = ?", [store_nbr])
        item = _safe_query_one(con, "SELECT * FROM items WHERE item_nbr = ?", [item_nbr])
        holiday = _safe_query_one(
            con,
            "SELECT type, locale, description, transferred FROM holidays WHERE date = CAST(? AS DATE) LIMIT 1",
            [target_date],
        )
    finally:
        con.close()

    context = {
        "store_nbr": store_nbr,
        "item_nbr": item_nbr,
        "target_date": target_date,
        "forecast": forecast,
        "store": store,
        "item": item,
        "holiday": holiday,
    }

    system_prompt = (
        "You are StockSense AI Assistant. Explain the demand forecast clearly in Arabic "
        "using ONLY the provided context facts (forecast units, store, item, holiday/calendar). "
        "Do not invent numbers."
    )
    user_prompt = f"User Question: {user_question}\nContext: {context}"

    answer = llm_fn(system_prompt, user_prompt) if llm_fn else None
    if not answer:
        units = forecast["predicted_units"] if forecast else "غير متاح"
        hol_txt = f"يوجد حدث/إجازة ({holiday['description']})" if holiday else "لا توجد إجازة مسجلة"
        item_txt = f"فئة المنتج: {item['family']}" if item else ""
        answer = (
            f"التوقع لفرع {store_nbr} ومنتج {item_nbr} يوم {target_date} هو {units} وحدة. "
            f"السبب من البيانات: {hol_txt}. {item_txt}".strip()
        )

    return {"answer": answer, "context": context}


def explain_promo_decision(
    store_nbr: int,
    item_nbr: int,
    user_question: str = "ليه قرار الخصم طلع كده؟",
    db_path: str = DEFAULT_DB_PATH,
    llm_fn=gemini_llm,
) -> dict:
    """Explain Model 2's promotion uplift and 20% discount profit/loss decision."""
    con = duckdb.connect(db_path, read_only=True)
    try:
        promo = _safe_query_one(
            con,
            "SELECT * FROM promo_decisions WHERE store_nbr = ? AND item_nbr = ?",
            [store_nbr, item_nbr],
        )
        store = _safe_query_one(con, "SELECT * FROM stores WHERE store_nbr = ?", [store_nbr])
        item = _safe_query_one(con, "SELECT * FROM items WHERE item_nbr = ?", [item_nbr])
    finally:
        con.close()

    context = {
        "store_nbr": store_nbr,
        "item_nbr": item_nbr,
        "promo_decision": promo,
        "store": store,
        "item": item,
    }

    system_prompt = (
        "You are StockSense Commercial Pricing Assistant. Explain why the 20% discount "
        "is recommended or not recommended in Arabic using ONLY the provided numbers "
        "(no-promo units, with-promo units, demand uplift %, revenue change %, profit change %)."
    )
    user_prompt = f"User Question: {user_question}\nContext: {context}"

    answer = llm_fn(system_prompt, user_prompt) if llm_fn else None
    if not answer:
        if not promo:
            answer = f"لا توجد بيانات توصية مسجلة لفرع {store_nbr} ومنتج {item_nbr}."
        else:
            answer = (
                f"القرار لفرع {store_nbr} ومنتج {item_nbr}: {promo['recommendation']}. "
                f"المبيعات بدون عرض: {promo['pred_units_no_promo']:.1f} وحدة، "
                f"ومع العرض: {promo['pred_units_with_promo']:.1f} وحدة "
                f"(زيادة متوقعة {promo['demand_uplift_pct']:.1f}%). "
                f"تأثير خصم 20% على الإيراد: {promo['revenue_change_at_20pct_discount']:.1f}%، "
                f"وعلى صافي الربح (بهامش 35%): {promo['profit_change_at_20pct_discount']:.1f}%."
            )

    return {"answer": answer, "context": context}
