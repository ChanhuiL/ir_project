import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data/wikIR1k/documents.csv"
DB_PATH = ROOT / "index/wikir_en1k/documents.db"


def build_docstore():
    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL
            )
        """)

        with CSV_PATH.open(
            encoding="utf-8", newline=""
        ) as f:
            reader = csv.reader(f)
            next(reader)

            conn.executemany(
                """
                INSERT OR REPLACE INTO documents
                (id, content) VALUES (?, ?)
                """,
                reader
            )

        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    build_docstore()