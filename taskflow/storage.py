import asyncio


class JobStorage:
    def __init__(self):
        self.queue: asyncio.Queue[str] = asyncio.Queue()

    async def enqueue(self, job_id: str) -> None:
        await self.queue.put(job_id)