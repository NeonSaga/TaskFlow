import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from taskflow.routes import router
from taskflow.storage import JobStorage
from taskflow.worker import worker


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.storage = JobStorage()

    worker_task = asyncio.create_task(
        worker(app.state.storage)
    )

    yield

    worker_task.cancel()

    try:
        await worker_task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="TaskFlow API",
    description="A background job processing system.",
    version="0.2.0",
    lifespan=lifespan,
)

app.include_router(router)