"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_datasets_endpoint_returns_catalog() -> None:
    response = client.get("/api/v1/datasets")
    body = response.json()

    assert response.status_code == 200
    assert len(body["items"]) >= 3
    assert body["items"][0]["id"] == "australia-food-drink-posts"


def test_capabilities_endpoint_returns_supported_options() -> None:
    response = client.get("/api/v1/analytics/capabilities")
    body = response.json()

    assert response.status_code == 200
    assert "reddit" in body["supported_platforms"]
    assert "post_count" in body["supported_metrics"]
    assert "top_terms" in body["supported_metrics"]
    assert body["default_lookback_days"] == 7


def test_summary_endpoint_supports_query_filters() -> None:
    response = client.get(
        "/api/v1/analytics/summary",
        params={"platform": "reddit", "topic": "election", "days": 7},
    )
    body = response.json()

    assert response.status_code == 200
    assert body["filters"]["platform"] == "reddit"
    assert body["filters"]["topic"] == "election"
    assert body["filters"]["days"] == 7
    assert body["metrics"][0]["name"] == "post_count"


def test_summary_endpoint_rejects_out_of_range_days() -> None:
    response = client.get("/api/v1/analytics/summary", params={"days": 0})

    assert response.status_code == 422


def test_trend_endpoint_rejects_unknown_metric() -> None:
    response = client.get("/api/v1/analytics/trends/unknown_metric")
    body = response.json()

    assert response.status_code == 400
    assert "Unsupported metric" in body["detail"]


def test_trend_endpoint_rejects_invalid_platform() -> None:
    response = client.get(
        "/api/v1/analytics/trends/post_count",
        params={"platform": "twitter"},
    )

    assert response.status_code == 422


def test_platform_comparison_endpoint_rejects_short_topic() -> None:
    response = client.get("/api/v1/analytics/platform-comparison", params={"topic": "a"})

    assert response.status_code == 422


def test_top_terms_endpoint_returns_food_drink_terms() -> None:
    response = client.get("/api/v1/analytics/top-terms", params={"limit": 3})
    body = response.json()

    assert response.status_code == 200
    assert body["limit"] == 3
    assert len(body["items"]) >= 1
    assert "term" in body["items"][0]


def test_term_sentiment_ranking_endpoint_returns_ranked_terms() -> None:
    response = client.get(
        "/api/v1/analytics/term-sentiment-ranking",
        params={"platform": "reddit", "limit": 3},
    )
    body = response.json()

    assert response.status_code == 200
    assert body["platform"] == "reddit"
    assert body["limit"] == 3
    assert len(body["items"]) >= 1
    assert "average_sentiment" in body["items"][0]


def test_ingestion_job_endpoint_accepts_payload() -> None:
    response = client.post(
        "/api/v1/ingestion/jobs",
        json={"source": "reddit", "topic": "election", "mode": "stream"},
    )
    body = response.json()

    assert response.status_code == 200
    assert body["status"] == "accepted_placeholder"
    assert body["job_id"] == "reddit-stream-placeholder"


def test_ingestion_job_endpoint_rejects_invalid_mode() -> None:
    response = client.post(
        "/api/v1/ingestion/jobs",
        json={"source": "reddit", "topic": "election", "mode": "manual"},
    )

    assert response.status_code == 422


def test_ingestion_job_endpoint_rejects_blank_source() -> None:
    response = client.post(
        "/api/v1/ingestion/jobs",
        json={"source": "   ", "topic": "election", "mode": "stream"},
    )

    assert response.status_code == 422

