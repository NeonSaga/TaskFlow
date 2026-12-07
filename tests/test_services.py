import pytest

from taskflow.models import Job, JobStatus
from taskflow.services import execute_job


def make_job(task_type: str, text: str) -> Job:
    from datetime import datetime, timezone

    return Job(
        id="test-id",
        task_type=task_type,
        input_text=text,
        status=JobStatus.queued,
        created_at=datetime.now(timezone.utc),
    )


@pytest.mark.asyncio
async def test_uppercase_job():
    job = make_job("uppercase", "hello taskflow")

    result = await execute_job(job)

    assert result == "HELLO TASKFLOW"


@pytest.mark.asyncio
async def test_count_job():
    job = make_job("count", "hello from taskflow")

    result = await execute_job(job)

    assert result == {
        "characters": 19,
        "words": 3,
    }


@pytest.mark.asyncio
async def test_unsupported_job():
    job = make_job("invalid", "hello")

    with pytest.raises(ValueError):
        await execute_job(job)