import asyncio
from pathlib import Path

import httpx
import pytest

from app.artifacts import EphemeralArtifactStore
from app.executor import JobExecutor, JobQueueFullError
from app.jobs import EphemeralJobStore
from app.pipeline import GeneratedScene, GeneratedVideoFile
from app.providers.agnes_video import ProviderDisabledError
from app.storyboard import build_storyboard
from app.workspaces import TemporaryWorkspace


class FakeProvider:
    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self.calls = 0

    def assert_zero_cost_enabled(self) -> None:
        if not self.enabled:
            raise ProviderDisabledError("Free access is not confirmed.")


def completed_result(workspace: TemporaryWorkspace) -> GeneratedVideoFile:
    output = workspace.child("final.mp4")
    output.write_bytes(b"finished-video")
    plan = build_storyboard("A cinematic scene")
    scenes = tuple(
        GeneratedScene(
            index,
            scene.purpose,
            f"v{index}",
            f"https://cdn.example/{index}.mp4",
            10,
        )
        for index, scene in enumerate(plan.scenes, start=1)
    )
    return GeneratedVideoFile(plan, scenes, output)


def test_executor_completes_job_and_publishes_artifact(tmp_path: Path) -> None:
    store = EphemeralJobStore()
    artifacts = EphemeralArtifactStore()
    provider = FakeProvider()

    async def pipeline(prompt, *, provider, workspace, aspect_ratio, on_scene_complete):
        for index in range(1, 4):
            on_scene_complete(index, 3)
        return completed_result(workspace)

    executor = JobExecutor(
        store,
        artifacts,
        provider,
        workspace_root=tmp_path,
        pipeline=pipeline,
    )

    async def run():
        job = await executor.submit("A cinematic scene", aspect_ratio="9:16")
        for _ in range(100):
            current = store.get(job.job_id)
            if current.status in {"completed", "failed"}:
                return job.job_id, current
            await asyncio.sleep(0.01)
        raise AssertionError("Executor did not finish in time.")

    job_id, result = asyncio.run(run())
    assert result.status == "completed"
    assert result.progress == 100
    assert result.prompt is None
    artifact = artifacts.get(job_id)
    assert artifact.path.read_bytes() == b"finished-video"
    artifacts.cleanup_all()


def test_executor_fails_closed_before_creating_a_job(tmp_path: Path) -> None:
    store = EphemeralJobStore()
    artifacts = EphemeralArtifactStore()
    executor = JobExecutor(
        store,
        artifacts,
        FakeProvider(enabled=False),
        workspace_root=tmp_path,
    )
    with pytest.raises(ProviderDisabledError):
        asyncio.run(executor.submit("A cinematic scene"))
    assert store._jobs == {}


def test_executor_rejects_queue_overflow(tmp_path: Path) -> None:
    store = EphemeralJobStore()
    artifacts = EphemeralArtifactStore()
    provider = FakeProvider()
    started = asyncio.Event()
    async def waiting_pipeline(prompt, *, provider, workspace, aspect_ratio, on_scene_complete):
        started.set()
        await asyncio.Event().wait()
        return completed_result(workspace)

    executor = JobExecutor(
        store,
        artifacts,
        provider,
        workspace_root=tmp_path,
        max_concurrent_jobs=1,
        max_pending_jobs=0,
        pipeline=waiting_pipeline,
    )

    async def run():
        first = await executor.submit("First video")
        await started.wait()
        with pytest.raises(JobQueueFullError):
            await executor.submit("Second video")
        await executor.cancel(first.job_id)
        return store.get(first.job_id)

    result = asyncio.run(run())
    assert result.status == "cancelled"
    assert result.prompt is None


def test_executor_timeout_marks_job_failed_and_cleans_workspace(tmp_path: Path) -> None:
    store = EphemeralJobStore()
    artifacts = EphemeralArtifactStore()

    async def waiting_pipeline(prompt, *, provider, workspace, aspect_ratio, on_scene_complete):
        workspace.child("temporary.mp4").write_bytes(b"partial")
        await asyncio.sleep(1)
        return completed_result(workspace)

    executor = JobExecutor(
        store,
        artifacts,
        FakeProvider(),
        workspace_root=tmp_path,
        timeout_seconds=0.01,
        pipeline=waiting_pipeline,
    )

    async def run():
        job = await executor.submit("A cinematic scene")
        for _ in range(100):
            current = store.get(job.job_id)
            if current.status == "failed":
                return job.job_id, current
            await asyncio.sleep(0.01)
        raise AssertionError("Executor did not time out.")

    job_id, result = asyncio.run(run())
    assert result.status == "failed"
    assert result.error_code == "generation_timeout"
    assert result.prompt is None
    assert not list((tmp_path / "narova").glob(f"job-{job_id}-*"))


def test_executor_failure_clears_prompt_and_workspace(tmp_path: Path) -> None:
    store = EphemeralJobStore()
    artifacts = EphemeralArtifactStore()

    async def failed_pipeline(prompt, *, provider, workspace, aspect_ratio, on_scene_complete):
        workspace.child("partial.mp4").write_bytes(b"partial")
        raise RuntimeError("sensitive provider error must not be stored")

    executor = JobExecutor(
        store,
        artifacts,
        FakeProvider(),
        workspace_root=tmp_path,
        pipeline=failed_pipeline,
    )

    async def run():
        job = await executor.submit("A cinematic scene")
        for _ in range(100):
            current = store.get(job.job_id)
            if current.status == "failed":
                return job.job_id, current
            await asyncio.sleep(0.01)
        raise AssertionError("Executor did not fail.")

    job_id, result = asyncio.run(run())
    assert result.status == "failed"
    assert result.error_code == "generation_failed"
    assert result.prompt is None
    assert not list((tmp_path / "narova").glob(f"job-{job_id}-*"))



@pytest.mark.parametrize(
    ("status_code", "expected"),
    [
        (400, "provider_request_rejected"),
        (401, "provider_authentication_failed"),
        (402, "provider_insufficient_quota"),
        (404, "provider_model_or_endpoint_not_found"),
        (429, "provider_rate_limited"),
        (503, "provider_temporarily_unavailable"),
    ],
)
def test_executor_classifies_provider_http_failures(
    status_code: int,
    expected: str,
) -> None:
    request = httpx.Request("POST", "https://provider.example/v1/videos")
    response = httpx.Response(status_code, request=request)
    error = httpx.HTTPStatusError(
        "provider error body must not be persisted",
        request=request,
        response=response,
    )
    assert JobExecutor._classify_failure(error) == expected
