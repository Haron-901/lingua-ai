"""Health endpoint tests."""

from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint() -> None:
    client = TestClient(app)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "app_name": "LinguaAI"}


def test_provider_status_endpoint_does_not_return_credentials() -> None:
    client = TestClient(app)

    response = client.get("/api/providers/status")

    assert response.status_code == 200
    body = response.json()
    assert "providers" in body
    assert all("api_key" not in provider for provider in body["providers"])
