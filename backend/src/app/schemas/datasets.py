"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from pydantic import BaseModel


class DatasetItem(BaseModel):
    id: str
    platform: str
    description: str
    update_mode: str
    example_topics: list[str]


class DatasetListResponse(BaseModel):
    items: list[DatasetItem]

