# دليل بناء الصفحات الأربع — Power BI Desktop (1280 × 720)

مرجع المقاسات والحقول لكل بصيرة. مش محتاج تكتب أي كود: المقاسات والمقاسات (measures)
موجودة في الموديل، وإنت بس بتسحب حقول وبتظبط مكان وحجم.

المقاسات الناقصة تعريفها في `dashboard/dax_measures.md` — بتتعمل مرة واحدة من
**Modeling → New measure** وبعد كده بتتسحب بالاسم زي أي حقل عادي.

---

## 0. قواعد عامة (اعملها مرة واحدة وتنسخها لكل صفحة)

1. **View → Page view → Actual size** قبل أي رسم، عشان الأرقام تبان بالمليمتر الحقيقي.
2. **Format page → Canvas settings → Type = Custom → 1280 × 720.**
3. هامش 24 بكسل من كل ناحية: منطقة الرسم الفعلية من X=24 إلى X=1256، ومن Y=16 إلى Y=692.
4. المسافة بين أي بصيرتين **12 بكسل**.
5. أي بصيرة: **Format → General → Properties** → اكتب X و Y و Width و Height بالأرقام اللي في الجداول.
6. المسطرة الأفقية الثابتة في كل الصفحات:

| العنصر | X | Y | W | H |
| --- | --- | --- | --- | --- |
| شريط العنوان (Text box) | 24 | 16 | 600 | 32 |
| سطر الشرح تحت العنوان | 24 | 50 | 760 | 20 |
| رقم الصفحة (Text box) | 1156 | 16 | 100 | 32 |
| فلتر التاريخ `DimDate[Date]` (Between) | 24 | 84 | 420 | 52 |
| فلتر نوع الفرع `Stores[type]` | 456 | 84 | 240 | 52 |
| فلتر العائلة `Items[family]` | 708 | 84 | 300 | 52 |
| سطر المصدر (Text box) | 1020 | 84 | 236 | 52 |
| صف الكروت (KPIs) | 24 | 148 | 1232 | 84 |

7. بعد ما تخلص الفلاتر التلاتة في صفحة 1: **View → Sync slicers** → علّم Sync + Visible
   في الصفحات الأربع، عشان نفس الفلتر يفضل شغال وإنت بتتنقل.

### مقاسات الكروت (KPI cards)

- **5 كروت:** العرض 236، والفرق بينهم 248 → X = 24 / 272 / 520 / 768 / 1016.
- **6 كروت:** العرض 195، والفرق 207 → X = 24 / 231 / 438 / 645 / 852 / 1059.
- **4 كروت:** العرض 299، والفرق 311 → X = 24 / 335 / 646 / 957.
- كل الكروت: Y = 148، H = 84.

> في الكارت: اسحب المقاس في خانة **Fields** → Format → Callout value = 30، Label = 10،
> وحُط تسمية الكارت في **Format → Visual → Title** (مثال: "Net Units").

---

## 1. صفحة Executive Overview

**الهدف:** اللجنة تفهم في 5 ثواني إحنا فين: الحجم الكلي، الاتجاه، ومصدر الحجم.

### الكروت (6 كروت، Y = 148، H = 84)

| # | المقاس | X | W |
| --- | --- | --- | --- |
| 1 | `Net Units` | 24 | 195 |
| 2 | `Total Transactions` | 231 | 195 |
| 3 | `Average Daily Units` | 438 | 195 |
| 4 | `Active Stores` | 645 | 195 |
| 5 | `Active Products` | 852 | 195 |
| 6 | `Net Units YoY %` | 1059 | 195 |

### البصيرات

| # | البصيرة | X | Y | W | H | الحقول |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Line chart — اتجاه شهري | 24 | 244 | 604 | 220 | X-axis: `DimDate[Year Month]` · Y-axis: `Net Units` |
| 2 | Clustered bar — أعلى 8 عائلات | 640 | 244 | 304 | 220 | Y-axis: `Items[family]` · X-axis: `Net Units` · Filter: Top N = 8 على `Net Units` |
| 3 | Clustered bar أفقي — أعلى 5 مدن | 956 | 244 | 300 | 220 | Y-axis: `Stores[city]` · X-axis: `Net Units` · Filter: Top N = 5 |
| 4 | Table — أداء الفروع | 24 | 476 | 604 | 216 | `Stores[city]`, `Stores[type]`, `Net Units`, `Return Rate %`, `Units per Transaction` |
| 5 | Line chart — الفواتير | 640 | 476 | 616 | 216 | X-axis: `DimDate[Year Month]` · Y-axis: `Total Transactions` |

**فورمات:**
- بصيرة 1: X-axis → Type = Continuous، وأظهر السنة/الشهر بترتيب `Year Month`.
- بصيرة 2 و3: Sort descending على `Net Units`، وداتا ليبلز ON.
- بصيرة 4: Totals OFF، وSort على `Net Units` تنازلي.
- سطر الشرح تحت العنوان: "Sample: 10 stores · 237 items · Jan 2013 – Aug 2017".

---

## 2. صفحة Sales & Seasonality

**الهدف:** إمتى بتبيع أكتر وإمتى أقل. الخريطة الحرارية هي أقوى بصيرة في التقرير كله،
فبتاخد أكبر مساحة.

### الكروت (5 كروت، Y = 148، H = 84)

| # | المقاس | X | W |
| --- | --- | --- | --- |
| 1 | `Net Units` | 24 | 236 |
| 2 | `Average Daily Units` | 272 | 236 |
| 3 | `Net Units MoM %` | 520 | 236 |
| 4 | `Net Units YoY %` | 768 | 236 |
| 5 | `Return Rate %` | 1016 | 236 |

### البصيرات

| # | البصيرة | X | Y | W | H | الحقول |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Matrix — خريطة حرارية** | 24 | 244 | 468 | 448 | Rows: `DimDate[Month Name]` · Columns: `DimDate[Day Name]` · Values: `Net Units` |
| 2 | Line chart — وحدات يومية | 504 | 244 | 372 | 220 | X-axis: `DimDate[Date]` · Y-axis: `Net Units` |
| 3 | Column + Line — سنة بسنة | 504 | 476 | 372 | 216 | X-axis: `DimDate[Year]` · Column Y: `Net Units` · Line Y (secondary): `Net Units YoY %` |
| 4 | Table — الفروع | 888 | 244 | 368 | 220 | `Stores[city]`, `Stores[type]`, `Net Units`, `Return Rate %` |
| 5 | Table — أفضل/أضعف الأصناف | 888 | 476 | 368 | 216 | `Items[family]`, `Net Units` · Filter: Top N = 10 (وبعدين كررها Bottom N = 10 لو المساحة سمحت) |
| 6 | Text box — ملاحظة | 24 | 700 | 900 | 16 | "الحبيبة: يوم × فرع × صنف. الخريطة بتقرأ الشهر × يوم الأسبوع." |

**فورمات الخريطة الحرارية (مهم):**
1. Format → **Cell elements → Background color** → ON → fx → **Format style = Gradient**،
   Minimum = `#0F1730`، Maximum = `#35E0A1`.
2. Format → Cell elements → Font color: خلّيها `#E8ECFF` لو الأرقام غامقة.
3. Row headers = `Month Name` (متأكد إنه Sort by `Month`)، وColumn headers = `Day Name`
   (Sort by `Day Of Week`) — كده الترتيب هيروح من يناير لديسمبر ومن الاتنين للحد.
4. Values → Display units = Millions، decimals = 1.

**ملاحظة على بصيرة 3:** خلّي سلسلة `Net Units YoY %` على **Secondary axis**، وإلا الخط
هيبقى مسطح عند الصفر.

---

## 3. صفحة Promotion Impact (observed)

**الهدف:** هل العرض بيرفع البيع؟ وبكام؟ — مع تنبيه صريح إن الرقم ملاحَظ مش سببي.

### الكروت (4 كروت، Y = 148، H = 84)

| # | المقاس | X | W |
| --- | --- | --- | --- |
| 1 | `Promo Share %` | 24 | 299 |
| 2 | `Promo Coverage %` | 335 | 299 |
| 3 | `Promo Lift % (observed)` | 646 | 299 |
| 4 | `Promo Units` | 957 | 299 |

### البصيرات

| # | البصيرة | X | Y | W | H | الحقول |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clustered column — عرض ضد غير عرض | 24 | 244 | 604 | 220 | X-axis: `Items[family]` · Y-axis: `Promo Units` + `Non Promo Units` |
| 2 | Clustered bar — الـlift حسب العائلة | 640 | 244 | 366 | 220 | Y-axis: `Items[family]` · X-axis: `Promo Lift % (observed)` · Top N = 10 |
| 3 | Clustered bar — الـlift حسب نوع الفرع | 1018 | 244 | 238 | 220 | Y-axis: `Stores[type]` · X-axis: `Promo Lift % (observed)` |
| 4 | Line chart — نصيب العرض عبر الزمن | 24 | 476 | 440 | 190 | X-axis: `DimDate[Year Month]` · Y-axis: `Promo Share %` |
| 5 | Table — تفصيل العائلات | 476 | 476 | 780 | 190 | `Items[family]`, `Promo Units`, `Non Promo Units`, `Promo Avg per Line`, `Base Avg per Line`, `Promo Lift % (observed)` |
| 6 | Text box — تنبيه | 476 | 674 | 780 | 18 | "Promo Lift % محسوب على نفس (صنف × فرع) في نفس الفترة — ملاحَظ، وليس أثرًا سببيًا." |

**فورمات:**
- بصيرة 1: ألوان `#35E0A1` (عرض) و`#93A1CC` (غير عرض) من Format → Data colors.
- بصيرة 2 و3: Conditional formatting على `Promo Lift %` (السالبة `#FF5D8F`، الموجبة `#35E0A1`).
- بصيرة 5: Sort descending على `Promo Lift % (observed)`.

---

## 4. صفحة Holidays & External

**الهدف:** إيه اللي غيّر الطلب غير العروض؟ (عطلات + سعر البترول) — ودي اللي بتخلي
تحليل الصفحة 3 مقنع.

### الكروت (4 كروت، Y = 148، H = 84)

| # | المقاس | X | W |
| --- | --- | --- | --- |
| 1 | `Holiday Days` | 24 | 299 |
| 2 | `Units on Holiday Days` | 335 | 299 |
| 3 | `Holiday Lift %` | 646 | 299 |
| 4 | `Average Oil Price` | 957 | 299 |

### البصيرات

| # | البصيرة | X | Y | W | H | الحقول |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clustered column — عطلة ضد يوم عادي | 24 | 244 | 420 | 220 | X-axis: (نص ثابت) · Y-axis: `Units on Holiday Days` + `Units on Normal Days` |
| 2 | Line chart بخطين — وحدات وسعر بترول | 456 | 244 | 800 | 220 | X-axis: `DimDate[Year Month]` · Y1: `Net Units` · Y2 (secondary): `Average Oil Price` |
| 3 | Matrix — حسب نوع العطلة | 24 | 476 | 440 | 190 | Rows: `Holidays[type]`, `Holidays[locale_name]` · Values: `Net Units`, `Holiday Days` |
| 4 | Table — قائمة العطلات | 476 | 476 | 780 | 190 | `Holidays[date]`, `Holidays[type]`, `Holidays[locale_name]`, `Holidays[description]`, `Holidays[transferred]`, `Net Units` |
| 5 | Text box — تنبيه | 476 | 674 | 780 | 18 | "الصفوف اللي `transferred = true` أيام عمل عادية (العطلة اتنقلت)، وبتحسب هنا كأيام عادية." |

**ملاحظة مهمة عن بصيرة 1:** مفيش عمود في الجدول اسمه "holiday/normal" — استخدم
بصيرتين بطاقة صغيرة جنب بعض، أو خلّي المحور X = نص ثابت واعمل مقياسين على Y.
لو شكلها مش مريح، البديل الأبسط: **Card** لـ`Units on Holiday Days` و**Card** لـ
`Units on Normal Days` جنب بعض (نفس مقاس الكارت 195×84)، وشيل بصيرة 1.

---

## 5. ترتيب التنفيذ المقترح داخل كل صفحة

1. الشريط الثابت: العنوان + سطر الشرح + رقم الصفحة + التلات فلاتر (انسخهم من صفحة 1).
2. الكروت (أول صف) — ده اللي بيحدد إيقاع الصفحة.
3. أكبر بصيرة في الصفحة (الخريطة الحرارية / الجدول) — خدها بمساحة واسعة.
4. البصيرات الصغيرة حوالين الكبيرة.
5. الفورمات: إخفاء Visual header، عناوين واضحة، أرقام بخانة عشرية واحدة.
6. آخر حاجة: **Format page → Wallpaper OFF**، وتأكد مفيش بصيرة خارجة عن الهامش.

## 6. تشيك نهائي قبل التسليم

- [ ] الأربع صفحات 1280×720، ومفيش حاجة خارج X=24..1256 أو Y=16..692.
- [ ] التلات فلاتر موجودة ومتزامنة على الأربع صفحات.
- [ ] كل كارت رقمه بيتغير لما تغيّر الفلتر (لو ثابت، يبقى فيه مشكلة علاقة).
- [ ] `DimDate` متعلّم كـ Date table، و`Net Units YoY %` بيطلع أرقام على مستوى السنة.
- [ ] `Return Rate %` صغير (أقل من 1%) — لو طلع كبير فيه مشكلة في الإشارة.
- [ ] مفيش بصيرة بتقول "Blank" — لو ظهرت، دي علاقة ناقصة أو تاريخ برّه مدى `DimDate`.
