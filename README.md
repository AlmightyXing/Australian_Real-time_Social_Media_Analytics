# Big Data Analytics on the Cloud

COMP90024 Assignment 2 repository for a cloud-based business analytics project. The current team direction is to study how Australian social media discussions about food and drinks can support restaurant business decision-making, using Fission, ElasticSearch, a RESTful backend API, and a Jupyter Notebook frontend.

## Assignment Alignment

This repository is organised to support the required project elements:

- GitLab repository workflow
- backend source code
- Jupyter Notebook frontend
- ElasticSearch for data management and analytics
- Fission for stream processing and ingestion
- Kubernetes deployment assets
- RESTful backend API exposed to the notebook frontend
- no frontend authentication or authorization
- README with installation, run, test, and code layout guidance

## Current Project Direction

The team is currently working around the following main question:

```text
How can Australian social media discussions about food and drinks support business decision-making?
```

The business framing is a hypothetical team planning to open or operate a food and beverage business in Australia. The project aims to use social media data and related external data to support decisions such as:

- product selection
- promotion priorities
- platform monitoring
- city or area positioning
- menu and product mix design

The current high-level analysis flow is:

1. Market attention scan
2. Consumer sentiment analysis
3. Platform difference analysis
4. Weather impact analysis
5. Actionable business insight synthesis

At this stage, the root README records the shared project direction only. Detailed module-level instructions should be maintained by the teammates responsible for those modules.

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

## Analytics Scope

The current planned analysis dimensions are:

- most frequently discussed food and drink terms
- positive and negative sentiment associated with those terms
- cross-platform discussion differences
- weather-related influence on discussion patterns and sentiment
- business-facing insight generation from the combined results

Representative analysis questions include:

1. What foods and drinks are discussed most frequently on Australian social media?
2. Which food and drink terms are associated with the most positive or negative sentiment?
3. How do food and drink discussions differ across social media platforms?
4. How do weather conditions influence food and drink discussions and sentiment in Australia?
5. What actionable business insights can be derived from these patterns for food and beverage businesses in Australia?

Planned data sources currently include:

- Reddit
- Mastodon
- BlueSky
- GDELT
- weather data such as BOM data if integrated by the team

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

The latest Elasticsearch-backed notebook API under `backend/API/` can be installed with:

```bash
pip install -r backend/API/requirements.txt
```

### 4. Run the backend locally

```bash
uvicorn app.main:app --app-dir backend/src --reload
```

The starter API will be available at `http://localhost:8000`, with OpenAPI docs at `http://localhost:8000/docs`.

The newer notebook-facing API that reads from Elasticsearch can be started with:

```bash
uvicorn app:app --app-dir backend/API --reload
```

For this API, the notebook base URL should point to the FastAPI service, for example:

```text
http://127.0.0.1:8000
```

Do not point the notebook to the Elasticsearch port `9200`; Elasticsearch is used by the backend, not directly by the notebook.

Local development is the right first step for now. For the assignment, the final system should also run on the cloud / NeCTAR environment, but the backend API contract and notebook integration can and should be developed locally first.

The current notebook-facing backend prototype supports these platform values in analytics queries:

- `reddit`
- `mastodon`
- `bluesky`
- `gdelt`

These align with the assignment's main social and news data sources. The list can be expanded later if the team agrees on additional sources or a refined data model.

The current starter backend is already aligned with the food/drink business-analysis direction. It exposes starter analytics endpoints for:

- top mentioned terms
- term sentiment ranking
- summary metrics
- cross-platform comparison
- weather-aware expansion hooks for future integration

The backend is intended to sit between ElasticSearch and the Jupyter Notebook frontend, so the notebook consumes RESTful JSON responses rather than querying raw storage directly.

### 5. Open the Jupyter frontend

```bash
jupyter notebook frontend/
```

Start by testing the notebook against the local backend. Once the backend contract is stable, the same notebook can later point to the cloud-hosted FastAPI base URL.

Current frontend notebooks include:

- `frontend/frontend_starter.ipynb`: original starter notebook for the `/api/v1` sample backend.
- `frontend/frontend_starter-Xiaohan.ipynb`: presentation-style notebook for the newer `/api` Elasticsearch-backed API.
- `frontend/frontend_traffic_zijun.ipynb`: traffic/public-transport exploratory notebook for Zijun's frontend section.

## Testing

Run the backend test suite with:

```bash
pytest test
```

The repository currently includes backend tests for the local starter API contract.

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

- finalised project-wide topic confirmation in every module README
- fully aligned production data schema across Fission, ElasticSearch, backend, and notebook layers
- weather-data integration and joining logic
- production-ready Kubernetes deployment and cloud demo flow
- final notebook storytelling, charts, and business recommendations
- final report, demo material, and LLM usage records
