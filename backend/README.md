# Backend Service

This folder contains the backend source code for the assignment, including the RESTful API, future data harvesters, analytics logic, Fission assets, and Kubernetes deployment manifests.

## Design Goals

- clean route / service separation
- environment-driven configuration
- simple test entry point
- easy future integration with ElasticSearch and Fission

## Planned Stack

- Python 3.11+
- FastAPI
- Uvicorn
- Pytest

## Folder Notes

- `src/`: API application code
- `fission/`: stream ingestion placeholders
- `kubernetes/`: deployment manifests
