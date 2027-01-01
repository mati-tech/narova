"""Bounded, SSRF-aware download of generated provider clips."""

from __future__ import annotations

import asyncio
import ipaddress
import socket
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlsplit

import httpx

from app.media import MediaToolError, probe_media

MAX_CLIP_DOWNLOAD_BYTES = 60 * 1024 * 1024
DOWNLOAD_TIMEOUT_SECONDS = 90
ALLOWED_CONTENT_TYPES = {
    "video/mp4",
    "video/webm",
    "video/quicktime",
    "application/octet-stream",
    "binary/octet-stream",
}


class MediaDownloadError(RuntimeError):
    """Raised when a provider clip cannot be downloaded safely."""


def _validate_public_host(
    hostname: str,
    resolver: Callable[..., list[tuple]] = socket.getaddrinfo,
) -> None:
    try:
        records = resolver(hostname, 443, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise MediaDownloadError("The provider media host could not be resolved.") from exc
    addresses = {record[4][0] for record in records}
    if not addresses:
        raise MediaDownloadError("The provider media host has no public address.")
    for value in addresses:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise MediaDownloadError("The provider media host resolved incorrectly.") from exc
        if not address.is_global:
            raise MediaDownloadError("Private or reserved media hosts are not allowed.")


def _validate_url(url: str) -> str:
    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise MediaDownloadError("The provider returned an invalid media URL.") from exc
    if (
        parsed.scheme != "https"
        or not hostname
        or parsed.username is not None
        or parsed.password is not None
        or port not in {None, 443}
        or parsed.fragment
    ):
        raise MediaDownloadError("Only public HTTPS media URLs are allowed.")
    return hostname


async def download_video_clip(
    url: str,
    destination: Path,
    workspace: Path,
    *,
    max_bytes: int = MAX_CLIP_DOWNLOAD_BYTES,
    transport: httpx.AsyncBaseTransport | None = None,
    resolver: Callable[..., list[tuple]] = socket.getaddrinfo,
) -> Path:
    """Download one provider clip into a private workspace with strict limits."""
    if max_bytes < 1:
        raise ValueError("Download size limit must be positive.")
    if workspace.is_symlink() or not workspace.is_dir():
        raise MediaDownloadError("The job workspace is not a real directory.")
    if (
        destination.is_symlink()
        or destination.parent.resolve(strict=True) != workspace.resolve(strict=True)
        or destination.suffix.lower() not in {".mp4", ".mov", ".webm"}
    ):
        raise MediaDownloadError("Download destination must be a supported workspace file.")

    hostname = _validate_url(url)
    await asyncio.to_thread(_validate_public_host, hostname, resolver)

    created = False
    try:
        async with httpx.AsyncClient(
            timeout=DOWNLOAD_TIMEOUT_SECONDS,
            follow_redirects=False,
            trust_env=False,
            transport=transport,
        ) as client:
            async with client.stream("GET", url) as response:
                response.raise_for_status()
                content_type = response.headers.get("content-type", "").split(";")[0].lower()
                if content_type not in ALLOWED_CONTENT_TYPES:
                    raise MediaDownloadError("Provider returned an unsupported media type.")
                content_length = response.headers.get("content-length")
                if content_length is not None:
                    try:
                        declared_size = int(content_length)
                    except ValueError as exc:
                        raise MediaDownloadError(
                            "Provider returned invalid content length."
                        ) from exc
                    if declared_size < 1 or declared_size > max_bytes:
                        raise MediaDownloadError("Provider clip exceeds the download size limit.")

                downloaded = 0
                with destination.open("xb") as file:
                    created = True
                    async for chunk in response.aiter_bytes(64 * 1024):
                        downloaded += len(chunk)
                        if downloaded > max_bytes:
                            raise MediaDownloadError(
                                "Provider clip exceeds the download size limit."
                            )
                        file.write(chunk)
    except asyncio.CancelledError:
        if created:
            destination.unlink(missing_ok=True)
        raise
    except MediaDownloadError:
        if created:
            destination.unlink(missing_ok=True)
        raise
    except (httpx.HTTPError, OSError) as exc:
        if created:
            destination.unlink(missing_ok=True)
        raise MediaDownloadError("Provider clip download failed.") from exc

    if downloaded == 0:
        destination.unlink(missing_ok=True)
        raise MediaDownloadError("Provider returned an empty media file.")
    try:
        info = probe_media(destination)
    except MediaToolError as exc:
        destination.unlink(missing_ok=True)
        raise MediaDownloadError("Downloaded provider clip is not valid video.") from exc
    if not info.has_video or not 4 <= info.duration_seconds <= 12:
        destination.unlink(missing_ok=True)
        raise MediaDownloadError("Downloaded clip has an unsupported duration or no video stream.")
    return destination
