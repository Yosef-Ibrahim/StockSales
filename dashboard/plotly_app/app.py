"""StockSense — interactive Plotly/Dash dashboard.

Run:
    python dashboard/plotly_app/app.py
    -> http://127.0.0.1:8050

The `?export` URL renders all four pages stacked with no chrome; the PDF is
produced by printing that URL with headless Chrome.
"""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):  # allow `python dashboard/plotly_app/app.py`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "plotly_app"

import pandas as pd
from dash import Dash, Input, Output, State, ctx, dcc, html, no_update

from . import data as D
from .pages import PAGES, render_page

MODEL = D.load()
DEFAULT = D.Filters(start=MODEL.start, end=MODEL.end)


# ------------------------------------------------------------------- chrome

def topbar(page_label: str, index: int) -> html.Div:
    return html.Div([
        html.Div([
            html.Div("S", className="mark"),
            html.Div([
                html.H1(["Stock", html.Span("Sense")]),
                html.Div("Favorita retail analytics · sample: 10 stores · 237 items · "
                         "Jan 2013 – Aug 2017", className="subtitle"),
            ]),
        ], className="brand"),
        html.Div([
            html.Div(page_label),
            html.Div([html.B(f"Page {index}"), " / 4"]),
        ], className="page-no"),
    ], className="topbar")


def filters_bar() -> html.Div:
    return html.Div([
        html.Div([
            html.Label("DATE RANGE", className="f-label"),
            dcc.DatePickerRange(
                id="f-date",
                min_date_allowed=MODEL.start.date(),
                max_date_allowed=MODEL.end.date(),
                start_date=MODEL.start.date(),
                end_date=MODEL.end.date(),
                display_format="DD MMM YYYY",
                first_day_of_week=1,
                minimum_nights=6,
            ),
        ], className="f-date"),
        html.Div([
            html.Label("STORE TYPE", className="f-label"),
            dcc.Checklist(
                id="f-type",
                options=[{"label": t, "value": t} for t in MODEL.store_types],
                value=[],
                className="type-list",
            ),
        ], className="f-type"),
        html.Div([
            html.Label("FAMILY", className="f-label"),
            dcc.Dropdown(
                id="f-family",
                options=[{"label": f.title(), "value": f} for f in MODEL.families],
                value=[],
                multi=True,
                placeholder="All 33 families",
            ),
        ], className="f-family"),
        html.Div(["Source: Favorita (Corporación El Rosado) · ", html.B("6 tables"),
                  " · star schema · units net of returns"], className="f-source"),
    ], className="filters")


def chips(xf: dict) -> list:
    out = []
    if xf.get("family"):
        out.append(html.Div([html.Span("family → "), html.B(xf["family"])], className="chip"))
    if xf.get("city"):
        out.append(html.Div([html.Span("city → "), html.B(xf["city"])], className="chip"))
    if out:
        out.append(html.Button("clear", id="xf-clear", n_clicks=0, className="chip-clear"))
        out.append(html.Span("cross-filter from a chart", className="chip-hint"))
    return out


def tabs_bar(active: str) -> html.Div:
    return html.Div([
        html.Button(label, id={"type": "tab", "key": key}, n_clicks=0,
                    className=f"tab{' active' if key == active else ''}")
        for key, label, _ in PAGES
    ], className="tabs")


def canvas(index: int, label: str, body: list, export: bool = False) -> html.Div:
    if export:
        return html.Div([topbar(label, index), html.Div(body)], className="canvas")
    return html.Div([
        topbar(label, index),
        html.Div(id="tabs-bar", children=tabs_bar("p1")),
        filters_bar(),
        html.Div(id="chips", className="chips"),
        html.Div(body, id="page-body"),
        html.Div([
            html.Span("Net units exclude returns · promotions are observed, not causal"),
            html.Span("StockSense · Power BI replica in Plotly"),
        ], className="footer"),
    ], className="canvas")


# --------------------------------------------------------------- layouts

def export_layout() -> html.Div:
    blocks = [canvas(i, label, render_page(key, MODEL, DEFAULT), export=True)
              for i, (key, label, _) in enumerate(PAGES, start=1)]
    return html.Div(blocks, className="app export")


def app_shell() -> html.Div:
    return html.Div([
        dcc.Store(id="xf", data={}),
        dcc.Store(id="tab", data="p1"),
        canvas(1, PAGES[0][1], render_page("p1", MODEL, DEFAULT)),
    ], className="app")


app = Dash(__name__, title="StockSense · Analytics", update_title=None,
           suppress_callback_exceptions=True)
server = app.server
app.layout = html.Div([dcc.Location(id="url"), html.Div(id="root")])


@app.callback(Output("root", "children"), Input("url", "search"))
def boot(search):
    """`?export` -> print-ready stack, `?export&page=n` -> a single page."""
    search = search or ""
    if "export" in search:
        import re
        match = re.search(r"page=(\d+)", search)
        if match:
            index = max(1, min(len(PAGES), int(match.group(1))))
            key, label, _ = PAGES[index - 1]
            return html.Div(
                [canvas(index, label, render_page(key, MODEL, DEFAULT), export=True)],
                className="app export single")
        return export_layout()
    return app_shell()


# -------------------------------------------------------------- callbacks

@app.callback(
    Output("tab", "data"),
    [Input({"type": "tab", "key": key}, "n_clicks") for key, _, _ in PAGES],
    State("tab", "data"),
    prevent_initial_call=True,
)
def set_tab(*args):
    trig = ctx.triggered_id
    return trig["key"] if isinstance(trig, dict) else no_update


@app.callback(
    Output("tabs-bar", "children"),
    Output("chips", "children"),
    Output("page-body", "children"),
    Input("tab", "data"),
    Input("f-date", "start_date"),
    Input("f-date", "end_date"),
    Input("f-type", "value"),
    Input("f-family", "value"),
    Input("xf", "data"),
)
def render(tab, start, end, types, families, xf):
    xf = xf or {}
    tab = tab or "p1"
    if xf.get("family"):
        families = [xf["family"]]
    filters = D.Filters(
        start=pd.Timestamp(start) if start else MODEL.start,
        end=pd.Timestamp(end) if end else MODEL.end,
        types=tuple(types or ()),
        families=tuple(families or ()),
        city=xf.get("city"),
    )
    return tabs_bar(tab), chips(xf), render_page(tab, MODEL, filters)


@app.callback(
    Output("xf", "data", allow_duplicate=True),
    Input("g-fam", "clickData"),
    Input("g-city", "clickData"),
    State("xf", "data"),
    prevent_initial_call=True,
)
def crossfilter(fam_click, city_click, xf):
    xf = dict(xf or {})
    trig = ctx.triggered_id
    payload = fam_click if trig == "g-fam" else city_click
    if not payload:
        return no_update
    value = payload["points"][0].get("y")
    key = "family" if trig == "g-fam" else "city"
    xf[key] = None if xf.get(key) == value else value
    return {k: v for k, v in xf.items() if v}


@app.callback(
    Output("xf", "data", allow_duplicate=True),
    Input("xf-clear", "n_clicks"),
    prevent_initial_call=True,
)
def clear_crossfilter(_n):
    return {}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050, debug=False)
