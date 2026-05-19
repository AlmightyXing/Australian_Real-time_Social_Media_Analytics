<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# Architecture Notes

## Goal

Provide a cloud-hosted analytics pipeline that collects Australia-related food/drink records, stores them in Elasticsearch, exposes them through a RESTful FastAPI backend, and presents results through a Jupyter Notebook frontend.

## High-Level Components

- `backend/fission/`: Fission functions and specs for social/news/weather harvesting and ingestion.
- `database/`: Elasticsearch mapping, query examples, and helper scripts.
- `backend/API/`: notebook-facing FastAPI service backed by Elasticsearch.
- `backend/kubernetes/`: Kubernetes manifests for deploying the FastAPI service on NeCTAR.
- `frontend/`: Jupyter Notebook analytics and visualisations.
- `docs/`: architecture and API notes.

## Data Flow

1. Fission harvesters collect or backfill BlueSky, Mastodon, GDELT, and weather-related records.
2. Ingestion functions standardise records and write them into Elasticsearch.
3. Elasticsearch stores processed social food posts in `social_food_posts`.
4. The FastAPI backend reads from Elasticsearch and exposes JSON endpoints.
5. Jupyter Notebook calls FastAPI endpoints such as `/api/dataframe`.
6. Notebook cells clean, aggregate, visualise, and interpret the returned data.

## Backend Boundary

The notebook depends on the FastAPI backend, not directly on Elasticsearch. This keeps:

- Elasticsearch credentials out of notebooks
- query logic centralised
- notebook code focused on analysis and visualisation
- deployment details hidden behind a stable REST interface

## Deployment Flow

The FastAPI backend is packaged as a Docker image, published to the GitLab Container Registry, and deployed through Kubernetes. The Kubernetes deployment uses:

- `backend-api` Deployment
- `backend-api-service` Service
- `backend-api-es-secret` for Elasticsearch environment variables
- `gitlab-registry-pull` for private registry access

The frontend can test the cloud API through:

```bash
kubectl port-forward service/backend-api-service -n big-data-analytics 8000:8000
```

## Analytics Scope

The final notebook focuses on:

- food and drink term popularity
- sentiment by food/drink term
- weather and sentiment relationships
- city comparison
- platform comparison
- time trends
- Melbourne free-public-transport event-window analysis

## Known Limits

- Location labels are inferred or incomplete.
- Sentiment analysis can misread sarcasm, slang, or context.
- Keyword matching can identify food-related posts but not always the exact sentiment target.
- Notebook results are a snapshot of the API data at execution time because harvesting may continue.
