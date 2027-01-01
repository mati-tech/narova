"""Strict zero-budget client for Agnes Video 2.5 Flash's current free promotion."""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Any

import httpx

from app.settings import Settings, settings

ALLOWED_FREE_VIDEO_MODEL = "agnes-video-2.5-flash"
AGNES_API_ROOT = "https://apihub.agnes-ai.com"
MIN_CLIP_SECONDS = 4
MAX_CLIP_SECONDS = 12


class ProviderDisabledError(RuntimeError):
    pass


class PaidOrUnknownModelError(RuntimeError):
    pass


class ProviderResponseError(RuntimeError):
    pass


class ProviderTimeoutError(TimeoutError):
    pass


@dataclass(frozen=True)
class VideoTask:
    video_id: str
    status: str
    progress: int = 0
    result_url: str | None = None


def normalize_clip_duration(seconds: float) -> str:
    """Validate a Flash clip duration and return the API's string value."""
    if not MIN_CLIP_SECONDS <= seconds <= MAX_CLIP_SECONDS:
        raise ValueError(
            f"An Agnes Flash clip must be between {MIN_CLIP_SECONDS} and "
            f"{MAX_CLIP_SECONDS} seconds."
        )
    if not float(seconds).is_integer():
        raise ValueError("Agnes Flash clip duration must be a whole number of seconds.")
    return str(int(seconds))


class AgnesVideoProvider:
    def __init__(self, config: Settings = settings) -> None:
        self.config = config

    def assert_zero_cost_enabled(self) -> None:
        if self.config.video_provider.lower() != "agnes":
            raise ProviderDisabledError("Video generation is disabled.")
        if not self.config.agnes_free_access_confirmed:
            raise ProviderDisabledError(
                "Agnes free-promotion access is not explicitly enabled."
            )
        if self.config.agnes_video_model != ALLOWED_FREE_VIDEO_MODEL:
            raise PaidOrUnknownModelError(
                "Only the allowlisted Agnes Video 2.5 Flash model is permitted."
            )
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
        self,
        prompt: str,
        duration_seconds: float = 5,
        aspect_ratio: str = "16:9",
    ) -> VideoTask:
        """Submit one 4–12 second 720P Flash clip; no paid fallback is permitted."""
        if not prompt.strip() or len(prompt) > 4000:
            raise ValueError("Prompt must contain 1–4000 characters.")
        if aspect_ratio not in {"16:9", "9:16", "1:1", "4:3", "3:4", "21:9"}:
            raise ValueError("Unsupported Agnes Flash aspect ratio.")

        payload = {
            "model": ALLOWED_FREE_VIDEO_MODEL,
            "prompt": prompt.strip(),
            "mode": "text",
            "seconds": normalize_clip_duration(duration_seconds),
            "size": "720P",
            "aspect_ratio": aspect_ratio,
            "n": 1,
        }
        async with httpx.AsyncClient(
            timeout=self.config.agnes_request_timeout_seconds,
            follow_redirects=False,
        ) as client:
            response = await client.post(
                f"{AGNES_API_ROOT}/v1/videos",
                headers=self._headers(),
                json=payload,
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()

        video_id = data.get("video_id")
        if not isinstance(video_id, str) or not video_id:
            raise ProviderResponseError(
                "Agnes create response did not contain video_id; task was not retried."
            )
        return VideoTask(
            video_id=video_id,
            status=str(data.get("status", "queued")).lower(),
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
                params={
                    "video_id": video_id,
                    "model_name": ALLOWED_FREE_VIDEO_MODEL,
                },
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()

        status = str(data.get("status", "unknown")).lower()
        if status in {"failed", "error", "cancelled"}:
            raise ProviderResponseError("Agnes video generation failed.")
        if status not in {"queued", "pending", "processing", "in_progress", "running", "completed"}:
            raise ProviderResponseError("Agnes returned an unknown task status.")
        result_url = data.get("url")
        if result_url is not None and not str(result_url).startswith("https://"):
            raise ProviderResponseError("Agnes returned a non-HTTPS result URL.")
        progress = int(data.get("progress") or 0)
        if not 0 <= progress <= 100:
            raise ProviderResponseError("Agnes returned invalid task progress.")
        if status == "completed" and not result_url:
            raise ProviderResponseError("Agnes completed a task without a result URL.")
        return VideoTask(
            video_id=video_id,
            status=status,
            progress=progress,
            result_url=str(result_url) if result_url else None,
        )

    async def wait_for_clip(
        self,
        video_id: str,
        *,
        timeout_seconds: float = 300,
        initial_poll_seconds: float = 2,
        max_poll_seconds: float = 10,
    ) -> VideoTask:
        """Poll one submitted task with bounded time and backoff.

        Polling is safe to repeat; create_clip is deliberately never retried
        because a network timeout after submission can be ambiguous.
        """
        if timeout_seconds <= 0 or initial_poll_seconds <= 0 or max_poll_seconds <= 0:
            raise ValueError("Polling time limits must be positive.")
        deadline = time.monotonic() + timeout_seconds
        delay = initial_poll_seconds
        transient_statuses = {429, 500, 502, 503, 504}
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ProviderTimeoutError("Agnes video task exceeded its polling time limit.")
            try:
                task = await asyncio.wait_for(self.get_clip(video_id), timeout=remaining)
            except httpx.HTTPStatusError as exc:
                if exc.response.status_code not in transient_statuses:
                    raise ProviderResponseError(
                        "Agnes task polling returned an HTTP error."
                    ) from exc
            except (httpx.TimeoutException, httpx.NetworkError, TimeoutError):
                task = None
            else:
                if task.status == "completed":
                    if not task.result_url:
                        raise ProviderResponseError("Agnes completed a task without a result URL.")
                    return task
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ProviderTimeoutError("Agnes video task exceeded its polling time limit.")
            await asyncio.sleep(min(delay, remaining))
            delay = min(delay * 1.5, max_poll_seconds)
