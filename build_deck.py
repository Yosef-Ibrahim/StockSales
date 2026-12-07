"""Build StockSense-Deck.pptx from the repository.

Reads theme.json, sources.md and assets/, regenerates the poster and the chart
images from dashboard/data via the dashboard's own Plotly builders, then writes
StockSense-Deck.pptx with a hand-written animation timing tree.

Usage:
    python build_deck.py
Output:
    StockSense-Deck.pptx        (repo root)
    assets/stock-sense-poster.png
    assets/deck/*.png            (charts, dashboard page render)
    assets/verification.json     (per-slide animation counts)
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from dashboard.plotly_app import data as D  # noqa: E402
from dashboard.plotly_app import figures as F  # noqa: E402
from dashboard.plotly_app.theme import AXIS  # noqa: E402

THEME = json.loads((ROOT / "theme.json").read_text(encoding="utf-8"))
T = {k: v["hex"].lstrip("#") for k, v in THEME["tokens"].items()}
SERIES = [c.lstrip("#") for c in THEME["series"]["colors"]]
FONT = THEME["font"]["family"]

BG, SURFACE, SURFACE2 = T["background"], T["surface"], T["surface-raised"]
BORDER, TEXT, MUTED = T["border"], T["text"], T["text-muted"]
ACCENT, ACCENT2 = T["accent"], T["accent-soft"]
WARN, NEG = T["warning"], T["negative"]
DIM = T["text-muted"]

W, H = 13.333, 7.5
MARGIN = 0.8
ASSETS = ROOT / "assets"
CHART_DIR = ASSETS / "deck"
CHART_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------- data
m = D.load()
flt = D.Filters(start=m.start, end=m.end)
sub = D.filter_fact(m, flt)
mt = D.metrics(m, sub, flt)

monthly_full = D.monthly(sub).iloc[:-1]   # 2017-08 is partial: the sample ends 2017-08-15
family = D.family_promo_table(sub)
heat = D.heat_matrix(sub)

# ---------------------------------------------------------------------- poster
POSTER = ASSETS / "stock-sense-poster.png"
ZONES = {
    "data": (0.35, 1.95, 3.25, 5.7),
    "pipeline": (3.75, 1.95, 5.45, 5.7),
    "models": (9.4, 4.55, 3.2, 3.1),
    "outputs": (9.4, 1.95, 3.2, 2.35),
    "tech": (0.35, 1.15, 15.3, 0.62),
}


def build_poster() -> None:
    """16:9 poster at 3200×1800 px, drawn from theme.json and the inventory."""
    fam = "Segoe UI" if any(f.name == "Segoe UI" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
    fig = plt.figure(figsize=(16, 9), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    fig.patch.set_facecolor("#" + BG)
    ax.set_facecolor("#" + BG)

    def c(hexv: str) -> str:
        return "#" + hexv

    def zone(key: str, title: str, color: str = ACCENT) -> None:
        x, y, w, h = ZONES[key]
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.14",
                                    facecolor=c(SURFACE), edgecolor=c(BORDER), linewidth=1.4))
        ax.text(x + 0.18, y + h - 0.28, title, color=c(color), fontsize=10.2, fontweight="bold",
                family=fam, va="center")

    def card(x, y, w, h, title, sub, edge=BORDER, fill=SURFACE2, title_size=7.6, sub_size=6.6):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.09",
                                    facecolor=c(fill), edgecolor=c(edge), linewidth=1.1))
        ax.text(x + 0.12, y + h - 0.17, title, color=c(TEXT), fontsize=title_size, fontweight="bold",
                family=fam, va="center")
        ax.text(x + 0.12, y + 0.12, sub, color=c(MUTED), fontsize=sub_size, family=fam,
                va="bottom", linespacing=1.25)

    ax.text(0.45, 8.52, "StockSense", color=c(TEXT), fontsize=30, fontweight="bold", family=fam)
    ax.text(0.47, 8.16, "Corporación Favorita grocery demand forecasting  ·  product × store × day  ·  target unit_sales",
            color=c(MUTED), fontsize=9.6, family=fam)
    ax.plot([0.47, 15.5], [7.95, 7.95], color=c(BORDER), linewidth=1.2)

    # data
    zone("data", "DATA SOURCES  ·  8 bronze files")
    rows = [("train.csv", "125,497,040 rows"),
            ("items.csv", "4,100 items"),
            ("stores.csv", "54 stores"),
            ("transactions.csv", "83,488 rows"),
            ("oil.csv", "1,218 prices"),
            ("holidays_events.csv", "350 events")]
    yy = 6.85
    for name, val in rows:
        ax.text(0.62, yy, name, color=c(TEXT), fontsize=8.0, family=fam, va="center")
        ax.text(3.32, yy, val, color=c(ACCENT), fontsize=7.5, family=fam, va="center", ha="right")
        yy -= 0.60
    ax.text(0.62, 3.10, "test.csv · sample_submission.csv\nnever read (README §2)",
            color=c(NEG), fontsize=7.2, family=fam, va="center", linespacing=1.35)
    ax.text(0.62, 2.55, "grain: (date, store_nbr, item_nbr)", color=c(MUTED), fontsize=6.9, family=fam)
    ax.text(0.62, 2.10, "target: unit_sales (double, may be negative)", color=c(MUTED), fontsize=6.9, family=fam)

    # pipeline
    zone("pipeline", "MEDALLION PIPELINE  ·  Azure Data Lake Storage Gen2 + Databricks")
    px, pw = 3.95, 5.05
    nodes = [
        ("BRONZE", "8 CSVs · abfss://bronze@machinestorge", ACCENT, False),
        ("Notebook 1 · Data Preprocessing.ipynb", "profile + oil imputation", MUTED, True),
        ("SILVER · data_cleaned", "6 parquet datasets", ACCENT, False),
        ("Notebook 2 · Data Integation.ipynb", "joins + 9 holiday flags", MUTED, True),
        ("SILVER · data_integrated/sales_integrated", "125,497,040-row integrated fact table", ACCENT, False),
        ("Notebook 3 · Prepared Data(Machine) (1).ipynb", "lags, rolling windows, relevance screen", MUTED, True),
        ("FEATURES", "in memory only — no write", WARN, False),
        ("GOLD", "absent — planned", NEG, True),
    ]
    yy = 7.02
    for label, sub_t, edge, dashed in nodes:
        ax.add_patch(FancyBboxPatch((px, yy - 0.40), pw, 0.40,
                                    boxstyle="round,pad=0.015,rounding_size=0.08",
                                    facecolor=c(SURFACE2), edgecolor=c(edge), linewidth=1.2,
                                    linestyle=(0, (4, 3)) if dashed else "solid"))
        ax.text(px + 0.14, yy - 0.13, label, color=c(TEXT), fontsize=7.3, fontweight="bold", family=fam, va="center")
        ax.text(px + 0.14, yy - 0.31, sub_t, color=c(MUTED), fontsize=6.3, family=fam, va="center")
        if yy > 2.4:
            ax.add_patch(FancyArrowPatch((px + pw / 2, yy - 0.41), (px + pw / 2, yy - 0.62),
                                         arrowstyle="->", mutation_scale=9, color=c(BORDER), linewidth=1.3))
        yy -= 0.63
    ax.text(px, 1.99, "writes: parquet, mode overwrite  ·  bronze is read-only", color=c(MUTED), fontsize=6.8, family=fam)

    # models
    zone("models", "MODELS", WARN)
    card(9.58, 6.60, 2.86, 0.62, "BUILT: none", "no .pkl / metrics file in the repo", edge=NEG)
    card(9.58, 5.72, 2.86, 0.76, "Recorded: relevance screen", "Pearson r · 1 % sample · rolling_mean_14 = 0.6815")
    card(9.58, 4.68, 2.86, 0.92, "PLANNED", "naive baselines · LightGBM / XGBoost\nOptuna tuning · NWRMSLE, perishable ×1.25", edge=WARN)

    # outputs
    zone("outputs", "OUTPUTS", ACCENT2)
    card(9.58, 3.26, 2.86, 0.55, "Dashboard", "Dash 4.5.2 / Plotly 7.2.0 · 4 pages", edge=ACCENT)
    card(9.58, 2.56, 2.86, 0.55, "RAG assistant", "FastAPI + BM25 over one PDF · 18 tests", edge=ACCENT2)
    card(9.58, 1.98, 2.86, 0.48, "Reports", "PDF · HTML · this deck")

    # tech strip
    x, y, w, h = ZONES["tech"]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.10",
                                facecolor=c(SURFACE), edgecolor=c(BORDER), linewidth=1.0))
    ax.text(x + 0.2, y + h / 2,
            "TECH   Azure ADLS Gen2 · Databricks · Spark Connect · PySpark · Python 3.12 · pandas · Plotly · Dash · FastAPI · BM25 · DuckDB (optional) · google-genai · python-pptx · pytest",
            color=c(MUTED), fontsize=6.9, family=fam, va="center")

    ax.text(0.45, 0.55, "Every box traces to a repository file — see sources.md",
            color=c(DIM), fontsize=7.0, family=fam)
    ax.text(15.55, 0.55, "Yosef Ibrahim · DEPI 2026", color=c(DIM), fontsize=7.0, family=fam, ha="right")

    fig.savefig(POSTER, facecolor=fig.get_facecolor())
    plt.close(fig)


# ---------------------------------------------------------------------- charts
def build_charts() -> dict[str, Path]:
    out: dict[str, Path] = {}
    figs = {
        "monthly_units": F.monthly_line(monthly_full, color="#35E0A1", name="Net units"),
        "promo_lift": F.lift_bar(family, "family", 8),
        "heatmap": F.heatmap(heat),
    }
    for name, fig in figs.items():
        fig.update_layout(width=1660, height=780, paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(family=FONT, size=46, color="#" + TEXT),
                          margin=dict(l=10, r=14, t=28, b=10))
        fig.update_xaxes(**{**AXIS, "tickfont": dict(size=38, color="#" + MUTED)})
        fig.update_yaxes(**{**AXIS, "tickfont": dict(size=38, color="#" + MUTED)})
        if name == "monthly_units":
            fig.update_traces(line=dict(width=5))
            fig.update_xaxes(tickangle=-22)
        elif name == "promo_lift":
            fig.update_traces(textfont=dict(size=32))
        else:
            fig.update_traces(textfont=dict(size=30))
        path = CHART_DIR / f"{name}.png"
        fig.write_image(str(path), scale=1)
        out[name] = path
    return out


def render_dashboard_page() -> Path:
    import pymupdf
    doc = pymupdf.open(ROOT / "dashboard" / "StockSense_Dashboard_Plotly.pdf")
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(2.4, 2.4))
    path = CHART_DIR / "dashboard_page1.png"
    pix.save(path)
    doc.close()
    return path


# ------------------------------------------------------------------- pptx core
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def _alpha_fill(shape, hex_color: str, alpha: float) -> None:
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(hex_color)
    sF = shape.fill._xPr.find(qn("a:solidFill"))
    clr = sF.find(qn("a:srgbClr"))
    el = etree.SubElement(clr, qn("a:alpha"))
    el.set("val", str(int(alpha * 100000)))


def rect(s, x, y, w, h, fill, line=None, radius=None, alpha=None, dashed=False, width=0.9):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                             Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shp.adjustments[0] = radius
    if fill is None:
        shp.fill.background()
    elif alpha is not None:
        _alpha_fill(shp, fill, alpha)
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(width)
        if dashed:
            shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    if shp.has_text_frame:
        shp.text_frame.text = ""
    return shp


def text(s, x, y, w, h, value, size=12.5, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=0, line_spacing=1.0, font=FONT, italic=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(value.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = rgb(color)
        if spacing:
            r.font._rPr.set("spc", str(spacing))
    return tb


def picture(s, path: Path, x, y, w, h, align="center"):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2 if align == "center" else x
    py = y + (h - ph) / 2
    return s.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph))


def badge(s, x, y, label, color=ACCENT, w=1.6, h=0.34, size=9.5):
    r = rect(s, x, y, w, h, color, radius=0.28, alpha=0.16, line=color, width=0.75)
    t = text(s, x, y, w, h, label.upper(), size=size, color=color, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=60)
    return [r, t]


def transition(slide, kind="fade", speed="med"):
    xml = ('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
           f' spd="{speed}"><p:{kind}/></p:transition>')
    el = etree.fromstring(xml)
    sld = slide.element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    clr = sld.find(qn("p:clrMapOvr"))
    if clr is not None:
        clr.addnext(el)
    else:
        sld.append(el)


def new_slide(notes=""):
    s = prs.slides.add_slide(BLANK)
    bg = rect(s, 0, 0, W, H, BG)
    s.shapes._spTree.remove(bg._element)
    s.shapes._spTree.insert(2, bg._element)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    transition(s)
    return s


def header(s, section, title, lead="", size=27):
    shapes = [text(s, MARGIN, 0.42, 9.6, 0.24, section.upper(), size=10, color=ACCENT, bold=True, spacing=180),
              text(s, MARGIN, 0.72, W - 2 * MARGIN, 0.62, title, size=size, bold=True, color=TEXT)]
    if lead:
        shapes.append(text(s, MARGIN, 1.36, W - 2 * MARGIN - 0.4, 0.46, lead, size=13, color=MUTED, line_spacing=1.18))
    shapes.append(rect(s, MARGIN, 1.24, 0.8, 0.032, ACCENT))
    return shapes


def footer(s, idx, section=""):
    text(s, MARGIN, H - 0.48, 5.6, 0.22, "StockSense  ·  Favorita demand forecasting", size=8.5, color=DIM, spacing=30)
    if section:
        text(s, W - MARGIN - 3.9, H - 0.48, 3.1, 0.22, section.upper(), size=8.5, color=DIM,
             align=PP_ALIGN.RIGHT, spacing=60)
    text(s, W - MARGIN - 0.7, H - 0.48, 0.7, 0.22, f"{idx:02d}", size=8.5, color=DIM, align=PP_ALIGN.RIGHT)


def kv_card(s, x, y, w, h, k, v, note="", accent=ACCENT, vsize=19):
    shapes = [rect(s, x, y, w, h, SURFACE, radius=0.10, line=BORDER),
              text(s, x + 0.18, y + 0.13, w - 0.3, 0.2, k.upper(), size=8.5, color=MUTED, bold=True, spacing=80),
              text(s, x + 0.18, y + 0.36, w - 0.3, 0.44, v, size=vsize, color=accent, bold=True)]
    if note:
        shapes.append(text(s, x + 0.18, y + h - 0.26, w - 0.3, 0.22, note, size=8.4, color=MUTED))
    return shapes


def grid_table(s, x, y, w, cols, rows, widths, row_h=0.4, head_h=0.32, size=10.2, accent_col=None):
    shapes = []
    total = sum(widths)
    xs = [x]
    for wd in widths[:-1]:
        xs.append(xs[-1] + w * wd / total)
    for cx, cw, label in zip(xs, widths, cols):
        shapes.append(text(s, cx, y, w * cw / total - 0.08, head_h, label.upper(), size=7.8, color=MUTED, bold=True, spacing=70))
    yy = y + head_h
    for row in rows:
        shapes.append(rect(s, x, yy, w, 0.006, BORDER, alpha=0.9))
        for ci, (cx, cw, cell) in enumerate(zip(xs, widths, row)):
            col = ACCENT if (accent_col is not None and ci == accent_col) else TEXT
            shapes.append(text(s, cx, yy + 0.045, w * cw / total - 0.08, row_h - 0.09, str(cell), size=size, color=col))
        yy += row_h
    shapes.append(rect(s, x, yy, w, 0.006, BORDER, alpha=0.9))
    return shapes


# ------------------------------------------------------------------- animation
def add_timing(slide, groups, dur=450):
    """Write a p:timing entrance tree. One click per group, fade entrance per shape."""
    groups = [[sid for sid in g] for g in groups if g]
    if not groups:
        return
    ns = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
    uid = 3
    clicks = []
    for ids in groups:
        inner = []
        for ei, sid in enumerate(ids):
            kind = "clickEffect" if ei == 0 else "withEffect"
            delay = 0 if ei == 0 else 160 * ei
            e = uid
            inner.append(
                f'<p:par><p:cTn id="{e}" fill="hold"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
                f'<p:par><p:cTn id="{e+1}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="{kind}">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
                f'<p:set><p:cBhvr><p:cTn id="{e+2}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:to><p:strVal val="visible"/></p:to></p:set>'
                f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{e+3}" dur="{dur}"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
                f'</p:childTnLst></p:cTn></p:par>'
                f'</p:childTnLst></p:cTn></p:par>'
            )
            uid += 4
        clicks.append(
            f'<p:par><p:cTn id="{uid}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
            + "".join(inner) +
            f'</p:childTnLst></p:cTn></p:par>'
        )
        uid += 1
    xml = (
        f'<p:timing {ns}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
        f'<p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq">'
        f'<p:childTnLst>{"".join(clicks)}</p:childTnLst></p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'
    )
    el = etree.fromstring(xml)
    sld = slide.element
    for old in sld.findall(qn("p:timing")):
        sld.remove(old)
    sld.append(el)


def ids(*items):
    out = []
    for it in items:
        if isinstance(it, (list, tuple)):
            out.extend(x.shape_id for x in it if hasattr(x, "shape_id"))
        elif hasattr(it, "shape_id"):
            out.append(it.shape_id)
    return out


# =========================================================================== slides
build_poster()
charts = build_charts()
dash_page = render_dashboard_page()
ANIM: dict[int, int] = {}

# ------------------------------------------------------------------------ 01 title
s = new_slide("Title. Numbers: README.md §2 and §4.2. Repository: "
              "github.com/Yosef-Ibrahim/DEPI-Graduation-Project.")
k = text(s, MARGIN, 1.05, 8, 0.26, "DEPI GRADUATION PROJECT  ·  2026", size=10.5, color=ACCENT, bold=True, spacing=220)
t = text(s, MARGIN, 1.55, 11.6, 1.0, "StockSense", size=58, bold=True, color=TEXT)
sub = text(s, MARGIN, 2.8, 10.6, 0.9, "Daily demand forecasting for Corporación Favorita grocery sales\none row per product × store × day  ·  target  unit_sales",
           size=16, color=MUTED, line_spacing=1.35)
owner = text(s, MARGIN, 4.05, 10.5, 0.4, "Yosef Ibrahim  ·  Data Engineering & AI  ·  github.com/Yosef-Ibrahim/DEPI-Graduation-Project",
             size=11.5, color=TEXT)
line = text(s, MARGIN, 4.55, 10.8, 0.6, "A medallion pipeline on Azure, a Plotly dashboard and a retrieval assistant —\nbuilt, documented, and explicit about what is still planned.",
            size=12.5, color=MUTED, line_spacing=1.25)
stats = (kv_card(s, MARGIN, 5.5, 2.6, 1.05, "training rows", "125,497,040", "README §4.2") +
         kv_card(s, 3.62, 5.5, 2.1, 1.05, "stores", "54", "README §2") +
         kv_card(s, 5.95, 5.5, 2.1, 1.05, "notebooks", "3", "README §1") +
         kv_card(s, 8.28, 5.5, 2.6, 1.05, "models trained", "0", "none committed", accent=WARN))
b = badge(s, 10.9, 6.02, "models: planned", WARN, w=1.55)
footer(s, 1, "title")
add_timing(s, [ids(k, t), ids(sub, owner, line), ids(stats, b)])
ANIM[1] = 3

# --------------------------------------------------------------------- 02 problem
s = new_slide("The problem slide carries no business-impact numbers: the repo records none. Source: README §1 and §9.")
h = header(s, "context", "A retailer cannot order what it cannot forecast",
           "Daily product × store demand decides stock, promotions and staffing — and it must exist before the day starts.")
cards = []
for i, (title, body, col) in enumerate([
        ("Stockouts", "Peak days empty shelves while slow stock sits in the back room.", ACCENT),
        ("Overstock", "Spoilage and tied-up cash; perishables make the cost visible.", SERIES[1]),
        ("Promotions", "A promotion needs a lift estimate before the buy, not after the sell-out.", SERIES[2]),
        ("Planning rhythm", "Every purchase order is a multi-day bet — the product asks for 1 to 16 days ahead.", SERIES[4])]):
    x = MARGIN + i * 3.0
    cards += [rect(s, x, 2.35, 2.78, 2.05, SURFACE, radius=0.09, line=BORDER),
              rect(s, x, 2.35, 0.06, 2.05, col, radius=0.03),
              text(s, x + 0.25, 2.55, 2.35, 0.3, title, size=15, bold=True, color=TEXT),
              text(s, x + 0.25, 3.0, 2.35, 1.3, body, size=11.5, color=MUTED, line_spacing=1.3)]
note = text(s, MARGIN, 4.85, 11.6, 0.5, "Why a forecast and not a rule of thumb: demand has a weekday cycle, holiday spikes and promotion lift, all of which the pipeline measures before any model is trained (README §6).",
            size=11.5, color=MUTED, line_spacing=1.25)
gapb = badge(s, MARGIN, 5.55, "no business-impact numbers in repo — qualitative slide", NEG, w=4.9, size=8.5)
footer(s, 2, "the problem")
add_timing(s, [ids(h), ids(cards), ids(note, gapb)])
ANIM[2] = 3

# ------------------------------------------------------------------------ 03 data
s = new_slide("Data slide. Counts from README.md §2 and §4.2. test.csv and sample_submission.csv "
              "are listed in bronze but never read.")
h = header(s, "the data", "Six Favorita tables, one grain",
           "The project lists 8 bronze files; 6 of them feed the model-ready grain.")
tbl = grid_table(s, MARGIN, 2.15, 8.6, ["file", "rows", "what it contributes"],
                 [("train.csv", "125,497,040", "daily unit_sales + onpromotion — the target table"),
                  ("items.csv", "4,100", "family, class, perishable"),
                  ("stores.csv", "54", "city, state, type, cluster"),
                  ("transactions.csv", "83,488", "store-day receipt count"),
                  ("oil.csv", "1,218", "daily WTI price (dcoilwtico)"),
                  ("holidays_events.csv", "350", "type, locale, locale_name, transferred")],
                 [2.2, 1.5, 5.0], row_h=0.46, size=10.8, accent_col=1)
chip = [rect(s, 9.75, 2.15, 2.75, 1.35, SURFACE, radius=0.10, line=BORDER),
        text(s, 9.95, 2.32, 2.4, 0.22, "PREDICTION GRAIN", size=8.2, color=MUTED, bold=True, spacing=80),
        text(s, 9.95, 2.6, 2.4, 0.75, "date × store_nbr × item_nbr", size=12.5, color=ACCENT, bold=True, line_spacing=1.2)]
chip2 = [rect(s, 9.75, 3.68, 2.75, 0.9, SURFACE, radius=0.10, line=BORDER),
         text(s, 9.95, 3.84, 2.4, 0.6, "target: unit_sales\ndouble — can be negative", size=10.5, color=TEXT, line_spacing=1.25)]
gap = text(s, 9.75, 4.8, 2.8, 1.1, "Never read:\ntest.csv\nsample_submission.csv", size=11, color=NEG, line_spacing=1.35)
b = badge(s, MARGIN, 5.55, "fact window 2013-01-01 → 2017-08-15", SERIES[4], w=5.2, size=8.6)
txt = text(s, 9.75, 6.0, 2.9, 0.6, "Returns are real: 7,795 negative unit_sales rows (0.006 %).", size=9.5, color=MUTED, line_spacing=1.2)
footer(s, 3, "the data")
add_timing(s, [ids(h, tbl), ids(chip, chip2, gap), ids(b, txt)])
ANIM[3] = 3

# ------------------------------------------------------------------- 04 medallion
s = new_slide("Medallion slide. Paths and the absence of a gold layer: README.md §3. "
              "Notebook file names are exact, including 'Integation'.")
h = header(s, "architecture", "Bronze → Silver → Gold: what exists, what does not",
           "One direction of flow: the 8 bronze files are read-only; every write lands in silver as parquet, mode overwrite.")
nodes = [("BRONZE", "8 Favorita CSVs", "abfss://bronze@machinestorge", ACCENT),
         ("SILVER · cleaned", "6 parquet datasets", "data_cleaned/<name>/", ACCENT),
         ("SILVER · integrated", "sales_integrated", "data_integrated/sales_integrated/", ACCENT),
         ("FEATURES", "in memory only", "no write — notebook 3 stops here", WARN),
         ("GOLD", "absent", "planned — no path exists", NEG)]
gateway = [("Data Preprocessing.ipynb", "profile + oil"),
           ("Data Integation.ipynb", "joins + flags"),
           ("Prepared Data(Machine) (1).ipynb", "lags + rolling")]
xs = [0.75, 3.2, 5.55, 7.9, 10.5]
card_shapes, gw_shapes = [], []
for i, (title, sub_t, path, col) in enumerate(nodes):
    x = xs[i]
    w = 2.1 if i < 3 else 2.15
    card_shapes += [rect(s, x, 2.25, w, 1.7, SURFACE, radius=0.09, line=col if col != ACCENT else BORDER),
                    rect(s, x, 2.25, w, 0.05, col, radius=0.02),
                    text(s, x + 0.16, 2.4, w - 0.3, 0.26, title, size=10.5, bold=True, color=col),
                    text(s, x + 0.16, 2.7, w - 0.3, 0.3, sub_t, size=12, bold=True, color=TEXT),
                    text(s, x + 0.16, 3.1, w - 0.3, 0.7, path, size=8.2, color=MUTED, line_spacing=1.2)]
    if i < 4:
        card_shapes.append(text(s, x + w + 0.05, 2.95, 0.25, 0.35, "→", size=16, color=ACCENT, bold=True))
for i, (nb, nb_sub) in enumerate(gateway):
    gx = xs[i] + 0.45
    gw_shapes += [rect(s, gx, 4.3, 1.55, 0.85, SURFACE2, radius=0.10, line=BORDER, dashed=(i == 2)),
                  text(s, gx + 0.1, 4.4, 1.35, 0.2, f"notebook {i+1}", size=7.5, color=MUTED, bold=True, spacing=70),
                  text(s, gx + 0.1, 4.6, 1.38, 0.5, nb, size=8.0, color=TEXT if i < 2 else WARN, line_spacing=1.05),
                  text(s, gx + 0.1, 4.98, 1.38, 0.16, nb_sub, size=7.2, color=MUTED)]
foot = text(s, MARGIN, 5.5, 11.6, 0.3, "Bronze is only ever read. No gold container or path appears in any notebook (README §3, §7 Section 9).",
            size=10.5, color=MUTED)
b = badge(s, 10.5, 5.9, "gold: planned", WARN, w=2.0)
footer(s, 4, "architecture")
add_timing(s, [ids(h), ids(card_shapes), ids(gw_shapes), ids(foot, b)])
ANIM[4] = 4

# ---------------------------------------------------------------- 05 notebook 1
s = new_slide("Notebook 1. All counts and the gap list: README.md §4. Exact file name: "
              "'Data Preprocessing.ipynb'.")
h = header(s, "data engineering · notebook 1", "Profile everything, change one thing",
           "Data Preprocessing.ipynb — 8 files profiled, 6 datasets written to silver.")
items = [("125,497,040", "rows · 6 columns · 2013-01-01 → 2017-08-15"),
         ("7,795", "negative unit_sales rows (0.006 %) — product returns"),
         ("21,657,651", "null onpromotion values (17.26 %) — early 2013 block"),
         ("2 / 4 / 9 / 29 / 71", "p25 / p50 / p75 / p95 / p99 of unit_sales"),
         ("43 → 0", "null oil prices → forward-fill, then backward-fill"),
         ("0", "orphan rows in train ⋈ items and train ⋈ stores")]
cards = []
for i, (num, desc) in enumerate(items):
    col = MARGIN + (i % 2) * 4.45
    row = 2.15 + (i // 2) * 1.12
    cards += [rect(s, col, row, 4.2, 0.95, SURFACE, radius=0.09, line=BORDER),
              text(s, col + 0.2, row + 0.12, 3.9, 0.34, num, size=16, bold=True, color=ACCENT),
              text(s, col + 0.2, row + 0.52, 3.9, 0.34, desc, size=9.3, color=MUTED)]
gapbox = [rect(s, 9.5, 2.15, 3.0, 1.8, SURFACE, radius=0.09, line=NEG, dashed=True),
          text(s, 9.7, 2.33, 2.65, 0.24, "GAP — DOCUMENTED, NOT APPLIED", size=8.2, color=NEG, bold=True, spacing=60),
          text(s, 9.7, 2.65, 2.65, 1.6, "Returns untouched (no clip, no flag).\nPromotion nulls untouched.\nIQR bounds −8.5 / 19.5 computed, never applied.\nOnly oil is modified.",
               size=10.2, color=MUTED, line_spacing=1.3)]
tb = text(s, MARGIN, 5.6, 8.6, 0.3, "write → abfss://silver@machinestorge.dfs.core.windows.net/data_cleaned/<name>/",
          size=10, color=ACCENT2)
footer(s, 5, "data engineering")
add_timing(s, [ids(h), ids(cards), ids(gapbox, tb)])
ANIM[5] = 3

# ---------------------------------------------------------------- 06 notebook 2
s = new_slide("Notebook 2. Join keys, holiday mapping and the missing fan-out check: README.md §5. "
              "Spelling 'Data Integation.ipynb' kept exactly as on disk.")
h = header(s, "data engineering · notebook 2", "Integrate without dropping a single sale",
           "Data Integation.ipynb — left joins onto the 125 M-row fact table, dimensions broadcast.")
steps = [("Join", "items on item_nbr → stores on store_nbr; both broadcast", ACCENT),
         ("Calendar", "year, quarter, month, day, day_of_week, week_of_year, is_weekend", ACCENT2),
         ("Holidays", "9 flags: Local → city, Regional → state, National → all stores", SERIES[1]),
         ("Transfers", "transferred = True excluded; celebration stays on the Transfer row", SERIES[2]),
         ("Macro", "oil on date · transactions on (date, store_nbr)", SERIES[4]),
         ("Collapse", "max() over many holiday rows per store-day · fillna(0)", SERIES[3])]
cards = []
for i, (title, body, col) in enumerate(steps):
    col_x = MARGIN + (i % 3) * 3.85
    row_y = 2.15 + (i // 3) * 1.6
    cards += [rect(s, col_x, row_y, 3.55, 1.18, SURFACE, radius=0.09, line=BORDER),
              rect(s, col_x, row_y, 0.05, 1.18, col, radius=0.02),
              text(s, col_x + 0.22, row_y + 0.14, 3.1, 0.28, title, size=13.5, bold=True, color=TEXT),
              text(s, col_x + 0.22, row_y + 0.5, 2.95, 0.62, body, size=9.8, color=MUTED, line_spacing=1.25)]
gap = text(s, MARGIN, 5.45, 11.6, 0.3, "Gap: no post-join row-count assertion — duplicate (date, store, item) rows would fan out silently (README §5.4).",
           size=10.3, color=NEG)
out = text(s, MARGIN, 5.9, 11.6, 0.3, "write → silver/data_integrated/sales_integrated/   ·   125,497,040 rows, one per (date, store, item)",
           size=10.3, color=ACCENT2)
footer(s, 6, "data engineering")
add_timing(s, [ids(h), ids(cards), ids(gap, out)])
ANIM[6] = 3

# ---------------------------------------------------------------- 07 notebook 3.1
s = new_slide("Notebook 3, part 1. Feature windows from README §6.1. The 16-day horizon, forecast "
              "origins and split are NOT in the code; planned rule is README §9 P0.6.")
h = header(s, "machine learning · notebook 3, part 1", "History, never the future, as features",
           "Prepared Data(Machine) (1).ipynb — every window ends the day before the target.")
feats = [("lag_1 / lag_7 / lag_14", "same store-item sale shifted 1, 7, 14 days", ACCENT),
         ("rolling_mean_7 / 14", "mean over rangeBetween(−7d, −1d) — current day excluded", ACCENT2),
         ("rolling_max / std_7 / 14", "peak demand and volatility of recent history", SERIES[1]),
         ("transactions_lag / rolling", "store traffic, lagged — same-day traffic is unknown", SERIES[4]),
         ("oil_lag / rolling", "daily WTI price, lagged for the same reason", SERIES[3])]
cards = []
for i, (name, desc, col) in enumerate(feats):
    y = 2.15 + i * 0.72
    cards += [rect(s, MARGIN, y, 6.5, 0.6, SURFACE, radius=0.12, line=BORDER),
              text(s, MARGIN + 0.2, y + 0.08, 3.1, 0.44, name, size=10.8, bold=True, color=col, anchor=MSO_ANCHOR.MIDDLE),
              text(s, MARGIN + 3.35, y + 0.08, 3.0, 0.44, desc, size=9.2, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)]
ok = [rect(s, 7.75, 2.15, 4.65, 1.1, SURFACE, radius=0.1, line=BORDER),
      text(s, 7.95, 2.29, 4.2, 0.22, "LEAKAGE-SAFE BY CONSTRUCTION", size=8.2, color=ACCENT, bold=True, spacing=70),
      text(s, 7.95, 2.55, 4.25, 0.6, "Backward-only windows verified on store 16 / item 208384:\nlag_1 on 2014-07-03 = 5 = sales on 07-02.",
           size=9.4, color=MUTED, line_spacing=1.2)]
gap = [rect(s, 7.75, 3.45, 4.65, 1.9, SURFACE, radius=0.1, line=WARN, dashed=True),
       text(s, 7.95, 3.59, 4.2, 0.22, "GAP — HORIZON AND ORIGINS", size=8.2, color=WARN, bold=True, spacing=70),
       text(s, 7.95, 3.87, 4.25, 0.85, "The code stops at the feature table:\nno forecast origins, no 16-day split, no train/test cut, no write.",
            size=10.2, color=TEXT, line_spacing=1.3),
       text(s, 7.95, 4.6, 4.25, 0.6, "Planned rule (README §9): train 2013 → 2017-03-31 · validation 04-01 → 06-30 · holdout 07-01 → 08-15.",
            size=8.8, color=MUTED, line_spacing=1.2)]
pb = badge(s, 10.7, 5.72, "planned", WARN, w=1.5)
footer(s, 7, "machine learning")
add_timing(s, [ids(h), ids(cards), ids(ok), ids(gap, pb)])
ANIM[7] = 4

# ---------------------------------------------------------------- 08 notebook 3.2
s = new_slide("Notebook 3, part 2. Pearson r values quoted from README.md §6.2 "
              "(1 % sample, seed 42, about 1.25 M rows).")
h = header(s, "machine learning · notebook 3, part 2", "Eight feature families, one relevance screen",
           "Pearson r against unit_sales · 1 % sample, seed 42, ≈1.25 M rows — relevance, not importance.")
tbl = grid_table(s, MARGIN, 2.15, 7.3, ["family", "example column", "r"],
                 [("Rolling history", "rolling_mean_14", "0.6815"),
                  ("Rolling history", "rolling_mean_7", "0.6527"),
                  ("Historical sales", "lag_7", "0.5259"),
                  ("Historical sales", "lag_1", "0.5187"),
                  ("Transactions", "transactions_lag_7", "0.1595"),
                  ("Product", "perishable", "0.0643"),
                  ("Promotion", "onpromotion", "0.0598"),
                  ("Calendar", "is_weekend", "0.0531"),
                  ("Oil", "oil_lag_1", "−0.0348"),
                  ("Holidays", "is_national_holiday", "≤ 0.0033")],
                 [2.3, 3.0, 1.1], row_h=0.4, size=10.5, accent_col=2)
caveat = [rect(s, 8.45, 2.15, 3.95, 1.95, SURFACE, radius=0.1, line=BORDER),
          text(s, 8.65, 2.29, 3.55, 0.22, "WHAT THIS TABLE IS NOT", size=8.2, color=WARN, bold=True, spacing=70),
          text(s, 8.65, 2.57, 3.6, 1.45, "Not importance: a univariate, linear screen.\nNumeric features only — family, city, state, type and class were never tested.\nSample-based, no confidence intervals.",
               size=9.4, color=MUTED, line_spacing=1.3)]
promo = [rect(s, 8.45, 4.35, 3.95, 1.2, SURFACE2, radius=0.1, line=BORDER),
         text(s, 8.65, 4.48, 3.55, 0.22, "PROMOTION, THE PLANNING DETAIL", size=8.0, color=ACCENT2, bold=True, spacing=60),
         text(s, 8.65, 4.75, 3.6, 0.7, "Past promotion behaviour is a feature. The known target-date promotion makes planning possible — it is not in the code yet.",
              size=8.8, color=MUTED, line_spacing=1.2)]
footer(s, 8, "machine learning")
add_timing(s, [ids(h, tbl), ids(caveat), ids(promo)])
ANIM[8] = 3

# ------------------------------------------------------------------ 09 models built
s = new_slide("Models built. Evidence: models/*/.gitkeep and outputs/*/.gitkeep; README §7 Section 10 "
              "marked not done; notebooks 01-06 are stubs; 18 tests pass (pytest -q).")
h = header(s, "models · built", "Models built: none — and the repository says so",
           "No trained model, no metric file. The honest slide lists what does exist.")
big = text(s, 0.72, 1.75, 2.2, 1.0, "0", size=88, bold=True, color=WARN)
bigsub = text(s, 0.78, 3.1, 3.3, 0.3, "trained models committed", size=12, bold=True, color=MUTED)
paths = text(s, 0.78, 3.55, 3.4, 0.8, "models/forecasting/  →  .gitkeep\nmodels/promo_impact/  →  .gitkeep",
             size=9.4, color=MUTED, line_spacing=1.35)
cards = []
for i, (tag, body, col) in enumerate([
        ("PLACEHOLDER", "Training code is one-line docstrings; notebooks 01–06 hold a single markdown cell and zero code.", NEG),
        ("RECORDED ANALYSIS", "Pearson relevance screen (slide 8) and observed promotion lift +54.6 % on the dashboard sample.", SERIES[4]),
        ("BUILT SOFTWARE", "18 tests pass: API contract, RAG guardrails, LLM wrapper, feature and reorder logic.", ACCENT)]):
    y = 2.1 + i * 1.35
    cards += [rect(s, 4.4, y, 8.1, 1.15, SURFACE, radius=0.09, line=BORDER),
              rect(s, 4.4, y, 0.05, 1.15, col, radius=0.02),
              text(s, 4.62, y + 0.14, 2.3, 0.24, tag, size=8.8, color=col, bold=True, spacing=80),
              text(s, 4.62, y + 0.44, 7.6, 0.6, body, size=10.2, color=TEXT if i else MUTED, line_spacing=1.2)]
b = badge(s, MARGIN, 6.15, "no rmse / mae is quoted — no metric file exists", NEG, w=6.0, size=8.8)
footer(s, 9, "models")
add_timing(s, [ids(h), ids(big, bigsub, paths), ids(cards, b)])
ANIM[9] = 3

# ---------------------------------------------------------------- 10 models planned
s = new_slide("Models planned, from README.md §9 P2. Every card is a plan, not a result.")
h = header(s, "models · planned", "Models planned — and what blocks each one",
           "Read from the repo's own next-steps list (README §9 P2). Nothing here has run.")
plans = [("Naive baselines", "lag_1 last value · lag_7 seasonal naive", "blocked by: no chronological split"),
         ("Gradient boosting", "LightGBM / XGBoost on log1p(unit_sales), perishable weights", "blocked by: encoding + gold layer"),
         ("Tuning", "Optuna against the validation window", "blocked by: a scored baseline"),
         ("Error analysis", "by family, store, promotion status and holiday", "blocked by: a trained model"),
         ("Save + submission", "best model on test.csv (2017-08-16 → 08-31)", "blocked by: all of the above")]
cards = []
for i, (title, body, block) in enumerate(plans):
    y = 2.12 + i * 0.86
    cards += [rect(s, MARGIN, y, 11.6, 0.74, SURFACE, radius=0.10, line=BORDER),
              text(s, MARGIN + 0.22, y + 0.08, 0.35, 0.55, f"{i+1}", size=13, bold=True, color=WARN, anchor=MSO_ANCHOR.MIDDLE),
              text(s, MARGIN + 0.7, y + 0.08, 3.1, 0.55, title, size=12, bold=True, color=TEXT, anchor=MSO_ANCHOR.MIDDLE),
              text(s, MARGIN + 3.85, y + 0.08, 4.9, 0.55, body, size=9.6, color=MUTED, anchor=MSO_ANCHOR.MIDDLE),
              text(s, 9.85, y + 0.08, 2.4, 0.55, block, size=8.4, color=NEG, anchor=MSO_ANCHOR.MIDDLE)]
b = badge(s, MARGIN, 6.5, "planned — nothing in this slide has been executed", WARN, w=6.2, size=8.6)
footer(s, 10, "models")
add_timing(s, [ids(h), ids(cards), ids(b)])
ANIM[10] = 3

# ------------------------------------------------------------------ 11 evaluation
s = new_slide("Evaluation. Method and split from README §9 P0.6 and P1.10. "
              "No comparison table exists, so the slide shows the template and says so.")
h = header(s, "models · evaluation", "How models will be compared — no comparison exists yet",
           "The repository defines the metric and the split; it records no score.")
mrow = [rect(s, MARGIN, 2.15, 5.6, 1.55, SURFACE, radius=0.1, line=BORDER),
        text(s, MARGIN + 0.22, 2.29, 5.1, 0.22, "METRIC", size=8.2, color=ACCENT, bold=True, spacing=80),
        text(s, MARGIN + 0.22, 2.57, 5.15, 0.9, "NWRMSLE — the competition metric\nsample weight 1.25 for perishable = 1, 1.0 otherwise",
             size=11, color=TEXT, line_spacing=1.3)]
split = [rect(s, MARGIN, 3.9, 5.6, 1.95, SURFACE, radius=0.1, line=BORDER),
         text(s, MARGIN + 0.22, 4.04, 5.1, 0.22, "CHRONOLOGICAL SPLIT (PLANNED)", size=8.2, color=ACCENT2, bold=True, spacing=80),
         text(s, MARGIN + 0.22, 4.33, 5.2, 1.4, "train  2013-01-01 → 2017-03-31\nvalidation  2017-04-01 → 2017-06-30\nholdout  2017-07-01 → 2017-08-15\nsubmission window  2017-08-16 → 2017-08-31\nnever a random shuffle",
              size=10, color=TEXT, line_spacing=1.28)]
tbl = grid_table(s, 6.9, 2.15, 5.5, ["model", "nwrmsle", "rmse", "mae"],
                 [("lag_1 baseline", "—", "—", "—"), ("lag_7 baseline", "—", "—", "—"),
                  ("LightGBM", "—", "—", "—"), ("XGBoost", "—", "—", "—")],
                 [2.4, 1.1, 1.0, 0.9], row_h=0.46, size=10.5)
note = text(s, 6.9, 4.25, 5.55, 0.5, "Template only: no row has a value, because no model has been trained or scored.", size=9.6, color=NEG, line_spacing=1.2)
chosen = [rect(s, 6.9, 4.9, 5.55, 0.95, SURFACE, radius=0.1, line=WARN, dashed=True),
          text(s, 7.12, 5.03, 5.1, 0.3, "CHOSEN MODEL: none yet", size=12, color=WARN, bold=True),
          text(s, 7.12, 5.38, 5.15, 0.35, "Selection cannot happen before a validation score exists.", size=9, color=MUTED)]
footer(s, 11, "models")
add_timing(s, [ids(h, mrow), ids(split), ids(tbl, note), ids(chosen)])
ANIM[11] = 4

# ------------------------------------------------------------------ 12 dashboard 1
s = new_slide("Dashboard part 1. Entry command and port from dashboard/plotly_app/app.py. "
              "The page image is rendered from dashboard/StockSense_Dashboard_Plotly.pdf, printed from the live app.")
h = header(s, "dashboard · part 1", "A Dash app over a committed sample",
           "dashboard/plotly_app/app.py — run it with python dashboard/plotly_app/app.py")
facts = []
for i, (k, v, col) in enumerate([
        ("entry", "python dashboard/plotly_app/app.py", ACCENT),
        ("url", "http://127.0.0.1:8050", ACCENT2),
        ("pages", "Executive · Seasonality · Promotion · Holidays", SERIES[1]),
        ("data", "dashboard/data/*.csv — 10 stores · 237 items · 2013–2017", SERIES[4]),
        ("framework", "Dash 4.5.2 · Plotly 7.2.0 (installed)", SERIES[3])]):
    y = 2.1 + i * 0.52
    facts += [text(s, MARGIN, y, 1.1, 0.3, k.upper(), size=8, color=col, bold=True, spacing=60),
              text(s, MARGIN + 1.2, y - 0.02, 5.0, 0.34, v, size=9.6, color=TEXT)]
img = picture(s, dash_page, 6.6, 2.0, 5.95, 4.0)
cap = text(s, 6.6, 6.1, 5.95, 0.4, "Page 1 of dashboard/StockSense_Dashboard_Plotly.pdf — printed from the live app (4 pages).",
           size=8.6, color=MUTED, line_spacing=1.15)
note = text(s, MARGIN, 5.7, 5.4, 0.8, "A Power BI replica also exists (dashboard/BUILD_STEPS.md, StockSense_Dashboard_Report.pdf); the Plotly app is the runnable one.",
            size=9.2, color=MUTED, line_spacing=1.2)
footer(s, 12, "dashboard")
add_timing(s, [ids(h), ids(facts), ids(img, cap, note)])
ANIM[12] = 3

# ------------------------------------------------------------------ 13 dashboard 2
s = new_slide("Dashboard part 2. Charts rebuilt with the dashboard's own builders (figures.py) and theme "
              "from dashboard/data/sales.csv, all sample rows; the partial month 2017-08 is dropped in the trend chart.")
h = header(s, "dashboard · part 2", "Three figures the dashboard actually produces",
           "Rebuilt with dashboard/plotly_app/figures.py and the dashboard palette — not a default Plotly template.")
c1 = picture(s, charts["monthly_units"], MARGIN, 2.0, 3.7, 2.1)
c2 = picture(s, charts["promo_lift"], 4.75, 2.0, 3.7, 2.1)
c3 = picture(s, charts["heatmap"], 8.7, 2.0, 3.85, 2.1)
caps = [text(s, MARGIN, 4.15, 3.7, 0.2, "MONTHLY NET UNITS", size=8.4, color=ACCENT, bold=True, spacing=60),
        text(s, MARGIN, 4.37, 3.7, 0.6, "dashboard/data/sales.csv · all sample rows · 2017-08 dropped (partial) · unit: units",
             size=8.4, color=MUTED, line_spacing=1.15),
        text(s, 4.75, 4.15, 3.7, 0.2, "OBSERVED LIFT BY FAMILY", size=8.4, color=ACCENT, bold=True, spacing=60),
        text(s, 4.75, 4.37, 3.7, 0.6, "data.py promotion_by_type() · promo vs non-promo units per line · unit: % · top 8 by volume",
             size=8.4, color=MUTED, line_spacing=1.15),
        text(s, 8.7, 4.15, 3.85, 0.2, "UNITS BY MONTH × WEEKDAY", size=8.4, color=ACCENT, bold=True, spacing=60),
        text(s, 8.7, 4.37, 3.85, 0.6, "data.py heat_matrix() · all sample rows · unit: units · darker = fewer units",
             size=8.4, color=MUTED, line_spacing=1.15)]
strip = [rect(s, MARGIN, 5.2, 11.75, 0.72, SURFACE, radius=0.08, line=BORDER),
         text(s, MARGIN + 0.2, 5.31, 11.35, 0.5, "All-sample totals behind the charts: 1,568,709 fact rows · 42.9 M net units · 31.6 M transactions · observed promotion lift 54.6 % · holiday lift 10.6 %.",
              size=10.2, color=MUTED, line_spacing=1.3)]
footer(s, 13, "dashboard")
add_timing(s, [ids(h), ids(c1, c2, c3), ids(caps, strip)])
ANIM[13] = 3

# --------------------------------------------------------------- 14 actual predicted
s = new_slide("Actual vs predicted is a gap slide: outputs/forecasts and models/forecasting contain only .gitkeep. "
              "The missing artifacts are named.")
h = header(s, "forecasting", "Actual versus predicted — the honest gap",
           "Every forecasting committee asks for this chart. The repository cannot draw it yet.")
bigcard = [rect(s, MARGIN, 2.05, 6.4, 2.95, SURFACE, radius=0.1, line=NEG, dashed=True),
           text(s, MARGIN + 0.3, 2.25, 5.8, 0.25, "WHAT IS MISSING", size=8.4, color=NEG, bold=True, spacing=80),
           text(s, MARGIN + 0.3, 2.65, 5.85, 0.35, "No prediction file exists.", size=15, color=TEXT, bold=True),
           text(s, MARGIN + 0.3, 3.2, 5.85, 0.7, "models/forecasting/  →  .gitkeep only\noutputs/forecasts/  →  .gitkeep only",
                size=11.5, color=MUTED, line_spacing=1.35),
           text(s, MARGIN + 0.3, 4.2, 5.85, 0.4, "So there is no predicted-vs-actual pair to plot.", size=12, color=MUTED)]
have = [rect(s, 7.6, 2.05, 4.9, 1.35, SURFACE, radius=0.1, line=BORDER),
        text(s, 7.82, 2.17, 4.5, 0.22, "WHAT ALREADY EXISTS", size=8.2, color=ACCENT, bold=True, spacing=70),
        text(s, 7.82, 2.45, 4.55, 0.85, "Actual daily sales: dashboard/data/sales.csv (sample).\nFeature code: notebook 3 (no split yet).",
             size=9.6, color=MUTED, line_spacing=1.3)]
need = [rect(s, 7.6, 3.6, 4.9, 1.55, SURFACE, radius=0.1, line=WARN, dashed=True),
        text(s, 7.82, 3.73, 4.5, 0.22, "WHAT WOULD PRODUCE IT", size=8.2, color=WARN, bold=True, spacing=70),
        text(s, 7.82, 4.01, 4.55, 1.0, "Train on the holdout split → write outputs/forecasts/<model>.csv (date, store_nbr, item_nbr, unit_sales) → overlay on daily totals.",
             size=9.6, color=TEXT, line_spacing=1.3)]
b = badge(s, MARGIN, 5.5, "gap slide — no invented values", NEG, w=4.4, size=8.8)
footer(s, 14, "forecasting")
add_timing(s, [ids(h), ids(bigcard), ids(have, need, b)])
ANIM[14] = 3

# ------------------------------------------------------------------------ 15 rag
s = new_slide("RAG chatbot. UI and retrieval are built (src/stocksense/rag/*, app/web); Gemini mode needs a key; "
              "text-to-SQL needs data/warehouse/stocksense.duckdb, which is absent. The 1-16 day horizon is in the knowledge base.")
h = header(s, "assistant", "The assistant: retrieval is built, the LLM is optional",
           "FastAPI + BM25 over one knowledge-base PDF, with guardrails before any answer.")
flow = []
for i, (title, sub_t, col) in enumerate([
        ("Chat UI", "app/web/index.html + app.js", ACCENT2),
        ("/api/ask", "FastAPI 0.4.0 · app/api/main.py", ACCENT),
        ("Guardrails", "question gate + read-only SQL check", SERIES[1]),
        ("BM25 retriever", "PDF chunks · top-k 4 · min score 0.8", SERIES[4])]):
    y = 2.1 + i * 0.92
    flow += [rect(s, MARGIN, y, 5.2, 0.72, SURFACE, radius=0.12, line=BORDER),
             text(s, MARGIN + 0.2, y + 0.1, 2.0, 0.5, title, size=11.5, bold=True, color=col, anchor=MSO_ANCHOR.MIDDLE),
             text(s, MARGIN + 2.25, y + 0.1, 2.8, 0.5, sub_t, size=8.6, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)]
    if i < 3:
        flow.append(text(s, MARGIN + 2.55, y + 0.66, 0.4, 0.26, "↓", size=12, color=BORDER, bold=True))
status = []
for i, (tag, body, col, dashed) in enumerate([
        ("BUILT", "UI · BM25 · guardrails · extractive answers", ACCENT, False),
        ("CONFIGURED", "Gemini answer mode — needs GEMINI_API_KEY", SERIES[1], False),
        ("INACTIVE", "text-to-SQL — DuckDB warehouse file absent", WARN, True),
        ("NOT RECORDED", "retrieval-quality numbers — notebook outputs empty", NEG, True)]):
    y = 2.1 + i * 0.95
    status += [rect(s, 6.35, y, 6.15, 0.78, SURFACE, radius=0.1, line=col, dashed=dashed),
               text(s, 6.52, y + 0.09, 1.4, 0.24, tag, size=8.2, color=col, bold=True, spacing=60),
               text(s, 6.52, y + 0.36, 5.8, 0.36, body, size=9.6, color=TEXT)]
cite = text(s, MARGIN, 5.9, 11.6, 0.35, "Index: docs/knowledge_base/StockSense_Knowledge_Base.pdf  ·  horizon answer: \"Days to forecast: 1 to 16\".",
            size=9.6, color=MUTED)
footer(s, 15, "assistant")
add_timing(s, [ids(h), ids(flow), ids(status), ids(cite)])
ANIM[15] = 4

# ------------------------------------------------------------------------ 16 poster
s = new_slide("The whole project in one view. Poster asset: assets/stock-sense-poster.png, 3200×1800, "
              "built from theme.json and sources.md. Staged build: data, pipeline, models, outputs.")
pic = s.shapes.add_picture(str(POSTER), 0, 0, width=Inches(W), height=Inches(H))
zone_shapes = []
for key in ("data", "pipeline", "models", "outputs"):
    x, y, w, h = ZONES[key]
    sx = x / 16 * W - 0.025
    sy = H - (y + h) / 9 * H - 0.025
    sw = w / 16 * W + 0.05
    sh = h / 9 * H + 0.05
    zone_shapes.append(rect(s, sx, sy, sw, sh, None, radius=0.045, line=ACCENT, width=1.75))
rect(s, 0.0, H - 0.56, W, 0.56, BG)
footer(s, 16, "poster")
add_timing(s, [ids(zone_shapes[0]), ids(zone_shapes[1]), ids(zone_shapes[2]), ids(zone_shapes[3])])
ANIM[16] = 4

# --------------------------------------------------------------------- 17 tech stack
s = new_slide("Tech stack. README §3 lists Azure, ADLS Gen2, Databricks and Spark; requirements.txt and pip list "
              "give the library versions.")
h = header(s, "stack", "Everything on this slide appears in the code",
           "Cloud from README §3; library versions from the installed environment / requirements.txt.")
groups = [("Cloud", ["Azure ADLS Gen2", "Databricks", "Spark Connect", "PySpark"]),
          ("Language", ["Python 3.12"]),
          ("Data", ["pandas 3.1.2", "NumPy 2.5.5"]),
          ("Visualisation", ["Plotly 7.2.0", "Dash 4.5.2"]),
          ("Serving", ["FastAPI 0.4.0", "uvicorn"]),
          ("RAG", ["BM25 (in-repo)", "google-genai", "DuckDB (optional)"]),
          ("Reports", ["reportlab", "pypdf", "python-pptx 1.0.2"]),
          ("Quality", ["pytest — 18 passing"])]
blocks = []
for i, (title, items) in enumerate(groups):
    bx = MARGIN + (i % 2) * 6.0
    by = 2.05 + (i // 2) * 1.23
    blocks += [rect(s, bx, by, 5.75, 1.05, SURFACE, radius=0.08, line=BORDER),
               text(s, bx + 0.18, by + 0.12, 1.3, 0.7, title.upper(), size=8.2, color=ACCENT, bold=True, spacing=80)]
    for j, item in enumerate(items):
        cx = bx + 1.55 + (j % 2) * 2.03
        cy = by + 0.1 + (j // 2) * 0.45
        blocks += [rect(s, cx, cy, 1.95, 0.34, SURFACE2, radius=0.25, line=BORDER),
                   text(s, cx, cy, 1.95, 0.34, item, size=8.4, color=TEXT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)]
footer(s, 17, "stack")
add_timing(s, [ids(h), ids(blocks)])
ANIM[17] = 2

# --------------------------------------------------------------------- 18 closing
s = new_slide("Closing. Lessons and next steps from README §8-§9; team from the repository owner.")
h = header(s, "close", "What we learned, what is next, and who built it", "")
cols = [("Learned", ["Medallion layers cleanly on ADLS + Databricks.", "Holiday flags need locale-aware mapping.", "Backward-only windows avoid leakage.", "An honest gap is stronger than a made-up metric."], ACCENT),
        ("Next", ["Decide returns, promo nulls and outliers.", "Encode categoricals; write the gold layer.", "Baselines, then LightGBM with NWRMSLE.", "16-day origins, then dashboard + RAG metrics."], SERIES[1]),
        ("Team", ["Yosef Ibrahim — owner", "Data Engineering & AI", "DEPI Graduation Project 2026", "github.com/Yosef-Ibrahim/DEPI-Graduation-Project"], SERIES[4])]
cards = []
for i, (title, items, col) in enumerate(cols):
    x = MARGIN + i * 4.0
    cards += [rect(s, x, 2.0, 3.7, 3.35, SURFACE, radius=0.09, line=BORDER),
              rect(s, x, 2.0, 3.7, 0.05, col, radius=0.02),
              text(s, x + 0.25, 2.18, 3.2, 0.32, title, size=16, bold=True, color=TEXT)]
    yy = 2.7
    for it in items:
        cards.append(text(s, x + 0.25, yy, 3.2, 0.55, "·  " + it, size=10, color=MUTED, line_spacing=1.2))
        yy += 0.6 if len(it) < 42 else 0.78
thanks = text(s, MARGIN, 5.8, 11.6, 0.4, "Thank you — questions welcome.", size=13, color=TEXT, bold=True)
footer(s, 18, "close")
add_timing(s, [ids(h), ids(cards), ids(thanks)])
ANIM[18] = 3

# ------------------------------------------------------------------------- save
OUT = ROOT / "StockSense-Deck.pptx"
prs.save(OUT)

counts = {}
with zipfile.ZipFile(OUT) as z:
    for i in range(1, 19):
        xml = z.read(f"ppt/slides/slide{i}.xml").decode("utf-8")
        counts[i] = xml.count('presetClass="entr"')
(ASSETS / "verification.json").write_text(json.dumps({
    "file": OUT.name,
    "slides": 18,
    "animation_counts": counts,
    "poster": POSTER.name,
    "charts": sorted(p.name for p in charts.values()),
}, indent=2), encoding="utf-8")
print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")
print("animation counts:", counts)
print("poster:", POSTER.name, POSTER.stat().st_size // 1024, "KB")
