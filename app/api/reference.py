"""Stores and items reference data: fills the website dropdowns and validates inputs."""
import csv
from functools import lru_cache
from pathlib import Path

from fastapi import HTTPException

DIR = Path(__file__).resolve().parents[2] / "data/reference"


@lru_cache
def _rows(name):
    with open(DIR / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@lru_cache
def _items():
    return {int(r["item_nbr"]): r for r in _rows("items.csv")}


def stores():
    return [{"store_nbr": int(r["store_nbr"]), "city": r["city"], "state": r["state"],
             "type": r["type"], "cluster": int(r["cluster"])} for r in _rows("stores.csv")]


def families():
    count = {}
    for r in _items().values():
        count[r["family"]] = count.get(r["family"], 0) + 1
    return [{"family": f, "items": n} for f, n in sorted(count.items())]


def item(n):
    return _items().get(n)


def check(store_nbr=None, item_nbr=None, family=None):
    if store_nbr is not None and store_nbr not in {s["store_nbr"] for s in stores()}:
        raise HTTPException(422, f"Unknown store {store_nbr}.")
    if item_nbr is not None and item_nbr not in _items():
        raise HTTPException(422, f"Unknown item number {item_nbr}.")
    if family and family not in {f["family"] for f in families()}:
        raise HTTPException(422, f"Unknown product family {family}.")
