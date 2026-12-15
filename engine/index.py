import json
from pathlib import Path

class InvertedIndex:
    def __init__(self, index_dir):
        self.index_dir = Path(index_dir)

        with open(
            self.index_dir / "vocabulary.json",
            encoding="utf-8"
        ) as f:
            self.vocabulary = json.load(f)

        with open(
            self.index_dir / "doc_stats.json",
            encoding="utf-8"
        ) as f:
            stats = json.load(f)

        self.doc_ids = stats["doc_ids"]
        self.doc_lengths = stats["doc_lengths"]
        self.avgdl = stats["avgdl"]
        self.N = len(self.doc_ids)

        self._file = open(
            self.index_dir / "postings.dat", "rb"
        )

    def get_postings(self, term):
        entry = self.vocabulary.get(term)

        if entry is None:
            return []

        offset, length, _ = entry

        self._file.seek(offset)
        data = self._file.read(length)

        return json.loads(data)

    def get_df(self, term):
        entry = self.vocabulary.get(term)
        return entry[2] if entry else 0

    def get_doc_length(self, doc_idx):
        return self.doc_lengths[doc_idx]

    def get_doc_id(self, doc_idx):
        return self.doc_ids[doc_idx]

    def close(self):
        self._file.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
