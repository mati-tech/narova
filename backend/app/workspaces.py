"""Secure, short-lived per-job filesystem workspace."""

from __future__ import annotations

import os
import shutil
import tempfile
import tempfile
import uuid
from pathlib import Path


class WorkspaceClosedError(RuntimeError):
    """Raised when code attempts to use a deleted workspace."""


class TemporaryWorkspace:
    """A private temporary directory with safe child-path handling.

    The caller must invoke cleanup() in a finally block or use the context
    manager. No path in this workspace is intended for permanent storage.
    """

    def __init__(
        self,
        *,
        root: str | Path | None = None,
        job_id: str | None = None,
    ) -> None:
        base = Path(root) if root is not None else Path(tempfile.gettempdir())
        if base.is_symlink():
            raise ValueError("Workspace base must not be a symbolic link.")
        base.mkdir(mode=0o700, parents=True, exist_ok=True)
        if base.is_symlink() or not base.is_dir():
            raise ValueError("Workspace base must be a real directory.")
        self.root = base / "narova"
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if self.root.is_symlink() or not self.root.is_dir():
            raise ValueError("Workspace root must be a real directory.")
        os.chmod(self.root, 0o700)

        safe_job_id = self._safe_component(job_id or uuid.uuid4().hex)
        self.path = Path(
            tempfile.mkdtemp(prefix=f"job-{safe_job_id}-", dir=self.root)
        )
        os.chmod(self.path, 0o700)
        self._closed = False

    def child(self, filename: str) -> Path:
        """Return a direct child path; reject traversal and nested paths."""
        self._ensure_open()
        safe_name = self._safe_component(filename)
        return self.path / safe_name

    def create_subdirectory(self, name: str) -> Path:
        """Create a private direct child directory."""
        target = self.child(name)
        target.mkdir(mode=0o700, exist_ok=False)
        return target

    def size_bytes(self) -> int:
        """Calculate workspace size without following symbolic links."""
        self._ensure_open()
        total = 0
        for current, directories, files in os.walk(self.path, followlinks=False):
            current_path = Path(current)
            for directory in directories:
                candidate = current_path / directory
                if candidate.is_symlink():
                    raise ValueError("Symbolic links are not allowed in a workspace.")
            for filename in files:
                candidate = current_path / filename
                if candidate.is_symlink():
                    raise ValueError("Symbolic links are not allowed in a workspace.")
                total += candidate.stat().st_size
        return total

    def enforce_size_limit(self, max_bytes: int) -> None:
        if max_bytes < 1:
            raise ValueError("Workspace size limit must be positive.")
        if self.size_bytes() > max_bytes:
            raise ValueError("Temporary workspace size limit exceeded.")

    def cleanup(self) -> None:
        """Delete the workspace; safe to call more than once."""
        if self._closed:
            return
        if self.path.exists():
            if self.path.is_symlink():
                raise ValueError("Refusing to delete a symbolic-link workspace.")
            shutil.rmtree(self.path)
        self._closed = True

    def __enter__(self) -> TemporaryWorkspace:
        self._ensure_open()
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        self.cleanup()

    def _ensure_open(self) -> None:
        if self._closed or not self.path.is_dir():
            raise WorkspaceClosedError("Temporary workspace is no longer available.")

    @staticmethod
    def _safe_component(value: str) -> str:
        if (
            not value
            or value in {".", ".."}
            or Path(value).name != value
            or "/" in value
            or "\\" in value
            or "\x00" in value
        ):
            raise ValueError("Workspace names must be simple path components.")
        return value



def cleanup_orphan_workspaces(root: str | Path | None = None) -> int:
    """Remove old process-local job directories after an application restart.

    This is safe for Narova's current single-worker Render service: no job from
    the previous process can still be active. Only job-prefixed directories
    inside the dedicated Narova temp root are touched.
    """
    target = (
        Path(root)
        if root is not None
        else Path(tempfile.gettempdir()) / "narova"
    )
    if target.is_symlink() or not target.is_dir():
        return 0
    removed = 0
    for child in target.iterdir():
        if child.name.startswith("job-") and child.is_symlink():
            child.unlink()
            removed += 1
        elif child.name.startswith("job-") and child.is_dir():
            shutil.rmtree(child)
            removed += 1
    return removed
