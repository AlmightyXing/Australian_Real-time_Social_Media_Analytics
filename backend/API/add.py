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

def scroll_all(index, batch_size=1000, query={"match_all": {}}):
    es = get_es()
    data = []

    # Initial search with scroll
    page = es.search(
        index=index,
        scroll="2m",
        size=batch_size,
        body={"query": query}
    )

    sid = page["_scroll_id"]
    hits = page["hits"]["hits"]

    # Loop until no more hits
    while hits:
        data.extend([h["_source"] for h in hits])
        page = es.scroll(scroll_id=sid, scroll="2m")
        sid = page["_scroll_id"]
        hits = page["hits"]["hits"]

    return data

@app.get("/api/top-foods")
def top_foods(limit: int = 10):
    docs = scroll_all(INDEX_NAME)

    # Extract food terms
    foods = []
    for d in docs:
        if "food_terms" in d and isinstance(d["food_terms"], list):
            foods.extend(d["food_terms"])

    # Count frequencies
    df = pd.DataFrame(foods, columns=["food"])
    counts = df["food"].value_counts().head(limit)

    return [{"food": f, "count": int(c)} for f, c in counts.items()]


@app.get("/api/platform-summary")
def platform_summary():
    docs = scroll_all(INDEX_NAME)

    platforms = [d.get("platform", "unknown") for d in docs]
    df = pd.DataFrame(platforms, columns=["platform"])
    counts = df["platform"].value_counts()

    return [{"platform": p, "count": int(c)} for p, c in counts.items()]

@app.get("/api/sentiment")
def sentiment(limit: int = 1000):
    docs = scroll_all(INDEX_NAME)

    # Trim to limit
    docs = docs[:limit]

    return [
        {
            "sentiment_score": d.get("sentiment_score"),
            "sentiment_label": d.get("sentiment_label"),
            "platform": d.get("platform"),
            "city": d.get("city")
        }
        for d in docs
    ]

@app.get("/api/dataframe")
def get_dataframe():
    docs = scroll_all(INDEX_NAME)

    df = pd.DataFrame.from_records(docs)

    # Flatten list fields
    for col in ["food_terms", "drink_terms", "all_terms"]:
        if col in df.columns:
            df[col] = df[col].apply(
                lambda x: x[0] if isinstance(x, list) and len(x) > 0 else "none"
            )

    # Reorder columns if they exist
    cols = [
        "platform", "source", "post_id", "text", "created_at", "city",
        "food_terms", "drink_terms", "all_terms","sentiment_score", "sentiment_label",
        "min_temperature", "max_temperature", "rainfall"
    ]
    df = df[[c for c in cols if c in df.columns]].fillna("none")

    return df.to_dict(orient="records")
