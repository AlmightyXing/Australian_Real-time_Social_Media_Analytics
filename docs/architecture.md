# Architecture Notes

## Goal

Expose analytics-ready data from the backend to a Jupyter Notebook through a RESTful API, while keeping ingestion and deployment concerns modular.

## High-Level Components

- `notebooks/`: analyst-facing client notebooks that call backend HTTP endpoints
- `backend/`: API layer, domain logic, and search/analytics access abstractions
- `infra/elasticsearch/`: ElasticSearch setup and index conventions
- `infra/fission/`: event-driven ingestion and transformation hooks
- `infra/kubernetes/`: deployment manifests for local or cloud clusters

## Recommended Flow

1. Stream or batch data enters through Fission-triggered ingestion logic
2. Processed records are written into ElasticSearch indices
3. Backend APIs query and aggregate data from ElasticSearch
4. Jupyter Notebook cells call backend endpoints for analysis and visualization

## Backend Boundary

The backend should remain the only component that the notebook directly depends on for application data access. This keeps:

- query logic centralized
- API contracts stable
- ElasticSearch internals hidden from notebook users

## Non-Goals for the Starter Skeleton

- detailed schema design
- production security hardening
- autoscaling strategy
- monitoring and observability implementation

