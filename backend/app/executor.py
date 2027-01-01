"""Bounded in-process job execution for the Render free web service."""

from __future__ import annotations

import asyncio
import logging

import httpx
from collections.abc import Callable
from pathlib import Path
from typing import Any

from app.artifacts import EphemeralArtifactStore
from app.jobs import (
    EphemeralJob,
    EphemeralJobStore,
    InvalidJobTransitionError,
    JobNotFoundError,
)
from app.pipeline import GeneratedVideoFile, VideoProvider, generate_video_file
from app.workspaces import TemporaryWorkspace

DEFAULT_EXECUTION_TIMEOUT_SECONDS = 25 * 60
DEFAULT_MAX_CONCURRENT_JOBS = 1
DEFAULT_MAX_PENDING_JOBS = 1
logger = logging.getLogger(__name__)


class JobQueueFullError(RuntimeError):
    """Raised when the bounded in-memory execution queue is full."""


PipelineCallable = Callable[..., Any]


class JobExecutor:
    """Runs at most one video job and holds at most one job in the queue.

    The queue and task registry are process-local. A Render restart interrupts
    work; startup cleanup removes orphaned workspaces instead of pretending
    that jobs survived.
    """

    def __init__(
        self,
        job_store: EphemeralJobStore,
        artifact_store: EphemeralArtifactStore,
        provider: VideoProvider,
        *,
        workspace_root: str | Path | None = None,
        max_concurrent_jobs: int = DEFAULT_MAX_CONCURRENT_JOBS,
        max_pending_jobs: int = DEFAULT_MAX_PENDING_JOBS,
        timeout_seconds: float = DEFAULT_EXECUTION_TIMEOUT_SECONDS,
        pipeline: PipelineCallable = generate_video_file,
    ) -> None:
        if max_concurrent_jobs < 1 or max_pending_jobs < 0 or timeout_seconds <= 0:
            raise ValueError("Executor limits must be positive.")
        self.job_store = job_store
        self.artifact_store = artifact_store
        self.provider = provider
        self.workspace_root = workspace_root
        self.max_concurrent_jobs = max_concurrent_jobs
        self.max_pending_jobs = max_pending_jobs
        self.timeout_seconds = timeout_seconds
        self.pipeline = pipeline
        self._semaphore = asyncio.Semaphore(max_concurrent_jobs)
        self._lock = asyncio.Lock()
        self._tasks: dict[str, asyncio.Task[None]] = {}

    @property
    def active_task_count(self) -> int:
        return sum(not task.done() for task in self._tasks.values())

    def has_task(self, job_id: str) -> bool:
        task = self._tasks.get(job_id)
        return task is not None and not task.done()

    async def submit(
        self,
        prompt: str,
        *,
        aspect_ratio: str = "16:9",
    ) -> EphemeralJob:
        """Reserve a bounded queue slot before creating the ephemeral job."""
        self.provider.assert_zero_cost_enabled()
        if aspect_ratio not in {"16:9", "9:16", "1:1"}:
            raise ValueError("Choose 16:9, 9:16 or 1:1 aspect ratio.")
        async with self._lock:
            self._tasks = {
                job_id: task
                for job_id, task in self._tasks.items()
                if not task.done()
            }
            capacity = self.max_concurrent_jobs + self.max_pending_jobs
            if len(self._tasks) >= capacity:
                raise JobQueueFullError("Narova is busy. Please try again shortly.")
            job = self.job_store.create(prompt)
            task = asyncio.create_task(
                self._run(job.job_id, job.prompt or "", aspect_ratio)
            )
            self._tasks[job.job_id] = task
            task.add_done_callback(
                lambda completed, job_id=job.job_id: self._tasks.pop(job_id, None)
            )
            return job

    async def cancel(self, job_id: str) -> EphemeralJob:
        """Cancel active work and wait for temporary workspace cleanup."""
        job = self.job_store.get(job_id)
        if job.status in {"completed", "failed", "cancelled"}:
            raise InvalidJobTransitionError("A terminal job cannot be cancelled.")
        task = self._tasks.get(job_id)
        if task is not None and not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        self.artifact_store.cleanup(job_id)
        return self.job_store.cancel(job_id)

    async def shutdown(self) -> None:
        """Stop all in-process jobs and remove every temporary artifact."""
        tasks = list(self._tasks.items())
        for _, task in tasks:
            if not task.done():
                task.cancel()
        if tasks:
            await asyncio.gather(
                *(task for _, task in tasks),
                return_exceptions=True,
            )
        for job_id, _ in tasks:
            try:
                job = self.job_store.get(job_id)
                if job.status in {"queued", "processing"}:
                    self.job_store.cancel(job_id)
            except JobNotFoundError:
                pass
        self._tasks.clear()
        self.artifact_store.cleanup_all()

    async def _run(
        self,
        job_id: str,
        prompt: str,
        aspect_ratio: str,
    ) -> None:
        workspace: TemporaryWorkspace | None = None
        try:
            async with self._semaphore:
                job = self.job_store.get(job_id)
                if job.status != "queued":
                    return
                self.job_store.update(
                    job_id,
                    status="processing",
                    progress=1,
                )
                workspace = TemporaryWorkspace(
                    root=self.workspace_root,
                    job_id=job_id,
                )

                def on_scene_complete(current: int, total: int) -> None:
                    try:
                        current_job = self.job_store.get(job_id)
                        if current_job.status == "processing":
                            progress = min(85, 10 + int(current / total * 75))
                            self.job_store.update(
                                job_id,
                                status="processing",
                                progress=progress,
                            )
                    except (JobNotFoundError, InvalidJobTransitionError):
                        return

                generated: GeneratedVideoFile = await asyncio.wait_for(
                    self.pipeline(
                        prompt,
                        provider=self.provider,
                        workspace=workspace,
                        aspect_ratio=aspect_ratio,
                        on_scene_complete=on_scene_complete,
                    ),
                    timeout=self.timeout_seconds,
                )
                self.job_store.update(
                    job_id,
                    status="processing",
                    progress=95,
                )
                self.artifact_store.publish(
                    job_id,
                    workspace,
                    generated.output_path,
                )
                workspace = None
                self.job_store.update(
                    job_id,
                    status="completed",
                    progress=100,
                )
        except asyncio.CancelledError:
            if workspace is not None:
                workspace.cleanup()
            raise
        except TimeoutError:
            if workspace is not None:
                workspace.cleanup()
            self._mark_failed(job_id, "generation_timeout")
        except Exception as exc:
            if workspace is not None:
                workspace.cleanup()
            self.artifact_store.cleanup(job_id)
            error_code = self._classify_failure(exc)
            if isinstance(exc, httpx.HTTPStatusError):
                logger.warning(
                    "Narova job %s failed at provider with HTTP %s",
                    job_id,
                    exc.response.status_code,
                )
            else:
                logger.warning(
                    "Narova job %s failed with %s",
                    job_id,
                    type(exc).__name__,
                )
            self._mark_failed(job_id, error_code)

    @staticmethod
    def _classify_failure(exc: Exception) -> str:
        """Expose safe, actionable error codes without storing provider bodies."""
        if isinstance(exc, httpx.HTTPStatusError):
            status_code = exc.response.status_code
            if status_code == 400:
                return "provider_request_rejected"
            if status_code == 401:
                return "provider_authentication_failed"
            if status_code == 402:
                return "provider_insufficient_quota"
            if status_code == 404:
                return "provider_model_or_endpoint_not_found"
            if status_code == 429:
                return "provider_rate_limited"
            if status_code >= 500:
                return "provider_temporarily_unavailable"
        if isinstance(exc, (httpx.TimeoutException, TimeoutError)):
            return "provider_timeout"
        return "generation_failed"

    def _mark_failed(self, job_id: str, error_code: str) -> None:
        try:
            job = self.job_store.get(job_id)
            if job.status in {"queued", "processing"}:
                self.job_store.update(
                    job_id,
                    status="failed",
                    progress=job.progress,
                    error_code=error_code,
                )
        except (JobNotFoundError, InvalidJobTransitionError):
            return
