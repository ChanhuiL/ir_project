
import ir_datasets
import pytrec_eval

from collections import defaultdict
from time import perf_counter
from tqdm import tqdm

from engine.search import retrieve


dataset = ir_datasets.load("wikir/en1k/test")

queries = list(dataset.queries_iter())
qrels = defaultdict(dict)

for qrel in dataset.qrels_iter():
    qrels[qrel.query_id][qrel.doc_id] = qrel.relevance


METRICS = {
    "map",
    "recip_rank",
    "P_5",
    "P_10",
    "ndcg_cut_10",
    "ndcg_cut_20",
    "recall_100",
    "recall_1000"
}


def evaluate(method, top_k=1000, k1=1.2, b=0.75):
    run = {}
    elapsed_times = []

    for query in tqdm(queries, desc=method):
        start = perf_counter()

        results = retrieve(
            query.text,
            method=method,
            top_k=top_k,
            k1=k1,
            b=b
        )

        elapsed_times.append(perf_counter() - start)

        run[query.query_id] = {
            doc["id"]: doc["score"]
            for doc in results
        }

    evaluator = pytrec_eval.RelevanceEvaluator(
        dict(qrels),
        METRICS
    )

    scores = evaluator.evaluate(run)

    print(f"\n===== {method.upper()} =====")

    for metric in sorted(METRICS):
        avg = sum(
            scores.get(qid, {}).get(metric, 0.0)
            for qid in qrels
        ) / len(qrels)

        print(f"{metric:15s}: {avg:.4f}")

    avg_time = sum(elapsed_times) / len(queries)

    print(f"Latency: {avg_time * 1000:.2f} ms")

    return scores


if __name__ == "__main__":
    # evaluate("tfidf")
    evaluate("bm25")
    evaluate("bm25", k1=1.5, b=0.00)
