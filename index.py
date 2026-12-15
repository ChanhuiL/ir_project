import json
import re
from collections import defaultdict
from pathlib import Path

import ir_datasets
from tqdm import tqdm

DATASET_NAME = "wikir/en1k"
OUTPUT_DIR = Path("index/wikir_en1k")
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")

def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())

def build_index(dataset_name: str):
    dataset = ir_datasets.load(dataset_name)

    inverted_index = defaultdict(list)
    doc_ids = []
    doc_lengths = []

    for doc_idx, doc in enumerate(
        tqdm(dataset.docs_iter(),
             total=dataset.docs_count(),
             desc="Indexing")
    ):
        tokens = tokenize(doc.text)

        doc_ids.append(doc.doc_id)
        doc_lengths.append(len(tokens))

        # Term별 등장 위치 수집
        term_positions = defaultdict(list)

        for pos, term in enumerate(tokens):
            term_positions[term].append(pos)

        # Positional inverted index 생성
        for term, positions in term_positions.items():
            inverted_index[term].append(
                [doc_idx, positions]
            )

    doc_count = len(doc_ids)
    total_tokens = sum(doc_lengths)

    doc_stats = {
        "doc_ids": doc_ids,
        "doc_lengths": doc_lengths,
        "avgdl": total_tokens / doc_count if doc_count else 0
    }

    return inverted_index, doc_stats

def save_index(inverted_index, doc_stats):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    vocabulary = {}

    with open(OUTPUT_DIR / "postings.dat", "wb") as f:
        for term, postings in tqdm(
            inverted_index.items(),
            desc="Saving postings"
        ):
            data = json.dumps(
                postings,
                separators=(",", ":")
            ).encode("utf-8")

            offset = f.tell()
            f.write(data)

            vocabulary[term] = [
                offset,
                len(data),
                len(postings)
            ]

    with open(
        OUTPUT_DIR / "vocabulary.json",
        "w", encoding="utf-8"
    ) as f:
        json.dump(vocabulary, f, separators=(",", ":"))

    with open(
        OUTPUT_DIR / "doc_stats.json",
        "w", encoding="utf-8"
    ) as f:
        json.dump(doc_stats, f, separators=(",", ":"))

def main():
    inverted_index, doc_stats = build_index(DATASET_NAME)

    save_index(inverted_index, doc_stats)

    print(f"Documents: {len(doc_stats['doc_ids']):,}")
    print(f"Vocabulary: {len(inverted_index):,}")
    print(f"Total tokens: {sum(doc_stats['doc_lengths']):,}")
    print(f"Average doc length: {doc_stats['avgdl']:.2f}")
    print(f"Index saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
