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
