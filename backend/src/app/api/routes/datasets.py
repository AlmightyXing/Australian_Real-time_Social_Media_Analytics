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

from app.schemas.datasets import DatasetListResponse
from app.services.dataset_service import DatasetService


router = APIRouter()
dataset_service = DatasetService()


@router.get("", response_model=DatasetListResponse)
def list_datasets() -> DatasetListResponse:
    return dataset_service.list_datasets()
