"""Render the four StockSense dashboard pages into one PDF.

Requires the Dash app to be running (python dashboard/plotly_app/app.py) and
Chrome or Edge installed.  Each page is printed on its own and the four PDFs
are merged with pypdf, which is more reliable than relying on CSS page breaks.

    python dashboard/plotly_app/build_pdf.py
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import pypdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "StockSense_Dashboard_Plotly.pdf"
PAGES = 4
URL = "http://127.0.0.1:8050/?export&page={page}"

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_chrome() -> str:
    for path in CHROME_PATHS:
        if Path(path).exists():
            return path
    raise SystemExit("Chrome/Edge not found — open the PDF export URL in a browser and print to PDF.")


def main() -> int:
    chrome = find_chrome()
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for page in range(1, PAGES + 1):
            dest = Path(tmp) / f"page{page}.pdf"
            proc = subprocess.run(
                [
                    chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                    "--virtual-time-budget=30000",
                    f"--user-data-dir={Path(tmp) / 'profile'}",
                    f"--print-to-pdf={dest}",
                    URL.format(page=page),
                ],
                capture_output=True, text=True,
            )
            if not dest.exists() or dest.stat().st_size < 5000:
                print(proc.stdout[-500:], proc.stderr[-500:])
                raise SystemExit(f"page {page} did not print")
            parts.append(dest)
            print(f"page {page}: {dest.stat().st_size // 1024} KB")

        writer = pypdf.PdfWriter()
        for part in parts:
            writer.append(str(part))
        with open(OUT, "wb") as fh:
            writer.write(fh)

    print(f"written {OUT} ({OUT.stat().st_size // 1024} KB, {PAGES} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
