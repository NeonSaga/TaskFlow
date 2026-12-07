from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, status

from taskflow.models import Job, JobRequest, JobStatus
from taskflow.storage import JobStorage


router = APIRouter()


def get_storage(request: Request) -> JobStorage:
    return request.app.state.storage


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post(
    "/jobs",
    response_model=Job,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_job(
    job_request: JobRequest,
    request: Request,
):
    if job_request.task_type not in {"uppercase", "count"}:
        raise HTTPException(
            status_code=400,
            detail="task_type must be 'uppercase' or 'count'",
        )

    storage = get_storage(request)

    job = Job(
        id=str(uuid4()),
        task_type=job_request.task_type,
        input_text=job_request.input_text,
        status=JobStatus.queued,
        created_at=datetime.now(timezone.utc),
    )

    storage.add(job)
    await storage.enqueue(job.id)

    return job


@router.get("/jobs", response_model=list[Job])
async def list_jobs(request: Request):
    return get_storage(request).list_all()


@router.get("/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str, request: Request):
    job = get_storage(request).get(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    return job