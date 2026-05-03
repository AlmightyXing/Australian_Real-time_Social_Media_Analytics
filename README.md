# Big Data Analytics on the Cloud

Starter repository skeleton for COMP90024 Assignment 2. This layout is intentionally aligned with the assignment PDF, while still giving the team a clean engineering base for backend APIs, Jupyter Notebook frontend work, ElasticSearch, Fission, and Kubernetes.

## Assignment Alignment

This scaffold directly supports the required project elements:

- GitLab repository workflow
- backend source code
- Jupyter Notebook frontend
- ElasticSearch for data management and analytics
- Fission for stream processing and ingestion
- Kubernetes deployment assets
- RESTful backend API exposed to the notebook frontend
- no frontend authentication or authorization
- README with installation, run, test, and code layout guidance

## Recommended Repository Name

The assignment asks for:

```text
COMP90024_team_<team number>
```

This local folder can be renamed later when your team number is confirmed.

## Repository Layout

This follows the structure recommended in the assignment, with a few small subfolders inside `backend/` for Fission and Kubernetes assets.

```text
.
|-- frontend/               # Jupyter Notebook frontend
|-- backend/                # APIs, harvesters, analytics, deployment-related backend assets
|-- test/                   # Automated backend tests
|-- database/               # ElasticSearch mappings, templates, queries
|-- data/                   # Small checked-in sample data if needed
|-- docs/                   # Architecture notes, report assets, project documentation
|-- llm/                    # Optional LLM usage documentation
|-- scripts/                # Small helper scripts
|-- README.md
`-- .gitlab-ci.yml
```

## Team-Friendly Split

One reasonable 5-person split is:

1. `backend/src/`: RESTful API routes, service layer, API contract
2. `frontend/`: notebook visualisations and backend consumption
3. `database/`: ElasticSearch index design, templates, query experiments
4. `backend/fission/`: stream ingestion functions and triggers
5. `backend/kubernetes/` plus CI: deployment manifests and release flow

## Quick Start

### 1. Initialize Git

```bash
git init
git branch -M main
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
pip install -e backend[dev]
```

### 4. Run the backend locally

```bash
uvicorn app.main:app --app-dir backend/src --reload
```

The starter API will be available at `http://localhost:8000`, with OpenAPI docs at `http://localhost:8000/docs`.

Local development is the right first step for now. For the assignment, the final system should also run on the cloud / NeCTAR environment, but the backend API contract and notebook integration can and should be developed locally first.

The current notebook-facing backend prototype supports these platform values in analytics queries:

- `reddit`
- `mastodon`
- `bluesky`
- `gdelt`

These align with the assignment's main social and news data sources. The list can be expanded later if the team agrees on additional sources or a refined data model.

The current starter scenario is also beginning to align with the team's ElasticSearch work around food/drink mentions and sentiment analysis. The backend already exposes starter analytics endpoints for:

- top mentioned terms
- term sentiment ranking
- summary metrics
- time-series trends
- cross-platform comparison

### 5. Open the Jupyter frontend

```bash
jupyter notebook frontend/
```

Start by testing the notebook against the local backend. Once the backend contract is stable, the same notebook can later point to the cloud-hosted API base URL.

## Testing

Run the backend test suite with:

```bash
pytest test
```

At this stage the repository only includes a basic health-check test as a starter.

Current backend validation also includes:

- request parameter validation for analytics endpoints
- supported platform / metric discovery through `GET /api/v1/analytics/capabilities`
- ingestion payload validation
- contract tests for notebook-facing API responses
- local sample-data-backed analytics responses aligned with the current food/drink scenario

## Notes for the Final Submission

- Set the GitLab repository to `private`
- Add the teaching team with `developer` or `maintainer` access when instructed
- Keep the repository clean: no `__pycache__`, `.idea`, `node_modules`, or similar generated files
- Share the cluster kubeconfig with the required naming format once your cluster is stable
- Add team member details to the final report and project file headers before submission

## What Is Still Placeholder-Only

- Real harvesters for BlueSky, GDELT, Mastodon, or Reddit
- Real ElasticSearch mappings and analytics queries
- Real Fission functions and triggers
- Production-ready Kubernetes deployment
- Assignment-specific notebook analysis and visualisations
- Final report, demo material, and LLM usage records
