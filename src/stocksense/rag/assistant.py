"""ProcureAssistant: guardrails -> retrieval over the knowledge-base PDF -> optional SQL -> a plain answer."""
import logging
import re
from pathlib import Path

from .guardrails import check_question
from .llm import get_llm
from .pdf_loader import load_chunks
from .prompts import SYSTEM, answer_prompt
from .retriever import BM25Retriever, tok
from .text_to_sql import TextToSQL

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[3]
DEFAULTS = {"knowledge_base_pdf": "docs/knowledge_base/StockSense_Knowledge_Base.pdf",
            "warehouse_path": "data/warehouse/stocksense.duckdb", "top_k": 4, "min_score": 0.8, "max_history_turns": 4}
HELLO = ("Hi! I can explain how StockSense works: the three tools, what each field means, and terms like lift or safety stock. "
         "What would you like to know?")
NOT_FOUND = ("I don't have information about that. Try asking about a tool, a field or a term such as forecast, "
             "promotion lift, safety stock or service level.")
GREET = re.compile(r"^\W*(hi|hello|hey|good (morning|afternoon|evening)|thanks|thank you)\b[\w\s!.,]{0,15}$", re.I)
ABOUT = re.compile(r"\b(what is|what's|whats|about|overview|introduce)\b.{0,25}\bstocksense\b|^\W*(help|what can (you|i) do)\W*$", re.I)
FAQ = re.compile(r"^Q:\s*(.+?\?)\s*A:\s*(.+)$", re.S)
FIELDS = re.compile(r"\b(enter|fill( in)?|inputs?|fields?|type in)\b", re.I)
CITE = re.compile(r"\s*[\[(]\s*(?:p|pp|page)\.?\s*\d+[^\])]*[\])]", re.I)
DATA_Q = re.compile(r"\b(how many|total|sum|average|avg|top|highest|lowest|count|most|least|per store|per item)\b", re.I)


def load_cfg():
    cfg, f = dict(DEFAULTS), ROOT / "configs/rag.yaml"
    if f.exists():
        import yaml
        cfg.update(yaml.safe_load(f.read_text()) or {})
    return cfg


def snippet(text, n=220):
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "..."


def plain(entry):
    """An FAQ entry answers with its answer part only; any other entry is used as written."""
    m = FAQ.match(entry["text"])
    return m.group(2).strip() if m else entry["text"]


def extractive(question, hits):
    """Offline answer: the best matching entry, plus a second one when it matches almost as well."""
    if not hits:
        return NOT_FOUND
    parts = [plain(hits[0])] + [plain(h) for h in hits[1:2] if h["score"] >= .75 * hits[0]["score"]]
    return parts[0] if len(parts) == 1 else "\n".join("\u2022 " + p for p in parts)


class ProcureAssistant:
    def __init__(self, cfg=None):
        self.cfg = {**load_cfg(), **(cfg or {})}
        self.pdf_path = ROOT / self.cfg["knowledge_base_pdf"]
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"{self.pdf_path} not found. Run: python scripts/build_knowledge_base.py")
        self.chunks = load_chunks(self.pdf_path)
        self.retriever = BM25Retriever(self.chunks)
        self.llm = get_llm()
        self.sql = TextToSQL(self.llm, ROOT / self.cfg["warehouse_path"])

    def info(self):
        return {"pages": max(c["page"] for c in self.chunks), "passages": len(self.chunks),
                "mode": "gemini" if self.llm else "extractive", "sql": self.sql.available}

    @staticmethod
    def reply(answer, mode, sources=()):
        return {"answer": answer, "sources": list(sources), "mode": mode, "sql": None}

    def field_list(self, query):
        """For 'what do I enter in the forecast tool?': every input of the tool whose name the question mentions."""
        q, best, score = set(tok(query)), None, 0
        for sec in ("3.", "4.", "5."):
            title = next((c["section"] for c in self.chunks if c["section"].startswith(sec)), None)
            if title and len(q & set(tok(title))) > score:
                best, score = title, len(q & set(tok(title)))
        out = []
        for c in self.chunks:
            if best and c["section"] == best:
                if c["text"].startswith("Result:"):
                    break
                if not c["text"].startswith("Purpose:"):
                    out.append(c["text"])
        return out

    def ask(self, question, history=()):
        ok, msg = check_question(question)
        if not ok:
            return self.reply(msg, "guardrail")
        if GREET.match(question):
            return self.reply(HELLO, "chat")
        if ABOUT.search(question):
            intro = [c for c in self.chunks if c["section"].startswith("1.")][:2]
            if intro:
                return self.reply("\n".join(c["text"] for c in intro), "about")
        history = [m for m in history if isinstance(m, dict)][-2 * self.cfg["max_history_turns"]:]
        query = question
        if len(tok(question)) < 2:  # a very short follow-up borrows context from the last user question
            prev = next((m.get("content", "") for m in reversed(history) if m.get("role") == "user"), "")
            query = f"{prev} {question}"
        hits = [h for h in self.retriever.search(query, self.cfg["top_k"]) if h["score"] >= self.cfg["min_score"]]
        fields = self.field_list(query) if (not self.llm and FIELDS.search(question)) else []
        if fields:
            return self.reply("\n".join("\u2022 " + t for t in fields), "extractive")
        data = None
        if self.sql.available and DATA_Q.search(question):
            try:
                data = self.sql.run(question)
            except Exception as e:
                log.warning("text-to-SQL failed: %s", e)
                data = None
        if not hits and not data:
            return self.reply(NOT_FOUND, "no-answer")
        mode = "extractive"
        if self.llm:
            try:
                answer, mode = self.llm(SYSTEM, answer_prompt(question, hits, history, data)), "gemini"
            except Exception as e:  # key/model/quota problems show up here: log them, then answer extractively
                log.warning("Gemini call failed, using the extractive answer: %s", e)
                answer = extractive(question, hits)
        else:
            answer = extractive(question, hits)
        answer = CITE.sub("", answer).strip()  # answers never carry reference marks
        seen, sources = set(), []
        for h in hits:
            if (h["page"], h["section"]) not in seen and len(sources) < 3:
                seen.add((h["page"], h["section"]))
                sources.append({"page": h["page"], "section": h["section"], "snippet": snippet(h["text"]), "score": h["score"]})
        return {"answer": answer, "sources": sources, "mode": mode, "sql": data}
