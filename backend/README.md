<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# Backend

This folder contains backend services and deployment assets for the assignment.

## Active Components

- `API/` - FastAPI service used by the Jupyter Notebook frontend. This is the current notebook-facing API backed by Elasticsearch.
- `fission/` - Fission functions, requirements, and specs for data harvesting and ingestion.
- `kubernetes/` - Kubernetes manifests for the backend API deployment.
- `src/` - earlier local API scaffold retained for tests and reference.

## Notebook-Facing API

The active frontend API is in:

```text
backend/API/app.py
```

It reads from Elasticsearch and exposes:

- `GET /api/dataframe`
- `GET /api/top-foods`
- `GET /api/platform-summary`
- `GET /api/sentiment`

Run locally:

```powershell
python -m pip install -r backend\API\requirements.txt
uvicorn app:app --app-dir backend/API --reload
```

Required environment variables:

```powershell
$env:ES_URL="https://127.0.0.1:9200"
$env:ES_USER="elastic"
$env:ES_PASSWORD="<password>"
$env:ES_INDEX_NAME="social_food_posts"
```

## Deployment

The API is packaged using `backend/API/Dockerfile` and deployed through Kubernetes resources in `backend/kubernetes/`.

See:

- `backend/API/README.md`
- `backend/kubernetes/README.md`
- `backend/fission/README.md`
