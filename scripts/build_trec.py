
import argparse
from pathlib import Path
from time import perf_counter

import ir_datasets
from tqdm import tqdm

from engine.search import retrieve


ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "eval"
DATASET_NAME = "wikir/en1k/test"


def generate_qrels(dataset):
    path = OUTPUT_DIR / "qrels.txt"

    with path.open("w", encoding="utf-8", newline="\n") as f:
        for qrel in dataset.qrels_iter():
            f.write(
                f"{qrel.query_id} 0 "
                f"{qrel.doc_id} {qrel.relevance}\n"
            )

    print(f"Qrels saved: {path}")


def generate_run(dataset, method="bm25",
                 top_k=1000, k1=1.2, b=0.75):

    path = OUTPUT_DIR / "run.txt"
    queries = list(dataset.queries_iter())

    total_time = 0.0
    total_results = 0

    with path.open("w", encoding="utf-8", newline="\n") as f:
        for query in tqdm(queries, desc=method):

            start = perf_counter()

            results, _ = retrieve(
                query.text,
                method=method,
                top_k=top_k,
                k1=k1,
                b=b
            )

            total_time += perf_counter() - start

            for rank, doc in enumerate(results, start=1):
                f.write(
                    f"{query.query_id} Q0 "
                    f"{doc['id']} {rank} "
                    f"{doc['score']:.17g} {method}\n"
                )

                total_results += 1

    avg_latency = (
        total_time / len(queries) * 1000
        if queries else 0.0
    )

    print("\n===== RUN SUMMARY =====")
    print(f"Dataset: {DATASET_NAME}")
    print(f"Method: {method}")
    print(f"Queries: {len(queries):,}")
    print(f"Top-K: {top_k:,}")
    print(f"Total results: {total_results:,}")
    print(f"Average latency: {avg_latency:.2f} ms")
    print(f"Run saved: {path}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--method",
        choices=["tfidf", "bm25"],
        default="bm25"
    )

    parser.add_argument("--top-k", type=int, default=1000)
    parser.add_argument("--k1", type=float, default=1.2)
    parser.add_argument("--b", type=float, default=0.75)

    args = parser.parse_args()

    if args.top_k <= 0:
        parser.error("--top-k must be positive")

    if args.k1 < 0 or not 0 <= args.b <= 1:
        parser.error("Invalid BM25 parameters")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    dataset = ir_datasets.load(DATASET_NAME)

    generate_qrels(dataset)

    generate_run(
        dataset,
        method=args.method,
        top_k=args.top_k,
        k1=args.k1,
        b=args.b
    )


if __name__ == "__main__":
    main()
