import json
from pathlib import Path
from elasticsearch import Elasticsearch

ES_URL = "https://127.0.0.1:9200"
ES_USER = "elastic"
ES_PASSWORD = "elastic"
INDEX_NAME = "australia_food_drink_posts"

PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_DIR / "data" / "sample_posts.json"

def main():
    es = Elasticsearch(
        ES_URL,
        basic_auth=(ES_USER, ES_PASSWORD),
        verify_certs=False
    )

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        posts = json.load(f)

    for post in posts:
        doc_id = f"{post['platform']}_{post['post_id']}"
        es.index(index=INDEX_NAME, id=doc_id, document=post)
        print(f"Inserted: {doc_id}")

    print(f"Inserted {len(posts)} sample posts.")

if __name__ == "__main__":
    main()
