from pydantic import BaseModel, Field


class IngestionJobCreate(BaseModel):
    source: str = Field(description="Source platform or dataset name.")
    topic: str | None = Field(default=None, description="Optional collection topic.")
    mode: str = Field(default="stream", description="Collection mode, e.g. stream or batch.")


class IngestionJobResponse(BaseModel):
    job_id: str
    status: str
    message: str

