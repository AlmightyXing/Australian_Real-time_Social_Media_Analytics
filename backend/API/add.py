"""
Team:COMP90024 Team 18
Student1:Junwei Huang - 1696246
Student2:Name - ID
Student3:Name - ID
Student4:Name - ID
Student5:Name - ID
"""

from fastapi import FastAPI
from elasticsearch import Elasticsearch
import os
import pandas as pd

app = FastAPI(title="Food Social Media API")

ES_URL = os.getenv("ES_URL", "https://127.0.0.1:9200")
ES_USER = os.getenv("ES_USER")
ES_PASSWORD = os.getenv("ES_PASSWORD")
INDEX_NAME = os.getenv("ES_INDEX_NAME", "australia_food_drink_posts")


def get_es():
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

@app.get("/api/top-foods")
def top_foods(limit: int = 10):
    es = get_es()
    body = {
        "size": 0,
        "aggs": {
            "foods": {
                "terms": {"field": "food_terms.keyword", "size": limit}
            }
        }
    }
    res = es.search(index="australia_food_drink_posts", body=body)
    buckets = res["aggregations"]["foods"]["buckets"]
    return [{"food": b["key"], "count": b["doc_count"]} for b in buckets]

@app.get("/api/platform-summary")
def platform_summary():
    es = get_es()
    body = {
        "size": 0,
        "aggs": {
            "platforms": {
                "terms": {"field": "platform.keyword", "size": 10}
            }
        }
    }
    res = es.search(index="australia_food_drink_posts", body=body)
    buckets = res["aggregations"]["platforms"]["buckets"]
    return [{"platform": b["key"], "count": b["doc_count"]} for b in buckets]

@app.get("/api/sentiment")
def sentiment(limit: int = 1000):
    es = get_es()
    body = {
        "size": limit,
        "_source": ["sentiment_score", "sentiment_label", "platform", "city"],
        "query": {"match_all": {}}
    }
    res = es.search(index="australia_food_drink_posts", body=body)
    return [hit["_source"] for hit in res["hits"]["hits"]]


@app.get("/api/dataframe")
def get_dataframe(limit: int = 10000):
    """
    Fetch documents from ElasticSearch and convert them into a Pandas DataFrame.
    Returns the DataFrame as JSON for frontend use.
    """
    es = get_es()
    body = {
        "size": limit,
        "query": {"match_all": {}}
    }
    res = es.search(index=INDEX_NAME, body=body)
    docs = [hit["_source"] for hit in res["hits"]["hits"]]

    # Convert to DataFrame
    df = pd.DataFrame.from_records(docs)

    # Flatten list fields: take first element or empty string
    for col in ["food_terms", "drink_terms", "all_terms"]:
        if col in df.columns:
            df[col] = df[col].apply(
                lambda x: x[0] if isinstance(x, list) and len(x) > 0 else "none"
            )

    # Optional: reorder columns
    df = df[
        ["platform", "source", "post_id", "text", "created_at", "city",
         "food_terms", "drink_terms", "sentiment_score", "sentiment_label",
         "min_temperature", "max_temperature", "rainfall"]
    ].fillna("none")

    return df.to_dict(orient="records")
