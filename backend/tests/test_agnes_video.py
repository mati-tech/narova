import pytest

from app.providers.agnes_video import (
    ALLOWED_FREE_VIDEO_MODEL,
    AgnesVideoProvider,
    PaidOrUnknownModelError,
    ProviderDisabledError,
    frames_for_duration,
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


def test_frame_count_obeys_provider_constraint() -> None:
    frames = frames_for_duration(5)
    assert frames <= 441
    assert (frames - 1) % 8 == 0


def test_single_clip_duration_is_bounded() -> None:
    with pytest.raises(ValueError):
        frames_for_duration(30)
