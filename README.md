# TaskFlow — Background Job API

A learning project for understanding API design, job queues, background workers,
status tracking, and eventually persistence and deployment.

## Requirements

- Python 3.11 or newer recommended
- VS Code or another editor

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app:app --reload
```

If PowerShell blocks activation, you can run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```

## Try it

Open the interactive API docs at http://127.0.0.1:8000/docs.

1. Call `GET /health`.
2. Call `POST /jobs` with this JSON:

```json
{
  "task_type": "uppercase",
  "input_text": "hello from taskflow"
}
```

3. Copy the returned `id`.
4. Call `GET /jobs/{job_id}` with that ID. The job should move from `queued`
   to `running` and then `completed`. The demo task waits two seconds so this
   transition is easier to observe.
5. Try the `count` task type:

```json
{
  "task_type": "count",
  "input_text": "learning backend one step at a time"
}
```

## Current limitations

This is an educational first version, not production-ready infrastructure:

- Jobs and results live only in process memory and disappear when the app restarts.
- One worker processes jobs sequentially.
- The queue is not shared across multiple application processes.
- There is no authentication, durable retry policy, or rate limiting yet.

Planned upgrades: automated tests, persistent storage, retry handling, Redis-backed queue,
separate worker process, Docker Compose, and deployment.
