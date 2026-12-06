# Model next to `Dashboard.pbix`

الـ CSVs اللي مستخرجة من موديل `Dashboard.pbix` موجودة في `dashboard/exports/`، والـ model definition اللي رابطها ببعض موجود هنا:

| ملف | إيه هو |
| --- | --- |
| `model.bim` | موديل Tabular كامل (TMSL): **120 علاقة**، منها **67 نشطة** و**53 غير نشطة** (اللي كانت هتعمل loop فالعلاقات). كل جدول ليه partition من نوع Power Query بيقرأ الـ CSV بتاعه. |
| `powerquery/<Table>.m` | نفس استعلام Power Query لكل جدول لو حبيت تلصقه في Advanced Editor بنفسك. |
| `README.md` | الملف ده. |

## التطبيق على `Dashboard.pbix`

**خيار 1 — Power BI Desktop (Get Data لكل CSV):**
1. افتح `Dashboard.pbix` في Power BI Desktop.
2. Home → Get data → Text/CSV، اختار الملفات من `dashboard/exports/` (المهم: الـ 4 اللي فيهم بيانات: `Model.csv`, `Culture.csv`, `Annotation.csv`, `DBPROPERTIES.csv`).
3. من Model view اعمل العلاقات: `child(column) → parent(ID)` زي ما في `_model_relationships.csv`.

**خيار 2 — Tabular Editor (موديل واحد جاهز):**
1. افتح `Dashboard.pbix` في Power BI Desktop.
2. External Tools → Tabular Editor.
3. Tabular Editor → File → Open → `model.bim` (هيفتح الموديل الكامل بالـ 73 جدول والعلاقات).
4. Tabular Editor → Model → Save to the connected database (أو Deploy) لأن الـ Desktop هو الـ instance المفتوح.
5. رجّع الـ Desktop → Refresh → Save — الموديل بقى مضموم في الـ `.pbix`.

**خيار 3 — من سطر الأوامر (Tabular Editor CLI):**
```
"%LOCALAPPDATA%\Programs\Tabular Editor 2\TabularEditor.exe" "dashboard/model/model.bim" -D localhost:PORT "<DB>"
```
الـ `PORT` بتاع Power BI Desktop موجود في `%LOCALAPPDATA%\Microsoft\Power BI Desktop\AnalysisServicesWorkspaces\*\Data\msmdsrv.port.txt`.

## ملاحظة على البيانات
الـ `Dashboard.pbix` اللي في الريبو موديله فاضي (0 صفوف في `Table`/`Column`/`Partition`/`Measure`)، والـ CSVs فيها الهيكل بس (headers) ما عدا `Model`, `Culture`, `Annotation`, `DBPROPERTIES`. علشان كده العلاقات هنا هي علاقات هيكل الـ metadata. لو الـ pbix فيه جداول بيانات حقيقية، شغّل:

```
./.venv/Scripts/python.exe scripts/extract_pbix_metadata.py
./.venv/Scripts/python.exe scripts/build_pbix_model.py
./.venv/Scripts/python.exe scripts/link_model_to_pbix.py
```

وهيتولّد نفس الموديل بجداولك وعلاقاتها.
