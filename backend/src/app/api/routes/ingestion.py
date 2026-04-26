from fastapi import APIRouter


router = APIRouter()


@router.post("/jobs")
def create_ingestion_job() -> dict[str, str]:
    return {
        "status": "accepted_placeholder",
        "message": "Connect this endpoint to Fission workflows later.",
    }

