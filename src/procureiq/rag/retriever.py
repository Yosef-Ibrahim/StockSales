"""Dependency-free BM25 retriever over the knowledge-base entries."""
import math
import re
from collections import Counter

STOP = set("a an the of and or to in on for is are was were be by with as at from that this it its how what which do does did "
           "can could would should i you we about me my tell there here please where when why who many much put enter field "
           "get want need use show see".split())
SYN = {"predict": "forecast", "prediction": "forecast", "projection": "forecast", "buy": "order", "purchase": "order",
       "discount": "promotion", "promo": "promotion", "conversation": "chat", "message": "chat", "old": "history",
       "previous": "history", "inventory": "stock", "shelf": "stock"}
PHRASES = [(re.compile(r"\b(too much|too many|excess|surplus)\b"), "overstock"),
           (re.compile(r"\b(too little|too few|not enough|shortage|run out|runs out|running out|out of stock|stockout)\b"), "understock")]
TERM = re.compile(r"^([A-Z][A-Za-z ]{1,28}):")


def tok(text):
    """Lower-case words without filler, plural endings removed and cut to 4 letters, so that
    'forecast', 'forecasting' and 'forecasts' (or 'order' and 'ordering') match each other."""
    text = text.lower()
    for pat, repl in PHRASES:
        text = pat.sub(repl, text)
    out = []
    for w in re.findall(r"[a-z0-9]+", text):
        if w in STOP:
            continue
        w = SYN.get(w, w)
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w[:4])
    return out


class BM25Retriever:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.docs, self.terms, self.titles = [], [], []
        for c in chunks:
            d = Counter(tok(c["text"]))
            for t in tok(c["section"]):  # the section title counts, but less than the entry's own words
                d[t] += 0.3
            self.docs.append(d)
            self.titles.append(set(tok(c["section"])))
            m = None if c["text"].startswith("Q:") else TERM.match(c["text"])
            ts = set(tok(m.group(1))) if m else set()  # "Store type: ..." is the entry for the term "store type"
            self.terms.append(set() if ts <= {"purp", "resu"} else ts)  # "Purpose" and "Result" are labels, not terms
        self.len = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.len) / max(len(self.len), 1)
        df = Counter(t for d in self.docs for t in d)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + .5) / (f + .5)) for t, f in df.items()}

    def search(self, query, k=4):
        q = tok(query)
        qs, scored = set(q), []
        for i, d in enumerate(self.docs):
            s = 0.0
            for t in qs:
                f = d.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
            if s > 0 and self.terms[i] and self.terms[i] <= qs:
                s += 2.0 * len(self.terms[i])  # the question names the term this entry defines
            common = qs & self.titles[i]
            if s > 0 and len(common) >= 2:
                s += 1.5 * len(common)  # the question is about this whole section
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return [{**self.chunks[i], "score": round(s, 3)} for s, i in scored[:k]]
