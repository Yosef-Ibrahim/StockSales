"""Load the knowledge-base PDF as a list of short entries (one bullet or paragraph each), tagged with page and section."""
import re

from pypdf import PdfReader

FOOTER = re.compile(r"StockSense Knowledge Base\s*(Page\s*\d+)?|^\s*Page\s*\d+\s*$", re.M)
HEADING = re.compile(r"^\d+\.\s+\S")
BULLET = re.compile(r"^[\u2022\u25cf\u25aa\u00b7\uf0b7\x7f]\s*")  # how a bullet comes out of the PDF depends on the reader


def load_chunks(path, skip=(1,)):
    """Every bullet in the PDF becomes one entry. The cover page (page 1) is skipped."""
    chunks, section, cur, start = [], "Overview", [], 0

    def flush():
        nonlocal cur
        text = " ".join(cur).strip()
        if text:
            chunks.append({"text": text, "page": start, "section": section})
        cur = []

    for pno, page in enumerate(PdfReader(str(path)).pages, 1):
        if pno in skip:
            continue
        for line in FOOTER.sub("", page.extract_text() or "").splitlines():
            line = line.strip()
            if not line:
                continue
            if HEADING.match(line) and len(line) < 70:
                flush()
                section = line
                continue
            if BULLET.match(line):
                flush()
                start, line = pno, BULLET.sub("", line)
            elif not cur:
                start = pno
            if line:
                cur.append(line)
    flush()
    return chunks
