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

PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_DIR / "data" / "sample_posts.json"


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

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        posts = json.load(f)

    for post in posts:
        doc_id = f"{post['platform']}_{post['post_id']}"
        es.index(index=INDEX_NAME, id=doc_id, document=post)
        logger.info(f"Inserted: {doc_id}")

    logger.info(f"Inserted {len(posts)} sample posts.")


if __name__ == "__main__":
    main()
