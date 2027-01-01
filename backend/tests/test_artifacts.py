from pathlib import Path

import pytest

from app.artifacts import ArtifactNotFoundError, EphemeralArtifactStore
from app.workspaces import TemporaryWorkspace


class Clock:
    def __init__(self) -> None:
        self.value = 100.0

    def __call__(self) -> float:
        return self.value

    def advance(self, seconds: float) -> None:
        self.value += seconds


def create_artifact(
    store: EphemeralArtifactStore,
    workspace_root: Path,
    job_id: str = "job-123",
):
    workspace = TemporaryWorkspace(root=workspace_root, job_id=job_id)
    path = workspace.child("final.mp4")
    path.write_bytes(b"finished-video")
    return workspace, store.publish(job_id, workspace, path)


def test_publish_and_get_short_lived_artifact(tmp_path: Path) -> None:
    store = EphemeralArtifactStore()
    workspace, artifact = create_artifact(store, tmp_path)
    assert store.get("job-123") == artifact
    assert store.has("job-123")
    store.cleanup("job-123")
    assert not workspace.path.exists()


def test_artifact_expires_and_cleans_workspace(tmp_path: Path) -> None:
    clock = Clock()
    store = EphemeralArtifactStore(ttl_seconds=10, clock=clock)
    workspace, _ = create_artifact(store, tmp_path)
    clock.advance(11)
    with pytest.raises(ArtifactNotFoundError):
        store.get("job-123")
    assert not workspace.path.exists()


def test_cleanup_expired_removes_multiple_artifacts(tmp_path: Path) -> None:
    clock = Clock()
    store = EphemeralArtifactStore(ttl_seconds=10, clock=clock)
    first, _ = create_artifact(store, tmp_path, "job-one")
    second, _ = create_artifact(store, tmp_path, "job-two")
    clock.advance(10)
    assert store.cleanup_expired() == 2
    assert not first.path.exists()
    assert not second.path.exists()


def test_publish_rejects_artifact_outside_workspace(tmp_path: Path) -> None:
    store = EphemeralArtifactStore()
    workspace = TemporaryWorkspace(root=tmp_path)
    outside = tmp_path / "outside.mp4"
    outside.write_bytes(b"video")
    try:
        with pytest.raises(ValueError, match="inside its job workspace"):
            store.publish("job-123", workspace, outside)
    finally:
        workspace.cleanup()
        outside.unlink(missing_ok=True)


def test_publish_rejects_non_mp4_artifact(tmp_path: Path) -> None:
    store = EphemeralArtifactStore()
    workspace = TemporaryWorkspace(root=tmp_path)
    path = workspace.child("final.mov")
    path.write_bytes(b"video")
    try:
        with pytest.raises(ValueError, match="inside its job workspace"):
            store.publish("job-123", workspace, path)
    finally:
        workspace.cleanup()


def test_cleanup_all_removes_every_registered_workspace(tmp_path: Path) -> None:
    store = EphemeralArtifactStore()
    first, _ = create_artifact(store, tmp_path, "job-one")
    second, _ = create_artifact(store, tmp_path, "job-two")
    assert store.cleanup_all() == 2
    assert not first.path.exists()
    assert not second.path.exists()
