from fastapi import APIRouter

from app.schemas.datasets import DatasetListResponse
from app.services.dataset_service import DatasetService


router = APIRouter()
dataset_service = DatasetService()


@router.get("", response_model=DatasetListResponse)
def list_datasets() -> DatasetListResponse:
    return dataset_service.list_datasets()
