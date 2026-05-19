"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class IngestionJobCreate(BaseModel):
    source: str = Field(
        description="Source platform or dataset name.",
        min_length=2,
        max_length=50,
    )
    topic: str | None = Field(default=None, description="Optional collection topic.")
    mode: Literal["stream", "batch"] = Field(
        default="stream",
        description="Collection mode, e.g. stream or batch.",
    )

    @field_validator("source")
    @classmethod
    def source_must_not_be_blank(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("source must not be blank")
        return normalized


class IngestionJobResponse(BaseModel):
    job_id: str
    status: str
    message: str

