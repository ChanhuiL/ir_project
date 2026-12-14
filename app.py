from flask import Flask, render_template, request
from engine.search import search

app = Flask(__name__)


@app.route("/", methods=["GET"])
def index():
    query = request.args.get("q", "").strip()
    results = search(query) if query else []

    return render_template(
        "index.html",
        query=query,
        results=results
    )


if __name__ == "__main__":
    app.run(debug=True)