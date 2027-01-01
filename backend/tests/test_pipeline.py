import asyncio

import pytest

from app.pipeline import VideoPipelineError, generate_storyboard_clips
from app.providers.agnes_video import ProviderDisabledError, VideoTask


class FakeProvider:
    def __init__(self) -> None:
        self.enabled = True
        self.created: list[tuple[str, float, str]] = []
        self.completed: list[str] = []

    def assert_zero_cost_enabled(self) -> None:
        if not self.enabled:
            raise ProviderDisabledError("Free access is not confirmed.")

    async def create_clip(
        self,
        prompt: str,
        duration_seconds: float,
        aspect_ratio: str,
    ) -> VideoTask:
        video_id = f"video-{len(self.created) + 1}"
        self.created.append((prompt, duration_seconds, aspect_ratio))
        return VideoTask(video_id, "queued")

    async def wait_for_clip(self, video_id: str) -> VideoTask:
        self.completed.append(video_id)
        return VideoTask(
            video_id,
            "completed",
            100,
            f"https://cdn.example/{video_id}.mp4",
        )


def test_pipeline_creates_three_clips_sequentially() -> None:
    provider = FakeProvider()
    progress: list[tuple[int, int]] = []
    result = asyncio.run(
        generate_storyboard_clips(
            "A cinematic train journey",
            provider=provider,
            aspect_ratio="9:16",
            on_scene_complete=lambda current, total: progress.append((current, total)),
        )
    )
    assert len(result.scenes) == 3
    assert [clip.duration_seconds for clip in result.scenes] == [10, 10, 10]
    assert [item[1] for item in provider.created] == [10, 10, 10]
    assert all(item[2] == "9:16" for item in provider.created)
    assert provider.completed == ["video-1", "video-2", "video-3"]
    assert progress == [(1, 3), (2, 3), (3, 3)]


def test_pipeline_checks_zero_cost_before_any_submission() -> None:
    provider = FakeProvider()
    provider.enabled = False
    with pytest.raises(ProviderDisabledError):
        asyncio.run(
            generate_storyboard_clips("A cinematic scene", provider=provider)
        )
    assert provider.created == []


def test_pipeline_stops_after_a_scene_fails() -> None:
    class FailingProvider(FakeProvider):
        async def wait_for_clip(self, video_id: str) -> VideoTask:
            if video_id == "video-2":
                raise VideoPipelineError("Simulated provider failure.")
            return await super().wait_for_clip(video_id)

    provider = FailingProvider()
    with pytest.raises(VideoPipelineError, match="Simulated provider failure"):
        asyncio.run(
            generate_storyboard_clips("A cinematic scene", provider=provider)
        )
    assert len(provider.created) == 2


def test_pipeline_rejects_incomplete_provider_result() -> None:
    class IncompleteProvider(FakeProvider):
        async def wait_for_clip(self, video_id: str) -> VideoTask:
            return VideoTask(video_id, "processing", 50)

    with pytest.raises(VideoPipelineError, match="completed clip"):
        asyncio.run(
            generate_storyboard_clips(
                "A cinematic scene", provider=IncompleteProvider()
            )
        )


def test_generate_video_file_downloads_and_assembles(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import app.pipeline as pipeline_module
    from app.workspaces import TemporaryWorkspace

    provider = FakeProvider()
    workspace = TemporaryWorkspace(root=tmp_path)
    downloaded: list[str] = []
    assembled: list[str] = []

    async def fake_download(url: str, destination: Path, workspace_path: Path) -> Path:
        downloaded.append(url)
        destination.write_bytes(b"clip")
        return destination

    def fake_assemble(
        clips: list[Path],
        output: Path,
        workspace_path: Path,
        aspect_ratio: str,
    ) -> Path:
        assembled.append(aspect_ratio)
        output.write_bytes(b"final-video")
        return output

    monkeypatch.setattr(pipeline_module, "download_video_clip", fake_download)
    monkeypatch.setattr(pipeline_module, "assemble_video", fake_assemble)
    result = asyncio.run(
        pipeline_module.generate_video_file(
            "A cinematic train journey",
            provider=provider,
            workspace=workspace,
            aspect_ratio="9:16",
        )
    )
    assert result.output_path.read_bytes() == b"final-video"
    assert len(downloaded) == 3
    assert assembled == ["9:16"]
    assert workspace.path.exists()
    workspace.cleanup()


def test_generate_video_file_cleans_workspace_after_download_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import app.pipeline as pipeline_module
    from app.workspaces import TemporaryWorkspace

    workspace = TemporaryWorkspace(root=tmp_path)

    async def failed_download(url: str, destination: Path, workspace_path: Path) -> Path:
        raise RuntimeError("download failed")

    monkeypatch.setattr(pipeline_module, "download_video_clip", failed_download)
    with pytest.raises(RuntimeError, match="download failed"):
        asyncio.run(
            pipeline_module.generate_video_file(
                "A cinematic train journey",
                provider=FakeProvider(),
                workspace=workspace,
            )
        )
    assert not workspace.path.exists()
