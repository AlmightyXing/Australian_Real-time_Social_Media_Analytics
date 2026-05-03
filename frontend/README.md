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
2. point the notebook to `http://localhost:8000/api/v1`
3. build charts and analysis against the REST API
4. later switch the notebook base URL to the deployed cloud backend

This keeps the notebook stable even when the backend moves from mock data to ElasticSearch-backed responses.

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
