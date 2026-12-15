# TaskFlow — Background Job Processing API

TaskFlow is a portfolio project demonstrating an authenticated REST API that accepts background jobs, persists their state in PostgreSQL, and dispatches execution to independent workers through Redis and RQ.

## Architecture

- **FastAPI** exposes the REST API and validates request/response data.
- **PostgreSQL** stores users, jobs, status, results, timestamps and errors.
- **SQLAlchemy** maps Python objects to relational database rows.
- **Alembic** manages versioned database schema migrations.
- **Redis + RQ** provide a queue and independent worker process.
- **JWT** authenticates API requests; Argon2 hashes passwords.
- **Docker Compose** runs API, worker, PostgreSQL and Redis.
- **Pytest** tests core logic and API behaviour; GitHub Actions runs tests on pushes and pull requests.

## Run locally with Docker

1. Install Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Replace `SECRET_KEY` with a long random value.
4. Run `docker compose up --build`.

API docs: http://localhost:8000/docs  
Health check: http://localhost:8000/health

The API container runs `alembic upgrade head` before starting.

## Run tests locally

Create and activate a virtual environment, then:

```powershell
python -m pip install -r requirements.txt
pytest -q
```

Tests use an isolated in-memory SQLite database and stub the queue; they do not require Docker, PostgreSQL or Redis.

## API workflow

### Register

`POST /auth/register`

```json
{"email":"you@example.com","password":"use-a-strong-password"}
```

### Obtain a token

`POST /auth/token` uses OAuth2 form fields (`username` is the email, plus `password`). Copy `access_token`.

### Authorize Swagger

Click **Authorize** and enter the email and password.

### Submit a job

`POST /jobs`

```json
{"task_type":"uppercase","input_text":"hello taskflow"}
```

Supported task types: `uppercase`, `count`.

### Track jobs

- `GET /jobs` — list the authenticated user's jobs.
- `GET /jobs/{job_id}` — retrieve one of the authenticated user's jobs.

A job moves through `queued`, `running`, then `completed` or `failed`. RQ retries failed executions up to three times with configured intervals.

## Important design notes and limitations

- This is an educational portfolio implementation, not a hardened production service.
- The demo tasks are intentionally small and deterministic.
- RQ retry behaviour is best-effort; production systems should add dead-letter handling, idempotency keys, alerting and operational dashboards.
- Add rate limiting, email verification, password reset, token revocation/refresh, secrets management and stricter CORS policy before exposing it to untrusted public traffic.
- `/health` reports dependency availability but does not replace full observability.

## Interview walkthrough

Explain the request lifecycle: client -> FastAPI validation/auth -> PostgreSQL job record -> Redis/RQ queue -> worker -> task execution -> PostgreSQL result/status -> client polling. Discuss why work is separated from the request-response cycle, how retries work, why job ownership is enforced, and what happens when Redis or a worker is unavailable.
