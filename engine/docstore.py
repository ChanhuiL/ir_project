import sqlite3
from pathlib import Path


class DocumentStore:
    def __init__(self, db_path):
        self.db_path = Path(db_path)

    def get(self, doc_id):
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                """
                SELECT id, content
                FROM documents
                WHERE id = ?
                """,
                (str(doc_id),)
            ).fetchone()

        if row is None:
            return None

        return {
            "id": row[0],
            "content": row[1]
        }