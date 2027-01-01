"""Sequential, zero-cost-gated orchestration of storyboard video clips."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from app.providers.agnes_video import VideoTask
from app.storyboard import Storyboard, build_storyboard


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
