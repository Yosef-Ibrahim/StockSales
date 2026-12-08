"""Input checks and read-only SQL validation."""
import re

from .schema_context import ALLOWED_TABLES

BLOCKED = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|detach|copy|pragma|call|grant|truncate|"
                     r"install|load|export|set)\b", re.I)
INJECTION = re.compile(r"ignore (all |any |the )?(previous|prior|above) (instructions|rules)|system prompt|"
                       r"reveal .{0,20}(prompt|instructions)|jailbreak", re.I)


def check_question(q):
    q = (q or "").strip()
    if not q:
        return False, "Please type a question."
    if len(q) > 600:
        return False, "Please keep questions under 600 characters."
    if INJECTION.search(q):
        return False, ("I can only answer questions about StockSense: the data, forecasts, promotions "
                       "and procurement planning.")
    return True, ""


def validate_sql(sql, allowed=ALLOWED_TABLES, limit=200):
    s = sql.strip().rstrip(";").strip()
    if ";" in s or "--" in s or "/*" in s:
        raise ValueError("Multiple statements and comments are not allowed.")
    if not re.match(r"(?is)^(select|with)\b", s):
        raise ValueError("Only SELECT queries are allowed.")
    if BLOCKED.search(s):
        raise ValueError("The query contains a forbidden keyword.")
    if re.search(r"(?i)\b(from|join)\s+['\"]", s):
        raise ValueError("Reading files is not allowed.")
    ctes = {c.lower() for c in re.findall(r"(?i)\b(\w+)\s+as\s*\(", s)}
    for t in re.findall(r"(?i)\b(?:from|join)\s+([a-z_][\w.]*)", s):
        if t.lower() not in allowed and t.lower() not in ctes:
            raise ValueError(f"Table not allowed: {t}")
    if not re.search(r"(?i)\blimit\s+\d+", s):
        s += f" LIMIT {limit}"
    return s
