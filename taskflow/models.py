from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    queued = "queued"
    running = "running"
    completed = "completed"
    failed = "failed"


class JobRequest(BaseModel):
    task_type: str = Field(description="'uppercase' or 'count'")
    input_text: str = Field(min_length=1, max_length=500)


class Job(BaseModel):
    id: str
    task_type: str
    input_text: str
    status: JobStatus
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    result: Any = None
    error: str | None = None