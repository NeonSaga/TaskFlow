from contextlib import asynccontextmanager
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4
import asyncio

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    queued = "queued"
    running = "running"
    completed = "completed"
    failed = "failed"


class JobRequest(BaseModel):
    # First version supports two demo tasks to keep the worker easy to understand.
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


jobs: dict[str, Job] = {}
job_queue: asyncio.Queue[str] = asyncio.Queue()
worker_task: asyncio.Task | None = None


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


async def execute_job(job: Job) -> Any:
    """
    Demo task handler. The sleep makes the job take long enough to observe
    its status changing from queued -> running -> completed.
    """
    await asyncio.sleep(2)

    if job.task_type == "uppercase":
        return job.input_text.upper()

    if job.task_type == "count":
        return {
            "characters": len(job.input_text),
            "words": len(job.input_text.split()),
        }

    raise ValueError(
        f"Unsupported task_type '{job.task_type}'. Use 'uppercase' or 'count'."
    )


async def worker() -> None:
    while True:
        job_id = await job_queue.get()
        try:
            job = jobs.get(job_id)
            if job is None:
                continue

            job.status = JobStatus.running
            job.started_at = now_utc()

            try:
                job.result = await execute_job(job)
                job.status = JobStatus.completed
            except Exception as exc:
                job.error = str(exc)
                job.status = JobStatus.failed
            finally:
                job.finished_at = now_utc()

        finally:
            job_queue.task_done()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global worker_task
    worker_task = asyncio.create_task(worker())
    yield
    worker_task.cancel()
    try:
        await worker_task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="TaskFlow API",
    description="A beginner-friendly background job processing system.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/jobs", response_model=Job, status_code=status.HTTP_202_ACCEPTED)
async def submit_job(request: JobRequest):
    if request.task_type not in {"uppercase", "count"}:
        raise HTTPException(
            status_code=400,
            detail="task_type must be 'uppercase' or 'count'",
        )

    job_id = str(uuid4())
    job = Job(
        id=job_id,
        task_type=request.task_type,
        input_text=request.input_text,
        status=JobStatus.queued,
        created_at=now_utc(),
    )
    jobs[job_id] = job
    await job_queue.put(job_id)
    return job


@app.get("/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str):
    job = jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/jobs", response_model=list[Job])
async def list_jobs():
    return list(jobs.values())
