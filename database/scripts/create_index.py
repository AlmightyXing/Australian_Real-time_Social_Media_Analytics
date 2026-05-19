"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

import json
import os
from pathlib import Path

from elasticsearch import Elasticsearch


ES_URL = os.getenv("ES_URL", "https://127.0.0.1:9200")
ES_USER = os.getenv("ES_USER")
ES_PASSWORD = os.getenv("ES_PASSWORD")
INDEX_NAME = os.getenv("ES_INDEX_NAME", "social_food_posts")

BASE_DIR = Path(__file__).resolve().parents[1]
MAPPING_FILE = BASE_DIR / "mappings" / "social_food_posts_mapping.json"


def get_es_client():
    if not ES_USER or not ES_PASSWORD:
        raise SystemExit(
            "Missing Elasticsearch credentials. "
            "Please set ES_USER and ES_PASSWORD environment variables first."
        )

    return Elasticsearch(
        ES_URL,
        basic_auth=(ES_USER, ES_PASSWORD),
        verify_certs=False,
    )


def main():
    es = get_es_client()

    with open(MAPPING_FILE, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    if es.indices.exists(index=INDEX_NAME):
        logger.info(f"Index already exists: {INDEX_NAME}")
        return

    es.indices.create(index=INDEX_NAME, body=mapping)
    logger.info(f"Created index: {INDEX_NAME}")


if __name__ == "__main__":
    main()
