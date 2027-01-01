from pathlib import Path

import pytest

from app import main
from app.artifacts import EphemeralArtifactStore
from app.executor import JobQueueFullError
from app.jobs import EphemeralJobStore
from app.workspaces import TemporaryWorkspace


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


def test_completed_job_exposes_temporary_download_url(tmp_path: Path) -> None:
    store = EphemeralJobStore()
    job = store.create("private prompt")
    store.update(job.job_id, status="processing", progress=90)
    store.update(job.job_id, status="completed", progress=100)
    workspace = TemporaryWorkspace(root=tmp_path)
    output = workspace.child("final.mp4")
    output.write_bytes(b"finished-video")
    original_artifacts = main.artifact_store
    original_store = main.job_store
    main.job_store = store
    main.artifact_store = EphemeralArtifactStore()
    main.artifact_store.publish(job.job_id, workspace, output)
    try:
        response = make_client().get(f"/jobs/{job.job_id}")
        assert response.status_code == 200
        assert response.json()["download_url"] == f"/jobs/{job.job_id}/download"
        assert "prompt" not in response.json()
    finally:
        main.artifact_store.cleanup_all()
        main.artifact_store = original_artifacts
        main.job_store = original_store


def test_download_returns_mp4_and_cleans_workspace(tmp_path: Path) -> None:
    store = EphemeralJobStore()
    job = store.create("private prompt")
    store.update(job.job_id, status="processing", progress=90)
    store.update(job.job_id, status="completed", progress=100)
    workspace = TemporaryWorkspace(root=tmp_path)
    output = workspace.child("final.mp4")
    output.write_bytes(b"finished-video")
    original_store = main.job_store
    original_artifacts = main.artifact_store
    main.job_store = store
    main.artifact_store = EphemeralArtifactStore()
    main.artifact_store.publish(job.job_id, workspace, output)
    try:
        response = make_client().get(f"/jobs/{job.job_id}/download")
        assert response.status_code == 200
        assert response.headers["content-type"] == "video/mp4"
        assert response.content == b"finished-video"
        assert not workspace.path.exists()
    finally:
        main.artifact_store.cleanup_all()
        main.artifact_store = original_artifacts
        main.job_store = original_store


def test_download_rejects_non_completed_job() -> None:
    store = EphemeralJobStore()
    job = store.create("private prompt")
    original_store = main.job_store
    main.job_store = store
    try:
        response = make_client().get(f"/jobs/{job.job_id}/download")
        assert response.status_code == 409
        assert response.json()["detail"]["code"] == "job_not_completed"
    finally:
        main.job_store = original_store


def test_create_job_queues_when_readiness_is_verified(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = EphemeralJobStore()

    class FakeExecutor:
        job_store = store

        async def submit(self, prompt: str, *, aspect_ratio: str):
            assert aspect_ratio == "9:16"
            return store.create(prompt)

        def has_task(self, job_id: str) -> bool:
            return False

    original_store = main.job_store
    original_executor = main.executor
    monkeypatch.setattr(main, "job_store", store)
    monkeypatch.setattr(main, "executor", FakeExecutor())
    monkeypatch.setattr(main, "generation_ready", lambda: True)
    try:
        response = make_client().post(
            "/jobs",
            json={"prompt": "A cinematic mountain sunrise", "aspect_ratio": "9:16"},
        )
        assert response.status_code == 202
        assert response.json()["status"] == "queued"
        assert store.get(response.json()["job_id"]).prompt == "A cinematic mountain sunrise"
    finally:
        main.job_store = original_store
        main.executor = original_executor


def test_create_job_returns_429_when_queue_is_full(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FullExecutor:
        async def submit(self, prompt: str, *, aspect_ratio: str):
            raise JobQueueFullError("busy")

    original_executor = main.executor
    monkeypatch.setattr(main, "executor", FullExecutor())
    monkeypatch.setattr(main, "generation_ready", lambda: True)
    try:
        response = make_client().post(
            "/jobs", json={"prompt": "A cinematic mountain sunrise"}
        )
        assert response.status_code == 429
        assert response.json()["detail"]["code"] == "generation_queue_full"
    finally:
        main.executor = original_executor
