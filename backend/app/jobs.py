"""In-memory, short-lived job state for Narova's no-history MVP.

This store is intentionally process-local: it is not a database and must never
be used for durable user history. Prompts are held only while a job is active.
"""
from __future__ import annotations

import threading
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

JobStatus = Literal["queued", "processing", "completed", "failed", "cancelled"]
TERMINAL_STATUSES = {"completed", "failed", "cancelled"}
DEFAULT_JOB_TTL_SECONDS = 20 * 60
MAX_PROMPT_LENGTH = 4000


class JobNotFoundError(LookupError):
    """Raised when a job is missing or has expired."""


class InvalidJobTransitionError(ValueError):
    """Raised when a job status transition is not permitted."""


@dataclass
class EphemeralJob:
    job_id: str
    status: JobStatus
    created_at: float
    expires_at: float
    progress: int = 0
    prompt: str | None = None
    error_code: str | None = None

    def public_view(self) -> dict[str, str | int | float | None]:
        """Return status metadata without ever exposing the private prompt."""
        return {
            "job_id": self.job_id,
            "status": self.status,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
            "progress": self.progress,
            "error_code": self.error_code,
        }


class EphemeralJobStore:
    """Small thread-safe process-local store with deterministic TTL cleanup."""

    def __init__(
        self,
        ttl_seconds: int = DEFAULT_JOB_TTL_SECONDS,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if ttl_seconds < 1:
            raise ValueError("Job TTL must be at least one second.")
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._jobs: dict[str, EphemeralJob] = {}
        self._lock = threading.RLock()

    def create(self, prompt: str) -> EphemeralJob:
        cleaned = prompt.strip()
        if not cleaned or len(cleaned) > MAX_PROMPT_LENGTH:
            raise ValueError(f"Prompt must contain 1–{MAX_PROMPT_LENGTH} characters.")
        now = self._clock()
        job = EphemeralJob(
            job_id=uuid.uuid4().hex,
            status="queued",
            created_at=now,
            expires_at=now + self._ttl_seconds,
            prompt=cleaned,
        )
        with self._lock:
            self._jobs[job.job_id] = job
        return self._copy(job)

    def get(self, job_id: str) -> EphemeralJob:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None or job.expires_at <= self._clock():
                self._jobs.pop(job_id, None)
                raise JobNotFoundError("Job was not found or has expired.")
            return self._copy(job)

    def update(
        self,
        job_id: str,
        *,
        status: JobStatus,
        progress: int,
        error_code: str | None = None,
    ) -> EphemeralJob:
        if not 0 <= progress <= 100:
            raise ValueError("Progress must be between 0 and 100.")
        with self._lock:
            job = self._require_active(job_id)
            allowed = {
                "queued": {"processing", "failed", "cancelled"},
                "processing": {"completed", "failed", "cancelled"},
            }
            same_active_status = status == job.status and status in {"queued", "processing"}
            if not same_active_status and status not in allowed.get(job.status, set()):
                raise InvalidJobTransitionError(
                    f"Cannot move a {job.status} job to {status}."
                )
            if status == "completed" and progress != 100:
                raise ValueError("A completed job must have 100 percent progress.")
            job.status = status
            job.progress = progress
            job.error_code = error_code
            if status in TERMINAL_STATUSES:
                job.prompt = None
            return self._copy(job)

    def cancel(self, job_id: str) -> EphemeralJob:
        with self._lock:
            job = self._require_active(job_id)
            if job.status in TERMINAL_STATUSES:
                raise InvalidJobTransitionError("A terminal job cannot be cancelled.")
            job.status = "cancelled"
            job.prompt = None
            job.error_code = None
            return self._copy(job)

    def cleanup_expired(self) -> int:
        now = self._clock()
        with self._lock:
            expired = [
                job_id for job_id, job in self._jobs.items()
                if job.expires_at <= now
            ]
            for job_id in expired:
                del self._jobs[job_id]
            return len(expired)

    def _require_active(self, job_id: str) -> EphemeralJob:
        job = self._jobs.get(job_id)
        if job is None or job.expires_at <= self._clock():
            self._jobs.pop(job_id, None)
            raise JobNotFoundError("Job was not found or has expired.")
        if job.status in TERMINAL_STATUSES:
            raise InvalidJobTransitionError("A terminal job cannot be changed.")
        return job

    @staticmethod
    def _copy(job: EphemeralJob) -> EphemeralJob:
        return EphemeralJob(**vars(job))
