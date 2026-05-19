<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# COMP90024 Team 18 - Big Data Analytics on the Cloud

This repository contains Team 18's COMP90024 Assignment 2 system for Australian food and drink social media analytics on the NeCTAR Research Cloud.

The system harvests and stores Australia-related food/drink discussion from BlueSky, Mastodon, and GDELT, enriches records with sentiment and weather context, stores the processed records in Elasticsearch, exposes notebook-facing REST endpoints through FastAPI, and presents analytics through Jupyter Notebook.

## Current System

- **Frontend:** Jupyter Notebook analytics in `frontend/`
- **API:** FastAPI notebook-facing service in `backend/API/`
- **Cloud deployment:** Docker image deployed through Kubernetes manifests in `backend/kubernetes/`
- **Streaming / ingestion:** Fission functions and specs in `backend/fission/`
- **Database:** Elasticsearch mapping, queries, and helper scripts in `database/`
- **Testing:** API contract and health tests in `test/`
- **Documentation:** architecture and API notes in `docs/`

## Main Data Sources

- BlueSky
- Mastodon
- GDELT
- Bureau of Meteorology weather data used for weather-aware analysis

The active Elasticsearch social-media index is:

```text
social_food_posts
```

## Repository Layout

```text
.
|-- frontend/               # Jupyter Notebook frontend and analysis notebooks
|-- backend/API/            # FastAPI service used by the frontend notebook
|-- backend/fission/        # Fission functions, triggers, and specs
|-- backend/kubernetes/     # Kubernetes manifests for the backend API
|-- backend/src/            # earlier local API scaffold and tests
|-- database/               # Elasticsearch mapping, queries, and scripts
|-- data/                   # small sample data only
|-- docs/                   # architecture and API documentation
|-- llm/                    # LLM usage notes if included in final submission
|-- scripts/                # helper scripts
|-- test/                   # automated tests
`-- README.md
```

## Local Setup

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the notebook-facing API dependencies:

```powershell
python -m pip install -r backend\API\requirements.txt
python -m pip install notebook pandas matplotlib seaborn plotly wordcloud scipy requests
```

## Run the Notebook-Facing API Locally

Set Elasticsearch connection variables:

```powershell
$env:ES_URL="https://127.0.0.1:9200"
$env:ES_USER="elastic"
$env:ES_PASSWORD="<password>"
$env:ES_INDEX_NAME="social_food_posts"
```

Start FastAPI:

```powershell
uvicorn app:app --app-dir backend/API --reload
```

The local API base URL is:

```text
http://127.0.0.1:8000
```

The notebook should call FastAPI, not Elasticsearch directly. Do not use port `9200` as the notebook API base URL.

## Run the Frontend Notebook

```powershell
jupyter notebook frontend
```

Primary notebook:

- `frontend/frontend_starter.ipynb` - final integrated presentation notebook with saved outputs. It includes the food/drink, sentiment, weather, city, platform, time trend, and Melbourne free-public-transport analyses.

Generated chart images such as `frontend/chart*.png` are ignored by Git and should be used only as local report assets.

## Cloud API Deployment

The backend API is containerised with Docker and deployed to Kubernetes.

Build image locally:

```powershell
docker build -t backend-api:dev -f backend/API/Dockerfile .
```

The GitLab registry image used by Kubernetes is:

```text
registry.gitlab.unimelb.edu.au:5005/xchen4347/comp90024_team_18/backend-api:latest
```

Apply Kubernetes manifests:

```powershell
kubectl apply -k backend/kubernetes/overlays/dev
```

Test through port-forward:

```powershell
kubectl port-forward service/backend-api-service -n big-data-analytics 8000:8000
```

Then open:

```text
http://127.0.0.1:8000/api/platform-summary
```

## API Endpoints Used by the Notebook

- `GET /api/dataframe`
- `GET /api/top-foods?limit=10`
- `GET /api/platform-summary`
- `GET /api/sentiment`

## Testing

Run tests with:

```powershell
pytest test
```

## Submission Notes

- Keep the repository private and add the teaching team as instructed.
- Do not commit credentials, kubeconfig files, `.env` files, virtual environments, caches, or generated chart images.
- Keep notebooks with outputs for review/presentation unless the team decides to clear outputs immediately before final packaging.
- Include the final report PDF and video link according to the assignment instructions.
