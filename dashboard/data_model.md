# Data Model — StockSense Dashboard

ستار سكيما على بيانات Favorita (Corporación Favorita، الإكوادور) جاهزة لموديل Power BI.
الـ CSV في `dashboard/data/` والـ Tabular model في `dashboard/model/star_schema.bim`.

## 1. الجداول الستة

| # | الجدول | النوع | الحبيبة (grain) | المفتاح | السطر الحقيقي (كامل) |
| --- | --- | --- | --- | --- | --- |
| 1 | `sales` | **Fact** | صف لكل (يوم × فرع × صنف) | `date` + `store_nbr` + `item_nbr` | 125,497,040 |
| 2 | `items` | Dim | صف لكل صنف | `item_nbr` | 4,100 |
| 3 | `stores` | Dim | صف لكل فرع | `store_nbr` | 54 |
| 4 | `transactions` | Fact | صف لكل (يوم × فرع) | `date` + `store_nbr` | 83,488 |
| 5 | `oil` | Fact | صف لكل يوم | `date` | 1,218 |
| 6 | `holidays` | جدول مرجعي | صف لكل (يوم × مناسبة × نطاق) | `date` + `locale` + `locale_name` | 350 |

الـ `sales` هو الحقيقة الأساسية: 125.5 مليون سطر × 54 فرع × 4,100 صنف × 1,685 يوم (2013-01-01 → 2017-08-15).

## 2. الأعمدة

**`sales`**
| العمود | النوع | الوصف |
| --- | --- | --- |
| `date` | date | يوم البيع |
| `store_nbr` | int | الفرع (FK → `stores`) |
| `item_nbr` | int | الصنف (FK → `items`) |
| `unit_sales` | double | الكمية المبيعة؛ القيم السالبة = مرتجعات |
| `onpromotion` | boolean | الصنف كان في عرض؟ فاضي في ~17% من الأسطر |

**`items`** — `item_nbr` (PK), `family` (33 عائلة), `class`, `perishable` (0/1).

**`stores`** — `store_nbr` (PK), `city`, `state`, `type` (A–E), `cluster`.

**`transactions`** — `date`, `store_nbr` (FK), `transactions` (عدد الفواتير في اليوم للفرع).

**`oil`** — `date` (PK), `dcoilwtico` (سعر خام WTI اليومي؛ عطلات/آخر الشهر = null).

**`holidays`** — `date`, `type`, `locale` (National / Regional / Local), `locale_name` (اسم الدولة/المدينة، أو `Ecuador` للوطني), `description`, `transferred` (لو `true` يبقى العطلة اتنقلت فيوم تاني واليوم ده شغل عادي).

## 3. العلاقات

| من | إلى | المفتاح | الكارديناليتي | الاتجاه |
| --- | --- | --- | --- | --- |
| `sales` | `items` | `item_nbr` | * : 1 | Single |
| `sales` | `stores` | `store_nbr` | * : 1 | Single |
| `sales` | `DimDate` | `date` → `Date` | * : 1 | Single |
| `transactions` | `stores` | `store_nbr` | * : 1 | Single |
| `transactions` | `DimDate` | `date` → `Date` | * : 1 | Single |
| `oil` | `DimDate` | `date` → `Date` | * : 1 | Single |
| `holidays` | `DimDate` | `date` → `Date` | * : 1 | Single |

```
            Items            DimDate            Stores
                ▲                ▲                 ▲
                │                │                 │
      ┌─────────┴────────────────┴─────────────────┴────────┐
      │                     Sales (fact)                    │
      └─────────────────────────────────────────────────────┘
                ▲                ▲                 ▲
                │                │                 │
              Oil          Transactions        Holidays
                 └───────────────┴─────────────────┘
                        (كلهم على DimDate)
```

**ملاحظات على القيود:**

- `transactions` مفتاحه مركّب (`date` + `store_nbr`)، وPower BI مش بيسمح بعلاقة على عمودين — علشان كده هو fact مستقل مربوط بـ `stores` و`DimDate` كل واحد لوحده، مش مربوط بـ `sales` مباشرة. القياسات اللي بتجمع الاتنين بتتكتب على مستوى اليوم/الفرع وبتتظبط لوحدها.
- `holidays` مالوش `store_nbr`، فمفيش علاقة مباشرة بينه وبين `sales`. الفلترة بـ `DimDate` بتنزّل الصفوف على `holidays` بس (يوم فيه عطلة ولا لأ)، ومش بتنزّل على المبيعات. لو عايز فلتر "المبيعات في أيام العطل" لازم جدول وسيط `HolidayStoreFlags` بحبيبة (يوم × فرع) و9 أعلام 0/1، ومستبعد منه `transferred = true`.
- `DimDate` جدول محسوب في الموديل (`CALENDAR` من 2013-01-01 لـ 2017-08-31) وفيه Year, Quarter, Month, Month Name, Day Of Week, Day Name, Week Of Year, Year Month, Is Weekend. لازم تعلّمه كـ Date table من Power BI Desktop (Table tools → Mark as date table) عشان الوقت الذكي (`SAMEPERIODLASTYEAR`) يشتغل صح.

## 4. المقاسات (DAX) الموجودة في `star_schema.bim`

| المقاس | الجدول | الصيغة |
| --- | --- | --- |
| `Net Units` | Sales | `SUM ( Sales[unit_sales] )` |
| `Promo Units` | Sales | `CALCULATE ( [Net Units], Sales[onpromotion] = TRUE )` |
| `Promo Share %` | Sales | `DIVIDE ( [Promo Units], [Net Units] )` |
| `Average Unit Sales` | Sales | `AVERAGE ( Sales[unit_sales] )` |
| `Units per Transaction` | Sales | `DIVIDE ( [Net Units], [Total Transactions] )` |
| `Net Units YoY %` | Sales | مقارنة بـ `SAMEPERIODLASTYEAR ( DimDate[Date] )` |
| `Total Transactions` | Transactions | `SUM ( Transactions[transactions] )` |

## 5. العيّنة اللي في `dashboard/data/`

الحجم الكامل مش عملي في Power BI Desktop، فالعيّنة مأخوذة على مستوى الكيانات مش الأسطر:
**10 فروع (اتنين من كل نوع A–E) × 8 أصناف أعلى مبيعًا في كل عائلة (~260 صنف) × كل الفترة الزمنية.**

كده الجرين والسلاسل الموسمية سليمة، والحجم بينزل من 125 مليون سطر لحوالي 3–4 مليون.

- `items.csv` / `stores.csv` مقتصرين على الأعضاء الداخلين في العيّنة، علشان مفيش صفوف فاضية في الـ visuals.
- `oil.csv` و`holidays.csv` كاملين (صغيرين).
- المرتجعات (`unit_sales` سالبة) و`onpromotion` الفاضي **متشالش** — دول جزء من البيانات الحقيقية.

## 6. إزاي تفتح الموديل

1. `Dashboard.pbix` → Power BI Desktop.
2. External Tools → Tabular Editor (لو مش متسطّب: `dotnet tool install -g TabularEditor`).
3. Tabular Editor → File → Open → `model/star_schema.bim`.
4. Model → Save to the connected database (أو Deploy) → ارجع للـ Desktop → Refresh → Save.
5. مسار كل CSV مكتوب جوه الـ partition نفسه (مفيش parameter وسيط)، فلو نقلت المشروع لمكان تاني أعد توليد الموديل: `python scripts/build_star_schema_model.py --data "<new folder>"`.

السكربتات اللي بتولّد كل ده:

```
python scripts/download_cleaned_sample.py --tables items,stores,oil,holidays,transactions
python scripts/download_cleaned_sample.py --tables train
python scripts/build_powerbi_sample.py
python scripts/build_star_schema_model.py
```
