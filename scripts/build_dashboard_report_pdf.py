"""Build the Arabic PDF report for the dashboard work.

Covers what was downloaded (files and megabytes), the sampling method, the
star-schema model and its relationships, the four report pages with their
visuals, the DAX measures, the data-quality checks and every step taken.

Usage:
    python scripts/build_dashboard_report_pdf.py
"""

from __future__ import annotations

import os
from pathlib import Path

from arabic_reshaper import reshape
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dashboard" / "StockSense_Dashboard_Report.pdf"

FONT_DIR = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("AR", os.path.join(FONT_DIR, "arial.ttf")))
pdfmetrics.registerFont(TTFont("ARB", os.path.join(FONT_DIR, "arialbd.ttf")))

NAVY = colors.HexColor("#07101F")
PANEL = colors.HexColor("#0F1730")
LINE = colors.HexColor("#1C2740")
GREEN = colors.HexColor("#35E0A1")
AMBER = colors.HexColor("#FFC53D")
PINK = colors.HexColor("#FF5D8F")
INK = colors.HexColor("#1B2233")
GREY = colors.HexColor("#5B6478")
LIGHT = colors.HexColor("#F2F5FA")

W, H = A4
MARGIN = 18 * mm
USABLE = W - 2 * MARGIN


def ar(text: str) -> str:
    return get_display(reshape(text))


s_h1 = ParagraphStyle("h1", fontName="ARB", fontSize=15, leading=24, textColor=INK, alignment=2, spaceAfter=2)
s_h2 = ParagraphStyle("h2", fontName="ARB", fontSize=11, leading=19, textColor=colors.HexColor("#0B4F3B"),
                      alignment=2, spaceBefore=8, spaceAfter=3)
s_body = ParagraphStyle("body", fontName="AR", fontSize=9.2, leading=16, textColor=colors.HexColor("#222222"),
                        alignment=2, spaceAfter=4)
s_bullet = ParagraphStyle("bullet", parent=s_body, rightIndent=8, leftIndent=2, spaceAfter=2.5, leading=15)
s_small = ParagraphStyle("small", fontName="AR", fontSize=8, leading=12, textColor=GREY, alignment=2)
s_cell = ParagraphStyle("cell", fontName="AR", fontSize=8.2, leading=12.5, alignment=2)
s_cellc = ParagraphStyle("cellc", fontName="AR", fontSize=8.2, leading=12.5, alignment=1)
s_cellh = ParagraphStyle("cellh", fontName="ARB", fontSize=8.4, leading=12.5, alignment=1, textColor=colors.white)


def h1(text: str) -> Paragraph:
    return Paragraph(ar(text), s_h1)


def h2(text: str) -> Paragraph:
    return Paragraph(ar(text), s_h2)


def p(text: str) -> Paragraph:
    return Paragraph(ar(text), s_body)


s_dot = ParagraphStyle("dot", fontName="ARB", fontSize=10, leading=14, textColor=GREEN, alignment=0)


def _index_table(markers: list[str], items: list[str]) -> Table:
    """Marker on the right, text on the left (reportlab columns run left to right)."""
    rows = [[Paragraph(ar(item), s_bullet), Paragraph(marker, s_dot)]
            for marker, item in zip(markers, items)]
    table = Table(rows, colWidths=[USABLE - 20, 20], hAlign="RIGHT")
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return table


def bullets(items: list[str]) -> list[Table]:
    return [_index_table(["\u25cf"] * len(items), items)]


def rtl_table(headers: list[str], rows: list[list[str]], widths: list[float] | None = None) -> Table:
    data = [[Paragraph(ar(h), s_cellh) for h in headers]]
    for row in rows:
        cells = []
        for index, value in enumerate(row):
            style = s_cellc if (index > 0 and len(value) < 14) else s_cell
            cells.append(Paragraph(ar(value), style))
        data.append(cells)
    # reportlab lays columns left to right; reverse so the first column sits on the right
    data = [list(reversed(row)) for row in data]
    if widths:
        widths = list(reversed(widths))
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B4F3B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D2E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
    ]))
    return table


class Diagram(Flowable):
    """A drawing callback rendered as a flowable."""

    def __init__(self, draw_fn, width: float, height: float):
        super().__init__()
        self.draw_fn = draw_fn
        self.width = width
        self.height = height

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        self.canv.saveState()
        self.draw_fn(self.canv, self.width, self.height)
        self.canv.restoreState()


def _edge(cx, cy, w, h, tx, ty):
    dx, dy = tx - cx, ty - cy
    if not dx and not dy:
        return cx, cy
    sx = (w / 2) / abs(dx) if dx else 1e9
    sy = (h / 2) / abs(dy) if dy else 1e9
    s = min(sx, sy)
    return cx + dx * s, cy + dy * s


def _box(c, cx, cy, w, h, title, subtitle, accent, fill="#0F1730"):
    c.setFillColor(colors.HexColor(fill))
    c.setStrokeColor(colors.HexColor(accent))
    c.setLineWidth(1.1)
    c.roundRect(cx - w / 2, cy - h / 2, w, h, 5, stroke=1, fill=1)
    c.setFillColor(colors.HexColor("#E8ECFF"))
    c.setFont("Helvetica-Bold", 8.4)
    c.drawCentredString(cx, cy + (3 if subtitle else 0), title)
    if subtitle:
        c.setFillColor(colors.HexColor("#93A1CC"))
        c.setFont("Helvetica", 6.4)
        c.drawCentredString(cx, cy - 7, subtitle)


def draw_erd(c, width, height):
    fact_w, fact_h = 132, 40
    fact = (width / 2, height / 2)
    sat_w, sat_h = 92, 30
    satellites = [
        ("Items", "item_nbr (PK)", 0.14, 0.86),
        ("DimDate", "Date (PK)", 0.50, 0.94),
        ("Stores", "store_nbr (PK)", 0.86, 0.86),
        ("Transactions", "date + store_nbr", 0.86, 0.14),
        ("Oil", "date (PK)", 0.50, 0.06),
        ("Holidays", "date + locale", 0.14, 0.14),
    ]

    for name, subtitle, fx, fy in satellites:
        cx, cy = width * fx, height * fy
        sx, sy = _edge(fact[0], fact[1], fact_w, fact_h, cx, cy)
        ex, ey = _edge(cx, cy, sat_w, sat_h, fact[0], fact[1])
        c.setStrokeColor(colors.HexColor("#4A5A7A"))
        c.setLineWidth(1)
        c.line(ex, ey, sx, sy)
        c.setFillColor(colors.HexColor("#93A1CC"))
        c.setFont("Helvetica-Bold", 6.5)
        dy = 4 if cy > fact[1] else -11
        c.drawCentredString(ex + (sx - ex) * 0.32, ey + (sy - ey) * 0.32 + dy, "1")
        c.drawCentredString(sx + (ex - sx) * 0.20, sy + (ey - sy) * 0.20 + dy, "*")
        _box(c, cx, cy, sat_w, sat_h, name, subtitle, "#93A1CC")

    _box(c, fact[0], fact[1], fact_w, fact_h, "Sales (fact)", "date x store x item", "#35E0A1", fill="#12203A")


def draw_pipeline(c, width, height):
    boxes = [
        ("Google Drive", "44 parquet / 810 MB", 0.16, 0.78, "#FFC53D"),
        (".cache/cleaned", "raw parquet cache", 0.50, 0.78, "#93A1CC"),
        ("duckdb sample", "10 stores x 237 items", 0.84, 0.78, "#5B3DF0"),
        ("dashboard/data", "6 CSV / 47 MB", 0.84, 0.22, "#35E0A1"),
        ("star_schema.bim", "7 tables / 7 rels", 0.50, 0.22, "#FFC53D"),
        ("Power BI report", "4 pages", 0.16, 0.22, "#FF5D8F"),
    ]
    bw, bh = 128, 34
    for name, subtitle, fx, fy, accent in boxes:
        _box(c, width * fx, height * fy, bw, bh, name, subtitle, accent, fill="#0F1730")

    def arrow(x1, y1, x2, y2):
        c.setStrokeColor(colors.HexColor("#4A5A7A"))
        c.setLineWidth(1.1)
        c.line(x1, y1, x2, y2)
        c.setFillColor(colors.HexColor("#4A5A7A"))
        c.saveState()
        c.translate(x2, y2)
        c.rotate(0 if x2 > x1 else 180)
        c.setFont("Helvetica-Bold", 9)
        c.drawRightString(0, -3, ">")
        c.restoreState()

    arrow(width * 0.16 + bw / 2, height * 0.78, width * 0.50 - bw / 2 - 2, height * 0.78)
    arrow(width * 0.50 + bw / 2, height * 0.78, width * 0.84 - bw / 2 - 2, height * 0.78)
    # elbow down on the right, then back to the left along the bottom row
    c.setStrokeColor(colors.HexColor("#4A5A7A"))
    c.line(width * 0.84, height * 0.78 - bh / 2, width * 0.84, height * 0.22 + bh / 2 + 6)
    arrow(width * 0.84 - bw / 2 - 2, height * 0.22, width * 0.50 + bw / 2 + 4, height * 0.22)
    arrow(width * 0.50 - bw / 2, height * 0.22, width * 0.16 + bw / 2 + 2, height * 0.22)

    c.setFillColor(colors.HexColor("#93A1CC"))
    c.setFont("Helvetica", 6.5)
    c.drawCentredString(width / 2, height * 0.50, "one-way pipeline, re-runnable with the same scripts")


# ------------------------------------------------------------------ content
story: list = []

story += [
    Paragraph(ar("ملخص تنفيذي"), s_h1),
    Spacer(1, 4),
]
story += bullets([
    "البيانات الستة (Favorita cleaned) اتحمّلت من Google Drive: 44 ملف parquet بحجم 809.9 ميجا، "
    "والجدول الأكبر هو train بـ 38 ملف (809.6 ميجا).",
    "اتعملت عيّنة على مستوى الكيانات: 10 فروع × 237 صنف في 33 عائلة × كل الفترة (2013-01-01 إلى 2017-08-15).",
    "الـ 6 جداول اتحولوا لـ 6 ملفات CSV في dashboard/data بحجم 47.0 ميجا و1,586,305 سطر.",
    "اتبنى موديل نجمي (star schema) كامل في dashboard/model/star_schema.bim: 7 جداول، 7 علاقات، 7 مقاسات.",
    "الصفحات الأربع اتخطّطت ومنهم واحدة جديدة (الأعياد والبترول) بدل صفحة التوقعات اللي مالها بيانات.",
    "الثيم dashboard/theme.json مأخوذ من ألوان الموقع الفعلية، والمقاسات الكاملة في dashboard/dax_measures.md.",
])

story += [Spacer(1, 6), h2("1. اللي اتحمّل بالظبط"), p(
    "المصدر: فولدر Google Drive المشترك، ومجلد «1- cleaned data / data_cleaned» اللي فيه مخرجات "
    "Databricks بعد خطوة التنظيف. نزّلت الجداول الستة المستخدمة في الموديل، واستثنيت مجلد test "
    "والـ feature_engineered.")]

story += [Spacer(1, 4), rtl_table(
    ["الجدول", "عدد ملفات parquet", "الحجم (ميجا)"],
    [["train (المبيعات)", "38", "809.64"],
     ["transactions", "2", "0.18"],
     ["items", "1", "0.03"],
     ["oil", "1", "0.01"],
     ["holidays", "1", "0.01"],
     ["stores", "1", "0.00"],
     ["الإجمالي", "44", "809.9"]],
    [USABLE * 0.45, USABLE * 0.27, USABLE * 0.28])]

story += [Spacer(1, 4), Paragraph(ar(
    "ملاحظة تشغيلية: التنزيل اتعطّل مرة واحدة عند الملف 27 بسبب حد استخدام Google Drive، "
    "فالسكربت بيكمّل من حيث وقف (بيتخطى الملفات الموجودة) واتعملت إعادة محاولة تلقائية "
    "لحد ما الـ 38 ملف كملوا. الملفات الخام محفوظة في .cache/cleaned ودي متضافة لـ .gitignore."), s_small)]

story += [PageBreak(), h1("2. العيّنة: إزاي اتاختارت"), p(
    "الحجم الكامل 125.5 مليون سطر مش عملي في Power BI Desktop، والعيّنة العشوائية بتكسر الحبيبة "
    "(يوم × فرع × صنف) وتخلي الموسمية مليانة فجوات وهمية. علشان كده العيّنة اتاخدت على مستوى "
    "الكيانات: فروع كاملة وأصناف كاملة مع كل الفترة الزمنية.")]

story += [Spacer(1, 3)] + bullets([
    "الفروع: 2 من كل نوع من أنواع المتاجر الخمسة (A حتى E) = 10 فروع: 9, 11, 16, 24, 25, 28, 29, 30, 44, 45.",
    "الأصناف: أعلى 8 أصناف مبيعًا في كل عائلة من 33 عائلة = 237 صنف.",
    "الفترة: من 2013-01-01 إلى 2017-08-15 لكامل الـ 1,685 يوم، بدون أي اقتطاع زمني.",
    "اتسابوا زي ما هما: المرتجعات (unit_sales سالبة) و onpromotion الفاضي (18%) — دول جزء من الحقيقة.",
])

story += [Spacer(1, 4), rtl_table(
    ["الملف", "عدد الصفوف", "الحجم (ميجا)"],
    [["sales.csv", "1,568,709", "46.71"],
     ["transactions.csv", "15,781", "0.28"],
     ["oil.csv", "1,218", "0.02"],
     ["holidays.csv", "350", "0.02"],
     ["items.csv", "237", "0.01"],
     ["stores.csv", "10", "0.00"],
     ["الإجمالي", "1,586,305", "47.0"]],
    [USABLE * 0.45, USABLE * 0.27, USABLE * 0.28])]

story += [PageBreak(), h1("3. الموديل النجمي والعلاقات")]
story += [p("الشكل: fact واحد أساسي (Sales) + جدولين أبعاد + جدول تاريخ محسوب، "
            "وحوليهم جدولين حقيقة أصغر (Transactions و Oil) وجدول مرجعي للأعياد، "
            "وكلهم مربوطين بالتاريخ.")]
story += [Spacer(1, 6), Diagram(draw_erd, USABLE, 230), Spacer(1, 6)]

story += [rtl_table(
    ["من (الابن)", "إلى (الأب)", "المفتاح", "الكارديناليتي"],
    [["Sales", "Items", "item_nbr", "* : 1"],
     ["Sales", "Stores", "store_nbr", "* : 1"],
     ["Sales", "DimDate", "date → Date", "* : 1"],
     ["Transactions", "Stores", "store_nbr", "* : 1"],
     ["Transactions", "DimDate", "date → Date", "* : 1"],
     ["Oil", "DimDate", "date → Date", "* : 1"],
     ["Holidays", "DimDate", "date → Date", "* : 1"]],
    [USABLE * 0.24, USABLE * 0.24, USABLE * 0.30, USABLE * 0.22])]

story += [Spacer(1, 6), h2("قيدين مهمين لازم تعرفهم"), ] + bullets([
    "transactions مفتاحه مركّب (date + store_nbr)، وPower BI مش بيسمح بعلاقة على عمودين، "
    "فبنيته كـ fact مستقل مربوط بالتاريخ والفرع — بيسمح بحساب الفواتير والوحدات لكل فاتورة "
    "على مستوى اليوم/الفرع، ومش بيتفلتر على المنتجات.",
    "holidays مالوش store_nbr، فمفيش علاقة مباشرة بينه وبين Sales؛ الفلترة بالتاريخ بتنزّل "
    "صفوف holidays بس ومش بتنزّل المبيعات. لو احتجنا فلتر «مبيعات أيام العطل» لازم جدول وسيط "
    "بحبيبة (يوم × فرع) و9 أعلام 0/1 ومستبعد منه transferred = true.",
])

story += [PageBreak(), h1("4. خط الأنابيب (إزاي البيانات مشيت)")]
story += [Spacer(1, 4), Diagram(draw_pipeline, USABLE, 175), Spacer(1, 8)]
story += bullets([
    "تحميل: download_cleaned_sample.py بينزّل parquet بالجدول اللي تحدده، وبيكمّل تلقائيًا بعد أي انقطاع.",
    "عيّنة: build_powerbi_sample.py بيستخدم duckdb على الملفات الخام، بيختار الفروع والأصناف، "
    "وبيكتب الـ 6 CSV مباشرة في dashboard/data.",
    "موديل: build_star_schema_model.py بيولّد star_schema.bim (TMSL) بالجداول والعلاقات والمقاسات، "
    "وكل partition بيقرأ ملف الـ CSV بمساره الكامل، فمفيش parameter وسيط.",
    "التقرير: الصفحات الـ 4 في Dashboard.pbix بتقرأ الـ CSV عبر الموديل — التحديث بيحتاج "
    "إعادة تشغيل نفس السكربتات بس.",
])

story += [PageBreak(), h1("5. صفحات الداشبورد (4 صفحات)"), p(
    "الخطة الأصلية كانت 5 صفحات فيها صفحة Forecasting & Inventory وصفحة ML Performance. "
    "الصفحتين دول مالهمش بيانات: مفيش جدول forecasts ولا inventory (stock / lead time / service level) "
    "في الموديل الحالي. فالصفحات الـ 4 المعتمدة هي:")]
story += [Spacer(1, 5)]

pages = [
    ("الصفحة 1 — Executive Overview",
     "ملخص قرار للجنة: شكل المبيعات باختصار في 5 ثواني.",
     "Net Units، Total Transactions، Average Daily Units، Active Stores (10)، Active Products (237)، Net Units YoY %.",
     "خط اتجاه الوحدات شهريًا، توزيع الوحدات على العائلات (Bar)، أكبر 5 فروع (Bar أفقي). "
     "فلاتر أعلى الصفحة: التاريخ، الفرع، العائلة.",
     "بتجاوب على: «إحنا فين؟» — الأرقام الكبيرة + اتجاه + مصدر الحجم."),
    ("الصفحة 2 — Sales & Seasonality",
     "فهم سلوك الطلب والموسمية، وهنا بيبان قوة بيانات Favorita.",
     "Net Units، Average Daily Units، Net Units MoM %، Net Units YoY %، Return Rate %.",
     "Excel/Matrix حراري للشهر × يوم الأسبوع، اتجاه يومي، مقارنة الفروع، أفضل وأضعف الأصناف، "
     "ومقارنة سنة بسنة (YoY) بنفس الفترة.",
     "بتجاوب على: «إمتى بتبيع أكتر وإمتى أقل؟» — والخريطة الحرارية هي أقوى visual في التقرير."),
    ("الصفحة 3 — Promotion Impact (observed)",
     "تحليل العروض مع فصل صريح بين التأثير المُلاحَظ والتأثير السببي.",
     "Promo Share %، Promo Coverage %، Promo Lift % (observed)، Promo Units.",
     "مقارنة وحدات العرض مقابل غير العرض، الـ lift حسب العائلة، حسب الفرع، وحسب الشهر، "
     "وجداول للعائلات اللي العرض فيها بيصنع فرق واضح.",
     "بتجاوب على: «هل العرض بيرفع البيع؟ وبكام؟» — مع تنبيه إن الرقم ملاحَظ مش سببي."),
    ("الصفحة 4 — Holidays & External Factors",
     "الصفحة الجديدة بدل صفحة التوقعات: العوامل الخارجية اللي بتخلط التحليل.",
     "Holiday Days، Units on Holiday Days، Holiday Lift %، Average Oil Price.",
     "وحدات أيام العطل مقابل الأيام العادية (وطني/إقليمي/محلي)، أثر transferred، "
     "علاقة سعر البترول بالوحدات (خط/Scatter شهري)، وتقاطع promo × holiday.",
     "بتجاوب على: «إيه اللي غير العرض كمان؟» — وبتدّي دليل عملي إن العرض مش السبب الوحيد، "
     "وده اللي بيخلي تحليل الصفحة 3 مقنع."),
]
for title, goal, kpis, visuals, answer in pages:
    block = [
        Paragraph(ar(title), s_h2),
        Paragraph(ar("الهدف: " + goal), s_body),
        Paragraph(ar("الأرقام (KPIs): " + kpis), s_body),
        Paragraph(ar("الرسومات: " + visuals), s_body),
        Paragraph(ar("بتعبر عن إيه: " + answer), s_body),
        Spacer(1, 4),
    ]
    story += [KeepTogether(block)]

story += [PageBreak(), h1("6. المقاسات (DAX)"), p(
    "المقاسات مكتوبة كاملة في dashboard/dax_measures.md، والملخص هنا:")]
story += [Spacer(1, 4), rtl_table(
    ["المقاس", "الجدول", "المعنى"],
    [["Net Units", "Sales", "مجموع الوحدات (صافي، المرتجعات داخلة)"],
     ["Return Rate %", "Sales", "المرتجعات ÷ الوحدات الموجبة"],
     ["Total Transactions", "Transactions", "عدد الفواتير — مش بيتفلتر على المنتجات"],
     ["Units per Transaction", "Sales", "الوحدات ÷ الفواتير"],
     ["Average Daily Units", "Sales", "الوحدات ÷ عدد أيام الفترة"],
     ["Net Units YoY %", "Sales", "مقارنة بنفس الفترة من السنة السابقة"],
     ["Promo Coverage %", "Sales", "نسبة الأسطر اللي في عرض"],
     ["Promo Lift % (observed)", "Sales", "فرق متوسط السطر في العرض عن غيره (ملاحَظ)"],
     ["Holiday Lift %", "Holidays", "فرق متوسط اليوم في العطلة عن اليوم العادي"],
     ["Average Oil Price", "Oil", "متوسط سعر البترول في الفترة"]],
    [USABLE * 0.30, USABLE * 0.18, USABLE * 0.52])]

story += [Spacer(1, 6), Paragraph(ar(
    "تصحيح مهم على الخطة الأصلية: Total Transactions مكانه جدول Transactions وليس FactSales، "
    "لأن transactions مش عمود في جدول المبيعات. وكذلك Sales Growth % اللي مكتوب بـ DATEADD شهر "
    "هو نمو شهري (MoM) ولازم يتسمى كده، والنمو السنوي بيتحسب بـ SAMEPERIODLASTYEAR."), s_small)]

story += [PageBreak(), h1("7. فحوصات الجودة اللي اتعملت")]
story += [rtl_table(
    ["الفحص", "النتيجة"],
    [["صفوف مكررة على الحبيبة (تاريخ × فرع × صنف)", "0"],
     ["فروع أو أصناف مش موجودة في الأبعاد", "0 / 0"],
     ["مدى تواريخ المبيعات", "2013-01-01 إلى 2017-08-15"],
     ["onpromotion فاضي", "283,362 من 1,568,709 (18%)"],
     ["وحدات سالبة (مرتجعات)", "192 — محفوظة زي ما هي"],
     ["oil", "1,218 يوم، بدون قيم فاضية"],
     ["holidays", "350 صف، منهم 12 transferred = true"],
     ["تغطية الأنواع", "A حتى E — 2 لكل نوع"]],
    [USABLE * 0.60, USABLE * 0.40])]

story += [Spacer(1, 8), h1("8. كل الخطوات اللي اتعملت")]
steps = [
    "فحص المشروع: الداشبورد الأصلي كان فاضي (1 صفحة، DataModel 8.8 كيلوبايت) وموديله 73 جدول metadata، "
    "ومفيش أي جدول بيانات فيه.",
    "تحديد الستة جداول ومصادرها: items و stores كانوا موجودين محليًا، والأربعة الباقيين على Azure.",
    "تجربة الوصول لـ Azure (az CLI / Databricks CLI / SAS) — مفيش أي أداة أو مفتاح على الجهاز، فاترفض المسار ده.",
    "الوصول لفولدر Google Drive المشترك وقراءة قائمة 276 ملف من غير تحميل الكل.",
    "تحميل الجداول الستة فقط (44 ملف parquet / 810 ميجا)، واستثناء test و feature_engineered.",
    "إعادة محاولة تلقائية بعد انقطاع Drive عند الملف 27 لحد إكمال الـ 38 ملف.",
    "قراءة الـ schema الفعلي لكل جدول بـ duckdb والتأكد من الأعمدة والأنواع.",
    "كتابة سكربت العيّنة: 10 فروع (2 لكل نوع) × أعلى 8 أصناف لكل عائلة × كل الفترة.",
    "إنتاج 6 ملفات CSV في dashboard/data بحجم 47 ميجا و1,586,305 سطر.",
    "كتابة مولد الموديل النجمي: 7 جداول، 7 علاقات، 7 مقاسات، و DimDate محسوب بـ CALENDAR.",
    "تشغيل فحوصات الجودة (تكرار، أيتام، تواريخ، قيم فاضية، مرتجعات) وكلها عدّت.",
    "كتابة التوثيق: dashboard/data_model.md و dashboard/dax_measures.md و dashboard/theme.json.",
]
story.append(_index_table([str(i) for i in range(1, len(steps) + 1)], steps))

story += [Spacer(1, 8), h1("9. القيود والخطوة الجاية")]
story += bullets([
    "الـ star_schema.bim اتولّد ومتحققش منه داخل Tabular Editor أو Power BI — أول Refresh هو الاختبار الحقيقي.",
    "مفيش بيانات مخزون أو أسعار بيع أو تكلفة، فما ينفعش نطلع Reorder Quantity كقرار تشغيلي.",
    "مفيش جدول forecasts، فصفحة ML Performance وصفحة Forecasting مؤجلتين لحد ما الموديل يخرج ملف توقعات.",
    "holidays فيها تواريخ برّه مدى DimDate (2012 وديسمبر 2017) — بتظهر بتاريخ فاضي في الفلترة.",
    "الخطوة الجاية: بناء الصفحات الأربع في Power BI Desktop على الموديل، وتعلّم DimDate كـ Date table.",
])


# ------------------------------------------------------------------ pages
def cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, W, H, stroke=0, fill=1)
    canvas.setFillColor(PANEL)
    canvas.roundRect(MARGIN, H - 210, USABLE, 130, 10, stroke=0, fill=1)
    canvas.setStrokeColor(GREEN)
    canvas.setLineWidth(2)
    canvas.line(MARGIN, H - 210, MARGIN + 120, H - 210)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 34)
    canvas.drawString(MARGIN + 18, H - 125, "StockSense")
    canvas.setFillColor(GREEN)
    canvas.setFont("Helvetica", 15)
    canvas.drawString(MARGIN + 18, H - 148, "Dashboard Data Report")
    canvas.setFillColor(colors.HexColor("#93A1CC"))
    canvas.setFont("Helvetica", 9.5)
    canvas.drawString(MARGIN + 18, H - 172, "six source tables  |  star schema  |  four report pages")
    canvas.setFillColor(colors.HexColor("#E8ECFF"))
    canvas.setFont("AR", 11)
    canvas.drawRightString(W - MARGIN, H - 240, ar("تقرير: البيانات، العيّنة، الموديل، والصفحات"))
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#93A1CC"))
    canvas.drawString(MARGIN, 60, "dashboard/data  |  dashboard/model/star_schema.bim  |  dashboard/theme.json")
    canvas.drawRightString(W - MARGIN, 60, "StockSense Analytics")
    canvas.restoreState()


def later(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(GREEN)
    canvas.rect(0, H - 6, W, 6, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#93A1CC"))
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(MARGIN, 28, "StockSense — Dashboard Data Report")
    canvas.drawRightString(W - MARGIN, 28, f"{doc.page}")
    canvas.restoreState()


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(OUT), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=MARGIN, bottomMargin=MARGIN,
                          title="StockSense Dashboard Data Report", author="StockSense",
                          creator="StockSense", producer="StockSense")
    frame_cover = Frame(MARGIN, MARGIN, USABLE, H - 2 * MARGIN, id="cover")
    frame_body = Frame(MARGIN, MARGIN + 10, USABLE, H - 2 * MARGIN - 10, id="body")
    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[frame_cover], onPage=cover),
        PageTemplate(id="Body", frames=[frame_body], onPage=later),
    ])
    from reportlab.platypus import NextPageTemplate

    flow = [NextPageTemplate("Body"), PageBreak()] + story
    doc.build(flow)
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
