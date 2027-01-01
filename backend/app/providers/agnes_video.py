"""Strict, zero-budget-gated client for Agnes AI's legacy video API."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from app.settings import Settings, settings

ALLOWED_FREE_VIDEO_MODEL = "agnes-video-v2.0"
AGNES_API_ROOT = "https://apihub.agnes-ai.com"


class ProviderDisabledError(RuntimeError):
    pass


class PaidOrUnknownModelError(RuntimeError):
    pass


class ProviderResponseError(RuntimeError):
    pass


@dataclass(frozen=True)
class VideoTask:
    video_id: str
    status: str
    progress: int = 0
    result_url: str | None = None


def frames_for_duration(seconds: float, fps: int = 24) -> int:
    """Return a frame count accepted by Agnes v2.0 (8n+1, <=441)."""
    if seconds <= 0 or seconds > 17.0:
        raise ValueError("A single Agnes v2.0 clip must be between 0 and 17 seconds.")
    target = round(seconds * fps)
    candidates = [8 * n + 1 for n in range(1, 56)]
    frames = min(candidates, key=lambda count: abs(count - target))
    if frames > 441:
        raise ValueError("Requested clip exceeds the provider frame limit.")
    return frames


class AgnesVideoProvider:
    def __init__(self, config: Settings = settings) -> None:
        self.config = config

    def assert_zero_cost_enabled(self) -> None:
        if self.config.video_provider.lower() != "agnes":
            raise ProviderDisabledError("Video generation is disabled.")
        if not self.config.agnes_free_access_confirmed:
            raise ProviderDisabledError("Agnes free access is not verified for this account.")
        if self.config.agnes_video_model != ALLOWED_FREE_VIDEO_MODEL:
            raise PaidOrUnknownModelError("Only the allowlisted free video model is permitted.")
        if not self.config.agnes_api_key.strip():
            raise ProviderDisabledError("AGNES_API_KEY is not configured.")
        if self.config.agnes_base_url.rstrip("/") != AGNES_API_ROOT:
            raise ProviderDisabledError("Unverified Agnes API host; refusing the request.")

    def _headers(self) -> dict[str, str]:
        self.assert_zero_cost_enabled()
        return {
            "Authorization": f"Bearer {self.config.agnes_api_key.strip()}",
            "Content-Type": "application/json",
        }

    async def create_clip(
        self, prompt: str, duration_seconds: float = 5.0,
        width: int = 1152, height: int = 768,
    ) -> VideoTask:
        """Submit one clip; 30-second composition is a later milestone."""
        if not prompt.strip() or len(prompt) > 4000:
            raise ValueError("Prompt must contain 1–4000 characters.")
        payload = {
            "model": ALLOWED_FREE_VIDEO_MODEL,
            "prompt": prompt.strip(),
            "width": width,
            "height": height,
            "num_frames": frames_for_duration(duration_seconds),
            "frame_rate": 24,
        }
        async with httpx.AsyncClient(
            timeout=self.config.agnes_request_timeout_seconds,
            follow_redirects=False,
        ) as client:
            response = await client.post(
                f"{AGNES_API_ROOT}/v1/videos", headers=self._headers(), json=payload
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()
        video_id = data.get("video_id")
        if not isinstance(video_id, str) or not video_id:
            raise ProviderResponseError("Agnes response did not contain video_id.")
        return VideoTask(
            video_id=video_id, status=str(data.get("status", "queued")),
            progress=int(data.get("progress") or 0),
        )

    async def get_clip(self, video_id: str) -> VideoTask:
        if not video_id or len(video_id) > 200:
            raise ValueError("Invalid video identifier.")
        async with httpx.AsyncClient(
            timeout=self.config.agnes_request_timeout_seconds,
            follow_redirects=False,
        ) as client:
            response = await client.get(
                f"{AGNES_API_ROOT}/agnesapi",
                headers=self._headers(),
                params={"video_id": video_id, "model_name": ALLOWED_FREE_VIDEO_MODEL},
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()
        status = str(data.get("status", "unknown")).lower()
        if status in {"failed", "error", "cancelled"}:
            raise ProviderResponseError("Agnes video generation failed.")
        result_url = data.get("url")
        if result_url is not None and not str(result_url).startswith("https://"):
            raise ProviderResponseError("Agnes returned a non-HTTPS result URL.")
        return VideoTask(
            video_id=video_id, status=status, progress=int(data.get("progress") or 0),
            result_url=str(result_url) if result_url else None,
        )
