<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# Notebook-Facing API

This folder contains the newer FastAPI service used by the current Jupyter Notebook frontend work.

## Purpose

The API sits between Jupyter Notebook and Elasticsearch. Notebooks should call this FastAPI service rather than querying Elasticsearch directly.

## Install

From the repository root:

```powershell
python -m pip install -r backend\API\requirements.txt
```

## Configuration

Set Elasticsearch connection details before running the service:

```powershell
$env:ES_URL="https://127.0.0.1:9200"
$env:ES_USER="elastic"
$env:ES_PASSWORD="<password>"
$env:ES_INDEX_NAME="social_food_posts"
```

`ES_URL` points to Elasticsearch. The notebook should not use this URL directly.

## Run

From the repository root:

```powershell
uvicorn app:app --app-dir backend/API --reload
```

The local FastAPI base URL is usually:

```text
http://127.0.0.1:8000
```

Use this value as `API_BASE_URL` in notebooks.

## Endpoints

- `GET /api/dataframe`
- `GET /api/top-foods?limit=10`
- `GET /api/platform-summary`
- `GET /api/sentiment`

## Notebook Usage

Example:

```python
API_BASE_URL = "http://127.0.0.1:8000"
DATA_ENDPOINT = f"{API_BASE_URL}/api/dataframe"
```

For cloud deployment, replace `API_BASE_URL` with the deployed FastAPI address.

## Docker

Build the notebook-facing API image from the repository root:

```powershell
docker build -t backend-api:dev -f backend/API/Dockerfile .
```

Run locally with Elasticsearch configuration:

```powershell
docker run --rm -p 8000:8000 `
  -e ES_URL="https://host.docker.internal:9200" `
  -e ES_USER="elastic" `
  -e ES_PASSWORD="<password>" `
  -e ES_INDEX_NAME="social_food_posts" `
  backend-api:dev
```

In Kubernetes, use the in-cluster Elasticsearch URL:

```text
https://elasticsearch-es-http.elastic.svc.cluster.local:9200
```

and provide credentials through the `backend-api-es-secret` Kubernetes Secret.
