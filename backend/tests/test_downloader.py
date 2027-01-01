import asyncio
from pathlib import Path

import httpx
import pytest

from app import downloader
from app.downloader import MediaDownloadError, download_video_clip
from app.media import MediaInfo


def public_resolver(host: str, port: int, *, type: int) -> list[tuple]:
    return [(2, 1, 6, "", ("93.184.216.34", port))]


def private_resolver(host: str, port: int, *, type: int) -> list[tuple]:
    return [(2, 1, 6, "", ("127.0.0.1", port))]


def make_transport(
    content: bytes = b"video",
    *,
    status: int = 200,
    content_type: str = "video/mp4",
    headers: dict[str, str] | None = None,
) -> httpx.MockTransport:
    response_headers = {"content-type": content_type}
    if headers:
        response_headers.update(headers)
    return httpx.MockTransport(
        lambda request: httpx.Response(
            status,
            headers=response_headers,
            content=content,
        )
    )


def test_downloads_and_validates_video_clip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    destination = workspace / "clip-01.mp4"
    monkeypatch.setattr(
        downloader,
        "probe_media",
        lambda path: MediaInfo(10, True, True),
    )
    result = asyncio.run(
        download_video_clip(
            "https://cdn.example/video.mp4",
            destination,
            workspace,
            transport=make_transport(),
            resolver=public_resolver,
        )
    )
    assert result == destination
    assert destination.read_bytes() == b"video"


def test_rejects_private_or_loopback_host(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    with pytest.raises(MediaDownloadError, match="Private or reserved"):
        asyncio.run(
            download_video_clip(
                "https://internal.example/video.mp4",
                workspace / "clip.mp4",
                workspace,
                transport=make_transport(),
                resolver=private_resolver,
            )
        )


@pytest.mark.parametrize(
    "url",
    [
        "http://cdn.example/video.mp4",
        "https://user:pass@cdn.example/video.mp4",
        "https://cdn.example:8443/video.mp4",
        "https://cdn.example/video.mp4#fragment",
    ],
)
def test_rejects_unsafe_urls(tmp_path: Path, url: str) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    with pytest.raises(MediaDownloadError):
        asyncio.run(
            download_video_clip(
                url,
                workspace / "clip.mp4",
                workspace,
                transport=make_transport(),
                resolver=public_resolver,
            )
        )


def test_rejects_oversized_content_length(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    with pytest.raises(MediaDownloadError, match="size limit"):
        asyncio.run(
            download_video_clip(
                "https://cdn.example/video.mp4",
                workspace / "clip.mp4",
                workspace,
                max_bytes=4,
                transport=make_transport(headers={"content-length": "5"}),
                resolver=public_resolver,
            )
        )
    assert not (workspace / "clip.mp4").exists()


def test_rejects_stream_larger_than_limit(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    with pytest.raises(MediaDownloadError, match="size limit"):
        asyncio.run(
            download_video_clip(
                "https://cdn.example/video.mp4",
                workspace / "clip.mp4",
                workspace,
                max_bytes=4,
                transport=make_transport(content=b"12345"),
                resolver=public_resolver,
            )
        )
    assert not (workspace / "clip.mp4").exists()


def test_rejects_non_video_content_type(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    with pytest.raises(MediaDownloadError, match="media type"):
        asyncio.run(
            download_video_clip(
                "https://cdn.example/video.mp4",
                workspace / "clip.mp4",
                workspace,
                transport=make_transport(content_type="text/html"),
                resolver=public_resolver,
            )
        )
    assert not (workspace / "clip.mp4").exists()


def test_rejects_redirects(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    with pytest.raises(MediaDownloadError):
        asyncio.run(
            download_video_clip(
                "https://cdn.example/video.mp4",
                workspace / "clip.mp4",
                workspace,
                transport=make_transport(
                    status=302,
                    headers={"location": "https://other.example/file.mp4"},
                ),
                resolver=public_resolver,
            )
        )
    assert not (workspace / "clip.mp4").exists()


def test_rejects_invalid_media_after_download(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    monkeypatch.setattr(
        downloader,
        "probe_media",
        lambda path: MediaInfo(10, False, False),
    )
    with pytest.raises(MediaDownloadError, match="not valid video"):
        asyncio.run(
            download_video_clip(
                "https://cdn.example/video.mp4",
                workspace / "clip.mp4",
                workspace,
                transport=make_transport(),
                resolver=public_resolver,
            )
        )
    assert not (workspace / "clip.mp4").exists()


def test_existing_destination_is_never_deleted(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    destination = workspace / "clip.mp4"
    destination.write_bytes(b"keep-me")
    with pytest.raises(MediaDownloadError):
        asyncio.run(
            download_video_clip(
                "https://cdn.example/video.mp4",
                destination,
                workspace,
                transport=make_transport(),
                resolver=public_resolver,
            )
        )
    assert destination.read_bytes() == b"keep-me"
