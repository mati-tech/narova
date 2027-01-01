import pytest

from app.storyboard import (
    SCENE_SECONDS,
    TOTAL_VIDEO_SECONDS,
    StoryboardError,
    build_storyboard,
)


def test_storyboard_is_exactly_30_seconds() -> None:
    plan = build_storyboard("A futuristic city at sunrise")
    assert plan.total_duration_seconds == TOTAL_VIDEO_SECONDS
    assert len(plan.scenes) == 3
    assert sum(scene.duration_seconds for scene in plan.scenes) == 30
    assert all(scene.duration_seconds == SCENE_SECONDS == 10 for scene in plan.scenes)


def test_storyboard_contains_three_distinct_story_beats() -> None:
    plan = build_storyboard("A tiny robot discovers a garden")
    assert [scene.purpose for scene in plan.scenes] == [
        "Opening / establish",
        "Action / detail",
        "Payoff / closing",
    ]


@pytest.mark.parametrize("aspect_ratio", ["16:9", "9:16", "1:1"])
def test_storyboard_supports_short_video_aspect_ratios(aspect_ratio: str) -> None:
    plan = build_storyboard("A cinematic ocean scene", aspect_ratio)
    assert plan.aspect_ratio == aspect_ratio
    assert all(f"Aspect ratio {aspect_ratio}" in scene.prompt for scene in plan.scenes)


def test_storyboard_repeats_continuity_instructions() -> None:
    plan = build_storyboard("A red vintage sports car driving in the rain")
    for scene in plan.scenes:
        assert "keep the same main subject" in scene.prompt
        assert "No titles, captions, logos" in scene.prompt


@pytest.mark.parametrize("prompt", ["", "  ", "x" * 4001])
def test_storyboard_rejects_invalid_prompts(prompt: str) -> None:
    with pytest.raises(StoryboardError):
        build_storyboard(prompt)


def test_storyboard_rejects_unsupported_aspect_ratio() -> None:
    with pytest.raises(StoryboardError):
        build_storyboard("A cinematic scene", "4:3")
