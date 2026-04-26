from fastapi import APIRouter


router = APIRouter()


@router.get("")
def list_datasets() -> dict[str, list[dict[str, str]]]:
    return {
        "items": [
            {
                "name": "placeholder-dataset",
                "description": "Replace with assignment-specific datasets.",
            }
        ]
    }

