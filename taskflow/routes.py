import json
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, status

from taskflow.database import SessionLocal
from taskflow.db_models import JobRecord
from taskflow.models import Job, JobRequest, JobStatus
from taskflow.storage import JobStorage


router = APIRouter()


def get_storage(request: Request) -> JobStorage:
    return request.app.state.storage


def to_job(record: JobRecord) -> Job:
    return Job(
        id=record.id,
        task_type=record.task_type,
        input_text=record.input_text,
        status=JobStatus(record.status),
        created_at=record.created_at,
        started_at=record.started_at,
        finished_at=record.finished_at,
        result=json.loads(record.result) if record.result else None,
        error=record.error,
    )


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

    job_id = str(uuid4())

    record = JobRecord(
        id=job_id,
        task_type=job_request.task_type,
        input_text=job_request.input_text,
        status=JobStatus.queued.value,
        created_at=datetime.now(timezone.utc),
    )

    with SessionLocal() as db:
        db.add(record)
        db.commit()
        db.refresh(record)

        response = to_job(record)

    await get_storage(request).enqueue(job_id)

    return response


@router.get("/jobs", response_model=list[Job])
async def list_jobs():
    with SessionLocal() as db:
        records = db.query(JobRecord).all()
        return [to_job(record) for record in records]


@router.get("/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str):
    with SessionLocal() as db:
        record = db.get(JobRecord, job_id)

        if record is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found",
            )

        return to_job(record)