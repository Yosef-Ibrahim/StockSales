"""Data dictionary shown to the text-to-SQL model.

Align table and column names with the ML team's warehouse (DuckDB file or Azure SQL export).
"""
SCHEMA = {
    "sales": ("Daily unit sales per store and item (Favorita train.csv).",
              {"date": "sale date", "store_nbr": "store id", "item_nbr": "item id",
               "unit_sales": "units sold (negative = return)", "onpromotion": "1 if the item was on promotion"}),
    "items": ("Product catalogue.", {"item_nbr": "item id", "family": "product family", "class": "product class",
                                     "perishable": "1 if perishable"}),
    "stores": ("Store master data.", {"store_nbr": "store id", "city": "city", "state": "state",
                                      "type": "store type A-E", "cluster": "store cluster"}),
    "transactions": ("Daily customer transactions per store.",
                     {"date": "date", "store_nbr": "store id", "transactions": "transaction count"}),
    "oil": ("Daily oil price.", {"date": "date", "dcoilwtico": "oil price"}),
    "holidays": ("Holidays and events.", {"date": "date", "type": "Holiday/Event/Additional/Transfer/Bridge/Work Day",
                                          "locale": "National/Regional/Local", "locale_name": "place",
                                          "description": "name", "transferred": "true if moved to another day"}),
    "forecasts": ("Model output (ML team): predicted unit sales.",
                  {"date": "forecast date", "store_nbr": "store id", "item_nbr": "item id",
                   "predicted_units": "forecast units"}),
    "promo_impact": ("Model output (ML team): estimated promotion lift.",
                     {"family": "product family", "store_type": "store type", "lift_pct": "estimated lift percent"}),
}
ALLOWED_TABLES = set(SCHEMA)


def render_schema():
    return "\n".join(f"{t}: {d}\n  columns: " + ", ".join(f"{c} ({x})" for c, x in cols.items())
                     for t, (d, cols) in SCHEMA.items())
