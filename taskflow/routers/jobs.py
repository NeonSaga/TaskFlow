import logging
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status
from redis.exceptions import RedisError
from rq import Retry
from sqlalchemy import select
from sqlalchemy.orm import Session
from taskflow.database import get_db
from taskflow.db_models import JobRecord, User
from taskflow.dependencies import get_current_user
from taskflow.queue import get_queue
from taskflow.schemas import JobCreate, JobRead
from taskflow.tasks import process_job

router = APIRouter(prefix="/jobs", tags=["jobs"])
logger = logging.getLogger(__name__)

@router.post("", response_model=JobRead, status_code=status.HTTP_202_ACCEPTED)
def submit_job(payload: JobCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = JobRecord(id=str(uuid4()), owner_id=user.id, task_type=payload.task_type, input_text=payload.input_text, status="queued", created_at=datetime.now(timezone.utc))
    db.add(job)
    db.commit()
    db.refresh(job)
    try:
        get_queue().enqueue(process_job, job.id, retry=Retry(max=3, interval=[10, 30, 60]), job_timeout=300)
    except RedisError:
        logger.exception("Failed to enqueue job %s", job.id)
        job.status = "failed"
        job.error = "Queue unavailable; please retry later."
        job.finished_at = datetime.now(timezone.utc)
        db.commit()
        raise HTTPException(status_code=503, detail="Job queue unavailable")
    return job

@router.get("", response_model=list[JobRead])
def list_jobs(limit: int = 50, offset: int = 0, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    limit = max(1, min(limit, 100))
    offset = max(0, offset)
    query = select(JobRecord).where(JobRecord.owner_id == user.id).order_by(JobRecord.created_at.desc()).offset(offset).limit(limit)
    return list(db.scalars(query))

@router.get("/{job_id}", response_model=JobRead)
def get_job(job_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = db.scalar(select(JobRecord).where(JobRecord.id == job_id, JobRecord.owner_id == user.id))
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
