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

