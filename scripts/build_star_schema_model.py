"""Generate the star-schema Tabular model (TMSL) for the dashboard.

Writes ``dashboard/model/star_schema.bim`` from the six CSVs in
``dashboard/data``: one fact (Sales) plus Stores, Items and a calculated
DimDate, with Transactions and Oil as smaller fact tables and Holidays hanging
off the date dimension.

Open it with Tabular Editor against ``Dashboard.pbix`` (File > Open > Model
from File, copy the tables, paste into the connected Power BI model, then
CTRL+S). Each partition embeds the absolute CSV path, so re-run this script
with --data if the folder moves.

Usage:
    python scripts/build_star_schema_model.py
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "dashboard" / "data"
DEFAULT_OUT = ROOT / "dashboard" / "model" / "star_schema.bim"

# (column, kind, format) -- kind drives both the M type and the model dataType
SALES = [("date", "date", None), ("store_nbr", "int", None), ("item_nbr", "int", None),
         ("unit_sales", "double", "#,0.00"), ("onpromotion", "bool", None)]
ITEMS = [("item_nbr", "int", "0"), ("family", "string", None), ("class", "int", "0"), ("perishable", "int", "0")]
STORES = [("store_nbr", "int", "0"), ("city", "string", None), ("state", "string", None),
          ("type", "string", None), ("cluster", "int", "0")]
TRANSACTIONS = [("date", "date", None), ("store_nbr", "int", None), ("transactions", "int", "#,0")]
OIL = [("date", "date", None), ("dcoilwtico", "double", "#,0.00")]
HOLIDAYS = [("date", "date", None), ("type", "string", None), ("locale", "string", None),
            ("locale_name", "string", None), ("description", "string", None), ("transferred", "bool", None)]

TABLES = [
    ("Sales", "sales.csv", SALES),
    ("Items", "items.csv", ITEMS),
    ("Stores", "stores.csv", STORES),
    ("Transactions", "transactions.csv", TRANSACTIONS),
    ("Oil", "oil.csv", OIL),
    ("Holidays", "holidays.csv", HOLIDAYS),
]

DATA_TYPES = {"date": "dateTime", "int": "int64", "double": "double", "bool": "boolean", "string": "string"}
M_TYPES = {"date": "type date", "int": "Int64.Type", "double": "type number", "bool": "type logical", "string": "type text"}
SUMMARIES = {"date": "none", "int": "none", "double": "sum", "bool": "none", "string": "none"}

RELATIONSHIPS = [
    ("Sales_Items", "Sales", "item_nbr", "Items", "item_nbr"),
    ("Sales_Stores", "Sales", "store_nbr", "Stores", "store_nbr"),
    ("Sales_DimDate", "Sales", "date", "DimDate", "Date"),
    ("Transactions_Stores", "Transactions", "store_nbr", "Stores", "store_nbr"),
    ("Transactions_DimDate", "Transactions", "date", "DimDate", "Date"),
    ("Oil_DimDate", "Oil", "date", "DimDate", "Date"),
    ("Holidays_DimDate", "Holidays", "date", "DimDate", "Date"),
]

MEASURES = {
    "Sales": [
        ("Net Units", "SUM ( Sales[unit_sales] )", "#,0"),
        ("Promo Units", "CALCULATE ( [Net Units], Sales[onpromotion] = TRUE )", "#,0"),
        ("Promo Share %", "DIVIDE ( [Promo Units], [Net Units] )", "0.0%"),
        ("Average Unit Sales", "AVERAGE ( Sales[unit_sales] )", "#,0.00"),
        ("Units per Transaction", "DIVIDE ( [Net Units], [Total Transactions] )", "#,0.00"),
        ("Net Units YoY %",
         "VAR CurrentUnits = [Net Units]\n"
         "VAR PreviousUnits = CALCULATE ( [Net Units], SAMEPERIODLASTYEAR ( DimDate[Date] ) )\n"
         "RETURN DIVIDE ( CurrentUnits - PreviousUnits, PreviousUnits )", "0.0%"),
    ],
    "Transactions": [("Total Transactions", "SUM ( Transactions[transactions] )", "#,0")],
}


def column(name: str, kind: str, fmt: str | None) -> dict:
    col = {"name": name, "dataType": DATA_TYPES[kind], "sourceColumn": name, "summarizeBy": SUMMARIES[kind]}
    if fmt:
        col["formatString"] = fmt
    return col


def m_partition(table: str, filename: str, columns: list[tuple[str, str, str | None]],
                data_dir: Path) -> list[str]:
    typed = [c for c in columns if c[1] != "bool"]
    booleans = [c for c in columns if c[1] == "bool"]

    # Absolute path written literally (no model-level parameter) so single tables
    # can be copy/pasted into another .pbix without a missing-expression error.
    steps = [
        f'Source = Csv.Document(File.Contents("{(data_dir / filename).as_posix()}"), '
        f'[Delimiter=",", Columns={len(columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv])',
        "Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true])",
    ]
    if typed:
        pairs = ", ".join('{{"{0}", {1}}}'.format(name, M_TYPES[kind]) for name, kind, _ in typed)
        steps.append(f"Typed = Table.TransformColumnTypes(Promoted, {{{pairs}}})")
    if booleans:
        previous = "Typed" if typed else "Promoted"
        pairs = ", ".join(
            '{{"{0}", each if Text.Trim(Text.From(_)) = "" then null else '
            'List.Contains({{"true", "1", "yes"}}, Text.Lower(Text.Trim(Text.From(_)))), type logical}}'.format(name)
            for name, _, _ in booleans
        )
        steps.append(f"Flags = Table.TransformColumns({previous}, {{{pairs}}})")
    last_step = steps[-1].split(" = ")[0]
    return ["let", "    " + ",\n    ".join(steps), "in", f"    {last_step}"]


def dim_date() -> dict:
    """Calculated date table.

    A calculated table cannot be given extra calculated columns afterwards, so
    every column is produced inside the table expression itself and is declared
    to the engine as ``calculatedTableColumn``.
    """

    def calc(name: str, data_type: str = "int64", fmt: str | None = None,
             sort_by: str | None = None) -> dict:
        col = {"name": name, "dataType": data_type, "sourceColumn": f"[{name}]",
               "type": "calculatedTableColumn", "summarizeBy": "none"}
        if fmt:
            col["formatString"] = fmt
        if sort_by:
            col["sortByColumn"] = sort_by
        return col

    expression = "\n".join([
        "ADDCOLUMNS (",
        "    CALENDAR ( DATE ( 2013, 1, 1 ), DATE ( 2017, 8, 31 ) ),",
        "    \"Year\", YEAR ( [Date] ),",
        "    \"Quarter\", QUARTER ( [Date] ),",
        "    \"Month\", MONTH ( [Date] ),",
        "    \"Month Name\", FORMAT ( [Date], \"MMM\" ),",
        "    \"Day Of Week\", WEEKDAY ( [Date], 2 ),",
        "    \"Day Name\", FORMAT ( [Date], \"DDD\" ),",
        "    \"Week Of Year\", WEEKNUM ( [Date], 2 ),",
        "    \"Year Month\", YEAR ( [Date] ) * 100 + MONTH ( [Date] ),",
        "    \"Is Weekend\", WEEKDAY ( [Date], 2 ) >= 6",
        ")",
    ])

    return {
        "name": "DimDate",
        "columns": [
            {"name": "Date", "dataType": "dateTime", "sourceColumn": "[Date]",
             "type": "calculatedTableColumn", "formatString": "Short Date", "summarizeBy": "none"},
            calc("Year"),
            calc("Quarter", fmt="\"Q\"0"),
            calc("Month"),
            calc("Month Name", "string", sort_by="Month"),
            calc("Day Of Week"),
            calc("Day Name", "string", sort_by="Day Of Week"),
            calc("Week Of Year"),
            calc("Year Month"),
            calc("Is Weekend", "boolean"),
        ],
        "partitions": [{
            "name": "DimDate",
            "mode": "import",
            "source": {"type": "calculated", "expression": expression},
        }],
    }


def build(data_dir: Path) -> dict:
    tables = []
    for name, filename, columns in TABLES:
        table = {
            "name": name,
            "columns": [column(*c) for c in columns],
            "partitions": [{"name": name, "mode": "import",
                            "source": {"type": "m",
                                       "expression": m_partition(name, filename, columns, data_dir)}}],
        }
        if name in MEASURES:
            table["measures"] = [{"name": m, "expression": expr, "formatString": fmt}
                                 for m, expr, fmt in MEASURES[name]]
        tables.append(table)

    tables.append(dim_date())

    return {
        "name": "StockSense",
        "compatibilityLevel": 1600,
        "model": {
            "culture": "en-US",
            "tables": tables,
            "relationships": [
                {"name": rel, "fromTable": from_table, "fromColumn": from_column,
                 "toTable": to_table, "toColumn": to_column, "crossFilteringBehavior": "oneDirection"}
                for rel, from_table, from_column, to_table, to_column in RELATIONSHIPS
            ],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default=str(DEFAULT_DATA))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args(argv)

    data_dir = Path(args.data).resolve()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    model = build(data_dir)
    out.write_text(json.dumps(model, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB, {time.strftime('%H:%M:%S')})")
    print(f"DataFolder = {data_dir}")
    print(f"tables: {len(model['model']['tables'])} | relationships: {len(model['model']['relationships'])}"
          f" | measures: {sum(len(t.get('measures', [])) for t in model['model']['tables'])}")
    missing = [f for _, f, _ in TABLES if not (data_dir / f).exists()]
    print("missing CSVs:", ", ".join(missing) if missing else "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
