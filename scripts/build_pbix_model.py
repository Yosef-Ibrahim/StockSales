"""Infer the relational model behind the extracted PBIX metadata tables.

The 73 CSVs written by ``extract_pbix_metadata.py`` are the Analysis Services
metadata collections.  Their foreign keys are encoded in the column names:
a column ``TableID`` points at ``Table.ID``, ``ColumnStorageID`` at
``ColumnStorage.ID``, and so on.  This script reads them back, recovers those
links and renders a self-contained HTML model page plus a relationships CSV.

Usage (from the project root):

    python scripts/build_pbix_model.py
    python scripts/build_pbix_model.py -d outputs/powerbi_exports
"""

from __future__ import annotations

import argparse
import csv
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "dashboard" / "exports"
DEFAULT_HTML = ROOT / "dashboard" / "model.html"

# Columns whose ``...ID`` suffix does not name a single metadata table.
POLYMORPHIC = {"ObjectID", "ObjectType", "MemberID", "SystemTableID", "SecondarySystemTableID"}


def read_index(directory: Path) -> list[dict]:
    with (directory / "_tables_index.csv").open(encoding="utf-8-sig", newline="") as handle:
        return [
            {"table": row["table"], "rows": int(row["rows"]), "file": row["file"]}
            for row in csv.DictReader(handle)
        ]


def read_columns(directory: Path, tables: list[dict]) -> dict[str, list[str]]:
    columns = {}
    for entry in tables:
        with (directory / entry["file"]).open(encoding="utf-8-sig", newline="") as handle:
            header = next(csv.reader(handle))
        columns[entry["table"]] = header
    return columns


def infer_relationships(columns: dict[str, list[str]]) -> list[dict]:
    names = {name.lower(): name for name in columns}
    links = []
    for table, header in columns.items():
        for column in header:
            if column in POLYMORPHIC or column == "ID" or not column.endswith("ID") or len(column) < 4:
                continue
            base = column[:-2]
            parent = names.get(base.lower())
            if not parent or parent == table:
                continue
            links.append({"child": table, "column": column, "parent": parent, "parent_column": "ID"})
    links.sort(key=lambda link: (link["child"], link["column"]))
    return links


def write_relationships(directory: Path, links: list[dict]) -> None:
    path = directory / "_model_relationships.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["child_table", "child_column", "parent_table", "parent_column"])
        for link in links:
            writer.writerow([link["child"], link["column"], link["parent"], link["parent_column"]])


def render_html(directory: Path, tables: list[dict], columns: dict[str, list[str]], links: list[dict], html_path: Path) -> Path:
    outgoing: dict[str, list[dict]] = {name: [] for name in columns}
    incoming: dict[str, int] = {name: 0 for name in columns}
    for link in links:
        outgoing[link["child"]].append(link)
        incoming[link["parent"]] += 1

    filled = [t for t in tables if t["rows"]]
    hubs = sorted(incoming.items(), key=lambda item: item[1], reverse=True)[:8]
    hub_max = hubs[0][1] if hubs and hubs[0][1] else 1

    cards = []
    for entry in sorted(tables, key=lambda t: t["table"]):
        name = entry["table"]
        row_badge = f'<span class="rows filled">{entry["rows"]} صف</span>' if entry["rows"] else '<span class="rows">فاضي</span>'
        fks = "".join(
            f'<li><span class="from">{html.escape(link["column"])}</span>'
            f'<span class="arrow">→</span><code>{html.escape(link["parent"])}</code></li>'
            for link in outgoing[name]
        )
        chips = "".join(f'<span class="chip">{html.escape(c)}</span>' for c in columns[name])
        cards.append(
            f"""
      <article class="card{' has-data' if entry["rows"] else ''}">
        <header><h3>{html.escape(name)}</h3>{row_badge}</header>
        <div class="count">{len(columns[name])} عمود · {len(outgoing[name])} علاقة</div>
        <div class="chips">{chips}</div>
        {f'<ul class="links">{fks}</ul>' if fks else '<ul class="links"><li class="muted">مفيش علاقات صادرة</li></ul>'}
      </article>"""
        )

    link_rows = "".join(
        f"<tr><td><code>{html.escape(link['child'])}</code></td>"
        f"<td>{html.escape(link['column'])}</td>"
        f"<td><code>{html.escape(link['parent'])}</code></td>"
        f"<td>{html.escape(link['parent_column'])}</td></tr>"
        for link in links
    )
    hub_rows = "".join(
        f'<li><span class="hub-name">{html.escape(name)}</span>'
        f'<span class="bar"><i style="width:{max(4, round(value / hub_max * 100))}%"></i></span>'
        f'<span class="hub-value">{value}</span></li>'
        for name, value in hubs
    )
    filled_rows = "".join(
        f'<li><code>{html.escape(t["table"])}</code><span>{t["rows"]} صف</span></li>' for t in filled
    )

    page = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>موديل بيانات Dashboard.pbix</title>
<style>
  :root {{
    --bg:#0f1524; --panel:#161f33; --panel-2:#1b2740; --line:#26334d;
    --text:#e8eefc; --muted:#93a3c0; --accent:#4f8cff; --accent-2:#23d3a6;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--text);
    font-family:"Segoe UI","Tahoma",system-ui,sans-serif; line-height:1.6; }}
  .wrap {{ max-width:1240px; margin:0 auto; padding:32px 20px 64px; }}
  header.page {{ border-bottom:1px solid var(--line); padding-bottom:20px; margin-bottom:28px; }}
  header.page h1 {{ margin:0 0 6px; font-size:28px; }}
  header.page p {{ margin:0; color:var(--muted); font-size:14px; }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin:22px 0 34px; }}
  .stat {{ background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:16px 18px; }}
  .stat b {{ display:block; font-size:26px; font-weight:700; }}
  .stat span {{ color:var(--muted); font-size:13px; }}
  h2 {{ font-size:18px; margin:34px 0 12px; display:flex; align-items:center; gap:8px; }}
  h2::before {{ content:""; width:6px; height:18px; border-radius:3px; background:var(--accent); }}
  .panel {{ background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:18px; overflow:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th,td {{ text-align:right; padding:8px 10px; border-bottom:1px solid var(--line); white-space:nowrap; }}
  th {{ color:var(--muted); font-weight:600; position:sticky; top:0; background:var(--panel); }}
  tr:last-child td {{ border-bottom:none; }}
  code {{ font-family:"Cascadia Code",Consolas,monospace; font-size:12.5px; color:#bcd3ff; }}
  .hubs {{ list-style:none; margin:0; padding:0; display:grid; gap:10px; }}
  .hubs li {{ display:grid; grid-template-columns:160px 1fr 40px; align-items:center; gap:10px; font-size:13px; }}
  .bar {{ background:var(--panel-2); border-radius:6px; height:10px; overflow:hidden; }}
  .bar i {{ display:block; height:100%; background:linear-gradient(90deg,var(--accent),var(--accent-2)); }}
  .hub-value {{ color:var(--muted); text-align:left; }}
  .filled-list {{ list-style:none; margin:0; padding:0; display:flex; flex-wrap:wrap; gap:10px; }}
  .filled-list li {{ background:var(--panel-2); border:1px solid var(--line); border-radius:10px;
    padding:6px 12px; font-size:13px; display:flex; gap:10px; }}
  .filled-list span {{ color:var(--accent-2); }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:14px; }}
  .card {{ background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:16px; }}
  .card.has-data {{ border-color:#2f6d5a; box-shadow:0 0 0 1px rgba(35,211,166,.18) inset; }}
  .card header {{ display:flex; align-items:baseline; justify-content:space-between; gap:8px; }}
  .card h3 {{ margin:0; font-size:15px; }}
  .rows {{ font-size:12px; color:var(--muted); background:var(--panel-2); border-radius:8px; padding:2px 8px; }}
  .rows.filled {{ color:#0b1a16; background:var(--accent-2); font-weight:700; }}
  .count {{ color:var(--muted); font-size:12px; margin:4px 0 10px; }}
  .chips {{ display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px; }}
  .chip {{ font-size:11.5px; color:var(--muted); border:1px solid var(--line); border-radius:6px; padding:1px 6px; }}
  .links {{ list-style:none; margin:0; padding:8px 0 0; border-top:1px dashed var(--line); display:grid; gap:4px; }}
  .links li {{ display:flex; align-items:center; gap:8px; font-size:12.5px; }}
  .from {{ color:var(--muted); }}
  .arrow {{ color:var(--accent); }}
  .muted {{ color:var(--muted); font-size:12.5px; }}
  footer {{ margin-top:40px; color:var(--muted); font-size:12px; border-top:1px solid var(--line); padding-top:16px; }}
</style>
</head>
<body>
<div class="wrap">
  <header class="page">
    <h1>موديل بيانات <code>Dashboard.pbix</code></h1>
    <p>العلاقات مستنتجة من أسماء الأعمدة في الـ metadata: العمود اللي بآخره <code>ID</code> بيربط على الجدول اللي اسمه مطابق لاسم العمود من غير <code>ID</code>. المصدر: <code>{html.escape(directory.relative_to(ROOT).as_posix())}/</code> — والموديل مربوط بـ <code>model/model.bim</code>.</p>
  </header>

  <section class="stats">
    <div class="stat"><b>{len(tables)}</b><span>جدول metadata</span></div>
    <div class="stat"><b>{len(links)}</b><span>علاقة بينهم</span></div>
    <div class="stat"><b>{sum(len(c) for c in columns.values())}</b><span>عمود</span></div>
    <div class="stat"><b>{len(filled)}</b><span>جداول فيها بيانات</span></div>
  </section>

  <h2>أكتر الجداول ارتباطًا بيها</h2>
  <div class="panel"><ul class="hubs">{hub_rows}</ul></div>

  <h2>الجداول اللي فيها بيانات فعلًا</h2>
  <div class="panel"><ul class="filled-list">{filled_rows or '<li class="muted">مفيش</li>'}</ul></div>

  <h2>كل العلاقات ({len(links)})</h2>
  <div class="panel">
    <table>
      <thead><tr><th>الجدول</th><th>العمود</th><th>بيربط على</th><th>العمود الهدف</th></tr></thead>
      <tbody>{link_rows}</tbody>
    </table>
  </div>

  <h2>كل الجداول والأعمدة</h2>
  <div class="grid">{''.join(cards)}</div>

  <footer>
    الموديل ده هو schema الـ metadata بتاع Analysis Services (المخزّن في قاعدة SQLite جوّه الـ DataModel المضغوط بـ XPress9). جداول حقيقة البيانات (<code>Table</code>, <code>Column</code>, <code>Partition</code>, <code>Measure</code>, <code>Relationship</code>) فاضية في الملف ده، علشان كده شكل الموديل هنا هو هيكل الـ metadata مش ستار-سكيما مبيعات.
  </footer>
</div>
</body>
</html>
"""
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(page, encoding="utf-8")
    return html_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-d", "--dir", default=str(DEFAULT_DIR), help="directory with the extracted CSVs")
    parser.add_argument("-o", "--html", default=str(DEFAULT_HTML), help="where to write the model page")
    args = parser.parse_args(argv)

    directory = Path(args.dir)
    if not (directory / "_tables_index.csv").exists():
        print(f"Run scripts/extract_pbix_metadata.py first: {directory / '_tables_index.csv'} is missing")
        return 1

    tables = read_index(directory)
    columns = read_columns(directory, tables)
    links = infer_relationships(columns)
    write_relationships(directory, links)
    page = render_html(directory, tables, columns, links, Path(args.html))
    print(f"Tables: {len(tables)} | columns: {sum(len(c) for c in columns.values())} | relationships: {len(links)}")
    print(f"Relationships CSV: {directory / '_model_relationships.csv'}")
    print(f"Model page:        {page}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
