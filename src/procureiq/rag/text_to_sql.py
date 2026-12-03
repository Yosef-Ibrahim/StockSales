"""Tabular RAG: question -> validated read-only SQL -> rows (needs an LLM and a DuckDB warehouse file)."""
import re
from pathlib import Path

from .guardrails import validate_sql
from .prompts import SQL_SYSTEM, sql_prompt
from .schema_context import render_schema


class TextToSQL:
    def __init__(self, llm, db_path):
        self.llm, self.db = llm, Path(db_path)

    @property
    def available(self):
        return self.llm is not None and self.db.exists()

    def run(self, question, max_rows=30):
        import duckdb
        raw = self.llm(SQL_SYSTEM, sql_prompt(question, render_schema()), 0)
        sql = validate_sql(re.sub(r"```(?:sql)?", "", raw).strip())
        con = duckdb.connect(str(self.db), read_only=True)
        try:
            cur = con.execute(sql)
            cols = [c[0] for c in cur.description]
            rows = [dict(zip(cols, r)) for r in cur.fetchmany(max_rows)]
        finally:
            con.close()
        return {"sql": sql, "rows": rows}
