# TaskFlow

TaskFlow is a learning and portfolio project: an authenticated FastAPI service that stores background jobs in PostgreSQL and dispatches them to an RQ worker through Redis.

## Architecture and flow

The API validates a request, checks its JWT, writes a queued job row, then enqueues `taskflow.tasks.process_job`. The worker loads the row, marks it running, executes a supported task, and stores its result or failure status. Clients poll job endpoints to see updates. SQLAlchemy handles persistence and Alembic manages schema changes.

Stack: Python 3.12, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Redis, RQ, JWT, Argon2, Docker Compose, Pytest, GitHub Actions.

## Features

- Registration and bearer token authentication.
- User scoped job listing and retrieval.
- `uppercase` and `count` jobs, processed asynchronously.
- Queue retries (three retries with 10, 30, and 60 second intervals).
- `/health` checks database and Redis connectivity.

## Project structure

`taskflow/routers/` contains API routes; `taskflow/tasks.py` is the worker entry point; `taskflow/db_models.py` and `database.py` define persistence; `migrations/` contains Alembic revisions; `tests/` covers services and API behavior; `.github/workflows/ci.yml` runs tests.

## Local setup

Use Python 3.12. Create a virtual environment, install requirements, and configure a reachable PostgreSQL and Redis instance. Copy `.env.example` to `.env`, then set `DATABASE_URL`, `REDIS_URL`, and a unique random `SECRET_KEY`. `ENVIRONMENT=production` requires a secret of at least 32 characters.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m alembic upgrade head
uvicorn taskflow.main:app --reload
```

In another terminal with the same environment, run `python -m taskflow.worker`. API docs are at `http://localhost:8000/docs`.

## Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Compose starts PostgreSQL, Redis, API, and worker. The API service runs `alembic upgrade head` before Uvicorn. Local Compose credentials are for development only. Stop with `docker compose down`; add `-v` only if you intend to remove the local database volume.

## Configuration

`.env.example` lists the supported variables. For local Compose, the default service hostnames `db` and `redis` work. When running API/worker directly on your host, use host reachable endpoints such as `localhost` instead. Never commit `.env` or real credentials. Production must supply a strong `SECRET_KEY`, hosted PostgreSQL URL using `postgresql+psycopg://...`, and Redis URL. Confirm your provider's TLS requirements and configure `rediss://` if required.

## Database migrations

Compose applies migrations on API startup. For a separately managed deployment, run `python -m alembic upgrade head` as a release step before starting API and worker processes. Do not run schema migrations independently from both services.

## API usage

- `POST /auth/register` accepts `{"email":"you@example.com","password":"at-least-eight"}`.
- `POST /auth/token` accepts OAuth2 form fields `username` (email) and `password`; use returned `access_token` as a Bearer token. Swagger's Authorize button accepts the email/password form.
- `POST /jobs` with `{"task_type":"uppercase","input_text":"hello"}` returns HTTP 202 and a job record. `count` is also supported.
- `GET /jobs` lists the current user's jobs; `GET /jobs/{job_id}` retrieves an owned job. A job progresses through queued/running to completed/failed.
- `GET /health` returns status and dependency checks. A degraded response indicates PostgreSQL or Redis is unreachable.

## Tests and CI

Run `python -m pytest -q`. API tests use SQLite and a mocked queue; they do not exercise real PostgreSQL, Redis, or worker integration. GitHub Actions installs requirements and runs this command on pushes and pull requests to `main` using Python 3.12.

## Deployment

Build and deploy the Docker image to a hosted container service, provision PostgreSQL and Redis, configure the environment variables above, and run migrations once as a release command. Run one API process and at least one worker process using `python -m taskflow.worker`; expose the API port and use `/health` for platform health checks. Configure persistent managed services, TLS URLs, backups, and secret storage at the provider. No cloud deployment has been performed or verified for this repository; provider-specific networking, Redis compatibility, and migration command configuration remain to be validated.

## Limitations

This is not a hardened production service. It has no rate limiting, email verification, password reset, token revocation/refresh, idempotency keys, dead letter workflow, alerting, or operational dashboard. Retry state and failure handling should be monitored and tested against the deployed RQ/Redis version before relying on it for critical work. Health checks confirm dependency reachability, not worker capacity or end-to-end job processing.
