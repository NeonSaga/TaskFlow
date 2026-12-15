class FakeQueue:
    def enqueue(self, *args, **kwargs):
        return None

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code in (200, 503)

def test_submit_job(client, monkeypatch):
    from taskflow.routers import jobs
    monkeypatch.setattr(jobs, "get_queue", lambda: FakeQueue())
    response = client.post("/jobs", json={"task_type": "uppercase", "input_text": "hello"})
    assert response.status_code == 202
    assert response.json()["status"] == "queued"

def test_list_jobs_is_user_scoped(client, monkeypatch):
    from taskflow.routers import jobs
    monkeypatch.setattr(jobs, "get_queue", lambda: FakeQueue())
    client.post("/jobs", json={"task_type": "count", "input_text": "one two"})
    response = client.get("/jobs")
    assert response.status_code == 200
    assert len(response.json()) == 1

def test_invalid_job_type_rejected(client):
    response = client.post("/jobs", json={"task_type": "bad", "input_text": "hello"})
    assert response.status_code == 422
