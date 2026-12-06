"""Link the extracted CSV tables to ``dashboard/Dashboard.pbix``.

The CSVs written by ``extract_pbix_metadata.py`` are the metadata collections
of the model inside the PBIX.  This script turns them into a Tabular model
definition so Power BI can load them:

* ``model/model.bim``       TMSL model: 73 tables with typed columns, one Power
                            Query (M) partition per CSV, and the inferred
                            relationships (loop-closing links are marked
                            inactive so the model stays importable).
* ``model/powerquery/*.m``  the same M expression as a single query file per
                            table, for pasting into the Advanced Editor.
* ``model/README.md``       how to apply the definition to Dashboard.pbix.

Usage (from the project root):

    python scripts/link_model_to_pbix.py
    python scripts/link_model_to_pbix.py -d dashboard/exports -p dashboard/Dashboard.pbix
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXPORTS = ROOT / "dashboard" / "exports"
DEFAULT_PBIX = ROOT / "dashboard" / "Dashboard.pbix"
DEFAULT_MODEL_DIR = ROOT / "dashboard" / "model"

INT64 = {"ID"}


def is_integer_column(name: str) -> bool:
    return name == "ID" or (name.endswith("ID") and len(name) > 2)


def m_type(name: str) -> str:
    return "Int64.Type" if is_integer_column(name) else "type text"


def data_type(name: str) -> str:
    return "int64" if is_integer_column(name) else "string"


def read_index(directory: Path) -> list[dict]:
    with (directory / "_tables_index.csv").open(encoding="utf-8-sig", newline="") as handle:
        return [{"table": row["table"], "rows": int(row["rows"]), "file": row["file"]} for row in csv.DictReader(handle)]


def read_columns(directory: Path, tables: list[dict]) -> dict[str, list[str]]:
    columns = {}
    for entry in tables:
        with (directory / entry["file"]).open(encoding="utf-8-sig", newline="") as handle:
            columns[entry["table"]] = next(csv.reader(handle))
    return columns


def read_relationships(directory: Path) -> list[dict]:
    path = directory / "_model_relationships.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return [
            {"child": row["child_table"], "column": row["child_column"], "parent": row["parent_table"], "parent_column": row["parent_column"]}
            for row in csv.DictReader(handle)
        ]


def mark_active(tables: list[str], links: list[dict]) -> list[bool]:
    """Active links must not close a loop, or Power BI reports ambiguity."""
    parent = {name: name for name in tables}

    def find(name: str) -> str:
        while parent[name] != name:
            parent[name] = parent[parent[name]]
            name = parent[name]
        return name

    active = []
    for link in links:
        root_child, root_parent = find(link["child"]), find(link["parent"])
        if root_child == root_parent:
            active.append(False)
        else:
            parent[root_child] = root_parent
            active.append(True)
    return active


def m_expression(csv_path: Path, columns: list[str]) -> str:
    path = str(csv_path).replace("\\", "/").replace('"', '""')
    transforms = ", ".join(f'{{"{c.replace(chr(34), chr(34) * 2)}", {m_type(c)}}}' for c in columns)
    return (
        "let\n"
        f'    Source = Csv.Document(File.Contents("{path}"), [Delimiter = ",", Encoding = 65001]),\n'
        '    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),\n'
        f'    Typed = Table.TransformColumnTypes(Promoted, {{{transforms}}})\n'
        "in\n"
        "    Typed"
    )


def write_queries(model_dir: Path, exports: Path, columns: dict[str, list[str]]) -> None:
    query_dir = model_dir / "powerquery"
    query_dir.mkdir(parents=True, exist_ok=True)
    for stale in query_dir.glob("*.m"):
        stale.unlink()
    for table, header in columns.items():
        (query_dir / f"{table}.m").write_text(m_expression(exports / f"{table}.csv", header), encoding="utf-8")


def write_bim(model_dir: Path, exports: Path, columns: dict[str, list[str]], links: list[dict], active: list[bool]) -> Path:
    tables = []
    for name in sorted(columns):
        header = columns[name]
        tables.append(
            {
                "name": name,
                "columns": [
                    {"name": column, "dataType": data_type(column), "sourceColumn": column, "lineageTag": f"{name}.{column}"}
                    for column in header
                ],
                "partitions": [
                    {
                        "name": name,
                        "mode": "import",
                        "source": {"type": "m", "expression": m_expression(exports / f"{name}.csv", header)},
                    }
                ],
            }
        )

    relationships = []
    for index, link in enumerate(links):
        name = f"{link['child']}.{link['column']} -> {link['parent']}.{link['parent_column']}"
        relationships.append(
            {
                "name": f"rel_{index:03d}_{name}"[:120],
                "fromTable": link["child"],
                "fromColumn": link["column"],
                "toTable": link["parent"],
                "toColumn": link["parent_column"],
                "fromCardinality": "many",
                "toCardinality": "one",
                "crossFilteringBehavior": "oneDirection",
                "securityFilteringBehavior": "oneDirection",
                "isActive": active[index],
            }
        )

    model = {
        "name": "Dashboard",
        "compatibilityLevel": 1606,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": tables,
            "relationships": relationships,
        },
    }
    path = model_dir / "model.bim"
    path.write_text(json.dumps(model, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def write_readme(model_dir: Path, pbix: Path, exports: Path, links: list[dict], active: list[bool]) -> Path:
    active_count = sum(active)
    inactive = len(links) - active_count
    readme = f"""# Model next to `Dashboard.pbix`

الـ CSVs اللي مستخرجة من موديل `{pbix.name}` موجودة في `{exports.relative_to(ROOT).as_posix()}/`، والـ model definition اللي رابطها ببعض موجود هنا:

| ملف | إيه هو |
| --- | --- |
| `model.bim` | موديل Tabular كامل (TMSL): **{len(links)} علاقة**، منها **{active_count} نشطة** و**{inactive} غير نشطة** (اللي كانت هتعمل loop فالعلاقات). كل جدول ليه partition من نوع Power Query بيقرأ الـ CSV بتاعه. |
| `powerquery/<Table>.m` | نفس استعلام Power Query لكل جدول لو حبيت تلصقه في Advanced Editor بنفسك. |
| `README.md` | الملف ده. |

## التطبيق على `Dashboard.pbix`

**خيار 1 — Power BI Desktop (Get Data لكل CSV):**
1. افتح `{pbix.name}` في Power BI Desktop.
2. Home → Get data → Text/CSV، اختار الملفات من `{exports.relative_to(ROOT).as_posix()}/` (المهم: الـ 4 اللي فيهم بيانات: `Model.csv`, `Culture.csv`, `Annotation.csv`, `DBPROPERTIES.csv`).
3. من Model view اعمل العلاقات: `child(column) → parent(ID)` زي ما في `_model_relationships.csv`.

**خيار 2 — Tabular Editor (موديل واحد جاهز):**
1. افتح `{pbix.name}` في Power BI Desktop.
2. External Tools → Tabular Editor.
3. Tabular Editor → File → Open → `model.bim` (هيفتح الموديل الكامل بالـ 73 جدول والعلاقات).
4. Tabular Editor → Model → Save to the connected database (أو Deploy) لأن الـ Desktop هو الـ instance المفتوح.
5. رجّع الـ Desktop → Refresh → Save — الموديل بقى مضموم في الـ `.pbix`.

**خيار 3 — من سطر الأوامر (Tabular Editor CLI):**
```
"%LOCALAPPDATA%\\Programs\\Tabular Editor 2\\TabularEditor.exe" "dashboard/model/model.bim" -D localhost:PORT "<DB>"
```
الـ `PORT` بتاع Power BI Desktop موجود في `%LOCALAPPDATA%\\Microsoft\\Power BI Desktop\\AnalysisServicesWorkspaces\\*\\Data\\msmdsrv.port.txt`.

## ملاحظة على البيانات
الـ `{pbix.name}` اللي في الريبو موديله فاضي (0 صفوف في `Table`/`Column`/`Partition`/`Measure`)، والـ CSVs فيها الهيكل بس (headers) ما عدا `Model`, `Culture`, `Annotation`, `DBPROPERTIES`. علشان كده العلاقات هنا هي علاقات هيكل الـ metadata. لو الـ pbix فيه جداول بيانات حقيقية، شغّل:

```
./.venv/Scripts/python.exe scripts/extract_pbix_metadata.py
./.venv/Scripts/python.exe scripts/build_pbix_model.py
./.venv/Scripts/python.exe scripts/link_model_to_pbix.py
```

وهيتولّد نفس الموديل بجداولك وعلاقاتها.
"""
    path = model_dir / "README.md"
    path.write_text(readme, encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-d", "--dir", default=str(DEFAULT_EXPORTS), help="folder with the exported CSVs")
    parser.add_argument("-p", "--pbix", default=str(DEFAULT_PBIX), help="the .pbix the model belongs to")
    parser.add_argument("-m", "--model-dir", default=str(DEFAULT_MODEL_DIR), help="where to write the model definition")
    args = parser.parse_args(argv)

    exports = Path(args.dir)
    if not (exports / "_tables_index.csv").exists():
        print(f"Missing {exports / '_tables_index.csv'} — run scripts/extract_pbix_metadata.py first")
        return 1
    model_dir = Path(args.model_dir)
    model_dir.mkdir(parents=True, exist_ok=True)

    tables = read_index(exports)
    columns = read_columns(exports, tables)
    links = read_relationships(exports)
    active = mark_active(list(columns), links)

    write_queries(model_dir, exports, columns)
    bim = write_bim(model_dir, exports, columns, links, active)
    readme = write_readme(model_dir, Path(args.pbix), exports, links, active)

    print(f"Tables: {len(columns)} | relationships: {len(links)} ({sum(active)} active, {len(links) - sum(active)} inactive)")
    print(f"Model definition: {bim}")
    print(f"Power Query files: {model_dir / 'powerquery'}")
    print(f"Instructions:     {readme}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
