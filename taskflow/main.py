from fastapi import FastAPI
from sqlalchemy import text
from redis.exceptions import RedisError
from taskflow.database import engine
from taskflow.queue import get_redis
from taskflow.routers import auth, jobs

app = FastAPI(title="TaskFlow API", version="1.0.0", description="Authenticated background job processing API.")

@app.get("/health", tags=["operations"])
def health():
    checks = {"database": False, "redis": False}
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        checks["database"] = True
    except Exception:
        pass
    try:
        checks["redis"] = bool(get_redis().ping())
    except RedisError:
        pass
    healthy = all(checks.values())
    return {"status": "ok" if healthy else "degraded", "checks": checks}

app.include_router(auth.router)
app.include_router(jobs.router)
