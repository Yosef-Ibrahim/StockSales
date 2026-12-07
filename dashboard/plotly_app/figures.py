"""Plotly figures for the StockSense dashboard (shared by the app and the PDF)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .theme import (AMBER, AXIS, BORDER, GREEN, MUTED, PINK, TEAL, TEXT, VIOLET,
                    HEAT_SCALE, num, pct_plain, style)

HOVER = "<b>%{x}</b><br>%{y:,.0f}<extra></extra>"


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def monthly_line(s: pd.Series, color: str = GREEN, name: str = "Net Units"):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list(s.index.astype(str)), y=s.to_numpy(),
        mode="lines", name=name, line=dict(color=color, width=2.2),
        fill="tozeroy", fillcolor=_rgba(color, 0.14),
        hovertemplate="<b>%{x}</b><br>" + name + ": %{y:,.0f}<extra></extra>",
    ))
    fig.update_xaxes(tickmode="array", tickvals=[str(v) for v in s.index.astype(str)][::6])
    fig.update_yaxes(tickformat=".2s")
    return style(fig, legend=False)


def daily_line(s: pd.Series, color: str = GREEN):
    fig = go.Figure(go.Scatter(
        x=s.index, y=s.to_numpy(), mode="lines", line=dict(color=color, width=1.2),
        hovertemplate="<b>%{x|%Y-%m-%d}</b><br>Units: %{y:,.0f}<extra></extra>",
    ))
    fig.update_yaxes(tickformat=".2s")
    return style(fig, legend=False)


def top_bar(df: pd.DataFrame, label: str, value: str, color: str = GREEN,
            orientation: str = "h"):
    d = df.iloc[::-1] if orientation == "h" else df
    if orientation == "h":
        trace = go.Bar(x=d[value], y=d[label], orientation="h",
                       marker=dict(color=color, cornerradius=3),
                       text=[num(v) for v in d[value]], textposition="outside",
                       textfont=dict(size=9, color=TEXT), cliponaxis=False,
                       hovertemplate="<b>%{y}</b><br>%{x:,.0f}<extra></extra>")
    else:
        trace = go.Bar(x=d[label], y=d[value], orientation="v",
                       marker=dict(color=color, cornerradius=3),
                       hovertemplate="<b>%{x}</b><br>%{y:,.0f}<extra></extra>")
    fig = go.Figure(trace)
    fig.update_layout(bargap=0.35)
    if orientation == "h" and len(d):
        vmax = float(d[value].max())
        fig.update_xaxes(range=[0, vmax * 1.22])
    return style(fig, legend=False)


def heatmap(pivot: pd.DataFrame):
    z = pivot.to_numpy(dtype=float)
    text = [[num(v) if v == v else "" for v in row] for row in z]
    fig = go.Figure(go.Heatmap(
        z=z, x=list(pivot.columns), y=list(pivot.index),
        colorscale=HEAT_SCALE, showscale=False,
        text=text, texttemplate="%{text}",
        textfont=dict(size=9, color="#04121A"),
        xgap=2, ygap=2,
        hovertemplate="<b>%{y} · %{x}</b><br>Net Units: %{z:,.0f}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=9.5))
    fig.update_xaxes(side="top", tickfont=dict(size=9.5))
    return style(fig, legend=False)


def yearly_bar_line(df: pd.DataFrame):
    """Column = Net Units, line = YoY % on a secondary axis."""
    yoy = df["units"].pct_change()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(
        x=df["year"], y=df["units"], name="Net Units",
        marker=dict(color=GREEN, cornerradius=3), width=0.55,
        hovertemplate="<b>%{x}</b><br>Units: %{y:,.0f}<extra></extra>",
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=df["year"], y=yoy, name="YoY %", mode="lines+markers",
        line=dict(color=AMBER, width=2), marker=dict(size=6),
        hovertemplate="<b>%{x}</b><br>YoY: %{y:.1%}<extra></extra>",
    ), secondary_y=True)
    fig.update_yaxes(tickformat=".2s", secondary_y=False, **AXIS)
    fig.update_yaxes(tickformat=".0%", secondary_y=True, showgrid=False,
                     tickfont=dict(size=10, color=AMBER))
    return style(fig)


def family_promo_bars(df: pd.DataFrame, n: int = 8):
    d = df.sort_values("units", ascending=False).head(n).iloc[::-1]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=d["family"], x=d["promo_units"], name="Promo",
                         orientation="h", marker=dict(color=GREEN),
                         hovertemplate="<b>%{y}</b><br>Promo: %{x:,.0f}<extra></extra>"))
    fig.add_trace(go.Bar(y=d["family"], x=d["base_units"], name="Non promo",
                         orientation="h", marker=dict(color="#93A1CC"),
                         hovertemplate="<b>%{y}</b><br>Non promo: %{x:,.0f}<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.28, bargroupgap=0.08)
    fig.update_xaxes(tickformat=".2s")
    return style(fig)


def lift_bar(df: pd.DataFrame, label: str, n: int = 10):
    d = df.sort_values("Promo Lift % (observed)", ascending=False).head(n).iloc[::-1]
    values = d["Promo Lift % (observed)"]
    colors = [PINK if v < 0 else GREEN for v in values]
    fig = go.Figure(go.Bar(
        x=values, y=d[label], orientation="h", marker=dict(color=colors, cornerradius=3),
        text=[pct_plain(v, 0) for v in values], textposition="outside",
        textfont=dict(size=9, color=TEXT), cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Lift: %{x:.1%}<extra></extra>",
    ))
    fig.update_xaxes(tickformat=".0%")
    vmax = float(values.max()) if len(values) else 0.0
    if vmax > 0:
        fig.update_xaxes(range=[0, vmax * 1.18])
    fig.update_layout(bargap=0.35)
    return style(fig, legend=False)


def promo_share_line(s: pd.Series):
    fig = go.Figure(go.Scatter(
        x=list(s.index.astype(str)), y=s.to_numpy(), mode="lines",
        line=dict(color=VIOLET, width=2.2), fill="tozeroy", fillcolor=_rgba(VIOLET, 0.16),
        hovertemplate="<b>%{x}</b><br>Promo share: %{y:.1%}<extra></extra>",
    ))
    fig.update_xaxes(tickmode="array", tickvals=[str(v) for v in s.index.astype(str)][::6])
    fig.update_yaxes(tickformat=".0%")
    return style(fig, legend=False)


def holiday_bar(mt: dict):
    vals = [mt["Units on Holiday Days"], mt["Units on Normal Days"]]
    counts = [mt["Holiday Days"], mt["Units on Normal Days"] and (mt["days"] - mt["Holiday Days"])]
    fig = go.Figure(go.Bar(
        x=["Holiday days", "Normal days"], y=vals,
        marker=dict(color=[AMBER, "#93A1CC"], cornerradius=4), width=0.5,
        customdata=counts,
        text=[num(v) for v in vals], textposition="outside",
        textfont=dict(size=10, color=TEXT), cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>Units: %{y:,.0f}<br>Days: %{customdata}<extra></extra>",
    ))
    fig.update_layout(bargap=0.45)
    fig.update_yaxes(tickformat=".2s")
    return style(fig, legend=False)


def units_oil(s_units: pd.Series, oil: pd.DataFrame):
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(
        x=list(s_units.index.astype(str)), y=s_units.to_numpy(), name="Net Units",
        mode="lines", line=dict(color=GREEN, width=2),
        fill="tozeroy", fillcolor=_rgba(GREEN, 0.10),
        hovertemplate="<b>%{x}</b><br>Units: %{y:,.0f}<extra></extra>",
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=list(oil["year_month"]), y=oil["dcoilwtico"], name="Oil (WTI $)",
        mode="lines", line=dict(color=AMBER, width=2, dash="dot"),
        hovertemplate="<b>%{x}</b><br>Oil: $%{y:.2f}<extra></extra>",
    ), secondary_y=True)
    fig.update_xaxes(tickmode="array", tickvals=[str(v) for v in s_units.index.astype(str)][::6])
    fig.update_yaxes(tickformat=".2s", secondary_y=False, **AXIS)
    fig.update_yaxes(tickprefix="$", secondary_y=True, showgrid=False,
                     tickfont=dict(size=10, color=AMBER))
    return style(fig)
