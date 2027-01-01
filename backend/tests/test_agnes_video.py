import pytest

from app.providers.agnes_video import (
    ALLOWED_FREE_VIDEO_MODEL,
    AgnesVideoProvider,
    PaidOrUnknownModelError,
    ProviderDisabledError,
    normalize_clip_duration,
)
from app.settings import Settings


def make_settings(**overrides: object) -> Settings:
    values: dict[str, object] = {
        "video_provider": "agnes",
        "agnes_api_key": "test-key",
        "agnes_free_access_confirmed": True,
        "agnes_video_model": ALLOWED_FREE_VIDEO_MODEL,
        "agnes_base_url": "https://apihub.agnes-ai.com",
    }
    values.update(overrides)
    return Settings(**values)


def test_provider_is_disabled_by_default() -> None:
    with pytest.raises(ProviderDisabledError):
        AgnesVideoProvider(Settings()).assert_zero_cost_enabled()


def test_free_access_must_be_explicitly_confirmed() -> None:
    provider = AgnesVideoProvider(make_settings(agnes_free_access_confirmed=False))
    with pytest.raises(ProviderDisabledError):
        provider.assert_zero_cost_enabled()


def test_paid_or_unknown_model_is_blocked() -> None:
    provider = AgnesVideoProvider(make_settings(agnes_video_model="agnes-video-2.5"))
    with pytest.raises(PaidOrUnknownModelError):
        provider.assert_zero_cost_enabled()


def test_missing_api_key_is_blocked() -> None:
    provider = AgnesVideoProvider(make_settings(agnes_api_key=""))
    with pytest.raises(ProviderDisabledError):
        provider.assert_zero_cost_enabled()


def test_only_verified_agnes_host_is_allowed() -> None:
    provider = AgnesVideoProvider(make_settings(agnes_base_url="https://example.com"))
    with pytest.raises(ProviderDisabledError):
        provider.assert_zero_cost_enabled()


@pytest.mark.parametrize("seconds", [4, 5, 8, 12])
def test_supported_clip_durations_are_normalized(seconds: int) -> None:
    assert normalize_clip_duration(seconds) == str(seconds)


@pytest.mark.parametrize("seconds", [0, 3, 13, 30, 5.5])
def test_unsupported_clip_durations_are_rejected(seconds: float) -> None:
    with pytest.raises(ValueError):
        normalize_clip_duration(seconds)


def test_wait_for_clip_polls_until_completed(monkeypatch: pytest.MonkeyPatch) -> None:
    import asyncio

    from app.providers.agnes_video import VideoTask

    provider = AgnesVideoProvider(make_settings())
    responses = iter(
        [
            VideoTask("video-1", "queued", 0),
            VideoTask("video-1", "processing", 60),
            VideoTask("video-1", "completed", 100, "https://cdn.example/video.mp4"),
        ]
    )

    async def fake_get_clip(video_id: str) -> VideoTask:
        return next(responses)

    async def no_wait(seconds: float) -> None:
        return None

    monkeypatch.setattr(provider, "get_clip", fake_get_clip)
    monkeypatch.setattr(asyncio, "sleep", no_wait)
    result = asyncio.run(
        provider.wait_for_clip("video-1", timeout_seconds=2, initial_poll_seconds=0.01)
    )
    assert result.status == "completed"
    assert result.result_url == "https://cdn.example/video.mp4"


def test_wait_for_clip_times_out(monkeypatch: pytest.MonkeyPatch) -> None:
    import asyncio

    from app.providers.agnes_video import ProviderTimeoutError

    provider = AgnesVideoProvider(make_settings())

    async def slow_get_clip(video_id: str):
        await asyncio.sleep(1)

    monkeypatch.setattr(provider, "get_clip", slow_get_clip)
    with pytest.raises(ProviderTimeoutError):
        asyncio.run(provider.wait_for_clip("video-1", timeout_seconds=0.01))


def test_get_clip_rejects_completed_task_without_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import asyncio
    import httpx

    from app.providers.agnes_video import ProviderResponseError

    provider = AgnesVideoProvider(make_settings())

    class Response:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, object]:
            return {"status": "completed", "progress": 100}

    class Client:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def get(self, *args: object, **kwargs: object):
            return Response()

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: Client())
    with pytest.raises(ProviderResponseError, match="without a result URL"):
        asyncio.run(provider.get_clip("video-1"))
