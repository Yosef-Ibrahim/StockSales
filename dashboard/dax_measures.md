# DAX Measures — StockSense Analytics

كل المقاسات مكتوبة على الموديل في `dashboard/model/star_schema.bim`
(`Sales`, `Items`, `Stores`, `Transactions`, `Oil`, `Holidays`, `DimDate`).

## 0. القرارات اللي بنيت عليها

| القرار | الاختيار | السبب |
| --- | --- | --- |
| المرتجعات | **الاحتفاظ بها**؛ `Sales[unit_sales]` سالبة في 192 سطر | `SUM` بيطلع صافي تلقائيًا، ولو شيلناها الأرقام تبقى أعلى من الحقيقة |
| تسمية الوحدات | `Net Units` = المجموع كما هو، و`Gross Units` = الموجب فقط | ما ينفعش نسمي الصافي Gross |
| النمو في صفحة 1 | **YoY** أساسي، وMoM تفصيل | اللجنة بتقارن بسنوات |
| `transactions` | جدول مستقل (يوم × فرع) | مش عمود في fact المبيعات، ومش بيتفلتر على العائلات |

## 1. المبيعات (Sales)

```dax
Net Units = SUM ( Sales[unit_sales] )

Gross Units =
CALCULATE ( SUM ( Sales[unit_sales] ), Sales[unit_sales] > 0 )

Returned Units =
- CALCULATE ( SUM ( Sales[unit_sales] ), Sales[unit_sales] < 0 )

Return Rate % =
DIVIDE ( [Returned Units], [Gross Units] )

Sales Lines = COUNTROWS ( Sales )

Average Unit Sales = AVERAGE ( Sales[unit_sales] )
```

## 2. المعاملات والكثافة

```dax
Total Transactions = SUM ( Transactions[transactions] )

Units per Transaction =
DIVIDE ( [Net Units], [Total Transactions] )

Average Daily Units =
DIVIDE ( [Net Units], DISTINCTCOUNT ( DimDate[Date] ) )

Active Stores = DISTINCTCOUNT ( Sales[store_nbr] )

Active Products = DISTINCTCOUNT ( Sales[item_nbr] )
```

> `Average Daily Units` بـ `DIVIDE` على عدد الأيام في الفترة المختارة، مش `AVERAGEX` على
> `VALUES(DimDate[Date])` — الاتنين مختلفين، والتاني بيقسم على أيام البيع بس.

## 3. النمو

```dax
Net Units YoY % =
VAR Current = [Net Units]
VAR Previous =
    CALCULATE ( [Net Units], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
RETURN DIVIDE ( Current - Previous, Previous )

Net Units MoM % =
VAR Current = [Net Units]
VAR Previous =
    CALCULATE ( [Net Units], DATEADD ( DimDate[Date], -1, MONTH ) )
RETURN DIVIDE ( Current - Previous, Previous )

Net Units MoM % (full months only) =
CALCULATE ( [Net Units MoM %], NOT ISBLANK ( [Net Units] ) )
```

## 4. العروض (Promotions)

```dax
Promo Units =
CALCULATE ( [Net Units], Sales[onpromotion] = TRUE )

Non Promo Units =
CALCULATE ( [Net Units], Sales[onpromotion] = FALSE )

Promo Share % =
DIVIDE ( [Promo Units], [Net Units] )

Promo Coverage % =
DIVIDE (
    CALCULATE ( COUNTROWS ( Sales ), Sales[onpromotion] = TRUE ),
    COUNTROWS ( Sales )
)

Promo Avg per Line =
DIVIDE (
    [Promo Units],
    CALCULATE ( COUNTROWS ( Sales ), Sales[onpromotion] = TRUE )
)

Base Avg per Line =
DIVIDE (
    [Non Promo Units],
    CALCULATE ( COUNTROWS ( Sales ), Sales[onpromotion] = FALSE )
)

Promo Lift % (observed) =
DIVIDE ( [Promo Avg per Line] - [Base Avg per Line], [Base Avg per Line] )
```

> `Promo Lift % (observed)` مقارنة **ملاحَظة** على نفس (صنف × فرع) في نفس المدة،
> مش أثر سببي. علشان ندّعي سببية محتاجين مطابقة (matching) أو تجربة/انحدار —
> والفرق بين الاتنين هو اللي هيشرحه تدفق `holidays` و`oil` في صفحة 4.

## 5. الأعياد والبترول

```dax
Holiday Days =
CALCULATE ( COUNTROWS ( DimDate ), TREATAS ( DISTINCT ( Holidays[date] ), DimDate[Date] ) )

Units on Holiday Days =
CALCULATE ( [Net Units], TREATAS ( DISTINCT ( Holidays[date] ), DimDate[Date] ) )

Units on Normal Days =
[Net Units] - [Units on Holiday Days]

Holiday Lift % =
DIVIDE (
    DIVIDE ( [Units on Holiday Days], [Holiday Days] ),
    DIVIDE ( [Units on Normal Days], COUNTROWS ( DimDate ) - [Holiday Days] )
) - 1

Average Oil Price = AVERAGE ( Oil[dcoilwtico] )

Units per Oil Dollar =
DIVIDE ( [Net Units], [Average Oil Price] )
```

> الاتصال بين `holidays` و`sales` مش مباشر: الفلتر بيمشي من `DimDate` ناحية `holidays`
> بس (One→Many)، فـ `CALCULATE ( [Net Units], Holidays[...] )` مش بيفلتر المبيعات.
> علشان كده الطواريخ بتتحوّل لفلتر على `DimDate[Date]` بـ `TREATAS`.
> ملاحظة: `holidays` فيها صفوف بتواريخ برّه مدى `DimDate` (2012 وديسمبر 2017) و`TREATAS`
> بيرميها تلقائيًا، فالأرقام بتفضل محصورة في مدى الجدول.

## 6. المقارنة بين المرتجعات والفروع

```dax
Stores with Returns =
CALCULATE ( DISTINCTCOUNT ( Sales[store_nbr] ), [Returned Units] > 0 )

Return Share of Lines % =
DIVIDE (
    CALCULATE ( COUNTROWS ( Sales ), Sales[unit_sales] < 0 ),
    COUNTROWS ( Sales )
)
```

## 7. توزيع المقاسات على الصفحات

| المقاس | صفحة 1 | صفحة 2 | صفحة 3 | صفحة 4 |
| --- | :-: | :-: | :-: | :-: |
| `Net Units`, `Total Transactions`, `Average Daily Units` | ● | ● | ● | ● |
| `Active Stores`, `Active Products` | ● | | | |
| `Net Units YoY %` | ● | ● | | |
| `Net Units MoM %` | | ● | | |
| `Promo Share %`, `Promo Coverage %`, `Promo Lift % (observed)` | | | ● | ● |
| `Holiday Days`, `Units on Holiday Days`, `Holiday Lift %` | | | | ● |
| `Average Oil Price` | | | | ● |
| `Return Rate %`, `Returned Units` | ● | ● | | |
