from app import main
from app.jobs import EphemeralJobStore


def make_client():
    from fastapi.testclient import TestClient

    return TestClient(main.app)


def test_job_creation_fails_closed_until_pipeline_is_ready() -> None:
    store = EphemeralJobStore()
    original_store = main.job_store
    main.job_store = store
    try:
        response = make_client().post(
            "/jobs", json={"prompt": "A cinematic mountain sunrise"}
        )
        assert response.status_code == 503
        assert response.json()["detail"]["code"] == "generation_pipeline_unavailable"
        assert store.cleanup_expired() == 0
    finally:
        main.job_store = original_store


def test_job_creation_rejects_blank_prompt() -> None:
    response = make_client().post("/jobs", json={"prompt": "   "})
    assert response.status_code == 422


def test_unknown_job_status_returns_not_found() -> None:
    response = make_client().get("/jobs/not-a-real-job")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "job_not_found"


def test_job_status_never_returns_prompt() -> None:
    store = EphemeralJobStore()
    job = store.create("private prompt text")
    original_store = main.job_store
    main.job_store = store
    try:
        response = make_client().get(f"/jobs/{job.job_id}")
        assert response.status_code == 200
        assert "prompt" not in response.json()
        assert "private prompt text" not in response.text
    finally:
        main.job_store = original_store


def test_cancel_job_returns_cancelled_without_prompt() -> None:
    store = EphemeralJobStore()
    job = store.create("private prompt text")
    original_store = main.job_store
    main.job_store = store
    try:
        response = make_client().delete(f"/jobs/{job.job_id}")
        assert response.status_code == 200
        assert response.json()["status"] == "cancelled"
        assert "prompt" not in response.json()
        assert store.get(job.job_id).prompt is None
    finally:
        main.job_store = original_store


def test_terminal_job_cannot_be_cancelled_twice() -> None:
    store = EphemeralJobStore()
    job = store.create("private prompt text")
    store.cancel(job.job_id)
    original_store = main.job_store
    main.job_store = store
    try:
        response = make_client().delete(f"/jobs/{job.job_id}")
        assert response.status_code == 409
        assert response.json()["detail"]["code"] == "job_not_cancellable"
    finally:
        main.job_store = original_store


def test_readiness_reports_generation_is_not_ready() -> None:
    response = make_client().get("/ready")
    assert response.status_code == 200
    assert response.json()["generation"] is False
    assert isinstance(response.json()["media_tools"]["ffmpeg"], bool)
    assert isinstance(response.json()["media_tools"]["ffprobe"], bool)
