"""Safe FFmpeg assembly for short generated clips."""

from __future__ import annotations

import json
import math
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_CLIPS = 10
MAX_INPUT_BYTES = 200 * 1024 * 1024
MAX_OUTPUT_BYTES = 250 * 1024 * 1024
OUTPUT_SECONDS = 30
OUTPUT_DIMENSIONS = {"16:9": (1280, 720), "9:16": (720, 1280), "1:1": (720, 720)}
PROBE_TIMEOUT_SECONDS = 20
ASSEMBLY_TIMEOUT_SECONDS = 180


class MediaToolError(RuntimeError):
    """Raised when media validation, probing or assembly fails."""


@dataclass(frozen=True)
class MediaInfo:
    duration_seconds: float
    has_video: bool
    has_audio: bool


def _run(
    command: list[str],
    timeout: int,
    *,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
        )
    except FileNotFoundError as exc:
        raise MediaToolError(
            "FFmpeg tools are not installed on this server."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise MediaToolError("Media processing exceeded its time limit.") from exc
    except subprocess.CalledProcessError as exc:
        raise MediaToolError("Media processing failed.") from exc


def probe_media(path: Path) -> MediaInfo:
    """Read duration and stream types using ffprobe without a shell."""
    if path.is_symlink() or not path.is_file():
        raise MediaToolError("A clip is missing or is not a regular file.")
    result = _run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "json",
            str(path),
        ],
        PROBE_TIMEOUT_SECONDS,
    )
    try:
        payload: dict[str, Any] = json.loads(result.stdout)
        duration = float(payload["format"]["duration"])
        streams = payload.get("streams", [])
        if not isinstance(streams, list) or not all(
            isinstance(stream, dict) for stream in streams
        ):
            raise TypeError("Invalid stream metadata.")
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise MediaToolError("FFprobe returned invalid media metadata.") from exc
    if not math.isfinite(duration) or duration <= 0:
        raise MediaToolError("A clip has an invalid duration.")
    stream_types = {item.get("codec_type") for item in streams}
    return MediaInfo(
        duration_seconds=duration,
        has_video="video" in stream_types,
        has_audio="audio" in stream_types,
    )


def _validate_clip_paths(clips: list[Path], workspace: Path) -> list[Path]:
    if not 1 <= len(clips) <= MAX_CLIPS:
        raise MediaToolError(f"A video must contain 1–{MAX_CLIPS} clips.")
    if workspace.is_symlink() or not workspace.is_dir():
        raise MediaToolError("The job workspace is not a real directory.")
    workspace_real = workspace.resolve(strict=True)
    validated: list[Path] = []
    total_bytes = 0
    for clip in clips:
        if clip.is_symlink() or not clip.is_file():
            raise MediaToolError("A clip is missing or is not a regular file.")
        resolved = clip.resolve(strict=True)
        if resolved.parent != workspace_real:
            raise MediaToolError("Clip files must be direct children of the job workspace.")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", clip.name):
            raise MediaToolError("A clip filename contains unsafe characters.")
        if clip.suffix.lower() not in {".mp4", ".mov", ".mkv", ".webm"}:
            raise MediaToolError("A clip has an unsupported file extension.")
        total_bytes += clip.stat().st_size
        validated.append(clip)
    if total_bytes > MAX_INPUT_BYTES:
        raise MediaToolError("Generated clips exceed the temporary input size limit.")
    return validated


def assemble_video(
    clips: list[Path],
    output: Path,
    workspace: Path,
    aspect_ratio: str = "16:9",
) -> Path:
    """Assemble clips into a 30-second 720p MP4, enforcing strict resource bounds.

    The caller owns workspace cleanup and must call it from a finally block.
    """
    validated = _validate_clip_paths(clips, workspace)
    if aspect_ratio not in OUTPUT_DIMENSIONS:
        raise MediaToolError("Choose 16:9, 9:16 or 1:1 aspect ratio.")
    output_width, output_height = OUTPUT_DIMENSIONS[aspect_ratio]
    if (
        output.is_symlink()
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", output.name)
        or output.parent.resolve(strict=True) != workspace.resolve(strict=True)
    ):
        raise MediaToolError("Output must be a direct child of the job workspace.")
    if output.resolve() in {clip.resolve() for clip in validated}:
        raise MediaToolError("Output must not overwrite an input clip.")
    if output.suffix.lower() != ".mp4":
        raise MediaToolError("The final output must use the MP4 extension.")

    media = [probe_media(clip) for clip in validated]
    if any(not item.has_video for item in media):
        raise MediaToolError("Every generated clip must contain a video stream.")
    if len({item.has_audio for item in media}) != 1:
        raise MediaToolError("Generated clips must have consistent audio streams.")
    total_duration = sum(item.duration_seconds for item in media)
    if total_duration < OUTPUT_SECONDS:
        raise MediaToolError("Generated clips do not provide 30 seconds of video.")

    manifest = workspace / "concat-list.txt"
    manifest.write_text(
        "".join(f"file '{clip.name}'\n" for clip in validated),
        encoding="utf-8",
    )
    command = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "concat",
        "-safe",
        "1",
        "-i",
        manifest.name,
        "-t",
        str(OUTPUT_SECONDS),
        "-map",
        "0:v:0",
        "-vf",
        (
            f"scale={output_width}:{output_height}:force_original_aspect_ratio=decrease,"
            f"pad={output_width}:{output_height}:(ow-iw)/2:(oh-ih)/2,"
            "setsar=1,fps=30,format=yuv420p"
        ),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "1",
        "-crf",
        "20",
    ]
    if media[0].has_audio:
        command.extend(["-map", "0:a:0", "-c:a", "aac", "-b:a", "128k"])
    else:
        command.append("-an")
    command.extend(["-movflags", "+faststart", output.name])
    _run(command, ASSEMBLY_TIMEOUT_SECONDS, cwd=workspace)

    if not output.is_file() or output.is_symlink():
        raise MediaToolError("FFmpeg did not create a valid output file.")
    if output.stat().st_size > MAX_OUTPUT_BYTES:
        output.unlink(missing_ok=True)
        raise MediaToolError("The final video exceeds the output size limit.")
    final_info = probe_media(output)
    if not final_info.has_video or abs(final_info.duration_seconds - OUTPUT_SECONDS) > 0.5:
        output.unlink(missing_ok=True)
        raise MediaToolError("The assembled video is not a valid 30-second video.")
    return output
