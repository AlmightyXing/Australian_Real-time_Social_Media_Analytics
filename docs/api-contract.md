<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# API Contract

The Jupyter Notebook frontend consumes the FastAPI service in `backend/API/app.py`.

The notebook should call the FastAPI base URL, for example:

```text
http://127.0.0.1:8000
```

The notebook should not call Elasticsearch directly, for example `https://127.0.0.1:9200`.

## Active Notebook API

Base path:

```text
/api
```

Endpoints:

- `GET /api/dataframe`
  - returns social food post records as JSON rows for pandas dataframe analysis
- `GET /api/top-foods?limit=10`
  - returns top food terms and counts
- `GET /api/platform-summary`
  - returns post counts grouped by platform
- `GET /api/sentiment`
  - returns sentiment score, sentiment label, platform, and city fields

## Required Backend Environment

The API reads Elasticsearch connection settings from environment variables:

```text
ES_URL
ES_USER
ES_PASSWORD
ES_INDEX_NAME
```

The active index is:

```text
social_food_posts
```

## Notebook Expectations

The frontend notebooks should:

- use standard HTTP requests to the FastAPI service
- treat JSON responses as the stable interface
- convert response rows into pandas DataFrames for analysis
- avoid storing Elasticsearch credentials in notebook code
- keep Elasticsearch query logic on the backend side

## Legacy Scaffold

The repository still contains an earlier local API scaffold under `backend/src/` for tests and reference. The final presentation notebook uses the Elasticsearch-backed API in `backend/API/`.
