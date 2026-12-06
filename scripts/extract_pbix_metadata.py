"""Extract every table inside a PBIX DataModel into tabular form (CSV).

A PBIX is a zip that carries a ``DataModel`` part: an Analysis Services
backup (ABF) stream, usually XPress9-compressed.  The model metadata sits in an
SQLite database inside that backup, with one physical table per metadata
collection (Model, Table, Column, Partition, Measure, Relationship, ...).

This script decompresses the stream, finds the embedded SQLite database and
writes one CSV per metadata table plus a ``_tables_index.csv`` summary.

Usage (from the project root):

    python scripts/extract_pbix_metadata.py
    python scripts/extract_pbix_metadata.py dashboard/Dashboard.pbix -o outputs/powerbi_exports

The CSV files are written with UTF-8 and a BOM so Excel opens Arabic and other
non-ASCII text correctly.
"""

from __future__ import annotations

import argparse
import csv
import io
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PBIX = ROOT / "dashboard" / "Dashboard.pbix"
DEFAULT_OUT = ROOT / "dashboard" / "exports"

SINGLE_THREAD_SIGNATURE = "This backup was created using XPress9 compression."
MULTI_THREAD_SIGNATURE = "This backup was created using multithreaded XPrs9."
STREAM_STORAGE_SIGNATURE = b"\xff\xfe" + "STREAM_STORAGE_SIGNATURE_)!@#$%^&*(".encode("utf-16le")


def read_zip_member(pbix_path: Path, member: str = "DataModel") -> bytes:
    with zipfile.ZipFile(pbix_path) as archive:
        return archive.read(member)


def detect_compression(stream: bytes) -> str:
    if STREAM_STORAGE_SIGNATURE in stream[:72]:
        return "uncompressed"
    signature = stream[:102].decode("utf-16le", errors="ignore")
    if SINGLE_THREAD_SIGNATURE in signature:
        return "single"
    if MULTI_THREAD_SIGNATURE in signature:
        return "multi"
    raise RuntimeError("Unknown DataModel compression format")


def decompress_single(stream: bytes) -> bytes:
    from xpress9 import Xpress9

    buffer = io.BytesIO(stream)
    buffer.seek(102)  # skip the signature block
    output = bytearray()
    engine = Xpress9()
    try:
        while True:
            header = buffer.read(8)
            if len(header) < 8:
                break
            raw_size = int.from_bytes(header[:4], "little")
            compressed_size = int.from_bytes(header[4:], "little")
            payload = buffer.read(compressed_size)
            if len(payload) < compressed_size:
                break
            output += engine.decompress(payload, raw_size)
    finally:
        del engine
    return bytes(output)


def decompress_multi(stream: bytes) -> bytes:
    from xpress9 import Xpress9

    buffer = io.BytesIO(stream)
    buffer.seek(102)
    chunks_per_thread = int.from_bytes(buffer.read(8), "little")
    prefix_chunks = int.from_bytes(buffer.read(8), "little")
    prefix_threads = int.from_bytes(buffer.read(8), "little")
    main_threads = int.from_bytes(buffer.read(8), "little")
    buffer.read(8)  # chunk uncompressed size

    output = bytearray()

    def read_group(threads: int, chunks: int) -> None:
        for _ in range(threads):
            engine = Xpress9()
            try:
                for _ in range(chunks):
                    raw_size = int.from_bytes(buffer.read(4), "little")
                    compressed_size = int.from_bytes(buffer.read(4), "little")
                    payload = buffer.read(compressed_size)
                    output.extend(engine.decompress(payload, raw_size))
            finally:
                del engine

    read_group(prefix_threads, prefix_chunks)
    read_group(main_threads, chunks_per_thread)
    return bytes(output)


SQLITE_MARKER = b"SQLite format 3\x00"


def sqlite_size(stream: bytes, offset: int) -> int:
    """Size of the SQLite database that starts at ``offset``, from its header."""
    page_size = int.from_bytes(stream[offset + 16 : offset + 18], "big")
    if page_size == 1:  # SQLite stores 64 KiB pages as the value 1
        page_size = 65536
    page_count = int.from_bytes(stream[offset + 28 : offset + 32], "big")
    return page_size * page_count


def find_sqlite_db(stream: bytes) -> tuple[bytes, dict]:
    """Locate the SQLite metadata database inside the decompressed stream.

    Modern Power BI models use the TabularMetadata storage engine: the model
    definition (tables, columns, partitions, measures, relationships, ...) is an
    SQLite database embedded as one of the backup files.  The backup directory
    is not always in the first header page, so the SQLite header is located
    directly and its size comes from the database header itself.
    """
    offset = stream.find(SQLITE_MARKER)
    if offset < 0:
        raise RuntimeError("No SQLite metadata database found inside the DataModel")
    size = sqlite_size(stream, offset)
    entry = {"path": "Metadata (embedded SQLite)", "size": size, "offset": offset}
    return stream[offset : offset + size], entry


def write_csv(path: Path, header: list[str], rows) -> int:
    count = 0
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def safe_name(name: str) -> str:
    cleaned = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
    return cleaned or "table"


def extract(pbix_path: Path, out_dir: Path) -> list[dict]:
    stream = read_zip_member(pbix_path)
    compression = detect_compression(stream)
    if compression == "uncompressed":
        unpacked = stream
    elif compression == "single":
        unpacked = decompress_single(stream)
    else:
        unpacked = decompress_multi(stream)

    db_bytes, entry = find_sqlite_db(unpacked)
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tmp:
        tmp.write(db_bytes)
        tmp_path = Path(tmp.name)

    summary = []
    try:
        connection = sqlite3.connect(f"file:{tmp_path}?mode=ro", uri=True)
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
            tables = [row[0] for row in cursor.fetchall()]
            for table in tables:
                cursor.execute(f'SELECT * FROM "{table}"')
                header = [d[0] for d in cursor.description]
                count = write_csv(out_dir / f"{safe_name(table)}.csv", header, cursor.fetchall())
                summary.append({"table": table, "rows": count, "columns": len(header), "file": f"{safe_name(table)}.csv"})
        finally:
            connection.close()
    finally:
        tmp_path.unlink(missing_ok=True)

    write_csv(
        out_dir / "_tables_index.csv",
        ["table", "rows", "columns", "file"],
        [[s["table"], s["rows"], s["columns"], s["file"]] for s in summary],
    )
    print(f"DataModel compression: {compression}")
    print(f"SQLite metadata file: {entry['path']} ({entry['size']:,} bytes at offset {entry['offset']})")
    print(f"Extracted {len(summary)} metadata tables -> {out_dir}")
    for s in summary:
        if s["rows"]:
            print(f"  {s['table']:<32} {s['rows']:>6} rows x {s['columns']} cols")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbix", nargs="?", default=str(DEFAULT_PBIX), help="path to the .pbix file")
    parser.add_argument("-o", "--out", default=str(DEFAULT_OUT), help="output directory for the CSV files")
    args = parser.parse_args(argv)

    pbix_path = Path(args.pbix)
    if not pbix_path.exists():
        print(f"PBIX not found: {pbix_path}", file=sys.stderr)
        return 1

    summary = extract(pbix_path, Path(args.out))
    if not any(s["rows"] for s in summary):
        print("Note: the model has no user tables; only the metadata schema was written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
