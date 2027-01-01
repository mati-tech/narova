"""Sequential, zero-cost-gated orchestration of storyboard video clips."""

from __future__ import annotations

import asyncio
from pathlib import Path
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from app.downloader import download_video_clip
from app.media import MAX_INPUT_BYTES, MAX_OUTPUT_BYTES, assemble_video
from app.providers.agnes_video import VideoTask
from app.storyboard import Storyboard, build_storyboard
from app.workspaces import TemporaryWorkspace


class VideoProvider(Protocol):
    def assert_zero_cost_enabled(self) -> None: ...

    async def create_clip(
        self,
        prompt: str,
        duration_seconds: float,
        aspect_ratio: str,
    ) -> VideoTask: ...

    async def wait_for_clip(self, video_id: str) -> VideoTask: ...


class VideoPipelineError(RuntimeError):
    """Raised when a scene cannot be generated safely."""


@dataclass(frozen=True)
class GeneratedScene:
    index: int
    purpose: str
    video_id: str
    result_url: str
    duration_seconds: int


@dataclass(frozen=True)
class GeneratedStoryboard:
    storyboard: Storyboard
    scenes: tuple[GeneratedScene, ...]


async def generate_storyboard_clips(
    prompt: str,
    *,
    provider: VideoProvider,
    aspect_ratio: str = "16:9",
    on_scene_complete: Callable[[int, int], None] | None = None,
) -> GeneratedStoryboard:
    """Generate three 10-second scenes sequentially, without paid retries.

    The provider's zero-cost gate is checked before the first task submission.
    A create request is never retried because a timeout can leave submission
    status ambiguous. Scenes are generated one at a time to cap concurrency.
    """
    provider.assert_zero_cost_enabled()
    storyboard = build_storyboard(prompt, aspect_ratio)
    generated: list[GeneratedScene] = []

    for scene in storyboard.scenes:
        created = await provider.create_clip(
            scene.prompt,
            duration_seconds=scene.duration_seconds,
            aspect_ratio=aspect_ratio,
        )
        if not created.video_id:
            raise VideoPipelineError("Video provider did not return a task identifier.")
        completed = await provider.wait_for_clip(created.video_id)
        if completed.status != "completed" or not completed.result_url:
            raise VideoPipelineError("Video provider did not return a completed clip.")
        generated.append(
            GeneratedScene(
                index=scene.index,
                purpose=scene.purpose,
                video_id=completed.video_id,
                result_url=completed.result_url,
                duration_seconds=scene.duration_seconds,
            )
        )
        if on_scene_complete is not None:
            on_scene_complete(scene.index, len(storyboard.scenes))

    if len(generated) != len(storyboard.scenes):
        raise VideoPipelineError("The storyboard did not produce all required clips.")
    return GeneratedStoryboard(storyboard=storyboard, scenes=tuple(generated))



@dataclass(frozen=True)
class GeneratedVideoFile:
    storyboard: Storyboard
    scenes: tuple[GeneratedScene, ...]
    output_path: Path


async def generate_video_file(
    prompt: str,
    *,
    provider: VideoProvider,
    workspace: TemporaryWorkspace,
    aspect_ratio: str = "16:9",
    on_scene_complete: Callable[[int, int], None] | None = None,
) -> GeneratedVideoFile:
    """Generate, download and assemble a 30-second MP4 in one job workspace.

    On failure or cancellation, all Narova-controlled job files are removed.
    On success, the caller owns the workspace and must delete it after delivery
    or when the short download TTL expires.
    """
    try:
        generated = await generate_storyboard_clips(
            prompt,
            provider=provider,
            aspect_ratio=aspect_ratio,
            on_scene_complete=on_scene_complete,
        )
        clip_paths: list[Path] = []
        for scene in generated.scenes:
            destination = workspace.child(f"scene-{scene.index:02d}.mp4")
            clip_paths.append(
                await download_video_clip(
                    scene.result_url,
                    destination,
                    workspace.path,
                )
            )
        workspace.enforce_size_limit(MAX_INPUT_BYTES)
        output_path = workspace.child("final.mp4")
        assembly_task = asyncio.create_task(
            asyncio.to_thread(
                assemble_video,
                clip_paths,
                output_path,
                workspace.path,
                aspect_ratio,
            )
        )
        try:
            assembled_path = await asyncio.shield(assembly_task)
        except asyncio.CancelledError:
            try:
                await asyncio.shield(assembly_task)
            except Exception:
                pass
            raise
        workspace.enforce_size_limit(MAX_INPUT_BYTES + MAX_OUTPUT_BYTES)
        return GeneratedVideoFile(
            storyboard=generated.storyboard,
            scenes=generated.scenes,
            output_path=assembled_path,
        )
    except BaseException:
        workspace.cleanup()
        raise
