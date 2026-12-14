import ir_datasets

documents = [
    {
        "id": 1,
        "title": "정보검색의 이해",
        "content": "정보검색 시스템의 기본 개념입니다."
    },
    {
        "id": 2,
        "title": "Python 프로그래밍",
        "content": "파이썬을 이용한 검색 엔진 구현입니다."
    },
    {
        "id": 3,
        "title": "BM25 알고리즘",
        "content": "정보검색에서 사용하는 랭킹 알고리즘입니다."
    }
]
# documents = ir_datasets.load("wikir/en1k")

def doc():
    return {
        "count": documents.count
    }


def search(query):
    query = query.lower()

    return [
        doc for doc in documents
        if query in doc["title"].lower()
        or query in doc["content"].lower()
    ]
