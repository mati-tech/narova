"""Short-lived, in-memory registry for completed video downloads."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Callable

from app.media import MAX_OUTPUT_BYTES
from app.workspaces import TemporaryWorkspace

DEFAULT_ARTIFACT_TTL_SECONDS = 5 * 60


class ArtifactNotFoundError(LookupError):
    """Raised when an artifact is missing or its download window expired."""


@dataclass(frozen=True)
class EphemeralArtifact:
    job_id: str
    workspace: TemporaryWorkspace
    path: Path
    expires_at: float


class EphemeralArtifactStore:
    """Process-local artifact registry; files exist only until delivery/expiry."""

    def __init__(
        self,
        ttl_seconds: int = DEFAULT_ARTIFACT_TTL_SECONDS,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if ttl_seconds < 1:
            raise ValueError("Artifact TTL must be at least one second.")
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._artifacts: dict[str, EphemeralArtifact] = {}
        self._lock = threading.RLock()

    def publish(
        self,
        job_id: str,
        workspace: TemporaryWorkspace,
        path: Path,
    ) -> EphemeralArtifact:
        """Register a completed MP4 without copying it or persisting metadata."""
        if not job_id or len(job_id) > 128:
            raise ValueError("Invalid job identifier.")
        if (
            path.is_symlink()
            or not path.is_file()
            or path.suffix.lower() != ".mp4"
            or path.resolve(strict=True).parent != workspace.path.resolve(strict=True)
        ):
            raise ValueError("Artifact must be an MP4 file inside its job workspace.")
        if path.stat().st_size < 1 or path.stat().st_size > MAX_OUTPUT_BYTES:
            raise ValueError("Artifact size is outside the permitted limit.")
        artifact = EphemeralArtifact(
            job_id=job_id,
            workspace=workspace,
            path=path,
            expires_at=self._clock() + self._ttl_seconds,
        )
        with self._lock:
            if job_id in self._artifacts:
                raise ValueError("A video artifact is already registered for this job.")
            self._artifacts[job_id] = artifact
        return artifact

    def get(self, job_id: str) -> EphemeralArtifact:
        expired: EphemeralArtifact | None = None
        with self._lock:
            artifact = self._artifacts.get(job_id)
            if artifact is None:
                raise ArtifactNotFoundError("Video artifact was not found.")
            if artifact.expires_at <= self._clock() or not artifact.path.is_file():
                expired = self._artifacts.pop(job_id, None)
            else:
                return artifact
        if expired is not None:
            expired.workspace.cleanup()
        raise ArtifactNotFoundError("Video artifact was not found or has expired.")

    def has(self, job_id: str) -> bool:
        try:
            self.get(job_id)
            return True
        except ArtifactNotFoundError:
            return False

    def cleanup(self, job_id: str) -> bool:
        with self._lock:
            artifact = self._artifacts.pop(job_id, None)
        if artifact is None:
            return False
        artifact.workspace.cleanup()
        return True

    def cleanup_expired(self) -> int:
        now = self._clock()
        with self._lock:
            expired = [
                (job_id, artifact)
                for job_id, artifact in self._artifacts.items()
                if artifact.expires_at <= now or not artifact.path.is_file()
            ]
            for job_id, _ in expired:
                self._artifacts.pop(job_id, None)
        for _, artifact in expired:
            artifact.workspace.cleanup()
        return len(expired)

    def cleanup_all(self) -> int:
        with self._lock:
            artifacts = list(self._artifacts.values())
            self._artifacts.clear()
        for artifact in artifacts:
            artifact.workspace.cleanup()
        return len(artifacts)
