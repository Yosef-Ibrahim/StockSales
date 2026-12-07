# StockSense — Build Steps (Power BI Desktop)

`Dashboard.pbix` is an empty report (no tables, no pages). Everything below is the
exact order to turn it into the four-page report that `StockSense_Dashboard_Report.pdf`
describes.

## Where the pieces live

| Piece | Path |
| --- | --- |
| Six CSV tables (sample) | `dashboard/data/*.csv` |
| Star-schema model (7 tables, 7 relationships, 7 measures) | `dashboard/model/star_schema.bim` |
| Theme (StockSense Dark) | `dashboard/theme.json` |
| Model docs | `dashboard/data_model.md` |
| Full measure list | `dashboard/dax_measures.md` |
| Report to hand in | `dashboard/StockSense_Dashboard_Report.pdf` |

Sample volume: 6 files, 1,568,709 sales lines, 10 stores, 237 items, 2013-01-01 → 2017-08-15.

---

## Phase 0 — Before you click anything

1. Copy the whole project folder path: `D:/Self Study programming/DEPI/graduation project/dashboard`.
2. Check the six CSVs exist in `dashboard/data/` — `sales.csv` is ~47 MB, the other five are small.
3. Keep `dashboard/model/star_schema.bim`, `dashboard/theme.json` and `dashboard/dax_measures.md` open in tabs: you will paste from them.

---

## Phase 1 — Load the six tables (≈10 min)

Do this manually; it needs no extra software.

1. Open `dashboard/Dashboard.pbix` in Power BI Desktop.
2. **Home → Get data → Text/CSV** → `dashboard/data/sales.csv` → **Transform Data** (not Load yet).
3. In Power Query check the types on the right of each column:
   `date` = Date, `store_nbr` = Whole Number, `item_nbr` = Whole Number,
   `unit_sales` = Decimal Number, `onpromotion` = True/False.
4. **Close & Apply**.
5. Repeat steps 2–4 for the other five files:

   | File | Columns to check |
   | --- | --- |
   | `items.csv` | `item_nbr` Int, `family` Text, `class` Int, `perishable` Int |
   | `stores.csv` | `store_nbr` Int, `city`/`state`/`type` Text, `cluster` Int |
   | `transactions.csv` | `date` Date, `store_nbr` Int, `transactions` Int |
   | `oil.csv` | `date` Date, `dcoilwtico` Decimal |
   | `holidays.csv` | `date` Date, `type`/`locale`/`locale_name`/`description` Text, `transferred` True/False |

6. Rename the queries to exactly: `Sales`, `Items`, `Stores`, `Transactions`, `Oil`, `Holidays`
   (right-click the query → Rename). Names matter — every measure in `dax_measures.md` uses them.

> Shortcut instead of steps 2–6: in Tabular Editor open `star_schema.bim`, copy all tables,
> paste into the model connected to the pbix, `Ctrl+S`, then Refresh. Same result, extra install.

---

## Phase 2 — Create the date table

1. **Modeling → New table** and paste this as `DimDate`:

```dax
DimDate =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2013, 1, 1 ), DATE ( 2017, 8, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", QUARTER ( [Date] ),
    "Month", MONTH ( [Date] ),
    "Month Name", FORMAT ( [Date], "MMM" ),
    "Day Of Week", WEEKDAY ( [Date], 2 ),
    "Day Name", FORMAT ( [Date], "DDD" ),
    "Week Of Year", WEEKNUM ( [Date], 2 ),
    "Year Month", YEAR ( [Date] ) * 100 + MONTH ( [Date] ),
    "Is Weekend", WEEKDAY ( [Date], 2 ) >= 6
)
```

2. `Date` → type **Date** (Data view → Column tools); `Year Month` → Whole Number; `Is Weekend` → True/False.
3. `Month Name` → **Sort by column → Month**. `Day Name` → **Sort by column → Day Of Week**.
4. Select the table → **Table tools → Mark as date table → Date**. This is required for
   `SAMEPERIODLASTYEAR` / `DATEADD` to behave.

---

## Phase 3 — Build the seven relationships (Model view)

Drag fact column onto dimension column, cardinality **Many to one (\*:1)**, cross-filter **Single**.
If Power BI guesses the other way round, double-click the line and fix it.

| From (fact) | To (dimension) | Key |
| --- | --- | --- |
| `Sales` | `Items` | `item_nbr` |
| `Sales` | `Stores` | `store_nbr` |
| `Sales` | `DimDate` | `date` → `Date` |
| `Transactions` | `Stores` | `store_nbr` |
| `Transactions` | `DimDate` | `date` → `Date` |
| `Oil` | `DimDate` | `date` → `Date` |
| `Holidays` | `DimDate` | `date` → `Date` |

`Transactions` and `Holidays` stay separate from `Sales` on purpose (composite grain / no store key).
Do **not** try to relate them to `Sales`.

---

## Phase 4 — Measures

Already in `star_schema.bim` (create them by hand if you used Phase 1 manually):
`Net Units`, `Promo Units`, `Promo Share %`, `Average Unit Sales`, `Units per Transaction`,
`Net Units YoY %`, `Total Transactions`.

Add the rest with **Modeling → New measure** (each on the table named in `dax_measures.md`):

```dax
Average Daily Units   = DIVIDE ( [Net Units], COUNTROWS ( DimDate ) )
Active Stores         = DISTINCTCOUNT ( Sales[store_nbr] )
Active Products       = DISTINCTCOUNT ( Sales[item_nbr] )

Gross Units           = CALCULATE ( SUM ( Sales[unit_sales] ), Sales[unit_sales] > 0 )
Returned Units        = - CALCULATE ( SUM ( Sales[unit_sales] ), Sales[unit_sales] < 0 )
Return Rate %         = DIVIDE ( [Returned Units], [Gross Units] )

Net Units MoM %       =
VAR Current  = [Net Units]
VAR Previous = CALCULATE ( [Net Units], DATEADD ( DimDate[Date], -1, MONTH ) )
RETURN DIVIDE ( Current - Previous, Previous )

Non Promo Units       = CALCULATE ( [Net Units], Sales[onpromotion] = FALSE )
Promo Coverage %      = DIVIDE ( CALCULATE ( COUNTROWS ( Sales ), Sales[onpromotion] = TRUE ), COUNTROWS ( Sales ) )
Promo Avg per Line    = DIVIDE ( [Promo Units], CALCULATE ( COUNTROWS ( Sales ), Sales[onpromotion] = TRUE ) )
Base Avg per Line     = DIVIDE ( [Non Promo Units], CALCULATE ( COUNTROWS ( Sales ), Sales[onpromotion] = FALSE ) )
Promo Lift % (observed) = DIVIDE ( [Promo Avg per Line] - [Base Avg per Line], [Base Avg per Line] )

Holiday Days          = CALCULATE ( COUNTROWS ( DimDate ), TREATAS ( DISTINCT ( Holidays[date] ), DimDate[Date] ) )
Units on Holiday Days = CALCULATE ( [Net Units], TREATAS ( DISTINCT ( Holidays[date] ), DimDate[Date] ) )
Units on Normal Days  = [Net Units] - [Units on Holiday Days]
Holiday Lift %        =
DIVIDE (
    DIVIDE ( [Units on Holiday Days], [Holiday Days] ),
    DIVIDE ( [Units on Normal Days], COUNTROWS ( DimDate ) - [Holiday Days] )
) - 1

Average Oil Price     = AVERAGE ( Oil[dcoilwtico] )
```

Why `TREATAS`: filtering `Holidays` does not filter `Sales` (the relationship flows
`DimDate → Holidays` only), so the holiday dates are pushed onto `DimDate[Date]` explicitly.
Rows of `holidays` outside the `DimDate` range (2012, Dec 2017) are dropped automatically.

Set formats: counts `#,0`, percentages `0.0%`, prices `#,0.00`.

---

## Phase 5 — Theme

1. **View → Themes → Browse for themes** → `dashboard/theme.json`.
2. Page background should turn `#07101F`; visuals `#0F1730` with an 8 px border.
3. **View → Page view → Actual size** while laying out.

---

## Phase 6 — Canvas and page names

1. **File → Options → Current file → Report settings**: keep 16:9.
2. Each page: **Format page → Canvas settings → Custom → 1280 × 720**.
3. Rename the four tabs: `1 Executive Overview`, `2 Sales & Seasonality`,
   `3 Promotion Impact`, `4 Holidays & External`.
4. Add a header text box on each page (12 px, `Net Units`/title in `#E8ECFF`) and one line
   of grey context (`#93A1CC`).
5. Put the same three slicers on every page, then **View → Sync slicers** so they match:
   `DimDate[Date]` (Between), `Stores[type]`, `Items[family]`.

---

## Phase 7 — Page 1: Executive Overview

Answers "where are we?" in five seconds.

1. Six **Card** visuals in one row: `Net Units`, `Total Transactions`, `Average Daily Units`,
   `Active Stores`, `Active Products`, `Net Units YoY %`.
2. **Line chart**: X = `DimDate[Year Month]`, Y = `Net Units` — monthly trend.
3. **Clustered bar**: Y = `Items[family]`, X = `Net Units`, sort descending, Top N filter = 8.
4. **Clustered bar (horizontal)**: Y = `Stores[city]`, X = `Net Units`, Top N = 5.
5. Check the three slicers filter all of the above.

## Phase 8 — Page 2: Sales & Seasonality

1. Five cards: `Net Units`, `Average Daily Units`, `Net Units MoM %`, `Net Units YoY %`, `Return Rate %`.
2. **Matrix heatmap**: Rows = `DimDate[Month Name]`, Columns = `DimDate[Day Name]`,
   Values = `Net Units`; Format → Cell elements → Background colour → Color scale.
   This is the strongest visual in the report — make it the biggest one.
3. **Line chart**: X = `DimDate[Date]`, Y = `Net Units` (daily, zoom off).
4. **Column chart**: X = `DimDate[Year]`, Y = `Net Units` + line = `Net Units YoY %` (secondary axis).
5. **Table**: `Stores[city]`, `Stores[type]`, `Net Units`, `Return Rate %`.
6. **Table** top 10 / bottom 10: `Items[family]` + `Net Units` with a Top N / Bottom N filter.

## Phase 9 — Page 3: Promotion Impact (observed)

1. Four cards: `Promo Share %`, `Promo Coverage %`, `Promo Lift % (observed)`, `Promo Units`.
2. **Clustered column**: X = `Items[family]`, Y = `Promo Units` and `Non Promo Units`.
3. **Bar**: X = `Promo Lift % (observed)`, Y = `Items[family]`, Top N = 10.
4. **Line**: X = `DimDate[Year Month]`, Y = `Promo Share %`.
5. **Bar**: X = `Promo Lift % (observed)`, Y = `Stores[type]`.
6. **Table**: `Items[family]`, `Promo Avg per Line`, `Base Avg per Line`, `Promo Lift % (observed)`.
7. Text box: "Lift is observed on the same item × store, not causal."

## Phase 10 — Page 4: Holidays & External Factors

1. Four cards: `Holiday Days`, `Units on Holiday Days`, `Holiday Lift %`, `Average Oil Price`.
2. **Clustered column**: `Units on Holiday Days` vs `Units on Normal Days`.
3. **Matrix**: Rows = `Holidays[type]`, Values = `Net Units` (only holiday dates land here).
4. **Line (two series, secondary axis)**: X = `DimDate[Year Month]`,
   Y1 = `Net Units`, Y2 = `Average Oil Price`.
5. **Table**: `Holidays[date]`, `Holidays[type]`, `Holidays[locale_name]`, `Holidays[description]`,
   `Holidays[transferred]`, `Net Units`.
6. Text box: months / rows where `transferred = true` are normal working days, not holidays.

---

## Phase 11 — Polish and verify

1. Every visual: title on, header icons off (the theme already hides the visual header).
2. Percentages to one decimal, units with thousands separator, dates `dd mmm yyyy`.
3. No visual overlaps the page edge; keep a 16 px margin.
4. Read the numbers against the PDF (page 7 checks): 10 stores, 237 items,
   `onpromotion` blank in 18% of lines, 192 negative lines stay in the data.

## Phase 12 — Save, screenshot, hand in

1. **File → Save as** → `dashboard/StockSense.pbix`.
2. **File → Export → Export to PDF** (or Win+Shift+S per page) → put the images in `dashboard/screenshots/`.
3. Those page screenshots go into `dashboard/StockSense_Dashboard_Report.pdf`
   (generated by `scripts/build_dashboard_report_pdf.py`); re-run the script after adding them.
4. If the project folder moves, regenerate the model with
   `python scripts/build_star_schema_model.py --data "<new path>/dashboard/data"` —
   each table reads its CSV by absolute path inside the partition.

---

## Quick order list (all twelve phases)

1. Verify paths → 2. Load six CSVs → 3. Create `DimDate` → 4. Sort columns + mark as date table
→ 5. Seven relationships → 6. Add the 17 extra measures → 7. Apply `theme.json`
→ 8. Canvas 1280×720 + page names + synced slicers → 9. Page 1 → 10. Page 2
→ 11. Page 3 → 12. Page 4 → 13. Formatting pass → 14. Save `StockSense.pbix`
→ 15. Screenshots → 16. Update the PDF report.
