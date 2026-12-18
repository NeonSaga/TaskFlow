from datetime import datetime, timezone
from rq import get_current_job
from taskflow.database import SessionLocal
from taskflow.db_models import JobRecord
from taskflow.services import execute_task

def process_job(job_id: str):
    """RQ worker entry point: load, execute and persist one job."""
    with SessionLocal() as db:
        job = db.get(JobRecord, job_id)
        if job is None or job.status == "completed":
            return
        job.status = "running"
        job.attempts += 1
        job.started_at = datetime.now(timezone.utc)
        job.error = None
        db.commit()
        try:
            result = execute_task(job.task_type, job.input_text)
            job.result = result
            job.status = "completed"
            job.finished_at = datetime.now(timezone.utc)
            db.commit()
            return result
        except Exception as exc:
            rq_job = get_current_job()
            retries_left = getattr(rq_job, "retries_left", None) if rq_job else None
            job.error = "Job execution failed. See worker logs for details."
            job.status = "queued" if retries_left else "failed"
            if not retries_left:
                job.finished_at = datetime.now(timezone.utc)
            db.commit()
            raise
