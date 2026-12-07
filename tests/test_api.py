from fastapi.testclient import TestClient

from taskflow.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_submit_job():
    with TestClient(app) as client:
        response = client.post(
            "/jobs",
            json={
                "task_type": "uppercase",
                "input_text": "hello",
            },
        )

        assert response.status_code == 202

        data = response.json()

        assert data["task_type"] == "uppercase"
        assert data["input_text"] == "hello"
        assert data["status"] == "queued"
        assert "id" in data


def test_invalid_job_type():
    with TestClient(app) as client:
        response = client.post(
            "/jobs",
            json={
                "task_type": "invalid",
                "input_text": "hello",
            },
        )

        assert response.status_code == 400


def test_job_not_found():
    with TestClient(app) as client:
        response = client.get("/jobs/does-not-exist")

        assert response.status_code == 404