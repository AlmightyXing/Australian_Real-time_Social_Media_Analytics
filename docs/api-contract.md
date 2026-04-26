# API Contract Draft

## Versioning

- Base path: `/api/v1`

## Starter Endpoints

- `GET /health`
  - service health indicator
- `GET /datasets`
  - list available logical datasets
- `GET /analytics/{metric_name}`
  - fetch a named aggregated metric
- `POST /ingestion/jobs`
  - register or trigger an ingestion workflow

These are placeholders to help the team discuss resource modeling. They are not fully implemented yet.

## Notebook Expectations

The Jupyter Notebook should:

- call backend endpoints with standard HTTP requests
- avoid direct ElasticSearch coupling unless required for debugging
- treat JSON responses as the stable interface for visualization and analysis

