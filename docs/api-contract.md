# API Contract Draft

## Versioning

There are currently two backend surfaces in the repository:

- Original starter backend: base path `/api/v1`, implemented under `backend/src/app`.
- Newer Elasticsearch-backed notebook API: base path `/api`, implemented under `backend/API/app.py`.

The frontend notebooks should call the FastAPI service URL, for example:

```text
http://127.0.0.1:8000
```

They should not call the Elasticsearch URL directly, for example `https://127.0.0.1:9200`.

## Original Starter Notebook-Facing Endpoints

- `GET /health`
  - service health indicator
- `GET /datasets`
  - list available logical datasets and platform sources
- `GET /analytics/summary`
  - return notebook-friendly aggregate metrics
  - example query params: `platform`, `topic`, `days`
  - current validation: `days` must be a positive integer
- `GET /analytics/capabilities`
  - expose currently supported platforms and metrics to notebook clients
- `GET /analytics/trends/{metric_name}`
  - return a simple time series for charts
  - example metrics: `post_count`, `average_sentiment`
  - supported platforms: `reddit`, `mastodon`, `bluesky`, `gdelt`
  - unsupported metrics currently return `400`
- `GET /analytics/platform-comparison`
  - compare high-level metrics across platforms for a topic
- `GET /analytics/top-terms`
  - expose the most frequently mentioned food/drink terms
- `GET /analytics/term-sentiment-ranking`
  - rank food/drink terms by average sentiment
- `POST /ingestion/jobs`
  - register or trigger an ingestion workflow
  - supported `mode`: `stream`, `batch`

These endpoints currently use local sample data and placeholder ElasticSearch query shapes so backend development already reflects the current food/drink analytics scenario before full ES integration is wired in.

## Current Elasticsearch-Backed Notebook API

The newer `backend/API/app.py` exposes:

- `GET /api/dataframe`
  - returns social food post records as JSON rows for notebook dataframe analysis
- `GET /api/top-foods`
  - returns top food terms and counts
  - query params: `limit`
- `GET /api/platform-summary`
  - returns post counts by platform
- `GET /api/sentiment`
  - returns sentiment score, sentiment label, platform, and city fields

This API expects Elasticsearch connection settings from environment variables:

```text
ES_URL
ES_USER
ES_PASSWORD
ES_INDEX_NAME
```

The current default social index used by this API is `social_food_posts`.

## Notebook Expectations

The Jupyter Notebook should:

- call backend endpoints with standard HTTP requests
- avoid direct ElasticSearch coupling unless required for debugging
- treat JSON responses as the stable interface for visualization and analysis

## Recommended First Integration Pattern

1. Notebook requests `GET /analytics/summary` to show headline metrics
2. Notebook may request `GET /analytics/capabilities` to discover supported metrics and platforms
3. Notebook requests `GET /analytics/top-terms` to build food/drink ranking tables
4. Notebook requests `GET /analytics/term-sentiment-ranking` for sentiment-based comparison
5. Notebook requests `GET /analytics/trends/{metric_name}` for charts
6. Notebook requests `GET /analytics/platform-comparison` for side-by-side analysis
7. Backend later swaps local sample-data logic for ElasticSearch-backed queries without changing the notebook contract

