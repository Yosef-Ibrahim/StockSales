"""Download the cleaned Favorita parquet files that Power BI needs.

The shared Google Drive folder holds the Databricks output of the cleaning step
(``1- cleaned data/data_cleaned/<table>/part-*.snappy.parquet``).  This script
pulls only the tables asked for and leaves them as parquet in ``.cache/cleaned``
so ``scripts/build_powerbi_sample.py`` can slice them into CSVs.

Usage:
    python scripts/download_cleaned_sample.py --tables items,stores,oil,holidays,transactions
    python scripts/download_cleaned_sample.py --tables train
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import gdown

FOLDER_ID = "1G5MjBGZjGJDBibumVN1IhPrL4qvt-yvj"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DEST = ROOT / ".cache" / "cleaned"
PATTERN = re.compile(r"1- cleaned data/data_cleaned/([^/]+)/(part-\d+.*\.parquet)$")


def list_cleaned() -> dict[str, list[tuple[str, str]]]:
    """Return {table: [(filename, drive_id), ...]} for the cleaned data only."""
    files = gdown.download_folder(id=FOLDER_ID, skip_download=True, quiet=True)
    tables: dict[str, list[tuple[str, str]]] = {}
    for entry in files:
        match = PATTERN.match(entry.path.replace("\\", "/"))
        if match:
            tables.setdefault(match.group(1), []).append((match.group(2), entry.id))
    return tables


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", default="items,stores,oil,holidays,transactions")
    parser.add_argument("--dest", default=str(DEFAULT_DEST))
    args = parser.parse_args(argv)

    wanted = [name.strip() for name in args.tables.split(",") if name.strip()]
    dest = Path(args.dest)
    available = list_cleaned()
    print("tables on Drive:", ", ".join(f"{k} ({len(v)} parts)" for k, v in sorted(available.items())))

    missing = [name for name in wanted if name not in available]
    if missing:
        print("not found on Drive:", ", ".join(missing))
        return 1

    total = 0
    for name in wanted:
        target = dest / name
        target.mkdir(parents=True, exist_ok=True)
        for filename, drive_id in sorted(available[name]):
            path = target / filename
            if path.exists() and path.stat().st_size:
                print(f"skip   {name}/{filename} ({path.stat().st_size:,} bytes)")
                continue
            print(f"get    {name}/{filename} ...", flush=True)
            result = gdown.download(id=drive_id, output=str(path), quiet=True)
            if not result or not path.exists():
                print(f"FAILED {name}/{filename}", file=sys.stderr)
                return 1
            total += path.stat().st_size
            print(f"  done {path.stat().st_size:,} bytes")

    downloaded = sum(p.stat().st_size for p in dest.rglob("*.parquet") if p.is_file())
    print(f"\nnew this run: {total / 1e6:.1f} MB | cache total: {downloaded / 1e6:.1f} MB in {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
