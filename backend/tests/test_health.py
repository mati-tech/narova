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
