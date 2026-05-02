from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_datasets_endpoint_returns_catalog() -> None:
    response = client.get("/api/v1/datasets")
    body = response.json()

    assert response.status_code == 200
    assert len(body["items"]) >= 3
    assert body["items"][0]["id"] == "reddit-australia"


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


def test_ingestion_job_endpoint_accepts_payload() -> None:
    response = client.post(
        "/api/v1/ingestion/jobs",
        json={"source": "reddit", "topic": "election", "mode": "stream"},
    )
    body = response.json()

    assert response.status_code == 200
    assert body["status"] == "accepted_placeholder"
    assert body["job_id"] == "reddit-stream-placeholder"

