from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_returns_service_identity() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["name"] == "Narova API"


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_discloses_unconfigured_dependencies() -> None:
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["checks"] == "provider_or_media_tools_unavailable"


def test_ephemeral_api_responses_are_not_cached() -> None:
    response = client.get("/providers/status")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store, private"
    assert response.headers["pragma"] == "no-cache"
