# Kubernetes Skeleton

This folder holds deployment manifests for local development and cloud deployment.

Suggested evolution:

- `base/` for shared resources
- `overlays/dev/` for local or team environment config
- `overlays/prod/` for final assignment deployment

## Notebook-Facing FastAPI

The backend notebook API is deployed as:

```text
Deployment: backend-api
Service: backend-api-service
Namespace: big-data-analytics
```

The deployment expects a container image:

```text
registry.gitlab.unimelb.edu.au:5005/xchen4347/comp90024_team_18/backend-api:latest
```

and a Kubernetes Secret named:

```text
backend-api-es-secret
```

The secret should provide:

```text
ES_URL=https://elasticsearch-es-http.elastic.svc.cluster.local:9200
ES_USER=elastic
ES_PASSWORD=<real password>
ES_INDEX_NAME=social_food_posts
```

Create/update it with:

```bash
kubectl create secret generic backend-api-es-secret \
  -n big-data-analytics \
  --from-literal=ES_URL='https://elasticsearch-es-http.elastic.svc.cluster.local:9200' \
  --from-literal=ES_USER='elastic' \
  --from-literal=ES_PASSWORD='<real password>' \
  --from-literal=ES_INDEX_NAME='social_food_posts' \
  --dry-run=client -o yaml | kubectl apply -f -
```

Apply the manifests:

```bash
kubectl apply -k backend/kubernetes/overlays/dev
```

Test from a laptop:

```bash
kubectl port-forward service/backend-api-service -n big-data-analytics 8000:8000
```

Then open:

```text
http://127.0.0.1:8000/api/platform-summary
```
