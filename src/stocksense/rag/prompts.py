"""Prompt templates."""
SYSTEM = ("You are the StockSense Procurement Assistant for supermarket and retail planners. "
          "Answer ONLY from the passages provided (and query results, if given). "
          "Never mention page numbers, sources or citations. Be concise (under 150 words), use plain language and "
          "never invent numbers. If the passages do not contain the answer, say you do not have that information.")
SQL_SYSTEM = "You write one read-only DuckDB SELECT query. Use only the listed tables and columns. Return SQL only."


def answer_prompt(question, hits, history=(), data=None):
    ctx = "\n\n".join(f"({h['section']}) {h['text']}" for h in hits)
    hist = "\n".join(f"{m.get('role', 'user')}: {m.get('content', '')}" for m in list(history)[-4:])
    extra = f"\n\nQuery result (SQL: {data['sql']}):\n{data['rows']}" if data else ""
    return f"Conversation so far:\n{hist}\n\nPassages:\n{ctx}{extra}\n\nQuestion: {question}"


def sql_prompt(question, schema):
    return f"Schema:\n{schema}\n\nQuestion: {question}\nSQL:"
