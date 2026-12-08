"""StockSense visual identity — shared by the Dash app and the PDF report."""

BG = "#07101F"
PANEL = "#0F1730"
BORDER = "#1C2740"
TEXT = "#E8ECFF"
MUTED = "#93A1CC"
GREEN = "#35E0A1"
AMBER = "#FFC53D"
PINK = "#FF5D8F"
VIOLET = "#5B3DF0"
TEAL = "#0FB5A0"
BLUE = "#8FB3FF"

FONT = "Segoe UI, Tahoma, sans-serif"

COLORWAY = [GREEN, AMBER, PINK, VIOLET, TEAL, BLUE]

# Ordered colour scale for the heatmap (same endpoints as the Power BI matrix)
HEAT_SCALE = [[0.0, "#0F1730"], [0.35, "#17395A"], [0.7, "#1E9E86"], [1.0, "#35E0A1"]]

LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family=FONT, size=11, color=TEXT),
    margin=dict(l=8, r=8, t=32, b=8),
    hoverlabel=dict(bgcolor=PANEL, bordercolor=BORDER, font=dict(color=TEXT, family=FONT, size=11)),
    colorway=COLORWAY,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=10, color=MUTED)),
    title=dict(font=dict(size=12, color=TEXT), x=0, xanchor="left", y=0.98),
)

AXIS = dict(
    gridcolor=BORDER,
    zerolinecolor=BORDER,
    linecolor=BORDER,
    tickfont=dict(size=10, color=MUTED),
    title=dict(font=dict(size=10, color=MUTED)),
    automargin=True,
)


def style(fig, title: str | None = None, height: int | None = None, legend: bool = True):
    """Apply the StockSense chassis to any figure."""
    fig.update_layout(**LAYOUT)
    if title:
        fig.update_layout(title=dict(text=title))
    if height:
        fig.update_layout(height=height)
    if not legend:
        fig.update_layout(showlegend=False)
    fig.update_xaxes(**AXIS)
    fig.update_yaxes(**AXIS)
    return fig


# ---------------------------------------------------------------- formatting

def num(value: float) -> str:
    """Compact number for cards and labels: 47.9M / 128.4K / 1,204."""
    if value != value:  # NaN
        return "—"
    v = float(value)
    sign = "-" if v < 0 else ""
    v = abs(v)
    if v >= 1e9:
        return f"{sign}{v / 1e9:,.2f}B"
    if v >= 1e6:
        return f"{sign}{v / 1e6:,.1f}M"
    if v >= 1e4:
        return f"{sign}{v / 1e3:,.1f}K"
    return f"{sign}{v:,.0f}"


def pct(value: float, digits: int = 1) -> str:
    if value != value:
        return "—"
    return f"{value * 100:+.{digits}f}%" if abs(value) < 100 else f"{value:,.{digits}f}"


def pct_plain(value: float, digits: int = 1) -> str:
    if value != value:
        return "—"
    return f"{value * 100:.{digits}f}%"


def money(value: float) -> str:
    if value != value:
        return "—"
    return f"${value:,.2f}"
