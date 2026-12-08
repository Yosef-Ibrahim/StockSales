"""Build the StockSense graduation deck and the EcoScan companion deck.

Every figure in the StockSense deck comes from the merged `trained_model` branch:
README.md sections 2-9 (row counts, NWRMSLE, WAPE, bias, per-horizon table,
split-gain table, 16-day test totals, T-Learner metrics, discount decisions) and
the header of the two training notebooks.  Charts are redrawn with matplotlib in
the project palette so the deck stays dark and consistent.

Every slide also gets its own painted background (deck_art.py), a slow ambient
drift on that background plus two glow orbs and a rotating ring, and a
PowerPoint 2010/2013 preset transition instead of a plain fade.

Usage:
    python build_presentation.py
Output:
    StockSense_EcoScan_Deck.pptx   (repo root, 37 slides)  <- both projects, one file
    StockSense_Project_Deck.pptx   (repo root, 29 slides)
    EcoScan_Deck.pptx              (repo root, 7 slides)
    assets/deck_ss/*.png           (charts)
    assets/deck_bg/*.jpg|png       (backgrounds, orbs, ring)
"""

from __future__ import annotations

import re

import deck_art
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "deck_ss"
OUT.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------ palette
BG = "07101F"
PANEL = "0F1730"
PANEL2 = "0B1428"
BORDER = "1C2740"
TEXT = "E8ECFF"
MUTED = "93A1CC"
DIM = "5E6E95"
MINT = "35E0A1"
AMBER = "FFC53D"
PINK = "FF5D8F"
BLUE = "2E8BFF"
CYAN = "29E0D0"
VIOLET = "7C5CFF"
FONT = "Segoe UI"

W, H = 13.333, 7.5
M = 0.8

# ------------------------------------------------------------------- charts
FAM = "Segoe UI" if any(f.name == "Segoe UI" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"


def _fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#" + BORDER)
    ax.tick_params(colors="#" + MUTED, labelsize=9, length=0)
    ax.grid(axis="x", color="#" + BORDER, linewidth=0.7, alpha=0.55)
    ax.set_axisbelow(True)
    return fig, ax


def chart_benchmark():
    models = ["Zeros baseline", "Seasonal naive (lag_7)", "Moving avg (rm_7)",
              "Moving avg (rm_28)", "Moving avg (rm_14)",
              "LightGBM calibrated", "LightGBM NWRMSLE-opt"]
    scores = [1.4909, 0.8504, 0.6926, 0.6909, 0.6840, 0.6061, 0.5925]
    colors = ["#" + DIM, "#" + DIM, "#" + MUTED, "#" + MUTED, "#" + MUTED, "#" + CYAN, "#" + MINT]
    fig, ax = _fig(7.6, 3.5)
    y = range(len(models))
    ax.barh(list(y), scores, color=colors, height=0.62)
    ax.set_yticks(list(y))
    ax.set_yticklabels(models, color="#" + TEXT, fontsize=9.2, fontfamily=FAM)
    ax.set_xlim(0, 1.72)
    ax.grid(axis="x", color="#" + BORDER, linewidth=0.7, alpha=0.5)
    ax.grid(axis="y", visible=False)
    for i, s in enumerate(scores):
        ax.text(s + 0.03, i, f"{s:.4f}", va="center", color="#" + TEXT, fontsize=9,
                fontweight="bold", fontfamily=FAM)
    ax.set_xlabel("Validation NWRMSLE  (lower is better)", color="#" + MUTED, fontsize=9, fontfamily=FAM)
    fig.tight_layout(pad=0.4)
    p = OUT / "bench.png"
    fig.savefig(p, transparent=True)
    plt.close(fig)
    return p


def chart_horizon():
    lgbm = [0.5392, 0.5640, 0.5791, 0.5898, 0.5908, 0.5956, 0.6122, 0.5948,
            0.5969, 0.5984, 0.6076, 0.6165, 0.6075, 0.5955, 0.5841, 0.6037]
    naive = [0.6538, 0.6985, 0.6680, 0.6509, 0.6710, 0.6658, 0.6801, 0.6771,
             0.7137, 0.7039, 0.6892, 0.7108, 0.7098, 0.7226, 0.7183, 0.7410]
    x = list(range(1, 17))
    fig, ax = _fig(7.5, 3.2)
    ax.plot(x, naive, color="#" + PINK, linewidth=2.2, marker="o", markersize=3.6, label="Naive (rolling_mean_7)")
    ax.plot(x, lgbm, color="#" + MINT, linewidth=2.8, marker="o", markersize=4.2, label="LightGBM (direct 1-16)")
    ax.fill_between(x, naive, lgbm, color="#" + MINT, alpha=0.10)
    ax.set_xticks(x)
    ax.set_xticklabels([f"+{d}" for d in x], color="#" + MUTED, fontsize=8.4, fontfamily=FAM)
    ax.set_ylim(0.50, 0.78)
    ax.grid(axis="y", color="#" + BORDER, linewidth=0.7, alpha=0.5)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("NWRMSLE", color="#" + MUTED, fontsize=9, fontfamily=FAM)
    leg = ax.legend(loc="upper left", frameon=False, fontsize=8.6, ncol=2)
    for t in leg.get_texts():
        t.set_color("#" + MUTED)
        t.set_fontfamily(FAM)
    ax.annotate("best day +1\n0.5392", xy=(1, 0.5392), xytext=(2.1, 0.512),
                color="#" + MINT, fontsize=8, fontfamily=FAM,
                arrowprops=dict(arrowstyle="-", color="#" + MINT, linewidth=0.8))
    fig.tight_layout(pad=0.4)
    p = OUT / "horizon.png"
    fig.savefig(p, transparent=True)
    plt.close(fig)
    return p


def chart_importance():
    feats = [("rolling_mean_14", 9.764489, MINT), ("rolling_mean_28", 8.146059, MINT),
             ("log_rm_28", 2.666272, CYAN), ("log_rm_7", 2.370897, CYAN),
             ("rolling_mean_7", 1.925901, MINT), ("log_rm_14", 1.147277, CYAN),
             ("target_onpromotion", 0.913595, AMBER), ("class", 0.590986, VIOLET),
             ("store_dow_ratio", 0.552140, CYAN), ("future_promo_days_16", 0.159785, AMBER),
             ("promo_count_7", 0.158415, AMBER), ("promo_count_28", 0.150114, AMBER),
             ("cv_14", 0.144601, CYAN), ("store_nbr", 0.141376, VIOLET),
             ("promo_count_14", 0.130841, AMBER)]
    names = [f[0] for f in feats][::-1]
    gains = [f[1] for f in feats][::-1]
    colors = ["#" + f[2] for f in feats][::-1]
    fig, ax = _fig(7.3, 4.1)
    ax.barh(names, gains, color=colors, height=0.66)
    ax.set_xlim(0, 11.6)
    ax.grid(axis="x", color="#" + BORDER, linewidth=0.7, alpha=0.5)
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", labelsize=8.8)
    for lbl in ax.get_yticklabels():
        lbl.set_color("#" + TEXT)
        lbl.set_fontfamily(FAM)
    for i, g in enumerate(gains):
        txt = f"{g:.2f}M" if g >= 1 else f"{int(g * 1e6):,}"
        ax.text(g + 0.14, i, txt, va="center", color="#" + MUTED, fontsize=8, fontfamily=FAM)
    ax.set_xlabel("Total split gain (millions)", color="#" + MUTED, fontsize=8.8, fontfamily=FAM)
    fig.tight_layout(pad=0.5)
    p = OUT / "importance.png"
    fig.savefig(p, transparent=True)
    plt.close(fig)
    return p


def chart_uplift():
    q = ["Q0\nlowest", "Q1", "Q2", "Q3", "Q4\nhighest"]
    no_promo = [1.67, 1.36, 1.70, 3.22, 12.88]
    with_promo = [4.30, 4.77, 6.52, 9.97, 29.46]
    x = range(5)
    fig, ax = _fig(5.9, 2.9)
    ax.bar([i - 0.19 for i in x], no_promo, width=0.36, color="#" + DIM, label="No promotion (actual)")
    ax.bar([i + 0.19 for i in x], with_promo, width=0.36, color="#" + MINT, label="Promotion (actual)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(q, color="#" + MUTED, fontsize=8.2, fontfamily=FAM)
    ax.grid(axis="y", color="#" + BORDER, linewidth=0.7, alpha=0.5)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Avg units", color="#" + MUTED, fontsize=8.6, fontfamily=FAM)
    for i, (a, b) in enumerate(zip(no_promo, with_promo)):
        ax.text(i + 0.19, b + 0.7, f"+{b - a:.2f}", ha="center", color="#" + AMBER,
                fontsize=8.2, fontweight="bold", fontfamily=FAM)
    leg = ax.legend(frameon=False, fontsize=8, loc="upper left")
    for t in leg.get_texts():
        t.set_color("#" + MUTED)
        t.set_fontfamily(FAM)
    fig.tight_layout(pad=0.3)
    p = OUT / "uplift.png"
    fig.savefig(p, transparent=True)
    plt.close(fig)
    return p


def chart_decision():
    vals = [42224, 68474, 63987]
    labels = ["Promote\n(profit gain)", "Do not discount\n(profit loss)", "Low baseline\n(<10 units)"]
    colors = ["#" + MINT, "#" + PINK, "#" + DIM]
    fig, ax = plt.subplots(figsize=(3.5, 3.5), dpi=200)
    fig.patch.set_alpha(0)
    wedges, _ = ax.pie(vals, colors=colors, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.30, edgecolor="#" + BG, linewidth=2.5))
    ax.text(0, 0.10, "174,685", ha="center", va="center", color="#" + TEXT,
            fontsize=15, fontweight="bold", fontfamily=FAM)
    ax.text(0, -0.16, "pairs scored", ha="center", va="center", color="#" + MUTED,
            fontsize=8, fontfamily=FAM)
    ax.text(0, -1.42, "20% discount  ·  35% margin", ha="center", color="#" + DIM,
            fontsize=7.6, fontfamily=FAM)
    fig.tight_layout(pad=0.1)
    p = OUT / "decision.png"
    fig.savefig(p, transparent=True)
    plt.close(fig)
    return p


def chart_funnel():
    stages = ["Bronze\nraw sales", "Silver\nintegrated", "Gold\ntraining rows", "Scored\n2017-08-16..31"]
    vals = [125.5, 125.5, 135.7, 12.9]
    fig, ax = _fig(5.6, 2.5)
    ax.bar(range(4), vals, color=["#" + BLUE, "#" + CYAN, "#" + MINT, "#" + AMBER], width=0.55)
    ax.set_xticks(range(4))
    ax.set_xticklabels(stages, color="#" + MUTED, fontsize=8, fontfamily=FAM)
    ax.set_yscale("log")
    ax.set_ylim(8, 400)
    ax.grid(axis="y", color="#" + BORDER, linewidth=0.7, alpha=0.45)
    ax.grid(axis="x", visible=False)
    ax.set_yticks([10, 100])
    ax.set_yticklabels(["10M", "100M"], color="#" + MUTED, fontsize=8, fontfamily=FAM)
    for i, v in enumerate(vals):
        ax.text(i, v * 1.18, f"{v}M", ha="center", color="#" + TEXT, fontsize=8.6,
                fontweight="bold", fontfamily=FAM)
    fig.tight_layout(pad=0.3)
    p = OUT / "funnel.png"
    fig.savefig(p, transparent=True)
    plt.close(fig)
    return p


CHARTS = {
    "bench": chart_benchmark,
    "horizon": chart_horizon,
    "importance": chart_importance,
    "uplift": chart_uplift,
    "decision": chart_decision,
    "funnel": chart_funnel,
}

# ---------------------------------------------------------------- pptx core
prs: Presentation
AMBIENT: dict = {}
STATE = {"n": 0, "deck": "ss", "deco": None}


def new_deck(deck="ss"):
    global prs
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    STATE["n"] = 0
    STATE["deck"] = deck
    STATE["deco"] = deck_art.decorations()
    AMBIENT.clear()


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
         anchor=MSO_ANCHOR.TOP, spacing=0, line_spacing=1.0, italic=False):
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
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = rgb(color)
        if spacing:
            r.font._rPr.set("spc", str(spacing))
    return tb


def rich(s, x, y, w, h, parts, size=12.5, align=PP_ALIGN.LEFT, spacing=0):
    """One paragraph built from [(text, color, bold), ...]."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    for value, color, bold in parts:
        r = p.add_run()
        r.text = value
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = rgb(color)
        if spacing:
            r.font._rPr.set("spc", str(spacing))
    return tb


def picture(s, path: Path, x, y, w, h, align="center", glass=True):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2 if align == "center" else x
    py = y + (h - ph) / 2
    pic = s.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph))
    if glass:
        card = rect(s, px - 0.10, py - 0.10, pw + 0.20, ph + 0.20, PANEL2,
                    radius=0.05, alpha=0.82)
        pic._element.addprevious(card._element)
    return pic


def badge(s, x, y, label, color=MINT, w=1.6, h=0.34, size=9.5):
    r = rect(s, x, y, w, h, color, radius=0.32, alpha=0.14, line=color, width=0.75)
    t = text(s, x, y, w, h, label.upper(), size=size, color=color, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=60)
    return [r, t]


# -------------------------------------------------------------- transitions
# Row = (markup, PowerPoint version, default duration in ms).  Every snippet
# below is byte-for-byte what PowerPoint itself writes for that effect, learned
# by setting PpEntryEffect on a probe deck and unzipping it again.
TRANSITIONS = {
    "fade": ("<p:fade/>", 14, 1100),
    "push": ('<p:push dir="l"/>', 14, 1200),
    "cover": ('<p:cover dir="l"/>', 14, 1200),
    "wipe": ('<p:wipe dir="l"/>', 14, 1100),
    "reveal": ('<p14:reveal dir="l"/>', 14, 1300),
    "pan": ('<p14:pan dir="l"/>', 14, 1300),
    "gallery": ('<p14:gallery dir="l"/>', 14, 1400),
    "conveyor": ('<p14:conveyor dir="l"/>', 14, 1300),
    "prism": ('<p14:prism dir="l"/>', 14, 1400),
    "flythrough": ("<p14:flythrough/>", 14, 1400),
    "warp": ('<p14:warp dir="in"/>', 14, 1300),
    "flip": ('<p14:flip dir="l"/>', 14, 1200),
    "switch": ('<p14:switch dir="l"/>', 14, 1300),
    "doors": ("<p14:doors/>", 14, 1300),
    "window": ("<p14:window/>", 14, 1300),
    "ripple": ('<p14:ripple dir="ru"/>', 14, 1500),
    "prestige": ('<p15:prstTrans prst="prestige"/>', 15, 1800),
    "fracture": ('<p15:prstTrans prst="fracture"/>', 15, 1800),
    "peelOff": ('<p15:prstTrans prst="peelOff"/>', 15, 1500),
    "pageCurl": ('<p15:prstTrans prst="pageCurlSingle"/>', 15, 1600),
    "origami": ('<p15:prstTrans prst="origami"/>', 15, 1500),
    "wind": ('<p15:prstTrans prst="wind"/>', 15, 1500),
    "fallOver": ('<p15:prstTrans prst="fallOver"/>', 15, 1400),
    "drape": ('<p15:prstTrans prst="drape"/>', 15, 1400),
}

# One smooth transition per slide, in deck order.  "name:dir" flips direction.
KINDS = {
    "ss": ["prestige", "conveyor:l", "reveal:l", "gallery:l", "fracture",
           "pan:l", "conveyor:r", "prism:l", "flythrough", "prestige",
           "gallery:r", "warp", "flip:l", "conveyor:l", "switch:l",
           "prism:u", "doors", "window", "peelOff", "pageCurl",
           "ripple", "fracture", "origami", "wind", "fallOver",
           "drape", "pan:u", "prism:r", "prestige"],
    "ecoscan": ["prestige", "conveyor:l", "reveal:l", "prism:l", "peelOff",
                "wind", "prestige"],
}
# The combined deck: 28 StockSense slides, the part-two divider, 7 EcoScan
# slides, then one shared closing slide.
KINDS["combo"] = (KINDS["ss"][:28] + ["prestige"] + KINDS["ecoscan"][:6]
                   + ["pageCurl"] + ["prestige"])


def transition(slide, kind="fade", dur=None):
    base, _, direction = kind.partition(":")
    body, level, default = TRANSITIONS.get(base, TRANSITIONS["fade"])
    if direction:
        body = re.sub(r'dir="[a-z]+"', f'dir="{direction}"', body)
    ns = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
          'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" '
          'xmlns:p15="http://schemas.microsoft.com/office/powerpoint/2012/main"')
    req = ' Requires="p14"' if level == 15 else ""
    xml = (f'<p:transition {ns} spd="slow" p14:dur="{dur or default}"{req}>'
           f'{body}</p:transition>')
    el = etree.fromstring(xml)
    sld = slide.element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    clr = sld.find(qn("p:clrMapOvr"))
    if clr is not None:
        clr.addnext(el)
    else:
        sld.append(el)


def new_slide(notes="", kind="fade"):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    STATE["n"] += 1
    n = STATE["n"]
    deck = STATE["deck"]

    # painted background, oversized so the slow drift never reveals an edge
    art = deck_art.background(n, deck=deck)
    bg = s.shapes.add_picture(str(art), Inches(-0.34), Inches(-0.20),
                              Inches(W + 0.68), Inches(H + 0.40))

    deco = STATE["deco"] or {}
    orb = orb2 = ring = None
    if deco:
        orb = s.shapes.add_picture(str(deco["orb_mint"]), Inches(-1.6), Inches(2.4),
                                   Inches(6.4), Inches(6.4))
        orb2 = s.shapes.add_picture(str(deco["orb_blue"]), Inches(8.8), Inches(-2.4),
                                    Inches(7.6), Inches(7.6))
        ring = s.shapes.add_picture(str(deco["ring"]), Inches(7.2), Inches(1.1),
                                    Inches(5.9), Inches(5.9))

    rect(s, 0, 0, W, H, BG, alpha=0.22)
    if notes:
        s.notes_slide.notes_text_frame.text = notes

    seq = KINDS.get(deck, [])
    transition(s, seq[n - 1] if 0 < n <= len(seq) else kind)

    layer = [(bg, "drift", 30000, -0.014, 0.008)]
    if orb is not None:
        layer.append((orb, "drift", 22000, 0.032, -0.020))
    if orb2 is not None:
        layer.append((orb2, "drift", 27000, -0.028, 0.015))
    if ring is not None:
        layer.append((ring, "spin", 52000))
    AMBIENT[s.element] = layer
    return s


def header(s, section, title, lead="", size=26):
    shapes = [text(s, M, 0.40, 9.6, 0.24, section.upper(), size=9.5, color=MINT, bold=True, spacing=180),
              text(s, M, 0.68, W - 2 * M, 0.60, title, size=size, bold=True, color=TEXT)]
    if lead:
        shapes.append(text(s, M, 1.29, W - 2 * M - 0.3, 0.44, lead, size=12, color=MUTED, line_spacing=1.16))
    shapes.append(rect(s, M, 1.19, 0.72, 0.03, MINT))
    return shapes


SS_FOOT = "StockSense  ·  Favorita demand & promotion intelligence"
FOOT_LINE = SS_FOOT


def footer(s, idx, section=""):
    text(s, M, H - 0.42, 5.6, 0.2, FOOT_LINE, size=8, color=DIM, spacing=30)
    if section:
        text(s, W - M - 3.9, H - 0.42, 3.1, 0.2, section.upper(), size=8, color=DIM,
             align=PP_ALIGN.RIGHT, spacing=60)
    text(s, W - M - 0.62, H - 0.42, 0.62, 0.2, f"{idx:02d}", size=8.5, color=MUTED, align=PP_ALIGN.RIGHT)


def kv_card(s, x, y, w, h, k, v, note="", accent=MINT, vsize=20, label="training rows"):
    shapes = [rect(s, x, y, w, h, PANEL, radius=0.09, line=BORDER),
              rect(s, x, y, 0.05, h, accent, radius=0.03),
              text(s, x + 0.22, y + 0.14, w - 0.34, 0.2, k.upper(), size=8, color=MUTED, bold=True, spacing=80),
              text(s, x + 0.22, y + 0.38, w - 0.34, 0.42, v, size=vsize, color=accent, bold=True)]
    if note:
        shapes.append(text(s, x + 0.22, y + h - 0.28, w - 0.34, 0.22, note, size=8.2, color=MUTED))
    return shapes


def grid_table(s, x, y, w, cols, rows, widths, row_h=0.38, head_h=0.3, size=9.8, accent_col=None,
               head_color=MUTED):
    shapes = []
    total = sum(widths)
    xs = [x]
    for wd in widths[:-1]:
        xs.append(xs[-1] + w * wd / total)
    for cx, cw, label in zip(xs, widths, cols):
        shapes.append(text(s, cx, y, w * cw / total - 0.08, head_h, label.upper(), size=7.4,
                           color=head_color, bold=True, spacing=70))
    yy = y + head_h
    for row in rows:
        shapes.append(rect(s, x, yy, w, 0.006, BORDER, alpha=0.9))
        for ci, (cx, cw, cell) in enumerate(zip(xs, widths, row)):
            col = MINT if (accent_col is not None and ci == accent_col) else TEXT
            shapes.append(text(s, cx, yy + 0.04, w * cw / total - 0.08, row_h - 0.08, str(cell),
                               size=size, color=col))
        yy += row_h
    shapes.append(rect(s, x, yy, w, 0.006, BORDER, alpha=0.9))
    return shapes


def card(s, x, y, w, h, title, body, accent=MINT, size=10.2, tsize=13):
    return [rect(s, x, y, w, h, PANEL, radius=0.06, line=BORDER),
            rect(s, x, y, 0.05, h, accent, radius=0.03),
            text(s, x + 0.24, y + 0.16, w - 0.4, 0.28, title, size=tsize, bold=True, color=TEXT),
            text(s, x + 0.24, y + 0.54, w - 0.42, h - 0.66, body, size=size, color=MUTED, line_spacing=1.22)]


def numbered(s, x, y, n, color=MINT):
    return [rect(s, x, y, 0.44, 0.44, color, radius=0.22, alpha=0.16, line=color, width=0.8),
            text(s, x, y, 0.44, 0.44, str(n), size=12.5, color=color, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)]


def add_timing(slide, groups, dur=420):
    ambient = AMBIENT.get(slide.element, [])
    groups = [[sid for sid in g] for g in groups if g]
    if not groups and not ambient:
        return
    ns = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
    uid = 3
    blocks = []

    # ambient layer: starts with the slide, loops forever, behind the content
    if ambient:
        inner = []
        for shape, how, dur_ms, *rest in ambient:
            sid = shape.shape_id
            e = uid
            if how == "spin":
                anim = (f'<p:animRot by="21600000"><p:cBhvr>'
                        f'<p:cTn id="{e+2}" dur="{dur_ms}" repeatCount="indefinite" fill="hold">'
                        f'<p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                        f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl>'
                        f'<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst>'
                        f'</p:cBhvr></p:animRot>')
            else:
                dx, dy = rest[0], rest[1]
                anim = (f'<p:animMotion origin="layout" path="M 0 0 L {dx} {dy} E" '
                        f'pathEditMode="relative" rAng="0" ptsTypes="">'
                        f'<p:cBhvr><p:cTn id="{e+2}" dur="{dur_ms}" '
                        f'repeatCount="indefinite" autoRev="1" fill="hold">'
                        f'<p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                        f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl>'
                        f'<p:attrNameLst><p:attrName>ppt_x</p:attrName>'
                        f'<p:attrName>ppt_y</p:attrName></p:attrNameLst>'
                        f'</p:cBhvr></p:animMotion>')
            inner.append(
                f'<p:par><p:cTn id="{e}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'<p:childTnLst><p:par><p:cTn id="{e+1}" presetID="0" presetClass="path" '
                f'fill="hold" nodeType="afterEffect" grpId="0">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'<p:childTnLst>{anim}</p:childTnLst></p:cTn></p:par>'
                f'</p:childTnLst></p:cTn></p:par>')
            uid += 3
        blocks.append(
            f'<p:par><p:cTn id="{uid}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par>')
        uid += 1

    clicks = []
    for ids_ in groups:
        inner = []
        for ei, sid in enumerate(ids_):
            kind = "clickEffect" if ei == 0 else "withEffect"
            delay = 0 if ei == 0 else 140 * ei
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
        f'<p:childTnLst>{"".join(blocks + clicks)}</p:childTnLst></p:cTn>'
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


def divider(s, number, title, subtitle, idx, accent=MINT, items=(), label="SECTION"):
    """Full-bleed section divider with a contents list."""
    shapes = [text(s, M, 1.5, 3.0, 0.24, label, size=9, color=MUTED, bold=True, spacing=200),
              text(s, M, 1.8, 3.2, 1.45, number, size=92, bold=True, color=accent),
              rect(s, M + 0.03, 3.45, 0.06, 1.8, accent, radius=0.03),
              text(s, M + 0.38, 3.4, 7.3, 0.8, title, size=38, bold=True, color=TEXT),
              text(s, M + 0.4, 4.28, 7.1, 0.8, subtitle, size=12.5, color=MUTED, line_spacing=1.32)]
    if items:
        shapes.append(text(s, 9.1, 2.1, 3.4, 0.22, "IN THIS SECTION", size=8, color=MUTED, bold=True, spacing=120))
        for i, it in enumerate(items):
            y = 2.48 + i * 0.66
            shapes += [rect(s, 9.1, y, 3.42, 0.54, PANEL, radius=0.08, line=BORDER),
                       rect(s, 9.1, y, 0.04, 0.54, accent, radius=0.02),
                       text(s, 9.32, y + 0.15, 3.05, 0.26, it, size=9.4, color=TEXT)]
    text(s, W - M - 0.62, H - 0.42, 0.62, 0.2, f"{idx:02d}", size=8.5, color=MUTED, align=PP_ALIGN.RIGHT)
    add_timing(s, [])
    return shapes


# ===================================================================== DECK 1
def build_stocksense(path: Path | None = None, reset: bool = True,
                     closing: bool = True, part_one: bool = False) -> int:
    global FOOT_LINE
    FOOT_LINE = SS_FOOT
    if reset:
        new_deck("ss")
    ch = {k: fn() for k, fn in CHARTS.items()}
    n = len(prs.slides)

    # ------------------------------------------------------------------ 01 cover
    n += 1
    s = new_slide(
        "Cover. 125,497,040 training rows, 54 stores, 3,370,464 test rows: README.md section 2. "
        "16-day horizon and NWRMSLE 0.5925: README.md sections 5-6.", kind="fade")
    band = [rect(s, 0, 0, W, 0.055, MINT), rect(s, 0, H - 0.055, W, 0.055, BLUE, alpha=0.5)]
    kick_text = ("PART ONE   ·   THE MERCHANT'S SIDE OF THE SHELF" if part_one
                 else "DEPI GRADUATION PROJECT   ·   AI & DATA SCIENCE   ·   2026")
    kick = text(s, M, 1.02, 8.4, 0.26, kick_text,
                size=10, color=MINT, bold=True, spacing=200)
    title = text(s, M, 1.48, 8.0, 1.05, "StockSense", size=62, bold=True, color=TEXT)
    tag = text(s, M, 2.72, 7.4, 1.15,
               "From five gigabytes of raw grocery receipts to a\n16-day demand forecast, a promotion profit engine\nand an AI analyst you can question.",
               size=15, color=MUTED, line_spacing=1.34)
    line = rect(s, M, 4.28, 3.1, 0.03, MINT)
    owner = text(s, M, 4.44, 7.9, 0.56,
                 "Eng Fatma   ·   Eng Yasmin   ·   Eng Kerollos   ·   Eng Mina\n"
                 "Eng Esraa  and  Eng Youssef Ibrahim",
                 size=11, color=TEXT, bold=True, line_spacing=1.34)
    repo = text(s, M, 5.14, 7.4, 0.3, "github.com/Yosef-Ibrahim/DEPI-Graduation-Project",
                size=10.5, color=DIM)
    pills = []
    for i, (label, col) in enumerate([("Data Engineering", MINT), ("Machine Learning", CYAN),
                                      ("Decision Platform", BLUE)]):
        pills += badge(s, M + i * 2.35, 5.55, label, col, w=2.2, h=0.36, size=8.6)
    cards = (kv_card(s, 8.55, 1.55, 2.05, 1.15, "raw rows", "125.5M", "train.csv", accent=CYAN) +
             kv_card(s, 10.78, 1.55, 1.85, 1.15, "stores", "54", "22 cities", accent=MINT) +
             kv_card(s, 8.55, 2.86, 2.05, 1.15, "items", "4,100", "33 families", accent=AMBER) +
             kv_card(s, 10.78, 2.86, 1.85, 1.15, "horizon", "16d", "direct", accent=PINK) +
             kv_card(s, 8.55, 4.17, 4.08, 1.05, "validation nwrmsle", "0.5925",
                     "−13.4% vs the best naive baseline", accent=MINT, vsize=26))
    foot = text(s, M, H - 0.75, 11.6, 0.3,
                "Corporación Favorita grocery dataset  ·  Azure Data Lake Gen2 + Databricks  ·  LightGBM  ·  FastAPI  ·  Plotly / Power BI",
                size=9, color=DIM)
    marker = text(s, 11.6, 5.55, 1.1, 0.3, "", size=9, color=DIM)
    footer(s, n, "part one" if part_one else "")
    add_timing(s, [ids(kick, title), ids(tag, line, owner, repo), ids(pills), ids(cards), ids(foot)])
    del marker, band

    # -------------------------------------------------------------- 02 snapshot
    n += 1
    s = new_slide(
        "Executive snapshot. Gold training rows 135,699,744; 3,370,464 test rows scored; "
        "12.94M calibrated units; 42,224 promote / 68,474 do-not-discount. README.md executive table.",
        kind="push")
    h = header(s, "executive snapshot", "The whole project in eight numbers",
               "Everything below was produced by the notebooks committed in this repository — no estimates.")
    kpis = (kv_card(s, M, 2.05, 2.82, 1.05, "raw rows processed", "125,497,040", "≈ 5 GB of CSV", accent=CYAN) +
            kv_card(s, 3.77, 2.05, 2.82, 1.05, "gold training rows", "135.7M", "52 origins × 16 days", accent=MINT) +
            kv_card(s, 6.74, 2.05, 2.82, 1.05, "validation nwrmsle", "0.5925", "vs 0.6840 naive", accent=MINT) +
            kv_card(s, 9.71, 2.05, 2.82, 1.05, "unit error (wape)", "53.14%", "vs 62.14% naive", accent=AMBER) +
            kv_card(s, M, 3.27, 2.82, 1.05, "volume bias", "−6.18%", "from −26.20% calibrated", accent=CYAN) +
            kv_card(s, 3.77, 3.27, 2.82, 1.05, "16-day forecast", "3,370,464", "rows scored for 54 stores", accent=BLUE) +
            kv_card(s, 6.74, 3.27, 2.82, 1.05, "promo decisions", "110,698", "gain vs loss, 174,685 scored", accent=PINK) +
            kv_card(s, 9.71, 3.27, 2.82, 1.05, "tests passing", "18", "pytest, contract + guardrails", accent=MINT))
    bullets = [("Direct, not recursive", "one model predicts all 16 days at once — no error compounding", MINT),
               ("Leak-free by construction", "every window ends the day before the origin", CYAN),
               ("Two outputs, two jobs", "NWRMSLE-optimal for accuracy, calibrated for order volume", AMBER),
               ("A second model for money", "T-Learner separates real uplift from discount loss", PINK)]
    rows = []
    for i, (t, b, c) in enumerate(bullets):
        y = 4.62 + i * 0.62
        rows += [rect(s, M, y, 11.73, 0.54, PANEL, radius=0.08, line=BORDER),
                 rect(s, M, y, 0.05, 0.54, c, radius=0.03),
                 text(s, M + 0.22, y + 0.16, 3.1, 0.26, t, size=11, bold=True, color=TEXT),
                 text(s, M + 3.4, y + 0.17, 8.1, 0.26, b, size=10.4, color=MUTED)]
    footer(s, n, "executive snapshot")
    add_timing(s, [ids(h), ids(kpis), ids(rows)])
    del bullets

    # --------------------------------------------------------------- 03 problem
    n += 1
    s = new_slide(
        "The problem. 39.8% of active store-item days sell zero units and 17.26% of onpromotion "
        "values are null in 2013: README.md sections 1 and 3. No monetary impact is claimed.",
        kind="cover")
    h = header(s, "the problem", "A supermarket bets sixteen days of stock before it opens",
               "Order too little and the shelf is empty at peak. Order too much and perishables rot. Both are decided in advance.")
    pains = [("Zero-inflated demand", "39.8% of active store-item days sell nothing; fast movers spike hard the same week.", PINK),
             ("Perishable clocks", "Dairy, bread and produce lose value every hour they sit in the back room.", AMBER),
             ("Promotion guesswork", "A discount is printed two weeks before anyone knows the lift.", CYAN),
             ("Calendar shocks", "350 holiday events, payday day 15 and month end reshape the whole week.", BLUE)]
    cards = []
    for i, (t, b, c) in enumerate(pains):
        x = M + i * 2.98
        cards += [rect(s, x, 2.05, 2.76, 1.55, PANEL, radius=0.07, line=BORDER),
                  rect(s, x, 2.05, 2.76, 0.05, c, radius=0.02),
                  text(s, x + 0.2, 2.24, 2.36, 0.3, t, size=12.5, bold=True, color=TEXT),
                  text(s, x + 0.2, 2.66, 2.34, 0.86, b, size=10, color=MUTED, line_spacing=1.2)]
    quote = [rect(s, M, 3.9, 11.73, 0.95, PANEL2, radius=0.07, line=BORDER),
             rect(s, M, 3.9, 0.05, 0.95, MINT, radius=0.03),
             text(s, M + 0.26, 4.08, 11.2, 0.6,
                  "“We do not have a data problem. We have 125 million rows and still cannot answer: how many units of this SKU, in this store, next Tuesday?”",
                  size=12, color=TEXT, italic=True, line_spacing=1.2)]
    three = []
    for i, (k, v, note, c) in enumerate([("data", "8 files · 5 GB", "one grain: date × store × item", CYAN),
                                         ("sites", "54 stores", "22 city-state pairs · types A-E", MINT),
                                         ("catalogue", "4,100 items", "33 families · perishable flag", AMBER)]):
        x = M + i * 3.94
        three += [rect(s, x, 5.25, 3.72, 1.25, PANEL, radius=0.07, line=BORDER),
                  text(s, x + 0.22, 5.42, 3.3, 0.2, k.upper(), size=8, color=MUTED, bold=True, spacing=80),
                  text(s, x + 0.22, 5.68, 3.3, 0.3, v, size=18, bold=True, color=c),
                  text(s, x + 0.22, 6.1, 3.3, 0.24, note, size=8.8, color=MUTED)]
    footer(s, n, "the problem")
    add_timing(s, [ids(h), ids(cards), ids(quote), ids(three)])
    del pains

    # ---------------------------------------------------------------- 04 pillars
    n += 1
    s = new_slide(
        "Five pillars. Mission wording follows the project poster; each pillar maps to a folder: "
        "notebooks, src/stocksense, app, dashboard.", kind="wipe")
    h = header(s, "how it is built", "Five pillars, one decision loop",
               "Data is only useful once it changes what a buyer orders and what a customer finds on the shelf.")
    pillars = [("Data Engineering", "Trusted foundation", ["Profiling & validation", "8 → 6 clean tables", "Medallion: bronze → gold"], CYAN),
               ("Machine Learning", "Forecast demand", ["76 leak-free features", "Direct 16-day LightGBM", "Two calibrated outputs"], MINT),
               ("Promotion Intelligence", "Price with evidence", ["T-Learner uplift", "Profit break-even", "Promote / don't promote"], AMBER),
               ("RAG Assistant", "Ask, explore, learn", ["BM25 over the KB", "Guardrails + SQL", "Explain any forecast"], BLUE),
               ("Analytics", "See the result", ["4-page Dash app", "Power BI model", "PDF & HTML reports"], PINK)]
    cards = []
    for i, (title, sub_t, bullets_, c) in enumerate(pillars):
        x = M + i * 2.36
        cards += [rect(s, x, 2.15, 2.16, 3.35, PANEL, radius=0.06, line=c, width=0.8),
                  rect(s, x, 2.15, 2.16, 0.05, c, radius=0.02),
                  text(s, x + 0.18, 2.28, 1.8, 0.5, f"0{i+1}", size=20, bold=True, color=c),
                  text(s, x + 0.18, 2.78, 1.85, 0.3, title, size=11.5, bold=True, color=TEXT),
                  text(s, x + 0.18, 3.08, 1.85, 0.28, sub_t, size=9.2, color=MUTED)]
        for j, b in enumerate(bullets_):
            cards += [text(s, x + 0.18, 3.55 + j * 0.5, 0.18, 0.2, "▪", size=8, color=c),
                      text(s, x + 0.38, 3.53 + j * 0.5, 1.6, 0.44, b, size=8.8, color=MUTED, line_spacing=1.1)]
    strip = [rect(s, M, 5.72, 11.73, 0.72, PANEL2, radius=0.07, line=BORDER),
             text(s, M + 0.24, 5.85, 2.2, 0.24, "TECH STACK", size=8, color=MINT, bold=True, spacing=120),
             rich(s, M + 2.15, 5.86, 9.2, 0.4,
                  [("Azure ADLS Gen2", TEXT, False), ("  ·  ", DIM, False), ("Databricks + PySpark", TEXT, False),
                   ("  ·  ", DIM, False), ("LightGBM", TEXT, False), ("  ·  ", DIM, False),
                   ("FastAPI", TEXT, False), ("  ·  ", DIM, False), ("Plotly / Dash", TEXT, False),
                   ("  ·  ", DIM, False), ("Power BI", TEXT, False), ("  ·  ", DIM, False),
                   ("DuckDB", TEXT, False), ("  ·  ", DIM, False), ("Gemini", TEXT, False)], size=10)]
    footer(s, n, "overview")
    add_timing(s, [ids(h), ids(cards), ids(strip)])
    del pillars

    # -------------------------------------------------------------- 05 divider DE
    n += 1
    s = new_slide("Section divider: data engineering. The pipeline is three notebooks on Azure Databricks.",
                  kind="fade")
    divider(s, "01", "Data Engineering",
            "Eight raw CSVs become one trusted, integrated, leak-free history — on a medallion lakehouse.",
            n, CYAN, items=["Sources & profiling", "Bronze → Silver → Gold", "Integration & holiday flags"])

    # ------------------------------------------------------------------ 06 data
    n += 1
    s = new_slide(
        "The data. File sizes and row counts: README.md section 2. test.csv is the forecast grid "
        "for 2017-08-16 to 2017-08-31, not a hold-out of train.", kind="push")
    h = header(s, "data engineering · sources", "Eight files, one grain, one target",
               "Kaggle Corporación Favorita, Ecuador · 2013-01-01 → 2017-08-31")
    rows = [("train.csv", "4.99 GB", "125,497,040", "daily unit_sales + onpromotion"),
            ("test.csv", "126 MB", "3,370,464", "16-day forecast grid to score"),
            ("items.csv", "102 KB", "4,100", "family, class, perishable"),
            ("stores.csv", "1.4 KB", "54", "city, state, type, cluster"),
            ("transactions.csv", "1.55 MB", "83,488", "store-day receipt count"),
            ("oil.csv", "20.6 KB", "1,218", "daily WTI price"),
            ("holidays_events.csv", "22.3 KB", "350", "type, locale, transferred"),
            ("sample_submission.csv", "40 MB", "—", "Kaggle template, never read")]
    tbl = grid_table(s, M, 2.02, 8.2, ["file", "size", "rows", "role"],
                     rows, [2.35, 0.95, 1.35, 3.6], row_h=0.42, size=9.4, accent_col=2)
    panel = [rect(s, 9.35, 2.02, 3.18, 4.55, PANEL, radius=0.07, line=BORDER),
             text(s, 9.57, 2.2, 2.8, 0.22, "PREDICTION GRAIN", size=8, color=MUTED, bold=True, spacing=80),
             text(s, 9.57, 2.46, 2.8, 0.6, "date\n× store_nbr\n× item_nbr", size=14, color=MINT, bold=True, line_spacing=1.25),
             rect(s, 9.57, 3.52, 2.75, 0.01, BORDER),
             text(s, 9.57, 3.66, 2.8, 0.22, "TARGET", size=8, color=MUTED, bold=True, spacing=80),
             text(s, 9.57, 3.92, 2.8, 0.5, "unit_sales", size=14, color=AMBER, bold=True),
             text(s, 9.57, 4.28, 2.8, 0.7, "double · fractional for weighed goods\n7,795 rows are negative (returns)", size=9, color=MUTED, line_spacing=1.2),
             rect(s, 9.57, 5.08, 2.75, 0.01, BORDER),
             text(s, 9.57, 5.2, 2.8, 0.22, "WHY IT IS HARD", size=8, color=MUTED, bold=True, spacing=80),
             text(s, 9.57, 5.46, 2.8, 0.95, "No zero-sales rows in train —\na missing row means “nothing sold”.\nThat single fact drives the whole feature design.", size=8.8, color=MUTED, line_spacing=1.22)]
    footer(s, n, "data engineering")
    add_timing(s, [ids(h, tbl), ids(panel)])
    del rows

    # --------------------------------------------------------------- 07 medallion
    n += 1
    s = new_slide(
        "Medallion architecture. 66,287,007 dense rows and 135,699,744 gold training rows: README.md "
        "section 3. Gold lives at abfss://gold@stocksensestorge.", kind="wipe")
    h = header(s, "data engineering · architecture", "Bronze → Silver → Gold, with a number on every step",
               "One direction of flow. Bronze is read-only; every write is parquet, mode overwrite.")
    stages = [("BRONZE", "8 CSV files", "125,497,040 rows", "abfss://bronze", CYAN),
              ("SILVER · CLEANED", "6 parquet tables", "profiled + oil filled", "data_cleaned/<name>/", CYAN),
              ("SILVER · INTEGRATED", "sales_integrated", "items · stores · calendar\nholidays · oil · receipts", "data_integrated/", BLUE),
              ("GOLD · FEATURES", "dense + framed", "66.3M dense rows\n135.7M train rows", "gold/Demand Forecasting Data/", MINT),
              ("GOLD · OUTPUTS", "predictions", "2.78M validation\n3.37M test rows", "gold/…Predictions/", MINT)]
    cards = []
    for i, (title, sub_t, body, where, c) in enumerate(stages):
        x = M + i * 2.39
        cards += [rect(s, x, 2.08, 2.2, 2.1, PANEL, radius=0.06, line=c, width=0.8),
                  rect(s, x, 2.08, 2.2, 0.05, c, radius=0.02),
                  text(s, x + 0.18, 2.2, 1.9, 0.22, title, size=8.4, bold=True, color=c, spacing=60),
                  text(s, x + 0.18, 2.46, 1.9, 0.28, sub_t, size=11.5, bold=True, color=TEXT),
                  text(s, x + 0.18, 2.8, 1.9, 0.7, body, size=9, color=MUTED, line_spacing=1.2),
                  text(s, x + 0.18, 3.52, 1.88, 0.56, where, size=7.6, color=DIM, line_spacing=1.15)]
        if i < 4:
            cards.append(text(s, x + 2.2, 3.05, 0.2, 0.3, "→", size=13, color=c, bold=True))
    nbs = []
    for i, (name, what) in enumerate([("Data Preprocessing.ipynb", "profile · validate · oil fill"),
                                      ("Data Integation.ipynb", "joins · calendar · holidays"),
                                      ("Demand Forcasting Data.ipynb", "densify · origins · features"),
                                      ("Demand Forecasting Training.ipynb", "train · evaluate · export")]):
        x = M + i * 2.96
        nbs += [rect(s, x, 4.45, 2.72, 0.95, PANEL2, radius=0.07, line=BORDER, dashed=True),
                text(s, x + 0.16, 4.58, 2.4, 0.2, f"notebook {i+1}", size=7.4, color=MUTED, bold=True, spacing=70),
                text(s, x + 0.16, 4.78, 2.45, 0.24, name, size=8.8, color=TEXT),
                text(s, x + 0.16, 5.08, 2.45, 0.22, what, size=7.8, color=MUTED)]
    note = text(s, M, 5.65, 11.6, 0.5,
                "Storage account machinestorge → stocksensestorge · Spark Connect, Python 3.12 · all joins broadcast the dimensions, never the fact table.",
                size=9.6, color=MUTED)
    footer(s, n, "data engineering")
    add_timing(s, [ids(h), ids(cards), ids(nbs), ids(note)])
    del stages

    # ------------------------------------------------------------- 08 notebook 1
    n += 1
    s = new_slide(
        "Notebook 1 profiling results, all from README.md section 3.1 and the notebook outputs: "
        "7,795 negative rows, 17.26% null promotions, 43 oil prices imputed, zero orphan joins.",
        kind="cover")
    h = header(s, "data engineering · notebook 1", "Profile everything before changing anything",
               "Data Preprocessing.ipynb — 125.5M rows inspected, one thing repaired: the oil series.")
    facts = [("125,497,040", "rows · 6 columns · 2013-01-01 → 2017-08-15", CYAN),
             ("2 / 4 / 9 / 29 / 71", "p25 / p50 / p75 / p95 / p99 of unit_sales", MINT),
             ("7,795", "negative rows = product returns (0.006%), kept on purpose", AMBER),
             ("21,657,651", "null onpromotion values (17.26%), flagged not invented", PINK),
             ("43 → 0", "missing WTI prices: forward-fill then backward-fill", CYAN),
             ("0 / 0", "orphan rows in train ⋈ items and train ⋈ stores", MINT)]
    cards = []
    for i, (num, desc, c) in enumerate(facts):
        col = M + (i % 2) * 4.05
        row = 2.05 + (i // 2) * 1.16
        cards += [rect(s, col, row, 3.82, 1.0, PANEL, radius=0.07, line=BORDER),
                  rect(s, col, row, 0.05, 1.0, c, radius=0.03),
                  text(s, col + 0.22, row + 0.12, 3.4, 0.32, num, size=15, bold=True, color=c),
                  text(s, col + 0.22, row + 0.52, 3.45, 0.34, desc, size=8.8, color=MUTED, line_spacing=1.12)]
    right = [rect(s, 9.0, 2.05, 3.53, 4.05, PANEL2, radius=0.07, line=BORDER),
             text(s, 9.22, 2.22, 3.1, 0.22, "DECISIONS AND THE REASON", size=8, color=MINT, bold=True, spacing=80)]
    reasons = [("Oil forward-fill", "43 gaps from weekends; a null would reach 125M rows"),
               ("Returns kept", "a refund is a real signal, not a bad row"),
               ("No dedupe needed", "id is unique across all 125.5M rows"),
               ("Nulls not imputed", "17.26% is a 2013 recording gap, not noise")]
    for i, (t, b) in enumerate(reasons):
        reasons_y = 2.56 + i * 0.86
        right += [text(s, 9.22, reasons_y, 3.1, 0.22, t, size=9.6, bold=True, color=TEXT),
                  text(s, 9.22, reasons_y + 0.24, 3.1, 0.5, b, size=8.6, color=MUTED, line_spacing=1.18)]
    write = text(s, M, 5.72, 7.9, 0.3,
                 "write → abfss://silver@machinestorge…/data_cleaned/<name>/  ·  parquet, mode overwrite  ·  bronze never modified",
                 size=9.2, color=CYAN)
    footer(s, n, "data engineering")
    add_timing(s, [ids(h), ids(cards), ids(right), ids(write)])
    del facts, reasons, write

    # ------------------------------------------------------------- 09 notebook 2
    n += 1
    s = new_slide(
        "Notebook 2 integration: broadcast joins, 7 calendar columns, 9 locale-aware holiday flags, "
        "transferred holidays excluded. Verified preview row from README.md section 5.3.", kind="push")
    h = header(s, "data engineering · notebook 2", "Integrate without dropping a single sale",
               "Data Integation.ipynb — left joins onto the fact table, every dimension broadcast.")
    steps = [("items", "on item_nbr → family, class, perishable", CYAN),
             ("stores", "on store_nbr → city, state, type, cluster", CYAN),
             ("calendar", "7 columns: year, quarter, month,\nday, day_of_week, week_of_year", BLUE),
             ("holidays", "9 flags: Local → city, Regional → state, National → all stores", MINT),
             ("oil", "on date → dcoilwtico (already gap-filled)", AMBER),
             ("transactions", "on (date, store_nbr) → store traffic", PINK)]
    cards = []
    for i, (t, b, c) in enumerate(steps):
        col = M + (i % 2) * 4.05
        row = 2.05 + (i // 2) * 1.1
        cards += [rect(s, col, row, 3.82, 0.94, PANEL, radius=0.07, line=BORDER),
                  rect(s, col, row, 0.05, 0.94, c, radius=0.03),
                  text(s, col + 0.22, row + 0.13, 3.4, 0.24, t, size=11.5, bold=True, color=TEXT),
                  text(s, col + 0.22, row + 0.42, 3.45, 0.46, b, size=8.8, color=MUTED, line_spacing=1.14)]
    proof = [rect(s, 9.0, 2.05, 3.53, 3.06, PANEL2, radius=0.07, line=MINT, width=0.8),
             text(s, 9.22, 2.2, 3.1, 0.22, "THE ROW THAT PROVED IT", size=8, color=MINT, bold=True, spacing=80),
             text(s, 9.22, 2.48, 3.1, 0.5, "store 25 · item 103665\n2013-01-01", size=10, color=MUTED, line_spacing=1.25)]
    fields = [("unit_sales", "7.0"), ("family", "BREAD/BAKERY"), ("city", "Salinas"),
              ("holiday", "1 · New Year"), ("oil", "93.14 back-filled"), ("transactions", "770")]
    for i, (k, v) in enumerate(fields):
        proof += [text(s, 9.22, 3.06 + i * 0.33, 1.5, 0.22, k, size=8.2, color=DIM),
                  text(s, 10.62, 3.06 + i * 0.33, 1.9, 0.22, v, size=8.6, color=TEXT, bold=True)]
    warn = [rect(s, M, 5.28, 11.73, 0.86, PANEL, radius=0.07, line=AMBER, dashed=True),
            text(s, M + 0.24, 5.4, 1.9, 0.22, "ONE HONEST GAP", size=8, color=AMBER, bold=True, spacing=80),
            text(s, M + 0.24, 5.64, 11.1, 0.42,
                 "No post-join row-count assertion in the notebook: a duplicate (date, store, item) would fan out silently. The training step re-checks uniqueness before writing gold.",
                 size=9.2, color=MUTED)]
    footer(s, n, "data engineering")
    add_timing(s, [ids(h), ids(cards), ids(proof), ids(warn)])
    del steps, fields

    # ------------------------------------------------------- 10 divider ML
    n += 1
    s = new_slide("Section divider: machine learning. Two models: demand forecasting and promotion impact.",
                  kind="fade")
    divider(s, "02", "Machine Learning",
            "Seventy-six leak-free features, one direct multi-horizon model, and a second model that prices the promotion.",
            n, MINT, items=["76 features, no leakage", "Model 1 · 16-day LightGBM", "Model 2 · promo T-Learner"])

    # ------------------------------------------------------------ 11 features
    n += 1
    s = new_slide(
        "Feature design: 76 features, 8 categorical and 68 numeric, grouped as in README.md section 4. "
        "item_nbr is excluded from splits to prevent ID memorisation.", kind="wipe")
    h = header(s, "machine learning · features", "Seventy-six features, and every one of them is knowable in advance",
               "Nothing in this list uses the target day — the whole table is anchored on the origin date.")
    groups = [("Forecast horizon", "horizon 1…16 as a categorical", "one model per day-ahead, not 16 models", MINT),
              ("Sales history", "lag 1/7/14/28 · rolling mean/max/std 7/14/28", "velocity, peaks, volatility", CYAN),
              ("Engineered signals", "log_rm · trend_7_28 · cv_14 · store_dow_ratio", "skew, momentum, weekday shape", BLUE),
              ("Store & product", "store · city · state · type · cluster · family · class", "format and category effects", VIOLET),
              ("Calendar", "day_of_week · payday · month start/end · family_dow_ratio", "payday and weekday seasonality", AMBER),
              ("Promotions", "target_onpromotion · future_promo_days_16 · promo_count", "scheduled promo is known early", PINK),
              ("Holidays", "13 flags · days_to_next_holiday · is_christmas", "pre-holiday stocking spikes", AMBER),
              ("Traffic & macro", "transactions_lag/mean · oil_lag/mean", "footfall and the oil economy", CYAN)]
    cards = []
    for i, (t, f, why, c) in enumerate(groups):
        col = M + (i % 2) * 5.9
        row = 2.0 + (i // 2) * 1.16
        cards += [rect(s, col, row, 5.66, 1.04, PANEL, radius=0.06, line=BORDER),
                  rect(s, col, row, 0.05, 1.04, c, radius=0.03),
                  text(s, col + 0.22, row + 0.12, 2.5, 0.24, t, size=11, bold=True, color=TEXT),
                  text(s, col + 2.75, row + 0.12, 2.8, 0.24, f"{i+1}/8", size=8, color=DIM, align=PP_ALIGN.RIGHT),
                  text(s, col + 0.22, row + 0.4, 5.2, 0.26, f, size=8.6, color=MUTED),
                  text(s, col + 0.22, row + 0.67, 5.2, 0.24, why, size=8.2, color=DIM)]
    bottom = text(s, M, 6.62, 11.6, 0.3,
                  "8 categorical + 68 numeric/binary = 76 inputs · perishable becomes a 1.25× sample weight, not a feature to be memorised.",
                  size=9.4, color=MUTED)
    footer(s, n, "machine learning")
    add_timing(s, [ids(h), ids(cards), ids(bottom)])
    del groups

    # --------------------------------------------------- 12 densify & framing
    n += 1
    s = new_slide(
        "Densification and direct multi-horizon framing: 174,685 pairs, 41,429,084 recorded + "
        "24,857,923 implicit zero days = 66,287,007 dense rows; 52 origins × 16 horizons = 135,699,744 rows. "
        "README.md section 3.4.", kind="push")
    h = header(s, "machine learning · dataset", "Make the zeros explicit, then frame sixteen days at once",
               "A missing row is not a zero — but for demand it should be. Densification fixes that, once.")
    funnel = picture(s, ch["funnel"], M, 1.92, 5.55, 3.0)
    fcap = text(s, M, 4.98, 5.55, 0.3, "volume per stage, millions of rows (log scale)", size=8.4, color=DIM)
    dens = text(s, M, 5.5, 5.55, 1.2,
                "Why densify at all: a lag is only trustworthy when “no row” and “sold zero” mean the same thing. After this step every store-item has a row for every day.",
                size=9, color=MUTED, line_spacing=1.25)
    steps = [("1 · Densify", "174,685 active (store, item) pairs expanded from first sale to 2017-08-15 → 66,287,007 daily rows, zero duplicate keys.", CYAN),
             ("2 · Frame", "52 weekly Tuesday origins (2016-08-02 → 2017-07-25) × 16 horizons → 135,699,744 training rows, 64 columns.", MINT),
             ("3 · Guard", "Negative returns clipped to 0.0; 51,312,527 zero-target rows kept so the model learns “nothing sells”.", AMBER),
             ("4 · Score", "origin 2017-08-15 × 16 days → 2,794,960 active test rows out of a 3,370,464-row grid.", BLUE)]
    cards = []
    for i, (t, b, c) in enumerate(steps):
        row = 1.98 + i * 1.16
        cards += [rect(s, 6.55, row, 5.98, 1.02, PANEL, radius=0.06, line=BORDER),
                  rect(s, 6.55, row, 0.05, 1.02, c, radius=0.03),
                  text(s, 6.77, row + 0.12, 2.4, 0.24, t, size=10.4, bold=True, color=c),
                  text(s, 6.77, row + 0.38, 5.6, 0.58, b, size=8.8, color=MUTED, line_spacing=1.16)]
    footer(s, n, "machine learning")
    add_timing(s, [ids(h), ids(funnel, fcap), ids(cards), ids(dens)])
    del steps, dens

    # ------------------------------------------------------------ 13 model 1
    n += 1
    s = new_slide(
        "Model 1 training design: log1p target, RMSE objective, weights 1 + 0.25 × perishable, "
        "early stopping at iteration 427, refit for 448 rounds. README.md section 5.", kind="cover")
    h = header(s, "machine learning · model 1", "One model, sixteen horizons, zero recursion",
               "A recursive forecast multiplies its own error sixteen times. A direct model asks each day independently.")
    left = [rect(s, M, 2.02, 6.05, 2.75, PANEL, radius=0.07, line=BORDER),
            text(s, M + 0.24, 2.2, 4.6, 0.24, "TRAINING DESIGN", size=8, color=MINT, bold=True, spacing=100)]
    design = [("target", "y = log1p(clip(unit_sales, 0, ∞))"),
              ("objective", "regression (RMSE) — aligned with NWRMSLE"),
              ("weights", "w = 1.0 + 0.25 × perishable"),
              ("early stop", "@ iteration 427 on 10 recent origins"),
              ("refit", "448 rounds (1.05 × best) before August"),
              ("leakage", "2-week embargo: origins 07-11 and 07-18 dropped")]
    for i, (k, v) in enumerate(design):
        left += [text(s, M + 0.24, 2.56 + i * 0.35, 1.3, 0.24, k, size=8.6, color=DIM),
                 text(s, M + 1.6, 2.56 + i * 0.35, 4.35, 0.24, v, size=9, color=TEXT)]
    right = [rect(s, 7.15, 2.02, 5.38, 2.75, PANEL, radius=0.07, line=BORDER),
             text(s, 7.39, 2.2, 4.8, 0.24, "TWO OUTPUTS, TWO JOBS", size=8, color=AMBER, bold=True, spacing=100),
             text(s, 7.39, 2.5, 4.9, 0.26, "predicted_unit_sales", size=12, bold=True, color=MINT),
             text(s, 7.39, 2.78, 4.9, 0.5, "expm1(ŷ) — the NWRMSLE-optimal point forecast. Use it to judge the model: 0.5925.", size=8.9, color=MUTED, line_spacing=1.2),
             text(s, 7.39, 3.36, 4.9, 0.26, "predicted_unit_sales_calibrated", size=12, bold=True, color=CYAN),
             text(s, 7.39, 3.64, 4.9, 0.8, "× 1.2712 (validation) / × 1.2904 (refit). expm1 of a log-mean always under-orders; this removes the −26.20% bias down to −6.18%.", size=8.9, color=MUTED, line_spacing=1.2)]
    why = [rect(s, M, 4.95, 11.73, 1.15, PANEL2, radius=0.07, line=BORDER),
           text(s, M + 0.24, 5.08, 2.4, 0.22, "WHY IT MATTERS", size=8, color=PINK, bold=True, spacing=100),
           text(s, M + 0.24, 5.34, 11.2, 0.62,
                "Accuracy is measured with the NWRMSLE output; procurement is planned with the calibrated one. Reporting a single number would have hidden a 20-point volume gap between “the score looked good” and “the order was too small”.",
                size=9.6, color=MUTED, line_spacing=1.22)]
    footer(s, n, "machine learning")
    add_timing(s, [ids(h), ids(left), ids(right), ids(why)])
    del design

    # ------------------------------------------------------------- 14 benchmark
    n += 1
    s = new_slide(
        "Benchmark over all 2,783,984 validation rows (2017-07-26 to 2017-08-10): README.md section 6. "
        "0.5925 vs 0.6840 best naive = 13.4% lower NWRMSLE; WAPE 53.14% vs 62.14%.", kind="wipe")
    h = header(s, "machine learning · results", "It beats every baseline, not just the easy one",
               "Same window, same rows, same metric: five baselines, one model, two output modes.")
    pic = picture(s, ch["bench"], 5.35, 1.95, 7.2, 3.55)
    read = [rect(s, M, 1.95, 4.3, 3.55, PANEL, radius=0.07, line=BORDER),
            text(s, M + 0.22, 2.12, 3.9, 0.22, "WHAT THE NUMBERS SAY", size=8, color=MINT, bold=True, spacing=100)]
    lines_ = [("−13.4%", "NWRMSLE vs the best moving average", MINT),
              ("−9.0 pp", "WAPE vs rolling_mean_7 (62.14 → 53.14)", CYAN),
              ("2.611", "MAE in units, vs 3.008 naive", AMBER),
              ("−26.20%", "volume bias of the raw output…", PINK),
              ("−6.18%", "…and after a leak-free ×1.2712 calibration", MINT)]
    for i, (v, d, c) in enumerate(lines_):
        read += [text(s, M + 0.22, 2.5 + i * 0.58, 1.35, 0.3, v, size=13, bold=True, color=c),
                 text(s, M + 1.6, 2.54 + i * 0.58, 2.6, 0.44, d, size=8.6, color=MUTED, line_spacing=1.14)]
    foot = text(s, M, 5.78, 11.6, 0.6,
                "Baselines are not strawmen: the 28-day and 14-day moving averages land within 0.9% of each other, which is exactly why a “better average” was never going to be enough.",
                size=9.6, color=MUTED, line_spacing=1.2)
    footer(s, n, "machine learning")
    add_timing(s, [ids(h), ids(read), ids(pic), ids(foot)])
    del lines_

    # ------------------------------------------------------------ 15 per-horizon
    n += 1
    s = new_slide(
        "Per-horizon NWRMSLE for days +1 to +16, LightGBM vs naive rolling_mean_7: README.md section 6. "
        "LightGBM wins on every horizon, 0.5392 on day +1 and 0.6122 on day +7.", kind="push")
    h = header(s, "machine learning · results", "Accuracy decays with distance — and still wins every day",
               "Day +1 is nearly as good as it gets; day +7 is the hardest, right after the 31 July payday.")
    pic = picture(s, ch["horizon"], 4.55, 1.98, 8.0, 3.4)
    left = [rect(s, M, 1.98, 3.5, 3.2, PANEL, radius=0.07, line=BORDER),
            text(s, M + 0.22, 2.14, 3.1, 0.22, "HORIZON HIGHLIGHTS", size=8, color=MINT, bold=True, spacing=100)]
    hl = [("+1", "0.5392", "2.129 MAE · Wednesday", MINT),
          ("+7", "0.6122", "worst day · post-payday −17.53% bias", PINK),
          ("+11", "0.6076", "49.91% raw WAPE", CYAN),
          ("+16", "0.6037", "2.238 MAE · still beats naive 0.7410", AMBER)]
    for i, (d, v, note, c) in enumerate(hl):
        left += [text(s, M + 0.22, 2.52 + i * 0.7, 0.55, 0.26, d, size=10.5, bold=True, color=c),
                 text(s, M + 0.82, 2.48 + i * 0.7, 1.2, 0.3, v, size=14, bold=True, color=TEXT),
                 text(s, M + 0.82, 2.82 + i * 0.7, 2.5, 0.36, note, size=8, color=MUTED, line_spacing=1.1)]
    insight = [rect(s, M, 5.58, 11.73, 0.72, PANEL2, radius=0.07, line=BORDER),
               rect(s, M, 5.58, 0.05, 0.72, AMBER, radius=0.03),
               text(s, M + 0.24, 5.7, 11.2, 0.5,
                    "The monotone decline is the honest shape of forecasting: uncertainty is a function of distance. The dip at +7 is a calendar hole — day_of_month is in the model, days_since_payday is not yet.",
                    size=9.4, color=MUTED, line_spacing=1.2)]
    footer(s, n, "machine learning")
    add_timing(s, [ids(h), ids(left), ids(pic), ids(insight)])
    del hl

    # ----------------------------------------------------------- 16 importance
    n += 1
    s = new_slide(
        "Top 15 features by total split gain (early stopping at iteration 427): README.md section 7. "
        "rolling_mean_14 leads with 9,764,489; store_dow_ratio gives 3.9x the gain of raw store_nbr.",
        kind="cover")
    h = header(s, "machine learning · interpretation", "What the model actually looks at",
               "Split gain is not correlation: it measures how much a feature is used to separate outcomes.")
    pic = picture(s, ch["importance"], 4.9, 1.92, 7.65, 4.05)
    left = [rect(s, M, 1.92, 3.85, 4.05, PANEL, radius=0.07, line=BORDER),
            text(s, M + 0.22, 2.08, 3.4, 0.22, "READING THE RANKING", size=8, color=MINT, bold=True, spacing=100)]
    notes_ = [("History dominates", "two rolling means and three log-means sit at the top.", MINT),
              ("Trend beats level", "cv_14 and store_dow_ratio outrank raw IDs: shape matters more than identity.", CYAN),
              ("Promotions are real", "target_onpromotion is 7th, and three promo_count features follow.", PINK),
              ("Metadata is thin", "class and store_nbr help, but they are not what carries the signal.", VIOLET)]
    for i, (t, b, c) in enumerate(notes_):
        left += [text(s, M + 0.22, 2.5 + i * 0.86, 0.2, 0.2, "▪", size=9, color=c),
                 text(s, M + 0.46, 2.46 + i * 0.86, 3.25, 0.24, t, size=9.6, bold=True, color=TEXT),
                 text(s, M + 0.46, 2.72 + i * 0.86, 3.25, 0.5, b, size=8.2, color=MUTED, line_spacing=1.16)]
    footer(s, n, "machine learning")
    add_timing(s, [ids(h), ids(left), ids(pic)])
    del notes_

    # --------------------------------------------------------------- 17 test 16d
    n += 1
    s = new_slide(
        "16-day test forecast 2017-08-16 to 2017-08-31: 3,370,464 rows scored, 12,935,814 calibrated units, "
        "711,056 cold-start rows (21.10%). README.md section 8.", kind="wipe")
    h = header(s, "machine learning · forecast", "The answer the business actually asked for",
               "16 days × 54 stores × the full 3,901-item test grid — scored, calibrated and flagged.")
    kpis = (kv_card(s, M, 2.05, 2.82, 1.02, "rows scored", "3,370,464", "2017-08-16 → 08-31", accent=BLUE) +
            kv_card(s, 3.77, 2.05, 2.82, 1.02, "active pairs", "174,685", "2,794,960 forecast rows", accent=MINT) +
            kv_card(s, 6.74, 2.05, 2.82, 1.02, "calibrated units", "12.94M", "raw output: 10.02M", accent=CYAN) +
            kv_card(s, 9.71, 2.05, 2.82, 1.02, "cold start", "21.10%", "711,056 rows flagged 0", accent=AMBER))
    rows = [("validation_predictions", "2,783,984", "actuals + raw + calibrated", "error analysis"),
            ("metrics_summary", "16 rows", "NWRMSLE · MAE · WAPE · bias", "Power BI perf page"),
            ("test_predictions", "2,794,960", "16-day active forecasts", "Dash / Power BI"),
            ("test_submission_predictions", "3,370,464", "full grid + is_cold_start", "ordering"),
            ("model_parquet", "1 booster", "lgb.Booster(model_str=…)", "FastAPI / Azure ML")]
    tbl = grid_table(s, M, 3.3, 7.55, ["gold artifact", "rows", "contents", "consumer"],
                     rows, [2.95, 1.1, 3.05, 1.5], row_h=0.42, size=8.8, accent_col=1)
    side = [rect(s, 8.65, 3.3, 3.88, 2.62, PANEL, radius=0.07, line=BORDER),
            text(s, 8.87, 3.46, 3.4, 0.22, "SANITY CHECK", size=8, color=MINT, bold=True, spacing=100),
            text(s, 8.87, 3.74, 3.45, 0.3, "12.94M units", size=16, bold=True, color=MINT),
            text(s, 8.87, 4.06, 3.45, 0.7,
                 "vs 13.68M actual units sold in the 16-day validation window — within 5.4% of the mid-August run-rate.",
                 size=8.8, color=MUTED, line_spacing=1.2),
            text(s, 8.87, 4.86, 3.45, 0.8,
                 "Cold-start rows are set to 0.0 on purpose: an item a store has never carried should not trigger a restock alert.",
                 size=8.6, color=MUTED, line_spacing=1.18)]
    footer(s, n, "machine learning")
    add_timing(s, [ids(h), ids(kpis), ids(tbl), ids(side)])
    del rows

    # ---------------------------------------------------------------- 18 model 2
    n += 1
    s = new_slide(
        "Model 2 T-Learner: control RMSLE 0.5935 (102 iterations), treated 0.6597 (81), 3-week embargo, "
        "1,112,274 validation rows. Break-even: +25% uplift for revenue, +133.3% for profit at 20%/35%. "
        "README.md section 9.", kind="push")
    h = header(s, "promotion intelligence · model 2", "A discount is not demand — it is arithmetic",
               "Model 2 predicts sales with and without the promotion, then puts a margin on the difference.")
    flow = []
    boxes = [("Same features", "59 inputs, 4 categoricals\n3-week temporal embargo", CYAN),
             ("Control model", "trained on 2,494,650\nnon-promo rows · RMSLE 0.5935", MUTED),
             ("Treated model", "trained on 1,559,260\npromo rows · RMSLE 0.6597", MINT),
             ("Uplift", "(Q̂₁ − Q̂₀) / Q̂₀\nper store-item", AMBER)]
    for i, (t, b, c) in enumerate(boxes):
        x = M + i * 2.95
        flow += [rect(s, x, 2.02, 2.62, 1.15, PANEL, radius=0.06, line=c, width=0.8),
                 text(s, x + 0.18, 2.14, 2.3, 0.24, t, size=10.4, bold=True, color=c),
                 text(s, x + 0.18, 2.44, 2.3, 0.62, b, size=8.4, color=MUTED, line_spacing=1.2)]
        if i < 3:
            flow.append(text(s, x + 2.62, 2.44, 0.3, 0.3, "→", size=13, color=c, bold=True))
    fin = [rect(s, M, 3.42, 11.73, 1.5, PANEL2, radius=0.07, line=BORDER),
           text(s, M + 0.24, 3.56, 3.0, 0.22, "FINANCIAL DECISION LAYER", size=8, color=PINK, bold=True, spacing=100),
           text(s, M + 0.24, 3.84, 5.5, 0.26, "Revenue change %   =  ((1 + u)(1 − d) − 1) × 100", size=10, color=TEXT),
           text(s, M + 0.24, 4.14, 5.5, 0.26, "Net profit change % =  ((1 + u)(1 − d/m) − 1) × 100", size=10, color=TEXT),
           text(s, M + 0.24, 4.5, 5.6, 0.3, "price cancels out of revenue — only uplift and discount remain", size=8.4, color=DIM),
           text(s, 6.35, 3.84, 5.9, 0.26, "at d = 20%: revenue needs uplift > +25%", size=10, color=AMBER, bold=True),
           text(s, 6.35, 4.14, 5.9, 0.26, "at d = 20%, m = 35%: profit needs uplift > +133.3%", size=10, color=PINK, bold=True),
           text(s, 6.35, 4.5, 5.9, 0.3, "the gap between those two lines is why “sales went up” is not a result", size=8.4, color=DIM)]
    foot = text(s, M, 5.2, 11.6, 0.9,
                "Assumption stated on the slide, not buried: Favorita has no historical unit_price, cost or discount_pct. Model 2 therefore learns binary promotion uplift and leaves the price and margin to the honest financial formula above.",
                size=9.6, color=MUTED, line_spacing=1.22)
    footer(s, n, "promotion intelligence")
    add_timing(s, [ids(h), ids(flow), ids(fin), ids(foot)])
    del boxes

    # ------------------------------------------------------------ 19 model 2 res
    n += 1
    s = new_slide(
        "Model 2 validation monotonicity (1,112,274 rows) and the 20% discount decisions over 174,685 "
        "pairs: 42,224 promote, 68,474 do not, 63,987 low baseline. README.md section 9.", kind="cover")
    h = header(s, "promotion intelligence · results", "The uplift is monotone — and 61% of discounts destroy profit",
               "If the model were noise, the top quintile would not average +16.58 extra units per store-item-day.")
    up = picture(s, ch["uplift"], M, 1.95, 5.95, 2.95)
    upcap = text(s, M, 4.98, 5.9, 0.3, "validation rows grouped by predicted uplift quintile · actual average units", size=8.4, color=DIM)
    donut = picture(s, ch["decision"], 6.05, 1.9, 2.95, 3.05)
    legends = []
    for i, (label, v, c) in enumerate([("Promote — profit gain", "42,224", MINT),
                                       ("Do not discount — loss", "68,474", PINK),
                                       ("Low baseline (<10 u)", "63,987", DIM)]):
        y = 2.2 + i * 0.62
        legends += [rect(s, 9.1, y + 0.07, 0.12, 0.12, c, radius=0.3),
                    text(s, 9.32, y, 2.1, 0.24, label, size=8.6, color=MUTED),
                    text(s, 11.4, y, 1.1, 0.26, v, size=12, bold=True, color=c, align=PP_ALIGN.RIGHT)]
    take = [rect(s, M, 5.45, 11.73, 0.9, PANEL, radius=0.07, line=BORDER),
            rect(s, M, 5.45, 0.05, 0.9, AMBER, radius=0.03),
            text(s, M + 0.24, 5.6, 11.2, 0.62,
                 "61% of the scored pairs would lose net profit at a 20% discount even though units rise. That is the number a promotion calendar should be built on — and the one a sales report never shows.",
                 size=9.6, color=MUTED, line_spacing=1.22)]
    footer(s, n, "promotion intelligence")
    add_timing(s, [ids(h), ids(up, upcap), ids(donut, legends), ids(take)])

    # ---------------------------------------------------------------- 20 merchant
    n += 1
    s = new_slide(
        "Merchant perspective. Every row restates a result already shown: 16-day calibrated units, "
        "per-horizon accuracy, discount decisions, store-day traffic features.", kind="push")
    h = header(s, "point of view · the merchant", "From “how much last month” to “how much next Tuesday”",
               "Four questions a category buyer asks every week — and what this system now answers.")
    rows = [("How much do I order?", "Calibrated 16-day forecast per store-item, 12.94M units for the coming fortnight, with a −6.18% volume bias instead of −26%.", MINT),
            ("When is my risk?", "Per-horizon NWRMSLE tells the buyer that day +7 (payday) is the weakest point, so safety stock is not spread uniformly.", CYAN),
            ("Should I discount?", "42,224 pairs gain, 68,474 lose, 63,987 have no baseline worth promoting — before the flyer is printed.", AMBER),
            ("What drives the day?", "Holiday flags, store weekday ratio, promo cadence and footfall are explicit features, so a spike has an explanation.", BLUE)]
    cards = []
    for i, (q, a, c) in enumerate(rows):
        y = 1.98 + i * 1.14
        cards += [rect(s, M, y, 8.1, 1.0, PANEL, radius=0.06, line=BORDER),
                  rect(s, M, y, 0.05, 1.0, c, radius=0.03),
                  text(s, M + 0.22, y + 0.12, 3.3, 0.26, q, size=11, bold=True, color=TEXT),
                  text(s, M + 0.22, y + 0.44, 7.55, 0.5, a, size=8.8, color=MUTED, line_spacing=1.16)]
    panel = [rect(s, 9.15, 1.98, 3.38, 4.5, PANEL2, radius=0.07, line=MINT, width=0.8),
             text(s, 9.37, 2.14, 3.0, 0.22, "WHAT CHANGES IN THE STORE", size=8, color=MINT, bold=True, spacing=80),
             text(s, 9.37, 2.44, 3.0, 0.4, "Less cash in the wrong shelf", size=11, bold=True, color=TEXT),
             text(s, 9.37, 2.8, 3.0, 0.8, "Over-ordering perishables is a write-off; under-ordering is a lost basket. A 16-day view moves both losses down at once.", size=8.6, color=MUTED, line_spacing=1.2),
             text(s, 9.37, 3.7, 3.0, 0.4, "Discounts with a hurdle", size=11, bold=True, color=TEXT),
             text(s, 9.37, 4.06, 3.0, 0.8, "A promo must clear +25% uplift to keep revenue and +133.3% to keep margin. Both are computed per store-item.", size=8.6, color=MUTED, line_spacing=1.2),
             text(s, 9.37, 4.96, 3.0, 0.4, "An answer for the meeting", size=11, bold=True, color=TEXT),
             text(s, 9.37, 5.32, 3.0, 0.8, "The assistant explains any single forecast from its own context, so a planner can defend a number without re-running a notebook.", size=8.6, color=MUTED, line_spacing=1.2)]
    footer(s, n, "point of view")
    add_timing(s, [ids(h), ids(cards), ids(panel)])
    del rows

    # --------------------------------------------------------------- 21 customer
    n += 1
    s = new_slide(
        "Customer perspective. These are the shopper-side consequences of the same model outputs: "
        "stock availability, freshness of perishables, honest promotion pricing.", kind="cover")
    h = header(s, "point of view · the customer", "The shopper never sees the model — only the shelf",
               "Every forecast error becomes something physical: an empty space, a tired lettuce, a fake “was” price.")
    left = [rect(s, M, 1.98, 5.75, 4.4, PANEL, radius=0.07, line=BORDER),
            text(s, M + 0.24, 2.14, 5.2, 0.22, "WHAT THE SHOPPER EXPERIENCES TODAY", size=8, color=PINK, bold=True, spacing=80)]
    bad = [("An empty gap on a peak day", "The item that sells most is exactly the one a flat average under-orders."),
           ("Substitution fatigue", "Buying the second-best brand because the first was not replenished."),
           ("“Was” prices that never existed", "A discount printed for the whole chain, not for the store that needed it."),
           ("Short shelf life on arrival", "Over-ordered perishables arrive old and leave the shelf early.")]
    for i, (t, b) in enumerate(bad):
        left += [text(s, M + 0.24, 2.5 + i * 0.94, 0.2, 0.2, "✕", size=9, color=PINK),
                 text(s, M + 0.52, 2.46 + i * 0.94, 5.0, 0.24, t, size=9.8, bold=True, color=TEXT),
                 text(s, M + 0.52, 2.72 + i * 0.94, 5.0, 0.5, b, size=8.4, color=MUTED, line_spacing=1.16)]
    right = [rect(s, 6.78, 1.98, 5.75, 4.4, PANEL2, radius=0.07, line=MINT, width=0.8),
             text(s, 7.02, 2.14, 5.2, 0.22, "WHAT THE MODEL GIVES BACK", size=8, color=MINT, bold=True, spacing=80)]
    good = [("The right units, on the right day", "A per-store, per-day forecast with the payday and holiday shape built in."),
            ("Freshness as a planning input", "Perishable items carry a 1.25× weight, so the model is scored hardest on what spoils."),
            ("A promotion that is actually a deal", "Only the 42,224 pairs where profit survives the discount are recommended."),
            ("Predictability the shopper can feel", "Fewer gaps at 18:00 on the 15th — the moment a flat average fails.")]
    for i, (t, b) in enumerate(good):
        right += [text(s, 7.02, 2.5 + i * 0.94, 0.2, 0.2, "✓", size=9, color=MINT),
                  text(s, 7.3, 2.46 + i * 0.94, 5.0, 0.24, t, size=9.8, bold=True, color=TEXT),
                  text(s, 7.3, 2.72 + i * 0.94, 5.0, 0.5, b, size=8.4, color=MUTED, line_spacing=1.16)]
    foot = text(s, M, 6.5, 11.6, 0.3, "Same model, two readings: a unit error for the buyer is a missing product for the shopper.",
                size=9.6, color=MUTED, italic=True)
    footer(s, n, "point of view")
    add_timing(s, [ids(h), ids(left), ids(right), ids(foot)])
    del bad, good

    # ---------------------------------------------------------- 22 divider platform
    n += 1
    s = new_slide("Section divider: insights and platform — dashboard, RAG assistant, API.", kind="fade")
    divider(s, "03", "Insights & Platform",
            "A forecast on a laptop changes nothing. The last mile is a dashboard, an API and an assistant that answers questions.",
            n, BLUE, items=["Dash & Power BI", "RAG assistant", "FastAPI service"])

    # -------------------------------------------------------------- 23 dashboard
    n += 1
    s = new_slide(
        "Analytics layer: the 4-page Dash app on the committed dashboard sample (10 stores, 237 items, "
        "1,568,709 rows) and the Power BI theme/model guides in dashboard/.", kind="wipe")
    h = header(s, "platform · analytics", "Four pages that a store manager can read in a minute",
               "Executive overview → seasonality → promotions → holidays, on the same palette as everything else.")
    pic = picture(s, ROOT / "assets" / "deck" / "dashboard_page1.png", M, 1.95, 7.9, 4.35)
    right = [rect(s, 8.95, 1.95, 3.58, 4.35, PANEL, radius=0.07, line=BORDER),
             text(s, 9.17, 2.11, 3.2, 0.22, "DELIVERABLES", size=8, color=MINT, bold=True, spacing=100)]
    items_ = [("Dash app", "4 pages · callbacks · cross-filtering", MINT),
              ("Power BI model", "star schema + DAX measures + theme", AMBER),
              ("PDF / HTML report", "self-contained, generated from the same data", CYAN),
              ("KPI strip", "net units · transactions · YoY · returns", BLUE)]
    for i, (t, b, c) in enumerate(items_):
        right += [rect(s, 9.17, 2.5 + i * 0.86, 0.05, 0.66, c, radius=0.03),
                  text(s, 9.36, 2.52 + i * 0.86, 3.0, 0.24, t, size=9.8, bold=True, color=TEXT),
                  text(s, 9.36, 2.78 + i * 0.86, 3.0, 0.44, b, size=8.2, color=MUTED, line_spacing=1.16)]
    foot = text(s, M, 6.45, 11.6, 0.3,
                "The dashboard runs on a committed 10-store sample so it starts in seconds; the full 125.5M-row pipeline is the Databricks path.",
                size=9.4, color=MUTED)
    footer(s, n, "platform")
    add_timing(s, [ids(h), ids(pic), ids(right), ids(foot)])
    del items_

    # ------------------------------------------------------------------ 24 RAG
    n += 1
    s = new_slide(
        "RAG assistant: guardrails, BM25 retrieval over the knowledge-base PDF (5 pages, 63 passages), "
        "optional DuckDB text-to-SQL, Gemini or extractive fallback. 18 tests pass.", kind="push")
    h = header(s, "platform · assistant", "An analyst you can argue with",
               "Retrieval first, generation second: the answer has to come from the project's own documents.")
    stage = [("Question", "natural language,\nArabic or English", CYAN),
             ("Guardrails", "in-scope check;\nread-only SQL only", BLUE),
             ("Retrieval", "BM25 · 63 passages\nfrom 5 KB pages", MINT),
             ("Generation", "Gemini if keyed,\nelse extractive", AMBER),
             ("Answer", "cites its context,\nno invented numbers", PINK)]
    cards = []
    for i, (t, b, c) in enumerate(stage):
        x = M + i * 2.39
        cards += [rect(s, x, 2.0, 2.16, 1.15, PANEL, radius=0.06, line=c, width=0.8),
                  text(s, x + 0.16, 2.12, 1.85, 0.24, t, size=10.4, bold=True, color=c),
                  text(s, x + 0.16, 2.42, 1.85, 0.62, b, size=8.2, color=MUTED, line_spacing=1.18)]
        if i < 4:
            cards.append(text(s, x + 2.16, 2.4, 0.24, 0.3, "→", size=12, color=c, bold=True))
    exp = [rect(s, M, 3.4, 5.75, 2.05, PANEL, radius=0.07, line=BORDER),
           text(s, M + 0.24, 3.55, 5.2, 0.22, "EXPLAINABILITY ENDPOINTS", size=8, color=MINT, bold=True, spacing=80),
           text(s, M + 0.24, 3.83, 5.2, 0.24, "GET /api/explain/forecast", size=9.6, bold=True, color=CYAN),
           text(s, M + 0.24, 4.06, 5.2, 0.4, "store · item · date → the forecast plus its context rows", size=8.4, color=MUTED),
           text(s, M + 0.24, 4.5, 5.2, 0.24, "GET /api/explain/promo", size=9.6, bold=True, color=AMBER),
           text(s, M + 0.24, 4.73, 5.2, 0.4, "store · item → uplift, revenue Δ%, profit Δ% and the decision", size=8.4, color=MUTED)]
    live = [rect(s, 6.8, 3.4, 5.73, 2.05, PANEL2, radius=0.07, line=BORDER),
            text(s, 7.04, 3.55, 5.2, 0.22, "VERIFIED ON THIS MACHINE", size=8, color=AMBER, bold=True, spacing=80),
            text(s, 7.04, 3.85, 5.2, 0.26, "“What is the forecast horizon in days?”", size=9, color=TEXT, italic=True),
            text(s, 7.04, 4.14, 5.2, 0.26, "→ “from 1 to 16”", size=9, color=MINT),
            text(s, 7.04, 4.5, 5.2, 0.8,
                 "18 pytest cases green · /api/health reports the assistant mode and whether the three ML endpoints are wired. The explain endpoints need the DuckDB warehouse export, which is not committed.",
                 size=8.4, color=MUTED, line_spacing=1.18)]
    foot = text(s, M, 5.72, 11.6, 0.6,
                "Design choice: the assistant is honest about its floor. Without a PDF passage or a query result it says so instead of answering from the model's memory.",
                size=9.4, color=MUTED, line_spacing=1.2)
    footer(s, n, "platform")
    add_timing(s, [ids(h), ids(cards), ids(exp, live), ids(foot)])
    del stage

    # ------------------------------------------------------------------ 25 API
    n += 1
    s = new_slide(
        "Platform surface: FastAPI service at port 8000, five endpoints plus explain routes, a model "
        "gateway that forwards to Azure ML endpoints named in .env. /api/health verified live.",
        kind="cover")
    h = header(s, "platform · service", "The same numbers, behind an endpoint",
               "FastAPI serves the website, the reference catalogue, the model gateway and the assistant.")
    rows = [("GET  /", "the StockSense web UI", "200, 3.9 KB", MINT),
            ("GET  /api/health", "assistant mode + which models are wired", "live", MINT),
            ("GET  /api/reference", "54 stores, 33 families", "live", MINT),
            ("GET  /api/items/{n}", "family · class · perishable", "live", MINT),
            ("POST /api/forecast", "16-day units for store · item", "gateway → Azure ML", AMBER),
            ("POST /api/promo-impact", "uplift and margin decision", "gateway → Azure ML", AMBER),
            ("POST /api/procurement", "reorder recommendation", "gateway → Azure ML", AMBER),
            ("POST /api/ask", "RAG assistant answer", "live", MINT)]
    tbl = grid_table(s, M, 1.98, 7.6, ["endpoint", "returns", "state"],
                     rows, [3.05, 3.1, 1.6], row_h=0.4, size=9, accent_col=2)
    panel = [rect(s, 8.7, 1.98, 3.83, 2.2, PANEL, radius=0.07, line=BORDER),
             text(s, 8.92, 2.12, 3.4, 0.22, "MODEL GATEWAY", size=8, color=MINT, bold=True, spacing=100),
             text(s, 8.92, 2.42, 3.45, 0.9, "The trained boosters are exported to gold/ as model_txt and reloaded with lgb.Booster(model_str=…). Locally the gateway forwards to Azure ML endpoints from .env.", size=8.4, color=MUTED, line_spacing=1.18),
             text(s, 8.92, 3.5, 3.45, 0.5, "AZURE_ML_FORECAST_URL\nAZURE_ML_PROMO_URL\nAZURE_ML_PROCUREMENT_URL", size=8, color=DIM, line_spacing=1.3)]
    health = [rect(s, 8.7, 4.3, 3.83, 1.5, PANEL2, radius=0.07, line=MINT, width=0.8),
              text(s, 8.92, 4.44, 3.4, 0.22, "GET /api/health  ·  VERIFIED", size=8, color=MINT, bold=True, spacing=80),
              text(s, 8.92, 4.74, 3.45, 0.9,
                   '{"pages": 5, "passages": 63,\n "mode": "extractive", "sql": false,\n "models": {"forecast": false, …}}',
                   size=8, color=TEXT, line_spacing=1.3)]
    footer(s, n, "platform")
    add_timing(s, [ids(h), ids(tbl), ids(panel), ids(health)])
    del rows

    # ------------------------------------------------------------------- 26 stack
    n += 1
    s = new_slide(
        "Technology stack, one line per layer, each item present in requirements.txt, pyproject.toml or "
        "the notebooks.", kind="push")
    h = header(s, "platform · stack", "Small stack, deliberately boring",
               "Every component was chosen because the previous step already produced its input.")
    groups = [("Cloud & storage", ["Azure Data Lake Storage Gen2", "Azure Databricks (serverless)", "ADLS parquet, abfss://"], CYAN),
              ("Data engineering", ["PySpark · Spark Connect", "Python 3.12", "Medallion bronze → silver → gold"], BLUE),
              ("Machine learning", ["LightGBM (direct multi-horizon)", "LightGBM T-Learner", "log1p target · NWRMSLE"], MINT),
              ("Serving & assistant", ["FastAPI + Uvicorn", "BM25 retrieval · Gemini", "DuckDB text-to-SQL"], AMBER),
              ("Analytics", ["Plotly · Dash 4.5", "Power BI semantic model", "python-pptx · reportlab"], PINK)]
    cards = []
    for i, (t, items_, c) in enumerate(groups):
        x = M + i * 2.36
        cards += [rect(s, x, 2.0, 2.16, 2.45, PANEL, radius=0.06, line=BORDER),
                  rect(s, x, 2.0, 2.16, 0.05, c, radius=0.02),
                  text(s, x + 0.18, 2.16, 1.85, 0.5, t, size=10, bold=True, color=TEXT, line_spacing=1.1)]
        for j, it in enumerate(items_):
            cards += [text(s, x + 0.18, 2.76 + j * 0.6, 0.14, 0.18, "▪", size=7.5, color=c),
                      text(s, x + 0.36, 2.72 + j * 0.6, 1.68, 0.56, it, size=8.4, color=MUTED, line_spacing=1.16)]
    foot = text(s, M, 4.75, 11.6, 0.55,
                "What is not here: no Kubernetes, no streaming, no feature store service. The workload is batch, the volume fits one Spark session, and the deck had to run on a laptop.",
                size=9.6, color=MUTED, line_spacing=1.2)
    footer(s, n, "platform")
    add_timing(s, [ids(h), ids(cards), ids(foot)])
    del groups

    # ------------------------------------------------------------ 27 limitations
    n += 1
    s = new_slide(
        "Limitations, stated by the project itself (README.md section 10): promotion selection bias, "
        "cold-start zeros, the day +7 payday gap, single-origin validation, binary onpromotion.",
        kind="wipe")
    h = header(s, "honest reading", "What this system still gets wrong",
               "A results slide without this one is marketing. These five are known, named and measurable.")
    lims = [("01", "Promotion selection bias", "Zero-sales densified rows got onpromotion = False, so historical promo effect is slightly understated. Next: promo-ablation benchmark.", PINK),
            ("02", "Cold start set to zero", "21.10% of test rows are stores that never carried the item. Safe for restock alerts, wrong for a nationwide launch.", AMBER),
            ("03", "Day +7 payday gap", "Horizon 7 has the worst bias (−17.53%) right after month end. A days_since_payday feature is the obvious fix.", CYAN),
            ("04", "One validation origin", "All metrics come from a single 16-day window. Two or three origins would harden the claim.", BLUE),
            ("05", "No price in the data", "Favorita has no unit_price, cost or discount_pct, so Model 2 learns binary uplift and defers pricing to the margin formula.", MINT)]
    cards = []
    for i, (num, t, b, c) in enumerate(lims):
        y = 1.98 + i * 0.95
        cards += [rect(s, M, y, 11.73, 0.84, PANEL, radius=0.06, line=BORDER),
                  rect(s, M, y, 0.05, 0.84, c, radius=0.03),
                  text(s, M + 0.24, y + 0.2, 0.5, 0.3, num, size=13, bold=True, color=c),
                  text(s, M + 0.86, y + 0.14, 3.0, 0.26, t, size=10.4, bold=True, color=TEXT),
                  text(s, M + 0.86, y + 0.44, 10.6, 0.34, b, size=8.6, color=MUTED)]
    footer(s, n, "honest reading")
    add_timing(s, [ids(h), ids(cards)])
    del lims

    # ---------------------------------------------------------------- 28 roadmap
    n += 1
    s = new_slide(
        "Roadmap: README.md section 10 (future work) and section 12 (reproduction). Nothing here is "
        "presented as already built.", kind="push")
    h = header(s, "what comes next", "Three moves that would change the numbers most",
               "Ordered by expected effect per week of work, not by how impressive they sound.")
    cols = [("Now · one sprint",
             ["days_since_payday and payday-window flags", "same-weekday lags aligned to the target date", "promo-ablation benchmark on densified rows"], MINT),
            ("Next · one month",
             ["multi-origin validation (2–3 windows)", "item-level fallback for cold-start pairs", "wire the three Azure ML endpoints into /api/forecast, /api/promo-impact"], AMBER),
            ("Later · production",
             ["nightly retrain on the last 10 origins", "DuckDB warehouse export so explain endpoints go live", "Power BI semantic model on gold predictions"], BLUE)]
    cards = []
    for i, (t, items_, c) in enumerate(cols):
        x = M + i * 3.94
        cards += [rect(s, x, 1.95, 3.72, 2.5, PANEL, radius=0.06, line=BORDER),
                  rect(s, x, 1.95, 3.72, 0.05, c, radius=0.02),
                  text(s, x + 0.24, 2.12, 3.2, 0.3, t, size=11.5, bold=True, color=c)]
        for j, it in enumerate(items_):
            cards += [text(s, x + 0.24, 2.6 + j * 0.64, 0.16, 0.18, "→", size=9, color=c),
                      text(s, x + 0.52, 2.55 + j * 0.64, 3.0, 0.6, it, size=8.6, color=MUTED, line_spacing=1.18)]
    foot = [rect(s, M, 4.95, 11.73, 0.95, PANEL2, radius=0.07, line=BORDER),
            text(s, M + 0.24, 5.07, 3.2, 0.22, "REPRODUCE IT", size=8, color=MINT, bold=True, spacing=100),
            text(s, M + 0.24, 5.33, 11.2, 0.5,
                 "8 CSVs → Data Preprocessing → Data Integation → Demand Forcasting Data → Demand Forecasting Training → promotion_impact_training, all on Databricks serverless; then uvicorn app.api.main:app --port 8000 for the platform.",
                 size=9.2, color=MUTED, line_spacing=1.2)]
    footer(s, n, "what comes next")
    add_timing(s, [ids(h), ids(cards), ids(foot)])
    del cols

    if not closing:
        if path is not None:
            prs.save(path)
        return len(prs.slides)

    closing_slide()

    if path is not None:
        prs.save(path)
    return len(prs.slides)


# ===================================================================== DECK 2
def build_ecoscan(path: Path | None = None, reset: bool = True,
                  closing: bool = True, opener: bool = False) -> int:
    global FOOT_LINE
    FOOT_LINE = "EcoScan  ·  green marketplace intelligence"
    if reset:
        new_deck("ecoscan")
    n = len(prs.slides)

    # ------------------------------------------------------------------- cover
    n += 1
    s = new_slide(
        "EcoScan companion deck, same visual system as StockSense. Content from ecoscan/README.md "
        "(vision, two user worlds, ML components) and ecoscan/presentation-script.md (the built MVP flow).",
        kind="fade")
    band = [rect(s, 0, 0, W, 0.055, MINT), rect(s, 0, H - 0.055, W, 0.055, CYAN, alpha=0.5)]
    kick_text = ("PART TWO   ·   THE SHOPPER'S SIDE OF THE SAME DATA" if opener
                 else "COMPANION PROJECT   ·   AI-POWERED GREEN MARKETPLACE")
    kick = text(s, M, 1.05, 8.4, 0.26, kick_text,
                size=10, color=MINT, bold=True, spacing=180)
    title = text(s, M, 1.5, 9.0, 1.0, "EcoScan", size=58, bold=True, color=TEXT)
    tag = text(s, M, 2.68, 8.2, 1.1,
               "A two-sided green retail platform: the shopper scans a product and learns its carbon cost;\nthe kiosk owner learns what to stock. The same demand data serves both.",
               size=14, color=MUTED, line_spacing=1.36)
    owner = text(s, M, 4.15, 8.0, 0.3,
                 "DEPI Graduation Project  ·  part two of one portfolio" if opener
                 else "DEPI Graduation Project  ·  companion to StockSense",
                 size=11.5, color=TEXT, bold=True)
    line = rect(s, M, 3.95, 2.6, 0.03, MINT)
    cards = (kv_card(s, M, 4.85, 2.72, 1.05, "user worlds", "2", "consumer · supplier", accent=CYAN) +
             kv_card(s, 3.65, 4.85, 2.72, 1.05, "ml components", "5", "scan → score → forecast", accent=MINT) +
             kv_card(s, 6.5, 4.85, 2.72, 1.05, "reward loop", "coins", "streak · quiz · squads", accent=AMBER))
    foot = text(s, M, H - 0.75, 11.6, 0.3, "Dark forest palette · React Native + Express + Python ML · RAG assistant on both sides",
                size=9, color=DIM)
    footer(s, n, "part two" if opener else "title")
    add_timing(s, [ids(kick, title), ids(tag, line, owner), ids(cards), ids(foot)])
    del band

    if opener:
        shopper_pov_slide()
        n = len(prs.slides)      # keep the running slide number in step

    # -------------------------------------------------------------- 02 two worlds
    n += 1
    s = new_slide(
        "The two user worlds and how they feed each other: ecoscan/README.md, 'How the Two Sides Connect'.",
        kind="push")
    h = header(s, "the idea", "One platform, two customers, one data loop",
               "The shopper's scan is the supplier's demand signal — if the platform is built to share it.")
    left = [rect(s, M, 1.95, 5.75, 3.3, PANEL, radius=0.07, line=CYAN, width=0.8),
            text(s, M + 0.24, 2.1, 5.2, 0.22, "WORLD 1 · CONSUMER & KIOSK", size=8, color=CYAN, bold=True, spacing=80),
            text(s, M + 0.24, 2.4, 5.2, 0.3, "“What should I buy?”", size=15, bold=True, color=TEXT)]
    c_items = ["Scan a barcode → carbon score and tier A/B/C", "Eco alternatives from local Egyptian brands",
               "Daily advice, quiz and streaks", "Virtual forest with a real-world tree certificate"]
    for i, it in enumerate(c_items):
        left += [text(s, M + 0.28, 2.95 + i * 0.56, 0.16, 0.2, "▪", size=8, color=CYAN),
                 text(s, M + 0.54, 2.9 + i * 0.56, 4.9, 0.5, it, size=9.4, color=MUTED, line_spacing=1.14)]
    right = [rect(s, 6.78, 1.95, 5.75, 3.3, PANEL, radius=0.07, line=MINT, width=0.8),
             text(s, 7.02, 2.1, 5.2, 0.22, "WORLD 2 · SUPPLIER & RETAILER", size=8, color=MINT, bold=True, spacing=80),
             text(s, 7.02, 2.4, 5.2, 0.3, "“Where should I sell?”", size=15, bold=True, color=TEXT)]
    s_items = ["Demand forecast per category and region", "Retailer scoring and ranking with SHAP reasons",
               "Market penetration map", "RAG assistant over contracts and price history"]
    for i, it in enumerate(s_items):
        right += [text(s, 7.06, 2.95 + i * 0.56, 0.16, 0.2, "▪", size=8, color=MINT),
                  text(s, 7.32, 2.9 + i * 0.56, 4.9, 0.5, it, size=9.4, color=MUTED, line_spacing=1.14)]
    loop = [rect(s, M, 5.42, 11.73, 0.72, PANEL2, radius=0.07, line=BORDER),
            text(s, M + 0.24, 5.55, 2.4, 0.22, "THE LOOP", size=8, color=AMBER, bold=True, spacing=120),
            rich(s, M + 1.55, 5.57, 9.9, 0.5,
                 [("scan", CYAN, True), ("  →  aggregated & anonymised  →  ", MUTED, False),
                  ("model learns the pattern", MINT, True), ("  →  ", MUTED, False),
                  ("supplier restocks", MINT, True), ("  →  ", MUTED, False),
                  ("shopper finds it", CYAN, True)], size=10)]
    footer(s, n, "the idea")
    add_timing(s, [ids(h), ids(left), ids(right), ids(loop)])
    del c_items, s_items

    # ------------------------------------------------------------ 03 consumer flow
    n += 1
    s = new_slide(
        "Consumer flow exactly as scripted in ecoscan/presentation-script.md: scan, planner, advice, quiz, "
        "squad, farm, passport.", kind="wipe")
    h = header(s, "the built product", "Seven screens, one habit",
               "The MVP that exists is the consumer loop: scan → learn → earn → compare → come back.")
    steps = [("Scan", "photo of a pack → tier and kg CO₂e", CYAN),
             ("Plan", "AI Eco Planner suggests tomorrow's goal", MINT),
             ("Advice", "one daily tip, one coin, streak +1", AMBER),
             ("Quiz", "5 questions, review explains each answer", BLUE),
             ("Squad", "weekly challenge with friends", PINK),
             ("Farm", "each reward plants a virtual tree", MINT),
             ("Passport", "carbon saved, trees, streak, trend", CYAN)]
    cards = []
    for i, (t, b, c) in enumerate(steps):
        col = M + (i % 4) * 2.96
        row = 2.0 + (i // 4) * 1.3
        cards += [rect(s, col, row, 2.72, 1.12, PANEL, radius=0.06, line=BORDER),
                  rect(s, col, row, 2.72, 0.05, c, radius=0.02),
                  text(s, col + 0.2, row + 0.16, 2.3, 0.28, f"{i+1}. {t}", size=11, bold=True, color=c),
                  text(s, col + 0.2, row + 0.54, 2.34, 0.5, b, size=8.6, color=MUTED, line_spacing=1.18)]
    loop = [rect(s, M, 4.95, 11.73, 0.95, PANEL2, radius=0.07, line=BORDER),
            text(s, M + 0.24, 5.08, 2.4, 0.22, "WHY IT RETURNS", size=8, color=AMBER, bold=True, spacing=120),
            text(s, M + 0.24, 5.35, 11.2, 0.5,
                 "Every screen ends with a reason to open the app tomorrow: a coin, a streak day, a squad message or a tree. The carbon number is the content, the loop is the product.",
                 size=9.6, color=MUTED, line_spacing=1.22)]
    footer(s, n, "the built product")
    add_timing(s, [ids(h), ids(cards), ids(loop)])
    del steps

    # ------------------------------------------------------------------ 04 ML
    n += 1
    s = new_slide(
        "Five ML components as designed in ecoscan/README.md, 'ML & AI Components'. These are the planned "
        "models; the MVP that ships today is the consumer loop.", kind="cover")
    h = header(s, "intelligence layer", "Five models behind one scanner",
               "Carbon scoring, recommendations, forecasting, supplier ranking, and a retrieval assistant on top.")
    comps = [("Carbon footprint", "Gradient boosting regressor", "attributes → kg CO₂e + tier A/B/C", MINT),
             ("Product recommendation", "Matrix factorisation + XGBoost re-rank", "top-10 to stock, with confidence", CYAN),
             ("Market trend forecast", "Prophet baseline → LSTM", "7 / 30 / 90-day demand per region", BLUE),
             ("Supplier intelligence", "XGBoost + SHAP", "retailer score 0-100 with reasons", AMBER),
             ("RAG assistant", "LangChain + vector store", "two personas: consumer and supplier", PINK)]
    cards = []
    for i, (t, algo, out, c) in enumerate(comps):
        y = 1.98 + i * 0.9
        cards += [rect(s, M, y, 7.85, 0.8, PANEL, radius=0.06, line=BORDER),
                  rect(s, M, y, 0.05, 0.8, c, radius=0.03),
                  text(s, M + 0.22, y + 0.12, 2.6, 0.26, t, size=10.4, bold=True, color=TEXT),
                  text(s, M + 2.9, y + 0.12, 2.5, 0.26, algo, size=8.8, color=c),
                  text(s, M + 2.9, y + 0.42, 4.7, 0.3, out, size=8.4, color=MUTED)]
    side = [rect(s, 8.95, 1.98, 3.58, 2.6, PANEL2, radius=0.07, line=BORDER),
            text(s, 9.17, 2.14, 3.2, 0.22, "AGENTIC LAYER", size=8, color=MINT, bold=True, spacing=100),
            text(s, 9.17, 2.46, 3.2, 0.5, "Four weekly agents", size=12, bold=True, color=TEXT),
            text(s, 9.17, 2.86, 3.2, 2.2,
                 "Market Watcher finds trending products.\nDemand Forecaster raises regional alerts.\nSupplier Scout ranks retailers.\nEco Report Writer ships the weekly PDF.",
                 size=9, color=MUTED, line_spacing=1.35)]
    foot = text(s, M, 6.5, 11.6, 0.3,
                "Honest labelling: the README marks these as milestones to build; the scanner, gamification and squad chat are the parts that run.",
                size=9.2, color=MUTED)
    footer(s, n, "intelligence layer")
    add_timing(s, [ids(h), ids(cards), ids(side), ids(foot)])
    del comps

    # ------------------------------------------------------------ 05 architecture
    n += 1
    s = new_slide(
        "EcoScan architecture from ecoscan/README.md: React Native app, Express API, Python ML services, "
        "RAG, agentic layer, Azure ML.", kind="push")
    h = header(s, "how it fits together", "Two front doors, one data spine",
               "Mobile for the shopper, a B2B portal for the supplier, and the same services behind both.")
    rows = [("Data sources", "scans · market APIs · Egyptian FMCG · ERP history", CYAN),
            ("Data engineering", "ETL · feature store · Azure Data Lake", BLUE),
            ("ML services", "recommendation · forecast · carbon · supplier score (FastAPI)", MINT),
            ("AI layer", "dual-persona RAG · agentic weekly reports", AMBER),
            ("API", "Node.js / Express + FastAPI for the model services", CYAN),
            ("Front ends", "React Native app · Streamlit / Power BI portal", PINK)]
    cards = []
    for i, (t, b, c) in enumerate(rows):
        y = 1.98 + i * 0.72
        cards += [rect(s, M, y, 7.4, 0.62, PANEL, radius=0.06, line=BORDER),
                  rect(s, M, y, 0.05, 0.62, c, radius=0.03),
                  text(s, M + 0.22, y + 0.18, 2.1, 0.26, t, size=9.8, bold=True, color=TEXT),
                  text(s, M + 2.4, y + 0.19, 4.8, 0.26, b, size=8.6, color=MUTED)]
    side = [rect(s, 8.6, 1.98, 3.93, 3.1, PANEL2, radius=0.07, line=BORDER),
            text(s, 8.82, 2.14, 3.5, 0.22, "DESIGN LANGUAGE", size=8, color=MINT, bold=True, spacing=100),
            text(s, 8.82, 2.46, 3.5, 0.5, "Dark forest, warm gold", size=11.5, bold=True, color=TEXT),
            text(s, 8.82, 2.86, 3.5, 0.6, "Background #0d1f17 · accent #e8c46a\nTier A #7fb069 · Tier B #e8c46a · Tier C #d9764a", size=8.4, color=MUTED, line_spacing=1.3),
            text(s, 8.82, 3.56, 3.5, 1.3, "Aligned here to the StockSense deck: same type ramp, same card geometry, same green accent — the two projects should look like one portfolio, not two.", size=8.4, color=MUTED, line_spacing=1.22)]
    foot = text(s, M, 6.45, 11.6, 0.3, "140 components are named in the README; this slide keeps only the ones that carry data.",
                size=9.2, color=MUTED)
    footer(s, n, "architecture")
    add_timing(s, [ids(h), ids(cards), ids(side), ids(foot)])
    del rows

    # ---------------------------------------------------------------- 06 impact
    n += 1
    s = new_slide(
        "Expected business impact as stated in ecoscan/README.md targets table — targets, not measured results.",
        kind="wipe")
    h = header(s, "why it matters", "The four numbers the platform is aiming at",
               "Stated as targets in the project README, not as delivered results — the distinction is the point.")
    rows = [("Restock decision", "1–2 hours by feel", "< 2 minutes with a recommendation", MINT),
            ("Demand accuracy", "no forecasting today", "< 12% MAPE per category", CYAN),
            ("Carbon coverage", "AI-only scoring", "95% coverage via ML + API", AMBER),
            ("Supplier query", "30–60 minutes of searching", "< 30 seconds with the assistant", PINK)]
    cards = []
    for i, (k, before, after, c) in enumerate(rows):
        y = 1.95 + i * 0.98
        cards += [rect(s, M, y, 11.73, 0.86, PANEL, radius=0.06, line=BORDER),
                  rect(s, M, y, 0.05, 0.86, c, radius=0.03),
                  text(s, M + 0.24, y + 0.16, 2.8, 0.26, k, size=10.6, bold=True, color=TEXT),
                  text(s, M + 3.1, y + 0.17, 3.05, 0.26, before, size=9.2, color=DIM),
                  text(s, M + 6.22, y + 0.14, 0.3, 0.26, "→", size=11, color=c, bold=True),
                  text(s, M + 6.62, y + 0.17, 4.9, 0.26, after, size=9.4, color=c, bold=True)]
    foot = text(s, M, 6.05, 11.6, 0.5,
                "EcoScan is the commercial counterweight to StockSense: one proves the forecasting and pricing depth, the other proves a product a non-technical user will actually open.",
                size=9.6, color=MUTED, line_spacing=1.2)
    footer(s, n, "why it matters")
    add_timing(s, [ids(h), ids(cards), ids(foot)])
    del rows

    if not closing:
        if path is not None:
            prs.save(path)
        return len(prs.slides)

    # ------------------------------------------------------------------ 07 close
    n = len(prs.slides) + 1
    s = new_slide("Closing slide of the EcoScan deck. Status mirrored from the README milestones.",
                  kind="fade")
    shapes = [rect(s, 0, 0, W, 0.055, MINT),
              text(s, M, 1.4, 8.0, 0.3, "THANK YOU", size=11, color=MINT, bold=True, spacing=260),
              text(s, M, 1.8, 9.4, 0.9, "Green choices, smart commerce", size=38, bold=True, color=TEXT),
              text(s, M, 2.85, 9.0, 0.4, "ecoscan/  ·  React Native · Express · Python ML · RAG", size=11, color=CYAN),
              rect(s, M, 3.4, 2.4, 0.03, MINT)]
    strip = [("2", "user worlds", CYAN), ("7", "consumer screens", MINT), ("5", "ML components", AMBER),
             ("4", "weekly agents", PINK)]
    for i, (v, k, c) in enumerate(strip):
        x = M + i * 2.9
        shapes += [text(s, x, 3.8, 2.6, 0.4, v, size=18, bold=True, color=c),
                   text(s, x, 4.24, 2.6, 0.3, k, size=8.8, color=MUTED)]
    note = [rect(s, M, 5.0, 11.73, 0.72, PANEL2, radius=0.07, line=BORDER),
            text(s, M + 0.24, 5.18, 11.2, 0.5,
                 "Kept as its own deck on purpose: StockSense is the analytical proof, EcoScan is the product story. Same design system, two different arguments.",
                 size=9.8, color=MUTED, line_spacing=1.22)]
    footer(s, n, "closing")
    add_timing(s, [ids(shapes), ids(strip), ids(note)])
    del strip

    if path is not None:
        prs.save(path)
    return len(prs.slides)


# ================================================================ SHARED SLIDES
def closing_slide() -> None:
    """One closing slide, used by the StockSense deck and by the combined deck."""
    global FOOT_LINE
    mixed = STATE["deck"] == "combo"
    if mixed:
        FOOT_LINE = "StockSense + EcoScan  ·  DEPI graduation project"
    n = len(prs.slides) + 1
    s = new_slide(
        "Closing. Two projects, one graduation project: StockSense (merchant side) and EcoScan "
        "(shopper side). Repository: github.com/Yosef-Ibrahim/DEPI-Graduation-Project.", kind="fade")
    shapes = [rect(s, 0, 0, W, 0.055, MINT),
              text(s, M, 1.5, 8.5, 0.3, "THANK YOU", size=11, color=MINT, bold=True, spacing=260),
              text(s, M, 1.9, 9.0, 1.0, "Questions, and then the demo", size=40, bold=True, color=TEXT),
              text(s, M, 3.05, 8.4, 0.34, "github.com/Yosef-Ibrahim/DEPI-Graduation-Project", size=12, color=CYAN),
              text(s, M, 3.45, 8.4, 0.34,
                   "stock\u200asense/ and ecoscan/  ·  notebooks · src · app · dashboard" if mixed
                   else "README.md · 5 notebooks · src/stocksense · app · dashboard",
                   size=10.5, color=MUTED),
              rect(s, M, 4.1, 2.4, 0.03, MINT)]
    if mixed:
        strip = [("2", "projects, one stack", MINT), ("0.5925", "NWRMSLE · merchant side", CYAN),
                 ("61%", "discounts killed", AMBER), ("A/B/C", "tier · shopper side", PINK)]
    else:
        strip = [("0.5925", "validation NWRMSLE", MINT), ("1–16", "days ahead", CYAN),
                 ("12.94M", "units forecast", AMBER), ("42,224", "promote decisions", PINK)]
    for i, (v, k, c) in enumerate(strip):
        x = M + i * 2.08
        shapes += [text(s, x, 4.5, 2.1, 0.4, v, size=17, bold=True, color=c),
                   text(s, x, 4.94, 2.1, 0.3, k, size=8.6, color=MUTED)]
    band_text = (
        "Part one turns five gigabytes of receipts into a sixteen-day forecast that is 13.4% better than the best baseline. Part two turns the same data into one number a shopper can read on a phone before they pay."
        if mixed else
        "Five gigabytes of receipts became a sixteen-day forecast that is 13.4% better than the best baseline, a promo engine that kills 61% of unprofitable discounts, and an assistant that can explain a single number.")
    band = [rect(s, 9.3, 1.9, 3.2, 2.45, PANEL, radius=0.07, line=BORDER),
            text(s, 9.52, 2.06, 2.8, 0.22, "IN ONE SENTENCE", size=8, color=MINT, bold=True, spacing=100),
            text(s, 9.52, 2.36, 2.8, 2.6, band_text, size=9.4, color=MUTED, line_spacing=1.32)]
    footer(s, n, "closing")
    add_timing(s, [ids(shapes), ids(strip), ids(band)])
    del strip


def part_two_divider() -> None:
    """Bridge between the two halves of the combined deck."""
    n = len(prs.slides) + 1
    s = new_slide(
        "Part two divider. The deck turns from the merchant's question (how many units do I order?) "
        "to the shopper's question (which pack should I buy?). Content: ecoscan/README.md and "
        "ecoscan/presentation-script.md.", kind="prestige")
    divider(s, "II", "EcoScan",
            "Part one ended in a purchase order. Part two starts at the other end of the receipt: the shopper standing in the aisle with a pack in hand.",
            n, MINT, label="PART TWO  ·  THE SHOPPER'S SIDE",
            items=["From the shopper's eyes", "Two worlds, one loop", "Seven screens, five models"])


def shopper_pov_slide() -> None:
    """Opening slide of part two: EcoScan read from the shopper's point of view."""
    n = len(prs.slides) + 1
    s = new_slide(
        "Part two opens on the shopper. Pains are the everyday version of the problem; gains map "
        "one-to-one to the shipped MVP screens in ecoscan/presentation-script.md (scan, alternatives, "
        "advice/quiz/squad, passport).", kind="reveal:l")
    h = header(s, "point of view · the shopper", "The shopper does not read a model — they buy a pack",
               "Every number in part one ends up here: a label, a price and a decision made in thirty seconds.")
    left = [rect(s, M, 1.95, 5.75, 3.98, PANEL, radius=0.07, line=BORDER),
            text(s, M + 0.24, 2.12, 5.2, 0.22, "WHAT THE SHOPPER FACES TODAY", size=8, color=PINK,
                 bold=True, spacing=80)]
    bad = [("A label that says nothing",
            "“Eco-friendly” is a sticker, not a number. Nothing on the pack compares it with the one beside it."),
           ("A price with no context",
            "The greener option looks dearer per pack, and nothing shows the cost per serving or per wash."),
           ("Guilt instead of a next step",
            "“Buy less plastic” is not a shopping list, and the shopper is still standing there at 8 pm."),
           ("A habit with no feedback",
            "One good week is invisible: nothing records what was saved, so nothing gets repeated.")]
    for i, (t, b) in enumerate(bad):
        left += [text(s, M + 0.24, 2.52 + i * 0.86, 0.2, 0.2, "✕", size=9, color=PINK),
                 text(s, M + 0.52, 2.48 + i * 0.86, 5.0, 0.24, t, size=9.8, bold=True, color=TEXT),
                 text(s, M + 0.52, 2.74 + i * 0.86, 5.0, 0.5, b, size=8.4, color=MUTED, line_spacing=1.16)]
    right = [rect(s, 6.78, 1.95, 5.75, 3.98, PANEL2, radius=0.07, line=MINT, width=0.8),
             text(s, 7.02, 2.12, 5.2, 0.22, "WHAT ECOSCAN GIVES BACK", size=8, color=MINT,
                  bold=True, spacing=80)]
    good = [("A number, and a tier",
             "Scan the barcode → kg CO₂e plus tier A/B/C, computed from product attributes instead of an adjective."),
            ("A swap, not a lecture",
             "Local Egyptian alternatives ranked by the same score, inside the same category and price band."),
            ("A reason to come back",
             "One tip a day, a five-question quiz, a squad challenge and a tree planted for every reward."),
            ("Proof that it added up",
             "The passport keeps carbon saved, trees, streak and a thirty-day trend — the receipt for the habit.")]
    for i, (t, b) in enumerate(good):
        right += [text(s, 7.02, 2.52 + i * 0.86, 0.2, 0.2, "✓", size=9, color=MINT),
                  text(s, 7.3, 2.48 + i * 0.86, 5.0, 0.24, t, size=9.8, bold=True, color=TEXT),
                  text(s, 7.3, 2.74 + i * 0.86, 5.0, 0.5, b, size=8.4, color=MUTED, line_spacing=1.16)]
    strip = [rect(s, M, 6.08, 11.73, 0.72, PANEL, radius=0.07, line=BORDER),
             text(s, M + 0.24, 6.2, 2.2, 0.22, "THE SHOPPER'S LOOP", size=8, color=AMBER,
                  bold=True, spacing=110),
             rich(s, M + 2.45, 6.24, 9.0, 0.4,
                  [("scan", CYAN, True), ("  →  ", MUTED, False), ("one number", MINT, True),
                   ("  →  ", MUTED, False), ("one swap", MINT, True), ("  →  ", MUTED, False),
                   ("one streak", AMBER, True), ("  →  ", MUTED, False),
                   ("every scan also feeds the merchant side", MUTED, False)], size=9.6)]
    footer(s, n, "point of view")
    add_timing(s, [ids(h), ids(left), ids(right), ids(strip)])


# =============================================================== COMBINED DECK
def build_combined(path: Path) -> int:
    """Both projects in one file: merchant side first, shopper side second."""
    new_deck("combo")
    build_stocksense(None, reset=False, closing=False, part_one=True)
    part_two_divider()
    build_ecoscan(None, reset=False, closing=False, opener=True)
    closing_slide()
    prs.save(path)
    return len(prs.slides)


if __name__ == "__main__":
    combined = ROOT / "StockSense_EcoScan_Deck.pptx"
    ss = ROOT / "StockSense_Project_Deck.pptx"
    es = ROOT / "EcoScan_Deck.pptx"
    done = [(combined, build_combined(combined))]
    # the standalone decks are kept as a by-product; a file open in PowerPoint
    # only skips that one file instead of failing the whole run
    for p in (ss, es):
        try:
            cnt = build_stocksense(p) if p is ss else build_ecoscan(p)
            done.append((p, cnt))
        except PermissionError:
            print(f"skipped {p.name}  (locked by another program)")
    for p, cnt in done:
        print(f"wrote {p.name}  ({p.stat().st_size / 1e6:.2f} MB)  slides {cnt}")
