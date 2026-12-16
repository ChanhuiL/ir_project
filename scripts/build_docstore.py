import sqlite3
import ir_datasets

from pathlib import Path
from tqdm import tqdm


ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "index/wikir_en1k/documents.db"

DATASET_NAME = "wikir/en1k"


def build_docstore():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    dataset = ir_datasets.load(DATASET_NAME)
    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL
            )
        """)

        documents = (
            (doc.doc_id, doc.text)
            for doc in tqdm(
                dataset.docs_iter(),
                total=dataset.docs_count(),
                desc="Building document store"
            )
        )

        conn.executemany("""
            INSERT OR REPLACE INTO documents
            (id, content) VALUES (?, ?)
        """, documents)

        conn.commit()

        count = conn.execute(
            "SELECT COUNT(*) FROM documents"
        ).fetchone()[0]

        print(f"Documents: {count:,}")
        print(f"Document store saved: {DB_PATH}")

    finally:
        conn.close()


if __name__ == "__main__":
    build_docstore()