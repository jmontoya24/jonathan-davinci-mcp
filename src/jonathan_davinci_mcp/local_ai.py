"""Local CPU helpers: transcription, vocal isolation, and background removal.

These call optional third-party libraries. They do not use API keys.
Model weights are downloaded by those libraries on first use and have their own licenses.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from jonathan_davinci_mcp.lookup import find_media_clip
from jonathan_davinci_mcp.results import fail, guard, ok


def _available(module: str) -> bool:
    return importlib.util.find_spec(module) is not None


def _ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def _stamp(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, rem = divmod(millis, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def _write_srt(path: Path, segments: list[dict[str, Any]]) -> None:
    lines = []
    for index, segment in enumerate(segments, start=1):
        lines.append(str(index))
        lines.append(f"{_stamp(segment['start'])} --> {_stamp(segment['end'])}")
        lines.append(segment["text"].strip())
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


@guard
def ai_runtime_status() -> dict:
    """Show which local AI libraries and ffmpeg are installed. No models are downloaded by this check."""
    return ok(
        faster_whisper=_available("faster_whisper"),
        demucs=_available("demucs"),
        rembg=_available("rembg"),
        pillow=_available("PIL"),
        ffmpeg=bool(_ffmpeg()),
        install_hint='pip install "jonathan-davinci-mcp[ai]"',
    )


@guard
def ai_transcribe(
    media_path: str,
    output_dir: str | None = None,
    model_size: str = "small",
    language: str | None = None,
) -> dict:
    """Transcribe an audio or video file on the CPU with faster-whisper and word timestamps.

    Writes a JSON file and an SRT file. Needs the optional ai extra. The first run downloads a Whisper model.
    """
    if not _available("faster_whisper"):
        return fail('faster-whisper is not installed. Run: pip install "jonathan-davinci-mcp[ai]"')
    source = Path(media_path).expanduser()
    if not source.exists():
        return fail(f"File not found: {source}")
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments_iter, info = model.transcribe(
        str(source),
        language=language,
        word_timestamps=True,
    )
    segments = []
    for segment in segments_iter:
        words = []
        for word in segment.words or []:
            words.append(
                {
                    "word": word.word,
                    "start": word.start,
                    "end": word.end,
                    "probability": word.probability,
                }
            )
        segments.append(
            {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text,
                "words": words,
            }
        )
    out = Path(output_dir).expanduser() if output_dir else source.parent
    out.mkdir(parents=True, exist_ok=True)
    stem = source.stem
    json_path = out / f"{stem}.transcript.json"
    srt_path = out / f"{stem}.srt"
    payload = {
        "source": str(source),
        "language": getattr(info, "language", language),
        "duration": getattr(info, "duration", None),
        "segments": segments,
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    _write_srt(srt_path, segments)
    return ok(json_path=str(json_path), srt_path=str(srt_path), segments=len(segments), language=payload["language"])


@guard
def ai_transcribe_clip(
    clip_name: str,
    folder_path: str | None = None,
    output_dir: str | None = None,
    model_size: str = "small",
    language: str | None = None,
) -> dict:
    """Transcribe the source file of a media pool clip."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    path = clip.GetClipProperty("File Path")
    if not path:
        return fail(f"Resolve did not return a file path for {clip_name!r}.")
    return ai_transcribe(str(path), output_dir, model_size, language)


@guard
def ai_isolate_vocals(media_path: str, output_dir: str | None = None, model_name: str = "htdemucs") -> dict:
    """Separate vocals from a music or mixed audio file with Demucs on the CPU.

    Writes a vocals stem. Needs the optional ai extra. Demucs model weights are not MIT;
    see THIRD_PARTY_NOTICES.md before using them commercially.
    """
    if not _available("demucs"):
        return fail('demucs is not installed. Run: pip install "jonathan-davinci-mcp[ai]"')
    source = Path(media_path).expanduser()
    if not source.exists():
        return fail(f"File not found: {source}")
    out = Path(output_dir).expanduser() if output_dir else source.parent / "jonathan-davinci-vocals"
    out.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        "-m",
        "demucs",
        "--two-stems",
        "vocals",
        "-n",
        model_name,
        "-o",
        str(out),
        str(source),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        return fail(completed.stderr.strip() or "Demucs failed.", command=command)
    vocals = list(out.rglob("vocals.wav"))
    if not vocals:
        return fail("Demucs finished but no vocals.wav was written.", output_dir=str(out))
    return ok(vocals_path=str(vocals[0]), output_dir=str(out), model=model_name)


@guard
def ai_remove_background(
    image_path: str,
    output_path: str | None = None,
    model_name: str = "u2net",
) -> dict:
    """Remove the background from an image with rembg on the CPU.

    The default model is u2net. Other rembg models have their own weight licenses.
    Video is not processed frame by frame by this tool.
    """
    if not _available("rembg") or not _available("PIL"):
        return fail('rembg and pillow are not installed. Run: pip install "jonathan-davinci-mcp[ai]"')
    source = Path(image_path).expanduser()
    if not source.exists():
        return fail(f"File not found: {source}")
    from PIL import Image
    from rembg import new_session, remove

    destination = Path(output_path).expanduser() if output_path else source.with_name(source.stem + ".cutout.png")
    destination.parent.mkdir(parents=True, exist_ok=True)
    session = new_session(model_name)
    with Image.open(source) as image:
        result = remove(image, session=session)
        result.save(destination)
    return ok(path=str(destination), model=model_name)


@guard
def ai_extract_audio(media_path: str, output_path: str | None = None) -> dict:
    """Extract a WAV file from a video or audio file with ffmpeg, if ffmpeg is installed."""
    ffmpeg = _ffmpeg()
    if not ffmpeg:
        return fail("ffmpeg is not installed or not on PATH.")
    source = Path(media_path).expanduser()
    if not source.exists():
        return fail(f"File not found: {source}")
    destination = Path(output_path).expanduser() if output_path else source.with_suffix(".wav")
    command = [ffmpeg, "-y", "-i", str(source), "-vn", "-acodec", "pcm_s16le", str(destination)]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        return fail(completed.stderr.strip() or "ffmpeg failed.")
    return ok(path=str(destination))


TOOLS = [
    ai_runtime_status,
    ai_transcribe,
    ai_transcribe_clip,
    ai_isolate_vocals,
    ai_remove_background,
    ai_extract_audio,
]
