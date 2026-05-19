"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from fastapi import APIRouter

from app.schemas.ingestion import IngestionJobCreate, IngestionJobResponse


router = APIRouter()


@router.post("/jobs", response_model=IngestionJobResponse)
def create_ingestion_job(payload: IngestionJobCreate) -> IngestionJobResponse:
    return IngestionJobResponse(
        job_id=f"{payload.source}-{payload.mode}-placeholder",
        status="accepted_placeholder",
        message="Connect this endpoint to Fission workflows later.",
    )
