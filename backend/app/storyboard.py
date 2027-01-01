"""Deterministic zero-cost storyboard planning for 30-second videos.

This first planner intentionally uses no external LLM. It keeps prompt planning
available without consuming credits while the video provider remains gated.
"""

from __future__ import annotations

from dataclasses import dataclass

TOTAL_VIDEO_SECONDS = 30
SCENE_COUNT = 3
SCENE_SECONDS = TOTAL_VIDEO_SECONDS // SCENE_COUNT
MAX_PROMPT_LENGTH = 4000
SUPPORTED_ASPECT_RATIOS = {"16:9", "9:16", "1:1"}


class StoryboardError(ValueError):
    """Raised when a user prompt cannot be converted into a storyboard."""


@dataclass(frozen=True)
class Scene:
    index: int
    duration_seconds: int
    purpose: str
    prompt: str


@dataclass(frozen=True)
class Storyboard:
    total_duration_seconds: int
    aspect_ratio: str
    scenes: tuple[Scene, ...]


def build_storyboard(prompt: str, aspect_ratio: str = "16:9") -> Storyboard:
    """Create three coherent 10-second scenes without calling a paid LLM."""
    cleaned = prompt.strip()
    if not cleaned or len(cleaned) > MAX_PROMPT_LENGTH:
        raise StoryboardError(
            f"Prompt must contain 1–{MAX_PROMPT_LENGTH} characters."
        )
    if aspect_ratio not in SUPPORTED_ASPECT_RATIOS:
        raise StoryboardError("Choose 16:9, 9:16 or 1:1 aspect ratio.")

    continuity = (
        "Visual continuity is essential: keep the same main subject, identity, "
        "appearance, clothing, environment, lighting direction, color palette "
        "and cinematic style throughout all scenes. Natural realistic motion, "
        "coherent physics, detailed composition. No titles, captions, logos, "
        "watermarks or readable text."
    )
    shot_directions = (
        (
            "Opening / establish",
            "Create an elegant establishing shot that clearly introduces the "
            "main subject and setting. Use a deliberate wide composition and "
            "a slow, controlled camera move. Establish the mood and visual world.",
        ),
        (
            "Action / detail",
            "Continue the same moment and visual world. Show the central action "
            "or most interesting detail with a closer composition and purposeful "
            "camera movement. Preserve the subject's exact appearance.",
        ),
        (
            "Payoff / closing",
            "Resolve the visual idea with a memorable hero composition. Let the "
            "main action reach a clear visual payoff, then finish with a stable "
            "cinematic ending suitable for a short-form video.",
        ),
    )
    scenes = tuple(
        Scene(
            index=index,
            duration_seconds=SCENE_SECONDS,
            purpose=purpose,
            prompt=(
                f"Create scene {index} of 3 for a 30-second video. "
                f"Aspect ratio {aspect_ratio}. Core idea: {cleaned}\n\n"
                f"Shot direction: {direction}\n\n{continuity}"
            ),
        )
        for index, (purpose, direction) in enumerate(shot_directions, start=1)
    )
    return Storyboard(
        total_duration_seconds=TOTAL_VIDEO_SECONDS,
        aspect_ratio=aspect_ratio,
        scenes=scenes,
    )
