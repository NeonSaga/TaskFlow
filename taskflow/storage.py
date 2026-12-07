import asyncio

from taskflow.models import Job


class JobStorage:
    def __init__(self):
        self.jobs: dict[str, Job] = {}
        self.queue: asyncio.Queue[str] = asyncio.Queue()

    def add(self, job: Job) -> None:
        self.jobs[job.id] = job

    def get(self, job_id: str) -> Job | None:
        return self.jobs.get(job_id)

    def list_all(self) -> list[Job]:
        return list(self.jobs.values())

    async def enqueue(self, job_id: str) -> None:
        await self.queue.put(job_id)