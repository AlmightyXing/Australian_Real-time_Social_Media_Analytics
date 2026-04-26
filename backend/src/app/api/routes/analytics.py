from fastapi import APIRouter


router = APIRouter()


@router.get("/{metric_name}")
def get_metric(metric_name: str) -> dict[str, str]:
    return {
        "metric": metric_name,
        "status": "not_implemented",
    }

