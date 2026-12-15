
import re
import math
import heapq
from collections import defaultdict
from pathlib import Path

from .index import InvertedIndex
from .docstore import DocumentStore


INDEX_DIR = (
    Path(__file__).resolve().parent.parent
    / "index" / "wikir_en1k"
)

index = InvertedIndex(INDEX_DIR)
docstore = DocumentStore(INDEX_DIR / "documents.db")

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_PATTERN.findall(text.lower())


def retrieve(query, method="bm25", top_k=1000,
             k1=1.2, b=0.75):

    if method not in ("tfidf", "bm25"):
        raise ValueError(f"Unknown method: {method}")

    terms = dict.fromkeys(tokenize(query))
    scores = defaultdict(float)

    for term in terms:
        df = index.get_df(term)

        if df == 0:
            continue

        postings = index.get_postings(term)

        if method == "tfidf":
            idf = math.log(index.N / df)

            for doc_idx, positions in postings:
                tf = len(positions)
                scores[doc_idx] += tf * idf

        else:
            idf = math.log1p(
                (index.N - df + 0.5) / (df + 0.5)
            )

            for doc_idx, positions in postings:
                tf = len(positions)
                dl = index.get_doc_length(doc_idx)

                score = idf * (
                    tf * (k1 + 1)
                ) / (
                    tf + k1 * (
                        1 - b + b * dl / index.avgdl
                    )
                )

                scores[doc_idx] += score

    ranked = heapq.nlargest(
        top_k,
        scores.items(),
        key=lambda item: item[1]
    )

    return [
        {
            "id": index.get_doc_id(doc_idx),
            "doc_idx": doc_idx,
            "score": score
        }
        for doc_idx, score in ranked
    ]


def search(query, method="bm25", top_k=100,
           k1=1.2, b=0.75):

    ranked = retrieve(query, method, top_k, k1, b)
    results = []

    for result in ranked:
        doc = docstore.get(result["id"])

        if doc is None:
            continue

        results.append({
            **result,
            "title": doc.get("title", result["id"]),
            "content": doc["content"]
        })

    return results
