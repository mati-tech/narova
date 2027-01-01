import json
import subprocess
from pathlib import Path

import pytest

from app import media
from app.media import MediaInfo, MediaToolError


def make_clip(workspace: Path, name: str = "clip-01.mp4") -> Path:
    path = workspace / name
    path.write_bytes(b"fake-video")
    return path


def test_rejects_clip_outside_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    outside = tmp_path / "outside.mp4"
    outside.write_bytes(b"fake")
    with pytest.raises(MediaToolError, match="direct children"):
        media._validate_clip_paths([outside], workspace)


@pytest.mark.parametrize("count", [0, 11])
def test_rejects_invalid_clip_count(tmp_path: Path, count: int) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clips = [make_clip(workspace, f"clip-{i}.mp4") for i in range(count)]
    with pytest.raises(MediaToolError, match="1–10"):
        media._validate_clip_paths(clips, workspace)


def test_rejects_unsupported_extension(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clip = make_clip(workspace, "clip.exe")
    with pytest.raises(MediaToolError, match="unsupported"):
        media._validate_clip_paths([clip], workspace)


def test_rejects_unsafe_filename(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clip = make_clip(workspace, "clip'\nfile.mp4")
    with pytest.raises(MediaToolError, match="unsafe characters"):
        media._validate_clip_paths([clip], workspace)


def test_rejects_input_size_over_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clip = make_clip(workspace)
    monkeypatch.setattr(media, "MAX_INPUT_BYTES", 2)
    with pytest.raises(MediaToolError, match="size limit"):
        media._validate_clip_paths([clip], workspace)


def test_probe_media_parses_stream_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    clip = make_clip(tmp_path)
    completed = subprocess.CompletedProcess(
        args=["ffprobe"],
        returncode=0,
        stdout=json.dumps(
            {
                "format": {"duration": "12.0"},
                "streams": [
                    {"codec_type": "video"},
                    {"codec_type": "audio"},
                ],
            }
        ),
        stderr="",
    )
    monkeypatch.setattr(media, "_run", lambda command, timeout: completed)
    assert media.probe_media(clip) == MediaInfo(12.0, True, True)


def test_probe_media_handles_missing_ffmpeg(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    clip = make_clip(tmp_path)

    def missing(
        command: list[str], timeout: int
    ) -> subprocess.CompletedProcess[str]:
        raise media.MediaToolError("FFmpeg tools are not installed on this server.")

    monkeypatch.setattr(media, "_run", missing)
    with pytest.raises(MediaToolError, match="not installed"):
        media.probe_media(clip)


def test_assembly_rejects_short_total_duration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clips = [make_clip(workspace, f"clip-{i}.mp4") for i in range(3)]
    monkeypatch.setattr(
        media, "probe_media", lambda path: MediaInfo(9.0, True, False)
    )
    with pytest.raises(MediaToolError, match="do not provide 30 seconds"):
        media.assemble_video(clips, workspace / "final.mp4", workspace)


def test_assembly_rejects_mixed_audio_streams(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clips = [make_clip(workspace, f"clip-{i}.mp4") for i in range(3)]
    results = iter(
        [
            MediaInfo(12, True, True),
            MediaInfo(12, True, False),
            MediaInfo(6, True, True),
        ]
    )
    monkeypatch.setattr(media, "probe_media", lambda path: next(results))
    with pytest.raises(MediaToolError, match="consistent audio"):
        media.assemble_video(clips, workspace / "final.mp4", workspace)


def test_assembly_builds_bounded_ffmpeg_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clips = [make_clip(workspace, f"clip-{i}.mp4") for i in range(3)]
    commands: list[list[str]] = []

    def run(
        command: list[str],
        timeout: int,
        *,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        assert cwd == workspace
        commands.append(command)
        if command[0] == "ffmpeg":
            (workspace / "final.mp4").write_bytes(b"final")
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    def probe(path: Path) -> MediaInfo:
        if path.name == "final.mp4":
            return MediaInfo(30, True, True)
        return MediaInfo(12, True, True)

    monkeypatch.setattr(media, "_run", run)
    monkeypatch.setattr(media, "probe_media", probe)
    result = media.assemble_video(clips, workspace / "final.mp4", workspace)
    assert result.name == "final.mp4"
    command = commands[0]
    assert "-t" in command
    assert command[command.index("-t") + 1] == "30"
    assert "-nostdin" in command
    assert "-c:v" in command
    assert "libx264" in command
    assert "final.mp4" in command


def test_assembly_rejects_output_outside_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clips = [make_clip(workspace)]
    with pytest.raises(MediaToolError, match="Output must be"):
        media.assemble_video(clips, tmp_path / "final.mp4", workspace)


def test_assembly_never_overwrites_an_input_clip(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clip = make_clip(workspace, "final.mp4")
    with pytest.raises(MediaToolError, match="must not overwrite"):
        media.assemble_video([clip], clip, workspace)


def test_probe_media_rejects_non_finite_duration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    clip = make_clip(tmp_path)
    completed = subprocess.CompletedProcess(
        args=["ffprobe"],
        returncode=0,
        stdout=json.dumps({"format": {"duration": "NaN"}, "streams": [{"codec_type": "video"}]}),
        stderr="",
    )
    monkeypatch.setattr(media, "_run", lambda command, timeout: completed)
    with pytest.raises(MediaToolError, match="invalid duration"):
        media.probe_media(clip)



def test_assembly_uses_vertical_dimensions_when_requested(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clips = [make_clip(workspace, f"clip-{i}.mp4") for i in range(3)]
    commands: list[list[str]] = []

    def run(
        command: list[str],
        timeout: int,
        *,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        commands.append(command)
        if command[0] == "ffmpeg":
            (workspace / "final.mp4").write_bytes(b"final")
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    def probe(path: Path) -> MediaInfo:
        return MediaInfo(30 if path.name == "final.mp4" else 10, True, False)

    monkeypatch.setattr(media, "_run", run)
    monkeypatch.setattr(media, "probe_media", probe)
    media.assemble_video(
        clips, workspace / "final.mp4", workspace, aspect_ratio="9:16"
    )
    vf = commands[0][commands[0].index("-vf") + 1]
    assert "scale=720:1280" in vf
    assert "pad=720:1280" in vf


def test_assembly_rejects_unsupported_aspect_ratio(tmp_path: Path) -> None:
    workspace = tmp_path / "job"
    workspace.mkdir()
    clip = make_clip(workspace)
    with pytest.raises(MediaToolError, match="aspect ratio"):
        media.assemble_video(
            [clip], workspace / "final.mp4", workspace, aspect_ratio="4:3"
        )
