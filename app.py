from flask import Flask, render_template, request
from time import perf_counter

from engine.search import search, index

app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
    query = request.args.get("q", "").strip()

    results = []
    elapsed_time = 0.0
    doc_count = 0

    if query:
        start = perf_counter()
        results, doc_count = search(query)
        elapsed_time = perf_counter() - start

    return render_template(
        "index.html",
        query=query,
        results=results,
        total_docs=index.N,
        result_count=doc_count,
        elapsed_time=elapsed_time
    )


if __name__ == "__main__":
    app.run(debug=True)