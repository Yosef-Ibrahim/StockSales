"""Slice the cleaned Favorita parquet into the six CSVs the dashboard reads.

The sample keeps whole entities instead of random rows: a handful of stores
(two per store type) and the best-selling items per family, always over the
full date range.  That keeps the (date, store, item) grain and the seasonality
intact while staying small enough for a Power BI import.

Run ``scripts/download_cleaned_sample.py --tables train`` first.

Usage:
    python scripts/build_powerbi_sample.py
    python scripts/build_powerbi_sample.py --stores 10 --items-per-family 8
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
CLEANED = ROOT / ".cache" / "cleaned"
OUT = ROOT / "dashboard" / "data"


def csv_size(path: Path) -> str:
    size = path.stat().st_size
    return f"{size / 1e6:.1f} MB" if size >= 1e6 else f"{size / 1e3:.0f} KB"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cleaned", default=str(CLEANED))
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--stores", type=int, default=10, help="stores kept, spread over all store types")
    parser.add_argument("--items-per-family", type=int, default=8)
    args = parser.parse_args(argv)

    cleaned = Path(args.cleaned)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for table in ("train", "items", "stores", "transactions", "oil", "holidays"):
        if not list((cleaned / table).glob("*.parquet")):
            print(f"missing {table}: run scripts/download_cleaned_sample.py --tables {table}")
            return 1

    def src(table: str) -> str:
        return (cleaned / table / "*.parquet").as_posix().replace("'", "''")

    con = duckdb.connect()
    started = time.time()

    print("reading schemas ...", flush=True)
    columns = {row[0] for row in con.execute(f"describe select * from read_parquet('{src('train')}')").fetchall()}
    fact_columns = [c for c in ("date", "store_nbr", "item_nbr", "unit_sales", "onpromotion") if c in columns]
    print("train columns:", ", ".join(sorted(columns)))

    print(f"picking {args.stores} stores (2 per type) ...", flush=True)
    con.execute(
        f"""
        CREATE TABLE picked_stores AS
        SELECT store_nbr FROM (
            SELECT store_nbr,
                   row_number() OVER (PARTITION BY type ORDER BY cluster, store_nbr) AS rn
            FROM read_parquet('{src('stores')}')
        ) WHERE rn <= 2
        ORDER BY store_nbr
        """
    )
    picked = con.execute("SELECT store_nbr FROM picked_stores").fetchall()
    print("stores:", [row[0] for row in picked])

    print(f"picking top {args.items_per_family} items per family ...", flush=True)
    con.execute(
        f"""
        CREATE TABLE picked_items AS
        WITH vol AS (
            SELECT item_nbr, SUM(unit_sales) AS units
            FROM read_parquet('{src('train')}')
            WHERE date >= DATE '2016-01-01'
              AND store_nbr IN (SELECT store_nbr FROM picked_stores)
            GROUP BY item_nbr
        ), ranked AS (
            SELECT v.item_nbr,
                   i.family,
                   row_number() OVER (PARTITION BY i.family ORDER BY v.units DESC) AS rn
            FROM vol v JOIN read_parquet('{src('items')}') i USING (item_nbr)
        )
        SELECT item_nbr FROM ranked WHERE rn <= {args.items_per_family} ORDER BY item_nbr
        """
    )
    item_count = con.execute("SELECT count(*) FROM picked_items").fetchone()[0]
    families = con.execute(
        f"SELECT count(DISTINCT family) FROM read_parquet('{src('items')}') WHERE item_nbr IN (SELECT item_nbr FROM picked_items)"
    ).fetchone()[0]
    print(f"items: {item_count:,} across {families} families")

    print("writing fact ...", flush=True)
    con.execute(
        f"""
        COPY (
            SELECT {", ".join(fact_columns)}
            FROM read_parquet('{src('train')}')
            WHERE store_nbr IN (SELECT store_nbr FROM picked_stores)
              AND item_nbr IN (SELECT item_nbr FROM picked_items)
            ORDER BY date, store_nbr, item_nbr
        ) TO '{(out / "sales.csv").as_posix()}' (HEADER, DELIMITER ',')
        """
    )

    print("writing dimensions and small facts ...", flush=True)
    con.execute(
        f"""COPY (SELECT * FROM read_parquet('{src('stores')}')
                WHERE store_nbr IN (SELECT store_nbr FROM picked_stores) ORDER BY store_nbr)
            TO '{(out / "stores.csv").as_posix()}' (HEADER, DELIMITER ',')"""
    )
    con.execute(
        f"""COPY (SELECT * FROM read_parquet('{src('items')}')
                WHERE item_nbr IN (SELECT item_nbr FROM picked_items) ORDER BY item_nbr)
            TO '{(out / "items.csv").as_posix()}' (HEADER, DELIMITER ',')"""
    )
    con.execute(
        f"""COPY (SELECT * FROM read_parquet('{src('transactions')}')
                WHERE store_nbr IN (SELECT store_nbr FROM picked_stores) ORDER BY date, store_nbr)
            TO '{(out / "transactions.csv").as_posix()}' (HEADER, DELIMITER ',')"""
    )
    con.execute(
        f"""COPY (SELECT * FROM read_parquet('{src('oil')}') ORDER BY date)
            TO '{(out / "oil.csv").as_posix()}' (HEADER, DELIMITER ',')"""
    )
    con.execute(
        f"""COPY (SELECT * FROM read_parquet('{src('holidays')}') ORDER BY date, locale, locale_name)
            TO '{(out / "holidays.csv").as_posix()}' (HEADER, DELIMITER ',')"""
    )

    print(f"\nwrote to {out} in {time.time() - started:.0f}s")
    total_rows = 0
    for name in ("sales", "items", "stores", "transactions", "oil", "holidays"):
        path = out / f"{name}.csv"
        rows = con.execute(f"SELECT count(*) FROM read_csv_auto('{path.as_posix()}')").fetchone()[0]
        total_rows += rows
        print(f"  {name + '.csv':<20} {rows:>10,} rows  {csv_size(path):>10}")
    print(f"  {'total':<20} {total_rows:>10,} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
