# Backend Service

This folder contains the backend source code for the assignment, including the RESTful API, future data harvesters, analytics logic, Fission assets, and Kubernetes deployment manifests.

## Design Goals

- clean route / service separation
- environment-driven configuration
- simple test entry point
- easy future integration with ElasticSearch and Fission
- stable JSON contracts for the Jupyter Notebook frontend

## Planned Stack

- Python 3.11+
- FastAPI
- Uvicorn
- Pytest

## Folder Notes

- `src/`: API application code
- `fission/`: stream ingestion placeholders
- `kubernetes/`: deployment manifests

## Current API Direction

The starter backend now exposes notebook-facing endpoints for:

- dataset catalog discovery
- analytics capabilities discovery
- summary analytics
- top terms ranking
- term sentiment ranking
- simple trend series for charts
- platform comparison views
- ingestion job registration placeholders

These responses currently use local sample data aligned with the current food/drink scenario, so frontend notebook work can begin before ElasticSearch integration is ready. The service layer also includes placeholder ElasticSearch query-shape builders so later integration has a clearer seam.

## Current Supported Platforms

The analytics endpoints currently validate `platform` against:

- `reddit`
- `mastodon`
- `bluesky`
- `gdelt`

This list matches the main data sources named in the assignment. It is a current contract choice, not a permanent hard limit, and can be updated later when the team finalises the real data pipeline.

## Recommended Next Step

Develop and validate the backend locally first:

1. run the FastAPI service on your laptop
2. confirm the Jupyter Notebook can call the REST endpoints
3. replace mock/sample responses with ElasticSearch-backed queries
4. deploy the same service to the cloud / Kubernetes environment

This matches the assignment workflow well: local development for speed, cloud deployment for final integration and demonstration.

## Current Validation and Quality Checks

The backend currently includes:

- response schemas for notebook-facing JSON
- parameter validation for analytics filters
- clear error responses for unsupported metrics
- payload validation for ingestion job creation
- automated tests for health, datasets, analytics, and ingestion endpoints
