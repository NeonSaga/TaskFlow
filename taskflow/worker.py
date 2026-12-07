import asyncio
from datetime import datetime, timezone

from taskflow.models import JobStatus
from taskflow.storage import JobStorage
from taskflow.services import execute_job


def now_utc():
    return datetime.now(timezone.utc)


async def worker(storage: JobStorage):
    while True:
        job_id = await storage.queue.get()

        try:
            job = storage.get(job_id)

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
            storage.queue.task_done()