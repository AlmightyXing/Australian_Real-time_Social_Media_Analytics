from pydantic import BaseModel


class DatasetItem(BaseModel):
    id: str
    platform: str
    description: str
    update_mode: str
    example_topics: list[str]


class DatasetListResponse(BaseModel):
    items: list[DatasetItem]

