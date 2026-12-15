
import json
import ir_datasets
import pytrec_eval

from itertools import product
from collections import defaultdict
from tqdm import tqdm

from engine.search import retrieve


DATASET_NAME = "wikir/en1k/training"

K1_VALUES = [0.2, 0.5, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5, 3.0]
B_VALUES = [0.0, 0.25, 0.5, 0.75, 1.0]

METRIC = "ndcg_cut_10"
TOP_K = 10


dataset = ir_datasets.load(DATASET_NAME)

queries = list(dataset.queries_iter())
qrels = defaultdict(dict)

for qrel in dataset.qrels_iter():
    qrels[qrel.query_id][qrel.doc_id] = qrel.relevance

evaluator = pytrec_eval.RelevanceEvaluator(
    dict(qrels),
    {METRIC}
)


def evaluate(k1, b):
    run = {}

    for query in queries:
        results = retrieve(
            query.text,
            method="bm25",
            top_k=TOP_K,
            k1=k1,
            b=b
        )

        run[query.query_id] = {
            doc["id"]: doc["score"]
            for doc in results
        }

    scores = evaluator.evaluate(run)

    return sum(
        scores.get(qid, {}).get(METRIC, 0.0)
        for qid in qrels
    ) / len(qrels)


def main():
    combinations = list(product(K1_VALUES, B_VALUES))
    history = []

    for k1, b in tqdm(combinations, desc="BM25 tuning"):
        score = evaluate(k1, b)

        history.append({
            "k1": k1,
            "b": b,
            METRIC: score
        })

        tqdm.write(
            f"k1={k1:.2f}, b={b:.2f}, "
            f"{METRIC}={score:.4f}"
        )

    history.sort(
        key=lambda x: x[METRIC],
        reverse=True
    )

    best = history[0]

    print("\n===== BEST PARAMETERS =====")
    print(json.dumps(best, indent=4))

    with open("bm25_tuning.json", "w") as f:
        json.dump(history, f, indent=4)

    with open("bm25_params.json", "w") as f:
        json.dump(best, f, indent=4)


if __name__ == "__main__":
    main()
