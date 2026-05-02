import json
from pathlib import Path
from elasticsearch import Elasticsearch

ES_URL = "https://127.0.0.1:9200"
ES_USER = "elastic"
ES_PASSWORD = "elastic"
INDEX_NAME = "australia_food_drink_posts"

BASE_DIR = Path(__file__).resolve().parents[1]
MAPPING_FILE = BASE_DIR / "mappings" / "social_food_posts_mapping.json"

def main():
    es = Elasticsearch(
        ES_URL,
        basic_auth=(ES_USER, ES_PASSWORD),
        verify_certs=False
    )

    with open(MAPPING_FILE, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    if es.indices.exists(index=INDEX_NAME):
        print(f"Index already exists: {INDEX_NAME}")
        return

    es.indices.create(index=INDEX_NAME, body=mapping)
    print(f"Created index: {INDEX_NAME}")

if __name__ == "__main__":
    main()
