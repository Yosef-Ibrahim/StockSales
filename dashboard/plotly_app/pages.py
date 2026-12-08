"""The four StockSense pages, rendered from the shared data layer.

Everything here is plain Dash HTML: the running app and the static PDF export
call the same four functions, so what you see on screen is what gets printed.
"""

from __future__ import annotations

import pandas as pd
from dash import dcc, html

from . import data as D
from . import figures as F
from .theme import num, pct, pct_plain

ROW1, ROW2 = 250, 240
CHART_H1, CHART_H2 = ROW1 - 34, ROW2 - 34


# ---------------------------------------------------------------- primitives

def kpi(label: str, value: str, sub: str = "", tone: str = "") -> html.Div:
    return html.Div([
        html.Div(label, className="k-label"),
        html.Div(value, className=f"k-value {tone}".strip()),
        html.Div(sub, className="k-sub"),
    ], className=f"kpi {tone}".strip())


def panel(title: str, child, width: str, height: int, subtitle: str = "") -> html.Div:
    return html.Div([
        html.Div([html.Span(title), html.Span(subtitle)] if subtitle
                 else [html.Span(title)], className="panel-title"),
        html.Div(child, className="panel-body"),
    ], className="panel", style={"width": width, "height": f"{height}px"})


def graph(fig, height: int, graph_id: str | None = None) -> dcc.Graph:
    kwargs = {"id": graph_id} if graph_id else {}
    return dcc.Graph(
        figure=fig,
        config={"displayModeBar": False, "displaylogo": False, "responsive": True},
        style={"height": f"{height}px", "width": "100%"},
        **kwargs,
    )


def table(df: pd.DataFrame, cols, limit: int = 10, height: int = 0) -> html.Div:
    """cols: list of (header, key, kind) with kind in text / int / num / pct / usd / tag."""
    df = df.head(limit)
    head = html.Thead(html.Tr([
        html.Th(h, className="num" if kind in ("int", "num", "pct", "usd") else "")
        for h, _, kind in cols
    ]))
    rows = []
    for _, r in df.iterrows():
        cells = []
        for _, key, kind in cols:
            v = r[key]
            cls = ""
            if kind == "int":
                txt, cls = f"{v:,.0f}", "num"
            elif kind == "num":
                txt, cls = num(v), "num"
            elif kind == "num2":
                txt, cls = ("—" if v != v else f"{v:,.2f}"), "num"
            elif kind == "pct":
                txt, cls = pct_plain(v, 1), "num"
            elif kind == "pct3":
                txt, cls = pct_plain(v, 3), "num"
            elif kind == "pct_sign":
                txt, cls = f"{v * 100:+.0f}%", "num " + ("pos" if v >= 0 else "neg")
            elif kind == "usd":
                txt, cls = f"${v:,.2f}", "num"
            elif kind == "tag":
                txt = html.Span(str(v), className="tag")
            else:
                txt = str(v)
            cells.append(html.Td(txt, className=cls))
        rows.append(html.Tr(cells))
    return html.Div(
        html.Table([head, html.Tbody(rows)], className="tbl"),
        className="tbl-wrap", style={"height": f"{height}px"} if height else None,
    )


def note(text: str) -> html.Div:
    return html.Div(text, className="note")


def row(children, height: int) -> html.Div:
    return html.Div(children, className="row", style={"height": f"{height}px"})


# -------------------------------------------------------------------- page 1

def page_executive(m: D.Model, f: D.Filters, sub: pd.DataFrame, mt: dict) -> list:
    cards = html.Div([
        kpi("NET UNITS", num(mt["Net Units"]), f"Gross {num(mt['Gross Units'])}"),
        kpi("TOTAL TRANSACTIONS", num(mt["Total Transactions"]), "receipts in scope", "amber"),
        kpi("AVERAGE DAILY UNITS", num(mt["Average Daily Units"]), f"over {mt['days']:,} days"),
        kpi("ACTIVE STORES", f"{mt['Active Stores']:,}", "of 10 sampled"),
        kpi("ACTIVE PRODUCTS", f"{mt['Active Products']:,}", "items with sales"),
        kpi("NET UNITS YOY %", pct(mt["Net Units YoY %"]),
            "same period last year",
            "pos" if mt["Net Units YoY %"] >= 0 else "neg"),
    ], className="cards")

    monthly = D.monthly(sub)
    fam = D.top_by(sub, "family", 8)
    city = D.top_by(sub, "city", 5)
    stores = D.store_table(m, sub, f)

    tx = D.filter_transactions(m, f).copy()
    tx["year_month"] = tx["date"].dt.strftime("%Y-%m")
    tx_month = tx.groupby("year_month")["transactions"].sum()

    r1 = row([
        panel("Monthly net units", graph(F.monthly_line(monthly), CHART_H1), "604px", ROW1),
        panel("Top 8 families", graph(F.top_bar(fam, "family", "units"), CHART_H1,
                                      graph_id="g-fam"), "304px", ROW1,
              "click to filter"),
        panel("Top 5 cities", graph(F.top_bar(city, "city", "units", color="#FFC53D"),
                                    CHART_H1, graph_id="g-city"), "300px", ROW1,
              "click to filter"),
    ], ROW1)

    r2 = row([
        panel("Store performance", table(stores, [
            ("City", "city", "text"), ("Type", "type", "tag"),
            ("Net units", "units", "num"), ("Return %", "Return Rate %", "pct3"),
            ("Units / txn", "Units per Transaction", "num2"),
        ], limit=7, height=CHART_H2), "604px", ROW2, "click a city bar above to filter"),
        panel("Monthly transactions", graph(F.monthly_line(tx_month, color="#FFC53D",
                                                          name="Transactions"), CHART_H2),
              "616px", ROW2),
    ], ROW2)

    return [cards, r1, r2]


# -------------------------------------------------------------------- page 2

def page_seasonality(m: D.Model, f: D.Filters, sub: pd.DataFrame, mt: dict) -> list:
    cards = html.Div([
        kpi("NET UNITS", num(mt["Net Units"]), f"over {mt['days']:,} days"),
        kpi("AVERAGE DAILY UNITS", num(mt["Average Daily Units"]), "per calendar day", "amber"),
        kpi("NET UNITS MOM %", pct(mt["Net Units MoM %"]), "vs previous month",
            "pos" if mt["Net Units MoM %"] >= 0 else "neg"),
        kpi("NET UNITS YOY %", pct(mt["Net Units YoY %"]), "vs same period last year",
            "pos" if mt["Net Units YoY %"] >= 0 else "neg"),
        kpi("RETURN RATE %", pct_plain(mt["Return Rate %"], 2),
            f"returned {num(mt['Returned Units'])} units", "pink"),
    ], className="cards")

    heat = D.heat_matrix(sub)
    daily = sub.groupby("date", observed=True)["units"].sum()
    stores = D.store_table(m, sub, f)
    years = D.by_year(sub)
    fam = D.top_by(sub, "family", 10)

    heat_panel = panel("Month x weekday heatmap",
                       graph(F.heatmap(heat), ROW1 + ROW2 + 12 - 34),
                       "468px", ROW1 + ROW2 + 12, "net units")

    right = html.Div([
        row([
            panel("Daily net units", graph(F.daily_line(daily), CHART_H1), "372px", ROW1),
            panel("Store performance", table(stores, [
                ("City", "city", "text"), ("Type", "type", "tag"),
                ("Net units", "units", "num"), ("Return %", "Return Rate %", "pct3"),
            ], limit=7, height=CHART_H1), "368px", ROW1),
        ], ROW1),
        row([
            panel("Yearly volume vs YoY", graph(F.yearly_bar_line(years), CHART_H2), "372px", ROW2),
            panel("Top 10 families", table(fam, [
                ("Family", "family", "text"), ("Net units", "units", "num"),
            ], limit=10, height=CHART_H2), "368px", ROW2),
        ], ROW2),
    ], style={"width": "752px"})

    body = html.Div([heat_panel, right], style={"display": "flex", "gap": "12px"})
    footer = note("Heatmap reads month x weekday. 2013 and 2017 are partial years on the "
                  "yearly chart, which is why the last YoY point drops.")
    return [cards, body, footer]


# -------------------------------------------------------------------- page 3

def page_promotion(m: D.Model, f: D.Filters, sub: pd.DataFrame, mt: dict) -> list:
    cards = html.Div([
        kpi("PROMO SHARE %", pct_plain(mt["Promo Share %"]), "of net units", "violet"),
        kpi("PROMO COVERAGE %", pct_plain(mt["Promo Coverage %"]), "of sales lines", "amber"),
        kpi("PROMO LIFT % (OBSERVED)", pct(mt["Promo Lift % (observed)"]),
            "avg / line vs base", "pos" if mt["Promo Lift % (observed)"] >= 0 else "neg"),
        kpi("PROMO UNITS", num(mt["Promo Units"]), f"base {num(mt['Non Promo Units'])}"),
    ], className="cards")

    fam = D.family_promo_table(sub)
    by_type = D.promotion_by_type(sub)
    share = D.promo_share_monthly(sub)

    r1 = row([
        panel("Promo vs non-promo units by family",
              graph(F.family_promo_bars(fam, 8), CHART_H1), "604px", ROW1),
        panel("Observed lift by family", graph(F.lift_bar(fam, "family", 10), CHART_H1),
              "366px", ROW1),
        panel("Lift by store type", graph(F.lift_bar(by_type, "type", 5), CHART_H1),
              "238px", ROW1),
    ], ROW1)

    detail = fam.head(10).copy()
    r2 = row([
        panel("Promo share over time", graph(F.promo_share_line(share), CHART_H2), "440px", ROW2),
        panel("Family detail", table(detail, [
            ("Family", "family", "text"),
            ("Promo", "promo_units", "num"), ("Base", "base_units", "num"),
            ("Promo/line", "Promo Avg per Line", "num"),
            ("Base/line", "Base Avg per Line", "num"),
            ("Lift", "Promo Lift % (observed)", "pct_sign"),
        ], limit=9, height=CHART_H2), "780px", ROW2),
    ], ROW2)

    footer = note("Promo Lift is computed on the same item x store in the same window: an "
                  "observed gap, not a causal effect. Matching or a controlled test would be "
                  "needed to claim causality.")
    return [cards, r1, r2, footer]


# -------------------------------------------------------------------- page 4

def page_holidays(m: D.Model, f: D.Filters, sub: pd.DataFrame, mt: dict) -> list:
    cards = html.Div([
        kpi("HOLIDAY DAYS", f"{mt['Holiday Days']:,}", "in the current slice", "amber"),
        kpi("UNITS ON HOLIDAY DAYS", num(mt["Units on Holiday Days"]),
            f"{pct_plain(mt['Units on Holiday Days'] / mt['Net Units'] if mt['Net Units'] else 0)} of total"),
        kpi("HOLIDAY LIFT %", pct(mt["Holiday Lift %"]),
            "per day vs normal day", "pos" if mt["Holiday Lift %"] >= 0 else "neg"),
        kpi("AVERAGE OIL PRICE", f"${mt['Average Oil Price']:,.2f}", "WTI, in period", "violet"),
    ], className="cards")

    hol_matrix = D.holiday_matrix(m, sub, f)
    hol_rows = D.holiday_rows(m, sub, f)
    o = D.oil_monthly(m, f)

    r1 = row([
        panel("Holiday vs normal day", graph(F.holiday_bar(mt), CHART_H1), "420px", ROW1),
        panel("Monthly units vs oil price",
              graph(F.units_oil(D.monthly(sub), o), CHART_H1), "800px", ROW1, "secondary axis"),
    ], ROW1)

    r2 = row([
        panel("By holiday type", table(hol_matrix, [
            ("Type", "type", "text"), ("Locale", "locale_name", "text"),
            ("Days", "days", "int"), ("Net units", "units", "num"),
        ], limit=8, height=CHART_H2), "440px", ROW2),
        panel("Holiday calendar in slice", table(hol_rows, [
            ("Date", "date", "text"), ("Type", "type", "text"),
            ("Locale", "locale_name", "text"), ("Description", "description", "text"),
            ("Moved", "transferred", "text"), ("Net units", "Net Units", "num"),
        ], limit=8, height=CHART_H2), "780px", ROW2),
    ], ROW2)

    footer = note("Rows with transferred = true are working days: the day off moved to another "
                  "date, so they are excluded from holiday lifts.")
    return [cards, r1, r2, footer]


PAGES = [
    ("p1", "1 · Executive Overview", page_executive),
    ("p2", "2 · Sales & Seasonality", page_seasonality),
    ("p3", "3 · Promotion Impact", page_promotion),
    ("p4", "4 · Holidays & External", page_holidays),
]


def render_page(key: str, m: D.Model, f: D.Filters) -> list:
    sub = D.filter_fact(m, f)
    mt = D.metrics(m, sub, f)
    for pk, _, fn in PAGES:
        if pk == key:
            return fn(m, f, sub, mt)
    return PAGES[0][2](m, f, sub, mt)
