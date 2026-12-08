"""StockSense data layer — one star model, two consumers (Dash app + PDF).

The six Favorita files in ``dashboard/data`` are loaded once, merged into a
single fact frame (sales x items x stores) plus the transaction / oil /
holiday / date tables.  Every measure below is a line-for-line translation of
the DAX in ``dashboard/dax_measures.md`` so the app and the PDF can never
disagree with each other.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# --------------------------------------------------------------------- model

@dataclass
class Model:
    fact: pd.DataFrame
    dim_date: pd.DataFrame
    transactions: pd.DataFrame
    oil: pd.DataFrame
    holidays: pd.DataFrame
    stores: pd.DataFrame
    items: pd.DataFrame
    holiday_dates: set = field(default_factory=set)

    @property
    def start(self) -> pd.Timestamp:
        return self.dim_date["Date"].min()

    @property
    def end(self) -> pd.Timestamp:
        return self.dim_date["Date"].max()

    @property
    def families(self) -> list[str]:
        return sorted(self.fact["family"].cat.categories.tolist())

    @property
    def store_types(self) -> list[str]:
        return sorted(self.fact["type"].cat.categories.tolist())


def _cat(values, categories, ordered=True):
    return pd.Categorical(values, categories=categories, ordered=ordered)


@lru_cache(maxsize=1)
def load() -> Model:
    """Read the sample CSVs and build the in-memory star model (cached)."""
    items = pd.read_csv(DATA_DIR / "items.csv")
    stores = pd.read_csv(DATA_DIR / "stores.csv")
    sales = pd.read_csv(
        DATA_DIR / "sales.csv",
        parse_dates=["date"],
        dtype={"store_nbr": "int16", "item_nbr": "int32", "unit_sales": "float32",
               "onpromotion": "string"},
    )

    item_family = items.set_index("item_nbr")["family"]
    store_meta = stores.set_index("store_nbr")

    family = _cat(sales["item_nbr"].map(item_family), sorted(items["family"].unique()))
    city = _cat(sales["store_nbr"].map(store_meta["city"]), sorted(stores["city"].unique()))
    stype = _cat(sales["store_nbr"].map(store_meta["type"]), sorted(stores["type"].unique()))

    units = sales["unit_sales"].to_numpy(dtype="float32")
    # onpromotion is blank in ~18% of the lines: those belong to neither side of
    # the promo / non-promo split, exactly like a BLANK in the Power BI column.
    promo = sales["onpromotion"].str.lower()
    is_promo = promo.eq("true").fillna(False).to_numpy(dtype=bool)
    is_base = promo.eq("false").fillna(False).to_numpy(dtype=bool)

    dt = sales["date"]
    fact = pd.DataFrame({
        "date": dt.to_numpy(),
        "store_nbr": sales["store_nbr"].to_numpy(),
        "item_nbr": sales["item_nbr"].to_numpy(),
        "family": family,
        "city": city,
        "type": stype,
        "units": units,
        "gross": np.clip(units, 0, None),
        "returned": -np.clip(units, None, 0),
        "is_promo": is_promo,
        "is_base": is_base,
        "promo_units": np.where(is_promo, units, 0.0).astype("float32"),
        "base_units": np.where(is_base, units, 0.0).astype("float32"),
        "promo_lines": is_promo.astype("int8"),
        "base_lines": is_base.astype("int8"),
        "year": dt.dt.year.astype("int16"),
        "month": dt.dt.month.astype("int8"),
        "day_of_week": dt.dt.dayofweek.astype("int8"),
        "year_month": _cat(dt.dt.strftime("%Y-%m"), sorted(dt.dt.strftime("%Y-%m").unique())),
        "month_name": _cat(dt.dt.month_name(), MONTHS),
        "day_name": _cat(dt.dt.day_name(), DAYS),
    })

    # DimDate — same calendar the Power BI model builds with ADDCOLUMNS
    dates = pd.date_range(sales["date"].min(), sales["date"].max(), freq="D")
    dim_date = pd.DataFrame({"Date": dates})
    dim_date["Year"] = dim_date["Date"].dt.year
    dim_date["Month"] = dim_date["Date"].dt.month
    dim_date["Day Of Week"] = dim_date["Date"].dt.dayofweek

    transactions = pd.read_csv(DATA_DIR / "transactions.csv", parse_dates=["date"])
    transactions = transactions.merge(
        stores[["store_nbr", "city", "type"]], on="store_nbr", how="left"
    )

    oil = pd.read_csv(DATA_DIR / "oil.csv", parse_dates=["date"])
    holidays = pd.read_csv(DATA_DIR / "holidays.csv", parse_dates=["date"])
    holidays["transferred"] = holidays["transferred"].astype(str).str.lower().eq("true")

    # A transferred holiday is a normal working day (the day off moved elsewhere)
    holiday_dates = set(holidays.loc[~holidays["transferred"], "date"].dt.normalize())

    return Model(fact=fact, dim_date=dim_date, transactions=transactions,
                 oil=oil, holidays=holidays, stores=stores, items=items,
                 holiday_dates=holiday_dates)


# ------------------------------------------------------------------ filtering

@dataclass(frozen=True)
class Filters:
    start: pd.Timestamp
    end: pd.Timestamp
    types: tuple[str, ...] = ()
    families: tuple[str, ...] = ()
    city: str | None = None

    @property
    def days(self) -> int:
        return int((self.end - self.start).days) + 1


def filter_fact(model: Model, f: Filters) -> pd.DataFrame:
    """Slicer panel -> boolean mask over the fact (numpy speed)."""
    fact = model.fact
    d = fact["date"].to_numpy()
    mask = (d >= np.datetime64(f.start)) & (d <= np.datetime64(f.end))
    if f.types:
        mask &= fact["type"].isin(list(f.types)).to_numpy()
    if f.families:
        mask &= fact["family"].isin(list(f.families)).to_numpy()
    if f.city:
        mask &= fact["city"].to_numpy() == f.city
    return fact.loc[mask]


def _sum_units(model: Model, start, end, f: Filters) -> float:
    fact = model.fact
    d = fact["date"].to_numpy()
    mask = (d >= np.datetime64(start)) & (d <= np.datetime64(end))
    if f.types:
        mask &= fact["type"].isin(list(f.types)).to_numpy()
    if f.families:
        mask &= fact["family"].isin(list(f.families)).to_numpy()
    if f.city:
        mask &= fact["city"].to_numpy() == f.city
    return float(fact["units"].to_numpy()[mask].sum())


def filter_transactions(model: Model, f: Filters) -> pd.DataFrame:
    tx = model.transactions
    mask = (tx["date"] >= f.start) & (tx["date"] <= f.end)
    if f.types:
        mask &= tx["type"].isin(list(f.types))
    if f.city:
        mask &= tx["city"] == f.city
    return tx.loc[mask]


def filter_oil(model: Model, f: Filters) -> pd.DataFrame:
    oil = model.oil
    return oil.loc[(oil["date"] >= f.start) & (oil["date"] <= f.end)]


# ------------------------------------------------------------------- measures

def metrics(model: Model, sub: pd.DataFrame, f: Filters) -> dict:
    """All 17 DAX measures over the current slice."""
    units = sub["units"].to_numpy(dtype="float64")
    net = float(units.sum())
    gross = float(sub["gross"].to_numpy(dtype="float64").sum())
    returned = float(sub["returned"].to_numpy(dtype="float64").sum())

    tx = filter_transactions(model, f)
    total_tx = float(tx["transactions"].sum())

    days = f.days
    avg_daily = net / days if days else float("nan")
    active_stores = int(sub["store_nbr"].nunique())
    active_products = int(sub["item_nbr"].nunique())

    # YoY: SAMEPERIODLASTYEAR
    prev_start = f.start - pd.DateOffset(years=1)
    prev_end = f.end - pd.DateOffset(years=1)
    prev = _sum_units(model, prev_start, prev_end, f)
    yoy = (net - prev) / prev if prev else float("nan")

    # MoM: DATEADD(-1, MONTH)
    m_start = f.start - pd.DateOffset(months=1)
    m_end = f.end - pd.DateOffset(months=1)
    prev_m = _sum_units(model, m_start, m_end, f)
    mom = (net - prev_m) / prev_m if prev_m else float("nan")

    promo_units = float(sub["promo_units"].to_numpy(dtype="float64").sum())
    base_units = float(sub["base_units"].to_numpy(dtype="float64").sum())
    promo_lines = int(sub["promo_lines"].to_numpy(dtype="int64").sum())
    base_lines = int(sub["base_lines"].to_numpy(dtype="int64").sum())
    lines = int(len(sub))

    promo_avg = promo_units / promo_lines if promo_lines else float("nan")
    base_avg = base_units / base_lines if base_lines else float("nan")
    lift = (promo_avg - base_avg) / base_avg if base_avg else float("nan")

    # Holidays: TREATAS ( DISTINCT ( Holidays[date] ), DimDate[Date] )
    in_range = [d for d in model.holiday_dates if f.start <= d <= f.end]
    holiday_days = len(in_range)
    if holiday_days:
        d = sub["date"].to_numpy()
        is_hol = np.isin(d.astype("datetime64[D]"), np.array(sorted(in_range), dtype="datetime64[D]"))
        on_holiday = float(units[is_hol].sum())
    else:
        on_holiday = 0.0
    normal_days = days - holiday_days
    normal_units = net - on_holiday
    holiday_lift = float("nan")
    if holiday_days and normal_days and normal_units:
        holiday_lift = (on_holiday / holiday_days) / (normal_units / normal_days) - 1

    oil_avg = float(filter_oil(model, f)["dcoilwtico"].mean())

    return {
        "Net Units": net,
        "Gross Units": gross,
        "Returned Units": returned,
        "Return Rate %": returned / gross if gross else float("nan"),
        "Sales Lines": lines,
        "Total Transactions": total_tx,
        "Units per Transaction": net / total_tx if total_tx else float("nan"),
        "Average Daily Units": avg_daily,
        "Average Unit Sales": float(units.mean()) if lines else float("nan"),
        "Active Stores": active_stores,
        "Active Products": active_products,
        "Net Units YoY %": yoy,
        "Net Units MoM %": mom,
        "Promo Units": promo_units,
        "Non Promo Units": base_units,
        "Promo Share %": promo_units / net if net else float("nan"),
        "Promo Coverage %": promo_lines / lines if lines else float("nan"),
        "Promo Avg per Line": promo_avg,
        "Base Avg per Line": base_avg,
        "Promo Lift % (observed)": lift,
        "Holiday Days": holiday_days,
        "Units on Holiday Days": on_holiday,
        "Units on Normal Days": normal_units,
        "Holiday Lift %": holiday_lift,
        "Average Oil Price": oil_avg,
        "days": days,
        "promo_lines": promo_lines,
        "base_lines": base_lines,
    }


# ---------------------------------------------------------------- aggregations

def monthly(sub: pd.DataFrame, column: str = "units") -> pd.Series:
    """Monthly totals, ordered by the calendar (year_month is an ordered category)."""
    return sub.groupby("year_month", observed=True)[column].sum()


def by_year(sub: pd.DataFrame) -> pd.DataFrame:
    return sub.groupby("year", observed=True).agg(units=("units", "sum")).reset_index()


def top_by(sub: pd.DataFrame, key: str, n: int = 8, column: str = "units") -> pd.DataFrame:
    g = sub.groupby(key, observed=True)[column].sum().sort_values(ascending=False).head(n)
    return g.reset_index()


def heat_matrix(sub: pd.DataFrame) -> pd.DataFrame:
    g = sub.groupby(["month_name", "day_name"], observed=True)["units"].sum()
    pivot = g.unstack("day_name").reindex(index=MONTHS, columns=DAYS)
    return pivot


def store_table(model: Model, sub: pd.DataFrame, f: Filters) -> pd.DataFrame:
    g = sub.groupby(["city", "type"], observed=True).agg(
        units=("units", "sum"),
        gross=("gross", "sum"),
        returned=("returned", "sum"),
        stores=("store_nbr", "nunique"),
    ).reset_index()
    g["city"] = g["city"].astype(str)
    g["type"] = g["type"].astype(str)
    g["Return Rate %"] = g["returned"] / g["gross"]
    tx = filter_transactions(model, f).groupby("city")["transactions"].sum()
    g["Transactions"] = g["city"].map(tx).fillna(0)
    g["Units per Transaction"] = g["units"] / g["Transactions"].replace(0, np.nan)
    return g.sort_values("units", ascending=False).reset_index(drop=True)


def family_promo_table(sub: pd.DataFrame) -> pd.DataFrame:
    g = sub.groupby("family", observed=True).agg(
        promo_units=("promo_units", "sum"),
        base_units=("base_units", "sum"),
        promo_lines=("promo_lines", "sum"),
        base_lines=("base_lines", "sum"),
        units=("units", "sum"),
    ).reset_index()
    g["Promo Avg per Line"] = g["promo_units"] / g["promo_lines"].replace(0, np.nan)
    g["Base Avg per Line"] = g["base_units"] / g["base_lines"].replace(0, np.nan)
    g["Promo Lift % (observed)"] = (
        (g["Promo Avg per Line"] - g["Base Avg per Line"]) / g["Base Avg per Line"]
    )
    g["Promo Share %"] = g["promo_units"] / g["units"].replace(0, np.nan)
    return g.sort_values("units", ascending=False).reset_index(drop=True)


def promotion_by_type(sub: pd.DataFrame) -> pd.DataFrame:
    g = sub.groupby("type", observed=True).agg(
        promo_units=("promo_units", "sum"),
        base_units=("base_units", "sum"),
        promo_lines=("promo_lines", "sum"),
        base_lines=("base_lines", "sum"),
    ).reset_index()
    g["Promo Avg per Line"] = g["promo_units"] / g["promo_lines"].replace(0, np.nan)
    g["Base Avg per Line"] = g["base_units"] / g["base_lines"].replace(0, np.nan)
    g["Promo Lift % (observed)"] = (
        (g["Promo Avg per Line"] - g["Base Avg per Line"]) / g["Base Avg per Line"]
    )
    return g


def promo_share_monthly(sub: pd.DataFrame) -> pd.Series:
    g = sub.groupby("year_month", observed=True).agg(
        promo=("promo_units", "sum"), units=("units", "sum")
    )
    return g["promo"] / g["units"].replace(0, np.nan)


def holiday_matrix(model: Model, sub: pd.DataFrame, f: Filters) -> pd.DataFrame:
    hol = model.holidays
    hol = hol[(hol["date"] >= f.start) & (hol["date"] <= f.end) & (~hol["transferred"])]
    daily = sub.groupby("date", observed=True)["units"].sum()
    g = hol.copy()
    g["Net Units"] = g["date"].map(daily).fillna(0.0)
    out = g.groupby(["type", "locale_name"], observed=True).agg(
        days=("date", "nunique"), units=("Net Units", "sum")
    ).reset_index()
    return out.sort_values("units", ascending=False).reset_index(drop=True)


def holiday_rows(model: Model, sub: pd.DataFrame, f: Filters) -> pd.DataFrame:
    hol = model.holidays
    hol = hol[(hol["date"] >= f.start) & (hol["date"] <= f.end)].copy()
    daily = sub.groupby("date", observed=True)["units"].sum()
    hol["Net Units"] = hol["date"].map(daily).fillna(0.0)
    hol["date"] = hol["date"].dt.strftime("%Y-%m-%d")
    return hol.sort_values(["date", "type"]).reset_index(drop=True)


def oil_monthly(model: Model, f: Filters) -> pd.DataFrame:
    oil = model.oil.copy()
    oil["year_month"] = oil["date"].dt.strftime("%Y-%m")
    g = oil.groupby("year_month")["dcoilwtico"].mean().reset_index()
    return g
