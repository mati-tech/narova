from pathlib import Path

import pytest

from app.workspaces import TemporaryWorkspace, WorkspaceClosedError


def test_workspace_is_private_and_cleanup_is_idempotent(tmp_path: Path) -> None:
    workspace = TemporaryWorkspace(root=tmp_path, job_id="job123")
    target = workspace.child("result.mp4")
    target.write_bytes(b"video")
    assert workspace.path.exists()
    assert workspace.path.stat().st_mode & 0o777 == 0o700
    workspace.cleanup()
    workspace.cleanup()
    assert not workspace.path.exists()
    with pytest.raises(WorkspaceClosedError):
        workspace.child("another.mp4")


def test_workspace_context_manager_cleans_up(tmp_path: Path) -> None:
    with TemporaryWorkspace(root=tmp_path) as workspace:
        path = workspace.child("prompt.txt")
        path.write_text("temporary", encoding="utf-8")
        directory = workspace.path
        assert path.exists()
    assert not directory.exists()


@pytest.mark.parametrize("name", ["", ".", "..", "../secret", "a/b", "a\\b", "/tmp/file"])
def test_workspace_rejects_path_traversal(tmp_path: Path, name: str) -> None:
    workspace = TemporaryWorkspace(root=tmp_path)
    try:
        with pytest.raises(ValueError):
            workspace.child(name)
    finally:
        workspace.cleanup()


def test_workspace_size_limit(tmp_path: Path) -> None:
    workspace = TemporaryWorkspace(root=tmp_path)
    try:
        workspace.child("clip.bin").write_bytes(b"123456")
        assert workspace.size_bytes() == 6
        workspace.enforce_size_limit(6)
        with pytest.raises(ValueError, match="size limit"):
            workspace.enforce_size_limit(5)
    finally:
        workspace.cleanup()


def test_workspace_refuses_symlink_root(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real, target_is_directory=True)
    with pytest.raises(ValueError, match="real directory"):
        TemporaryWorkspace(root=link)
