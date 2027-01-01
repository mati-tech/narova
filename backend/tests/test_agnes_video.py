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
