import asyncio
from typing import Any

from taskflow.models import Job


async def execute_job(job: Job) -> Any:
    """
    Executes the requested demo task.
    The delay lets us observe the job's status changing.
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
        f"Unsupported task_type '{job.task_type}'."
    )