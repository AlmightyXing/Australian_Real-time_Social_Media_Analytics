# API Contract Draft

## Versioning

- Base path: `/api/v1`

## Notebook-Facing Endpoints

- `GET /health`
  - service health indicator
- `GET /datasets`
  - list available logical datasets and platform sources
- `GET /analytics/summary`
  - return notebook-friendly aggregate metrics
  - example query params: `platform`, `topic`, `days`
- `GET /analytics/trends/{metric_name}`
  - return a simple time series for charts
  - example metrics: `post_count`, `average_sentiment`
- `GET /analytics/platform-comparison`
  - compare high-level metrics across platforms for a topic
- `POST /ingestion/jobs`
  - register or trigger an ingestion workflow

These endpoints currently return mock/sample data so the notebook can start integrating against stable JSON responses before ElasticSearch queries are implemented.

## Notebook Expectations

The Jupyter Notebook should:

- call backend endpoints with standard HTTP requests
- avoid direct ElasticSearch coupling unless required for debugging
- treat JSON responses as the stable interface for visualization and analysis

## Recommended First Integration Pattern

1. Notebook requests `GET /analytics/summary` to show headline metrics
2. Notebook requests `GET /analytics/trends/{metric_name}` for charts
3. Notebook requests `GET /analytics/platform-comparison` for side-by-side analysis
4. Backend later swaps mock/sample responses for ElasticSearch-backed queries without changing the notebook contract

