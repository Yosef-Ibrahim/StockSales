"""Builds the PDF the help chatbot answers from.

Edit the text below and re-run:  python scripts/build_knowledge_base.py
Rules the chatbot relies on: keep numbered headings ("1. Title") and write every fact as its own bullet.
"""
import math
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, HRFlowable, PageBreak, Paragraph, SimpleDocTemplate

OUT = Path(__file__).resolve().parents[1] / "docs/knowledge_base/StockSense_Knowledge_Base.pdf"
W, H = A4
NAVY, GREEN, AMBER, INK = (colors.HexColor(c) for c in ("#0a1226", "#1fae7c", "#f2a900", "#1c2440"))
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=NAVY, spaceBefore=12, spaceAfter=3)
BUL = ParagraphStyle("u", fontName="Helvetica", fontSize=10.5, leading=15, textColor=INK, leftIndent=14, bulletIndent=2, spaceAfter=6)
S = []


def h1(t):
    S.extend([CondPageBreak(5 * cm), Paragraph(t, H1), HRFlowable(width="100%", thickness=1.4, color=AMBER, spaceAfter=8)])


def fmt(t):
    m = re.match(r"^Q: (.+?\?) A: (.+)$", t)
    if m:
        return f"<b>Q: {m.group(1)}</b><br/>A: {m.group(2)}"
    return re.sub(r"^([A-Z][A-Za-z ]{1,28}):", r"<b>\1:</b>", t)


def ul(items):
    for t in items:
        S.append(Paragraph(fmt(t), BUL, bulletText="\u2022"))


# ---------------------------------------------------------------- content
h1("1. About StockSense")
ul(["StockSense helps supermarkets and retail stores decide how much of each product to order and which products to promote. "
    "It turns past sales into demand forecasts and turns forecasts into clear order recommendations.",
    "It solves three common problems: not knowing how much of each product to order, overstocking or understocking compared with "
    "real demand, and not knowing which products make good promotion candidates or how much extra a promotion will sell.",
    "The website has three tools. Demand Forecast predicts daily sales for a product in a store. Promotion Impact estimates how many "
    "extra units a promotion will sell. Procurement Plan tells you how much to order.",
    "Every tool asks for a few simple inputs such as the store, the product and the dates. You pick from lists and date pickers, "
    "so nothing you type can be misunderstood.",
    "The help chat, the round icon at the bottom right of every page, explains any page, field or result."])

h1("2. Using the Website")
ul(["Start page: the first screen welcomes you. Press Get started, or choose one of the three tool cards, to open a tool.",
    "Moving between tools: use the tabs at the top of the page. Press the StockSense logo to return to the start page.",
    "Help chat: press the round icon at the bottom right to open it, type your question and press Enter or the arrow button. "
    "The suggested questions change with the page you are on.",
    "New chat: press the plus button at the top of the help chat to start a fresh conversation.",
    "Chat history: press the clock button to see your earlier chats. Open one to continue it, or delete it with the cross. "
    "Chats are saved in this browser only.",
    "Back: when the history list is open, press the back arrow to return to the conversation. Press the cross to close the help chat."])

h1("3. Demand Forecast")
ul(["Purpose: Demand Forecast predicts how many units of a product a store will sell each day, so you can plan how much to order.",
    "Store: the store to forecast. Choose one of the 54 stores. Its city and type help make the forecast more accurate.",
    "Product family: the group of products, for example BEVERAGES or DAIRY. If you do not enter an item number, the result is the "
    "total for the whole family in that store.",
    "Item number: optional. Enter it to forecast one exact product. It takes priority over the product family, and the page shows "
    "the item's family and whether it is perishable.",
    "Start date: the first day you want a forecast for.",
    "Days to forecast: how many days to predict, from 1 to 16.",
    "Promotion planned: switch it on if the product will be on promotion during these days. Promotions raise sales, so telling the "
    "tool in advance gives a better forecast.",
    "Result: a bar chart with one bar for each day showing the expected units sold."])

h1("4. Promotion Impact")
ul(["Purpose: Promotion Impact estimates how many extra units a promotion will sell compared with not running it.",
    "Product family: the group of products you want to promote.",
    "Store type: the store format, from A to E. Leave it on All store types to include every store.",
    "Promotion start and end: the first and last day of the planned promotion. The end date cannot be before the start date.",
    "Result: the units you would sell without the promotion (the baseline), the units with the promotion, the extra units (the lift) "
    "and the lift in percent.",
    "Lift: the extra sales caused by a promotion. A lift of 30 percent means the promotion is expected to sell 30 percent more than usual.",
    "Use it to compare product families, choose the best candidates for a promotion and plan the extra stock a promotion needs.",
    "Promotions are hard to measure because stores often promote products that already sell well. The estimate takes this into account."])

h1("5. Procurement Plan")
ul(["Purpose: Procurement Plan tells you how much of a product to order, based on the forecast and the stock you have.",
    "Store and item number: the store placing the order and the product to order.",
    "Order date: the day you place the order.",
    "Stock on hand: the units you have right now, on the shelf and in the back room.",
    "Already on order: units you ordered earlier that have not been delivered yet.",
    "Lead time: the number of days between placing an order and receiving it.",
    "Days between orders: how often you place an order for this product.",
    "Service level: how sure you want to be of not running out of stock. 95 percent is a common choice. A higher level keeps more "
    "safety stock, which costs more but lowers the risk of empty shelves.",
    "Promotion planned: switch it on if the product will be on promotion, because sales will be higher.",
    "Result: the expected demand for the period, the safety stock, the reorder point and the recommended order quantity."])

h1("6. Key Ideas")
ul(["Demand forecast: an estimate of how many units customers will buy in the coming days.",
    "Baseline: the sales expected without a promotion.",
    "Promotion lift: the extra sales a promotion creates compared with the baseline.",
    "Lead time: the days between ordering and delivery. During this time you must cover demand from the stock you have.",
    "Safety stock: extra stock kept to protect against sales being higher than forecast or deliveries being late.",
    "Reorder point: the stock level at which you should place a new order. Reorder point = demand during lead time + safety stock.",
    "Order quantity: how much to order now. Order quantity = forecast demand over the lead time and the days between orders + safety "
    "stock - stock on hand - stock already on order. It is never below zero.",
    "Service level: the chance of not running out of stock during the lead time. Higher service levels need more safety stock.",
    "Perishable products: products that spoil quickly, such as bread or dairy. Order smaller amounts more often, because overstock turns into waste.",
    "Overstock and understock: overstock ties up money and storage and can cause waste. Understock means lost sales and unhappy "
    "customers. The tools help you balance the two."])

h1("7. Tips for Better Results")
ul(["Choose the exact store and product you are planning for.",
    "Enter your current stock counts, not estimates.",
    "Keep the lead time realistic. Late deliveries are a common cause of empty shelves.",
    "Switch on Promotion planned whenever a promotion is coming, even a small one.",
    "Forecast no further than 16 days ahead."])

h1("8. Frequently Asked Questions")
ul(["Q: What is StockSense? A: StockSense is a website that helps stores forecast demand, measure the effect of promotions and plan how much to order.",
    "Q: What can I do with StockSense? A: Use Demand Forecast to predict daily sales, Promotion Impact to see how many extra units a "
    "promotion will sell, and Procurement Plan to find out how much to order.",
    "Q: Do I need to type anything? A: Only numbers such as stock and lead time. Everything else is chosen from lists and date pickers.",
    "Q: How many days can I forecast? A: Up to 16 days at a time.",
    "Q: What does promotion planned mean? A: It tells the tool that the product will be on promotion, because promotions raise sales.",
    "Q: Which stores and products can I choose? A: You can choose from 54 stores and 33 product families, or enter an exact item number.",
    "Q: Why does Procurement Plan ask for my stock? A: The order quantity depends on what you already have and what is already on its way, "
    "so only the missing amount is ordered.",
    "Q: What is a good service level? A: 95 percent is a common choice. Use a higher level for products that must never run out.",
    "Q: What if a tool says it is not available yet? A: The service behind that tool is not connected at the moment. "
    "Your entries are fine, so try again later.",
    "Q: How do I start a new chat or see old chats? A: Use the plus button for a new chat and the clock button for your history. "
    "Chats are saved in this browser.",
    "Q: Why does the help chat not answer my question? A: It only knows about StockSense. Try asking about a tool, a field or a term "
    "such as lift or safety stock."])


# ---------------------------------------------------------------- pages
def cover(c, d):
    c.setFillColor(NAVY); c.rect(0, 0, W, H, stroke=0, fill=1)
    n = 34
    for i in range(n):
        h = 70 + 170 * (.5 + .5 * math.sin(i * .5) * math.cos(i * .17))
        c.setFillColor(AMBER if i % 6 == 0 else GREEN); c.setFillAlpha(.55)
        c.roundRect(i * W / n + 3, 0, W / n - 6, h, 3, stroke=0, fill=1)
    c.setFillAlpha(1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 46)
    c.drawString(2.2 * cm, H - 9 * cm, "StockSense")
    c.setFillColor(AMBER); c.setFont("Helvetica", 20); c.drawString(2.2 * cm, H - 10.4 * cm, "Guide")
    c.setFillColor(colors.HexColor("#c9d3f5")); c.setFont("Helvetica", 11)
    c.drawString(2.2 * cm, H - 12.2 * cm, "Forecast demand, measure promotion impact and plan what to order.")


def later(c, d):
    c.setFillColor(GREEN); c.rect(0, H - .35 * cm, W, .35 * cm, stroke=0, fill=1)


OUT.parent.mkdir(parents=True, exist_ok=True)
SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                  title="StockSense Guide", author="StockSense", creator="StockSense", producer="StockSense").build(
    [PageBreak()] + S, onFirstPage=cover, onLaterPages=later)
print("Wrote", OUT)
