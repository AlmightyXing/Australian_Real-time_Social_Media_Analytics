# Frontend

This folder is reserved for the Jupyter Notebook frontend required by the assignment.

Suggested contents:

- exploratory notebooks
- API consumption examples
- charts and comparative analysis
- presentation-ready result notebooks

The notebook should consume backend REST endpoints rather than directly embedding backend business logic or directly coupling itself to ElasticSearch.

## Local-First Workflow

The recommended development flow is:

1. run the backend locally
2. point the notebook to the active FastAPI base URL
3. build charts and analysis against the REST API
4. later switch the notebook base URL to the deployed cloud backend

This keeps the notebook stable even when the backend moves from mock data to ElasticSearch-backed responses.

For the latest Elasticsearch-backed API in `backend/API/app.py`, start the backend with:

```powershell
uvicorn app:app --app-dir backend/API --reload
```

Then set the notebook base URL to:

```python
API_BASE_URL = "http://127.0.0.1:8000"
```

The notebook should not use `https://127.0.0.1:9200` as its API base URL. Port `9200` is the Elasticsearch port; notebooks should call FastAPI endpoints instead.

## Current Starter Scenario

The notebook starter is now aligned with the current backend food/drink analytics prototype. It includes starter calls for:

- dataset discovery
- analytics capabilities discovery
- summary metrics
- top terms
- term sentiment ranking
- trend charting
- platform comparison

This gives the frontend a concrete local workflow even before the cloud deployment is finalised.

## Current Notebooks

- `frontend_starter.ipynb`: older starter notebook that calls the original `/api/v1` sample backend.
- `frontend_starter-Xiaohan.ipynb`: broader presentation notebook that calls the newer `/api` endpoints.
- `frontend_traffic_zijun.ipynb`: Zijun's traffic/public-transport analysis notebook. It uses `/api/dataframe` and explores whether traffic or public transport related discussion overlaps with food, restaurant, and sentiment patterns.

Because multiple teammates are working on the frontend, each person should preferably develop their section in a clearly named notebook first, then merge polished cells into the final presentation notebook after the team agrees on structure.
