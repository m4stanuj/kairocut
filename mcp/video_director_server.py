"""
KairoCut (M4ST Video Director) — Unified All-in-One MCP Server & CLI
Connects any AI agent (Antigravity, Claude Code, Codex, OpenCode) to:
yt-dlp, ffmpeg/ffprobe, whisperX, beat/silence detection, 9:16 portrait reframe,
loudness normalization, editorial SFX mixing, stock B-roll, snapshot-first
contact sheets, Instagram 9:16 safe zones, Gemini media, OpenMontage, and Remotion.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

try:
    from fastmcp import FastMCP
except ImportError:
    FastMCP = None  # type: ignore

# Instagram Reels / YouTube Shorts safe margins on 1080x1920 vertical canvas
REEL_SAFE_ZONE = {"width": 1080, "height": 1920, "top_margin_px": 250, "bottom_margin_px": 420}


def _find_bin(name: str) -> str:
    hit = shutil.which(name)
    if hit:
        return hit
    ext = ".exe" if os.name == "nt" else ""
    env_override = os.environ.get(f"{name.upper().replace('-', '_')}_BIN", "").strip()
    if env_override and Path(env_override).exists():
        return env_override
    kdenlive_bin = os.environ.get("KDENLIVE_BIN", "").strip()
    if kdenlive_bin:
        cand = Path(kdenlive_bin) / f"{name}{ext}"
        if cand.exists():
            return str(cand)
    raise FileNotFoundError(
        f"Required binary '{name}' not found in PATH. Set {name.upper().replace('-', '_')}_BIN or KDENLIVE_BIN."
    )


def _find_optional_dir(*candidates: Path) -> Path | None:
    for c in candidates:
        if c.exists():
            return c
    return None


def _find_optional_dir(*candidates: Path) -> Path | None:
    for c in candidates:
        if c.exists():
            return c
    return None


def probe_media(media_path: str) -> dict[str, Any]:
    """Return duration, resolution, fps, video/audio codecs, and bitrate via ffprobe."""
    ffprobe = _find_bin("ffprobe")
    p = Path(media_path).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(f"Media file not found: {p}")
    out = subprocess.check_output(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(p)],
        text=True,
        timeout=30,
    )
    data = json.loads(out)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    return {
        "path": str(p),
        "duration_sec": round(float(fmt.get("duration", 0.0)), 3),
        "size_bytes": int(fmt.get("size", 0)),
        "video": (
            {
                "codec": v.get("codec_name"),
                "width": v.get("width"),
                "height": v.get("height"),
                "fps": v.get("r_frame_rate"),
            }
            if v
            else None
        ),
        "audio": (
            {"codec": a.get("codec_name"), "sample_rate": a.get("sample_rate"), "channels": a.get("channels")}
            if a
            else None
        ),
    }


def download_media(url: str, output_dir: str = "downloads", audio_only: bool = False) -> dict[str, Any]:
    """Download video or audio from URL using yt-dlp."""
    ytdlp = _find_bin("yt-dlp")
    out_dir = Path(output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    template = str(out_dir / "%(title).80s [%(id)s].%(ext)s")
    cmd = [ytdlp, "--no-playlist", "--print", "after_move:filepath", "-o", template]
    if audio_only:
        cmd += ["-x", "--audio-format", "mp3"]
    else:
        cmd += ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]
    cmd.append(url)
    res = subprocess.check_output(cmd, text=True, timeout=300, stderr=subprocess.STDOUT)
    filepath = res.strip().splitlines()[-1]
    return {"downloaded": filepath, "meta": probe_media(filepath) if Path(filepath).exists() else None}


def detect_silences(media_path: str, noise_db: float = -35.0, min_duration: float = 0.4) -> list[dict[str, float]]:
    """Detect silent intervals in media using ffmpeg silencedetect."""
    ffmpeg = _find_bin("ffmpeg")
    p = Path(media_path).expanduser().resolve()
    proc = subprocess.run(
        [
            ffmpeg,
            "-i",
            str(p),
            "-map",
            "0:a:0",
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_duration}",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
    )
    silences: list[dict[str, float]] = []
    start: float | None = None
    for line in proc.stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([0-9.]+)", line)
        m_end = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m_start:
            start = float(m_start.group(1))
        elif m_end and start is not None:
            end = float(m_end.group(1))
            silences.append({"start": start, "end": end, "duration": round(end - start, 3)})
            start = None
    return silences


def detect_beats(media_path: str, threshold_db: float = -22.0) -> dict[str, Any]:
    """Detect audio energy beats/onsets (uses librosa if available, else ffmpeg RMS onset scan)."""
    p = Path(media_path).expanduser().resolve()
    try:
        import librosa  # type: ignore

        y, sr = librosa.load(str(p), sr=None)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        times = [round(float(t), 3) for t in librosa.frames_to_time(beat_frames, sr=sr)]
        bpm = float(tempo.item() if hasattr(tempo, "item") else tempo)
        return {"engine": "librosa", "tempo_bpm": round(bpm, 1), "beat_times_sec": times[:200]}
    except (ImportError, OSError, RuntimeError, ValueError):
        ffmpeg = _find_bin("ffmpeg")
        proc = subprocess.run(
            [
                ffmpeg,
                "-i",
                str(p),
                "-map",
                "0:a:0",
                "-af",
                (
                    "aresample=16000,asetnsamples=n=320:p=0,"
                    "astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level"
                ),
                "-f",
                "null",
                "-",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
        peaks: list[float] = []
        cur_t = 0.0
        above_threshold = False
        for line in proc.stderr.splitlines():
            mt = re.search(r"pts_time:([0-9.]+)", line)
            if mt:
                cur_t = float(mt.group(1))
            mv = re.search(r"RMS_level=(-inf|-?[0-9.]+)", line)
            if mv:
                lvl = float(mv.group(1))
                if lvl > threshold_db and not above_threshold and (not peaks or cur_t - peaks[-1] >= 0.25):
                    peaks.append(round(cur_t, 3))
                above_threshold = lvl > threshold_db
        return {"engine": "ffmpeg-rms-fallback", "threshold_db": threshold_db, "beat_times_sec": peaks[:200]}


def remove_silence(
    media_path: str,
    output_path: str,
    noise_db: float = -35.0,
    min_duration: float = 0.4,
) -> dict[str, Any]:
    """Trim silent segments and re-encode cleanly with CPU libx264 (-preset fast)."""
    ffmpeg = _find_bin("ffmpeg")
    source = Path(media_path).expanduser().resolve()
    out_p = Path(output_path).expanduser().resolve()
    if source == out_p:
        raise ValueError("Choose an output path different from the input.")
    meta = probe_media(str(source))
    total = meta["duration_sec"]
    silences = detect_silences(str(source), noise_db=noise_db, min_duration=min_duration) if meta["audio"] else []
    keep: list[tuple[float, float]] = []
    cur = 0.0
    for s in silences:
        if s["start"] - cur > 0.05:
            keep.append((cur, s["start"]))
        cur = s["end"]
    if total - cur > 0.05:
        keep.append((cur, total))
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if not silences or not keep:
        shutil.copy2(source, out_p)
        return {"output": str(out_p), "silences_removed": 0, "meta": probe_media(str(out_p))}

    has_v = meta["video"] is not None
    has_a = meta["audio"] is not None
    parts = []
    concat_inputs = []
    for idx, (st, en) in enumerate(keep):
        if has_v:
            parts.append(f"[0:v]trim=start={st}:end={en},setpts=PTS-STARTPTS[v{idx}]")
            concat_inputs.append(f"[v{idx}]")
        if has_a:
            parts.append(f"[0:a]atrim=start={st}:end={en},asetpts=PTS-STARTPTS[a{idx}]")
            concat_inputs.append(f"[a{idx}]")
    v_count = 1 if has_v else 0
    a_count = 1 if has_a else 0
    out_pads = ("[outv]" if has_v else "") + ("[outa]" if has_a else "")
    parts.append(f"{''.join(concat_inputs)}concat=n={len(keep)}:v={v_count}:a={a_count}{out_pads}")
    cmd = [ffmpeg, "-y", "-i", str(source), "-filter_complex", ";".join(parts)]
    if has_v:
        cmd += ["-map", "[outv]", "-c:v", "libx264", "-preset", "fast", "-threads", "16"]
    if has_a:
        cmd += ["-map", "[outa]", "-c:a", "aac", "-b:a", "192k"]
    cmd.append(str(out_p))
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)
    return {
        "output": str(out_p),
        "silences_removed": len(silences),
        "kept_segments": len(keep),
        "meta": probe_media(str(out_p)),
    }


def normalize_loudness(
    media_path: str,
    output_path: str,
    target_lufs: float = -14.0,
    true_peak: float = -1.5,
    lra: float = 11.0,
) -> dict[str, Any]:
    """Normalize audio track to target integrated LUFS while copying video stream."""
    ffmpeg = _find_bin("ffmpeg")
    source = Path(media_path).expanduser().resolve()
    out_p = Path(output_path).expanduser().resolve()
    if source == out_p:
        raise ValueError("Choose an output path different from the input.")
    meta = probe_media(str(source))
    if meta["audio"] is None:
        raise ValueError(f"Cannot normalize loudness: '{source.name}' has no audio stream.")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    filter_expr = f"loudnorm=I={target_lufs}:TP={true_peak}:LRA={lra}"
    cmd = [ffmpeg, "-y", "-i", str(source), "-af", filter_expr]
    if meta["video"] is not None:
        cmd += ["-c:v", "copy"]
    cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out_p)]
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=240)
    return {
        "output": str(out_p),
        "target_lufs": target_lufs,
        "true_peak_db": true_peak,
        "meta": probe_media(str(out_p)),
    }


def reframe_portrait_split(
    video_path: str,
    output_path: str,
    width: int = 1080,
    height: int = 1920,
    blur_sigma: int = 24,
) -> dict[str, Any]:
    """Reframe landscape/square video into 9:16 vertical stage with ambient blurred backdrop."""
    ffmpeg = _find_bin("ffmpeg")
    source = Path(video_path).expanduser().resolve()
    out_p = Path(output_path).expanduser().resolve()
    if source == out_p:
        raise ValueError("Choose an output path different from the input.")
    meta = probe_media(str(source))
    if meta["video"] is None:
        raise ValueError(f"Cannot reframe video: '{source.name}' has no video stream.")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"split[bg][fg];"
        f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},boxblur={blur_sigma}:1[b];"
        f"[fg]scale={width}:-2:force_original_aspect_ratio=decrease[f];"
        f"[b][f]overlay=(W-w)/2:(H-h)/2"
    )
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(source),
        "-filter_complex",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-threads",
        "16",
        "-pix_fmt",
        "yuv420p",
    ]
    if meta["audio"] is not None:
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    cmd += ["-movflags", "+faststart", str(out_p)]
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)
    return {"output": str(out_p), "aspect": f"{width}x{height}", "meta": probe_media(str(out_p))}


def normalize_loudness(
    media_path: str,
    output_path: str,
    target_lufs: float = -14.0,
    true_peak: float = -1.5,
    lra: float = 11.0,
) -> dict[str, Any]:
    """Normalize audio track to target integrated LUFS while copying video stream."""
    ffmpeg = _find_bin("ffmpeg")
    source = Path(media_path).expanduser().resolve()
    out_p = Path(output_path).expanduser().resolve()
    if source == out_p:
        raise ValueError("Choose an output path different from the input.")
    meta = probe_media(str(source))
    if meta["audio"] is None:
        raise ValueError(f"Cannot normalize loudness: '{source.name}' has no audio stream.")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    filter_expr = f"loudnorm=I={target_lufs}:TP={true_peak}:LRA={lra}"
    cmd = [ffmpeg, "-y", "-i", str(source), "-af", filter_expr]
    if meta["video"] is not None:
        cmd += ["-c:v", "copy"]
    cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out_p)]
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=240)
    return {"output": str(out_p), "target_lufs": target_lufs, "true_peak_db": true_peak, "meta": probe_media(str(out_p))}


def reframe_portrait_split(
    video_path: str,
    output_path: str,
    width: int = 1080,
    height: int = 1920,
    blur_sigma: int = 24,
) -> dict[str, Any]:
    """Reframe landscape/square video into 9:16 vertical stage with ambient blurred backdrop."""
    ffmpeg = _find_bin("ffmpeg")
    source = Path(video_path).expanduser().resolve()
    out_p = Path(output_path).expanduser().resolve()
    if source == out_p:
        raise ValueError("Choose an output path different from the input.")
    meta = probe_media(str(source))
    if meta["video"] is None:
        raise ValueError(f"Cannot reframe video: '{source.name}' has no video stream.")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"split[bg][fg];"
        f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},boxblur={blur_sigma}:1[b];"
        f"[fg]scale={width}:-2:force_original_aspect_ratio=decrease[f];"
        f"[b][f]overlay=(W-w)/2:(H-h)/2"
    )
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(source),
        "-filter_complex",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-threads",
        "16",
        "-pix_fmt",
        "yuv420p",
    ]
    if meta["audio"] is not None:
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    cmd += ["-movflags", "+faststart", str(out_p)]
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)
    return {"output": str(out_p), "aspect": f"{width}x{height}", "meta": probe_media(str(out_p))}


def extract_frame(video_path: str, timestamp_sec: float = 0.5, output_image: str = "preview.png") -> dict[str, Any]:
    """Extract a single PNG frame for visual QA verification."""
    ffmpeg = _find_bin("ffmpeg")
    out_p = Path(output_image).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [ffmpeg, "-y", "-ss", str(timestamp_sec), "-i", str(Path(video_path).resolve()), "-frames:v", "1", str(out_p)],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return {"frame": str(out_p), "size_bytes": out_p.stat().st_size}


def build_contact_sheet(
    video_path: str,
    output_image: str = "contact_sheet.png",
    cols: int = 2,
    rows: int = 2,
) -> dict[str, Any]:
    """Snapshot-First QA: tile evenly spaced frames from video into one contact-sheet PNG before final render."""
    ffmpeg = _find_bin("ffmpeg")
    meta = probe_media(video_path)
    dur = max(meta["duration_sec"], 0.5)
    total_frames = max(cols * rows, 1)
    fps_expr = f"{total_frames}/{dur:.3f}"
    out_p = Path(output_image).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(Path(video_path).resolve()),
            "-vf",
            f"fps={fps_expr},scale=640:-1,tile={cols}x{rows}:padding=8:color=#0f172a",
            "-frames:v",
            "1",
            str(out_p),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    return {"contact_sheet": str(out_p), "grid": f"{cols}x{rows}", "size_bytes": out_p.stat().st_size}


def burn_subtitles(video_path: str, srt_path: str, output_path: str, safe_zone_9x16: bool = False) -> dict[str, Any]:
    """Burn SRT subtitles into video with libx264 (-preset fast); optionally enforce 9:16 safe margins."""
    ffmpeg = _find_bin("ffmpeg")
    source = Path(video_path).expanduser().resolve()
    out_p = Path(output_path).expanduser().resolve()
    if source == out_p:
        raise ValueError("Choose an output path different from the input.")
    if safe_zone_9x16:
        video = probe_media(str(source))["video"]
        if not video or video["width"] * 16 != video["height"] * 9:
            raise ValueError("Safe-zone captions require a 9:16 source video.")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    style = "Alignment=2,Fontsize=12,MarginV=66,MarginL=16,MarginR=24" if safe_zone_9x16 else "Fontsize=22,MarginV=36"
    with tempfile.TemporaryDirectory(prefix="kairocut-subs-") as temp_dir:
        shutil.copyfile(Path(srt_path).expanduser(), Path(temp_dir) / "captions.srt")
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(source),
                "-vf",
                f"subtitles=captions.srt:force_style='{style}'",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-threads",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                "-movflags",
                "+faststart",
                str(out_p),
            ],
            cwd=temp_dir,
            check=True,
            capture_output=True,
            text=True,
            timeout=300,
        )
    return {"output": str(out_p), "safe_zone_9x16": safe_zone_9x16, "meta": probe_media(str(out_p))}


def transcribe_words(
    media_path: str,
    engine: str = "whisperx",
    model: str = "small",
    language: str | None = None,
    output_dir: str = "transcripts",
) -> dict[str, Any]:
    """Run word-level transcription via whisperx CLI."""
    out_dir = Path(output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    p = Path(media_path).expanduser().resolve()
    if engine == "whisperx":
        wx = _find_bin("whisperx")
        cmd = [
            wx,
            str(p),
            "--model",
            model,
            "--output_dir",
            str(out_dir),
            "--output_format",
            "all",
            "--compute_type",
            "int8",
        ]
        if language:
            cmd += ["--language", language]
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=600)
        return {
            "engine": "whisperx",
            "output_dir": str(out_dir),
            "files": sorted(x.name for x in out_dir.glob(f"{p.stem}.*")),
        }
    raise ValueError(f"Unsupported engine '{engine}'. Use 'whisperx' or m4st-audio MCP.")


def generate_voiceover(
    text: str,
    lang: str = "hinglish",
    style: str = "default",
    backend: str = "auto",
    output_dir: str = "voiceovers",
    name: str = "voiceover",
    bgm_path: str | None = None,
) -> dict[str, Any]:
    """Generate broadcast-polished voiceover (-14 LUFS) via optional Voiceover Studio bridge."""
    env_script = os.environ.get("VOICEOVER_STUDIO_SCRIPT", "").strip()
    studio_script = _find_optional_dir(
        *( [Path(env_script)] if env_script else [] ),
        Path(__file__).resolve().parents[2] / "voiceover-studio" / "voiceover.py",
    )
    if studio_script is None:
        raise FileNotFoundError(
            "voiceover.py bridge not found. Set VOICEOVER_STUDIO_SCRIPT or place voiceover-studio/ next to this repo."
        )
    out_dir = Path(output_dir).expanduser().resolve()
    cmd = [
        sys.executable,
        str(studio_script),
        "--backend",
        backend,
        "--lang",
        lang,
        "--style",
        style,
        "--out-dir",
        str(out_dir),
        "--name",
        name,
        "--text",
        text,
    ]
    if bgm_path:
        cmd.extend(["--bgm", str(Path(bgm_path).expanduser().resolve())])
    proc = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=120)
    polished = out_dir / f"{name}_polished.wav"
    return {"polished_wav": str(polished), "backend": backend, "lang": lang, "style": style, "log": proc.stdout.strip()}


def gemini_media(
    action: str,
    prompt_or_input: str,
    out_path: str,
    model: str | None = None,
    extra_args: list[str] | None = None,
) -> dict[str, Any]:
    """Run gemini-api CLI for tts, music, video, image, or transcribe."""
    if action not in {"tts", "music", "video", "image", "transcribe"}:
        raise ValueError(f"Unsupported gemini_media action: {action}")
    gemini_bin = _find_bin("gemini-api")
    out_p = Path(out_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    cmd = [gemini_bin, action]
    if action == "transcribe":
        cmd.extend(["-i", str(Path(prompt_or_input).expanduser().resolve())])
    else:
        cmd.append(prompt_or_input)
    if model:
        cmd.extend(["-m", model])
    if extra_args:
        cmd.extend(extra_args)
    cmd.extend(["--out", str(out_p)])
    proc = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)
    return {"action": action, "output": str(out_p), "stdout": proc.stdout.strip()}


def list_openmontage_pipelines() -> dict[str, Any]:
    """List available OpenMontage YAML production pipelines when installed."""
    env_dir = os.environ.get("OPENMONTAGE_PIPELINES_DIR", "").strip()
    p_dir = _find_optional_dir(
        *( [Path(env_dir)] if env_dir else [] ),
        Path(__file__).resolve().parents[2] / "repos" / "openmontage" / "pipeline_defs",
    )
    if p_dir is None:
        return {"pipelines_dir": "", "pipelines": []}
    files = sorted(f.name for f in p_dir.glob("*.y*ml"))
    return {"pipelines_dir": str(p_dir), "pipelines": files}


def render_remotion_composition(
    project_dir: str,
    composition_id: str,
    out_path: str,
    props_json: str | None = None,
) -> dict[str, Any]:
    """Render a Remotion composition to MP4/MOV via npx remotion render."""
    npx_bin = _find_bin("npx")
    proj = Path(project_dir).expanduser().resolve()
    if not proj.exists():
        raise FileNotFoundError(f"Remotion project directory not found: {proj}")
    out_p = Path(out_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    cmd = [npx_bin, "remotion", "render", composition_id, str(out_p)]
    if props_json:
        cmd.extend(["--props", props_json])
    proc = subprocess.run(cmd, cwd=str(proj), check=True, capture_output=True, text=True, timeout=600)
    return {"composition": composition_id, "output": str(out_p), "stdout": proc.stdout.strip()}


def fetch_broll(
    query: str,
    output_dir: str = "broll",
    source: str = "auto",
    media_type: str = "image",
    limit: int = 4,
) -> dict[str, Any]:
    """Fetch archival/stock B-roll from Wikimedia Commons (zero-key) or Pexels."""
    import importlib.util

    fetcher_path = Path(__file__).resolve().parent / "broll_fetcher.py"
    spec = importlib.util.spec_from_file_location("broll_fetcher", fetcher_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load broll_fetcher from {fetcher_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assets = mod.fetch_broll_assets(
        query=query,
        out_dir=Path(output_dir).expanduser().resolve(),
        source=source,
        media_type=media_type,
        limit=limit,
    )
    return {"query": query, "count": len(assets), "assets": assets}


def list_sfx_pack() -> dict[str, Any]:
    """List bundled 48 kHz editorial SFX WAVs (whoosh, pop, click, riser, impact)."""
    sfx_dir = Path(__file__).resolve().parents[1] / "assets" / "sfx"
    files = sorted(str(p) for p in sfx_dir.glob("*.wav")) if sfx_dir.exists() else []
    return {"sfx_dir": str(sfx_dir), "files": files}


def mix_sfx(
    audio_path: str,
    sfx_events: list[dict[str, Any]],
    out_path: str,
) -> dict[str, Any]:
    """Overlay SFX events onto a voice/audio track at millisecond timestamps."""
    ffmpeg = _find_bin("ffmpeg")
    base_p = Path(audio_path).expanduser().resolve()
    out_p = Path(out_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    sfx_dir = Path(__file__).resolve().parents[1] / "assets" / "sfx"

    if not sfx_events:
        shutil.copy2(base_p, out_p)
        return {"output": str(out_p), "events_mixed": 0}

    inputs = ["-i", str(base_p)]
    filters: list[str] = []
    mix_labels = ["[0:a]"]
    for idx, ev in enumerate(sfx_events, 1):
        raw_sfx = str(ev["sfx"])
        cand = Path(raw_sfx)
        if not cand.exists():
            cand = sfx_dir / (raw_sfx if raw_sfx.endswith(".wav") else f"{raw_sfx}.wav")
        if not cand.exists():
            raise FileNotFoundError(f"SFX not found: {raw_sfx}")
        inputs.extend(["-i", str(cand)])
        delay_ms = max(0, int(ev.get("ms", 0)))
        gain_db = float(ev.get("gain_db", -6.0))
        lbl = f"[s{idx}]"
        filters.append(f"[{idx}:a]volume={gain_db}dB,adelay={delay_ms}|{delay_ms}{lbl}")
        mix_labels.append(lbl)

    amix_expr = f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0[out]"
    filter_complex = ";".join(filters) + f";{amix_expr}"
    subprocess.run(
        [ffmpeg, "-y", *inputs, "-filter_complex", filter_complex, "-map", "[out]", "-ar", "48000", str(out_p)],
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return {"output": str(out_p), "events_mixed": len(sfx_events), "meta": probe_media(str(out_p))}


def _find_earshot() -> str:
    hit = shutil.which("earshot")
    if hit:
        return hit
    env_bin = os.environ.get("EARSHOT_BIN", "").strip()
    if env_bin and Path(env_bin).exists():
        return env_bin
    raise FileNotFoundError("earshot CLI not found in PATH or EARSHOT_BIN. Install via: pip install earshot")


def generate_sfx(prompt: str, output_path: str = "sfx_generated.wav") -> dict[str, Any]:
    """Generate a procedural CPU SFX WAV from text using Earshot (zero ML weights)."""
    earshot = _find_earshot()
    out_p = Path(output_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [earshot, "make", prompt, "-o", str(out_p)],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    if not out_p.exists() or out_p.stat().st_size == 0:
        raise RuntimeError(f"Earshot failed to write {out_p}: {res.stderr}")
    return {
        "output": str(out_p),
        "prompt": prompt,
        "size_bytes": out_p.stat().st_size,
        "summary": res.stdout.strip(),
    }


def render_3d_prop(sculta_code: str, output_path: str = "prop.png", view: str = "iso") -> dict[str, Any]:
    """Render a watertight 3D prop (.glb or studio .png) in milliseconds via Sculta WASM."""
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        raise FileNotFoundError("npx not found in PATH.")
    out_p = Path(output_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".sculta", delete=False, encoding="utf-8") as tmp:
        tmp.write(sculta_code.rstrip() + "\n")
        tmp_path = Path(tmp.name)
    try:
        flag = "--render" if out_p.suffix.lower() == ".png" else "--out"
        cmd = [npx, "-y", "sculta-3d", "eval", "--strict", "--scene", flag, str(out_p)]
        if flag == "--render":
            cmd.extend(["--view", view])
        cmd.append(str(tmp_path))
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=True)
    finally:
        tmp_path.unlink(missing_ok=True)
    if not out_p.exists() or out_p.stat().st_size == 0:
        raise RuntimeError(f"Sculta failed to write {out_p}: {res.stderr}")
    return {
        "output": str(out_p),
        "size_bytes": out_p.stat().st_size,
        "sculta_log": res.stdout.strip(),
    }


def apply_anime_impact(
    video_path: str,
    output_path: str,
    impact_time_sec: float,
    freeze_sec: float = 0.12,
    zoom: float = 1.18,
) -> dict[str, Any]:
    """Apply anime impact frame (single-frame invert flash + punch-in zoom) at impact_time_sec."""
    ffmpeg = _find_bin("ffmpeg")
    in_p = Path(video_path).expanduser().resolve()
    out_p = Path(output_path).expanduser().resolve()
    if not in_p.exists():
        raise FileNotFoundError(f"Media file not found: {in_p}")
    out_p.parent.mkdir(parents=True, exist_ok=True)

    meta = probe_media(str(in_p))
    video = meta.get("video")
    if not video:
        raise ValueError(f"Cannot apply anime impact: '{in_p.name}' has no video stream.")
    in_w = int(video["width"])
    in_h = int(video["height"])

    flash_end = round(impact_time_sec + 0.04, 3)
    zoom_end = round(impact_time_sec + max(freeze_sec, 0.08), 3)
    z_expr = f"if(between(t,{impact_time_sec},{zoom_end}),{zoom},1)"
    vf = (
        f"negate=enable='between(t,{impact_time_sec},{flash_end})',"
        f"scale=w='iw*{z_expr}':h='ih*{z_expr}':eval=frame,"
        f"crop=w={in_w}:h={in_h}:x='(iw-{in_w})/2':y='(ih-{in_h})/2'"
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-i", str(in_p),
            "-vf", vf,
            "-c:v", "libx264", "-preset", "fast", "-threads", "16",
            "-c:a", "copy",
            str(out_p),
        ],
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    )
    return {
        "output": str(out_p),
        "impact_time_sec": impact_time_sec,
        "freeze_sec": freeze_sec,
        "zoom": zoom,
        "meta": probe_media(str(out_p)),
    }


if FastMCP is not None:
    mcp = FastMCP("kairocut")
    for fn in (
        probe_media,
        download_media,
        detect_silences,
        detect_beats,
        remove_silence,
        normalize_loudness,
        reframe_portrait_split,
        extract_frame,
        build_contact_sheet,
        burn_subtitles,
        transcribe_words,
        generate_voiceover,
        gemini_media,
        list_openmontage_pipelines,
        render_remotion_composition,
        fetch_broll,
        list_sfx_pack,
        mix_sfx,
        generate_sfx,
        render_3d_prop,
        apply_anime_impact,
    ):
        mcp.tool()(fn)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        import argparse

        ap = argparse.ArgumentParser(prog="kairocut")
        ap.add_argument("--cli", action="store_true")
        sub = ap.add_subparsers(dest="cmd", required=True)
        p_probe = sub.add_parser("probe")
        p_probe.add_argument("path")
        p_sil = sub.add_parser("silences")
        p_sil.add_argument("path")
        p_beats = sub.add_parser("beats")
        p_beats.add_argument("path")
        p_cut = sub.add_parser("cut-silence")
        p_cut.add_argument("path")
        p_cut.add_argument("out")
        p_norm = sub.add_parser("normalize-loudness")
        p_norm.add_argument("path")
        p_norm.add_argument("out")
        p_norm.add_argument("--lufs", type=float, default=-14.0)
        p_ref = sub.add_parser("reframe-9x16")
        p_ref.add_argument("path")
        p_ref.add_argument("out")
        p_frm = sub.add_parser("frame")
        p_frm.add_argument("path")
        p_frm.add_argument("out")
        p_frm.add_argument("--t", type=float, default=0.5)
        p_cs = sub.add_parser("contact-sheet")
        p_cs.add_argument("path")
        p_cs.add_argument("out")
        p_subs = sub.add_parser("burn-subtitles")
        p_subs.add_argument("path")
        p_subs.add_argument("srt")
        p_subs.add_argument("out")
        p_subs.add_argument("--safe-zone-9x16", action="store_true")
        sub.add_parser("sfx")
        p_mix = sub.add_parser("mix-sfx")
        p_mix.add_argument("path")
        p_mix.add_argument("out")
        p_mix.add_argument("--events", default="[]")
        p_gsfx = sub.add_parser("generate-sfx")
        p_gsfx.add_argument("prompt")
        p_gsfx.add_argument("out")
        p_r3d = sub.add_parser("render-3d")
        p_r3d.add_argument("code")
        p_r3d.add_argument("out")
        p_r3d.add_argument("--view", default="iso")
        p_imp = sub.add_parser("anime-impact")
        p_imp.add_argument("path")
        p_imp.add_argument("out")
        p_imp.add_argument("--t", type=float, required=True)
        p_imp.add_argument("--freeze", type=float, default=0.12)
        p_imp.add_argument("--zoom", type=float, default=1.18)

        args = ap.parse_args()
        if args.cmd == "probe":
            print(json.dumps(probe_media(args.path), indent=2))
        elif args.cmd == "silences":
            print(json.dumps(detect_silences(args.path), indent=2))
        elif args.cmd == "beats":
            print(json.dumps(detect_beats(args.path), indent=2))
        elif args.cmd == "cut-silence":
            print(json.dumps(remove_silence(args.path, args.out), indent=2))
        elif args.cmd == "normalize-loudness":
            print(json.dumps(normalize_loudness(args.path, args.out, target_lufs=args.lufs), indent=2))
        elif args.cmd == "reframe-9x16":
            print(json.dumps(reframe_portrait_split(args.path, args.out), indent=2))
        elif args.cmd == "frame":
            print(json.dumps(extract_frame(args.path, args.t, args.out), indent=2))
        elif args.cmd == "contact-sheet":
            print(json.dumps(build_contact_sheet(args.path, args.out), indent=2))
        elif args.cmd == "burn-subtitles":
            print(json.dumps(burn_subtitles(args.path, args.srt, args.out, args.safe_zone_9x16), indent=2))
        elif args.cmd == "sfx":
            print(json.dumps(list_sfx_pack(), indent=2))
        elif args.cmd == "mix-sfx":
            print(json.dumps(mix_sfx(args.path, json.loads(args.events), args.out), indent=2))
        elif args.cmd == "generate-sfx":
            print(json.dumps(generate_sfx(args.prompt, args.out), indent=2))
        elif args.cmd == "render-3d":
            print(json.dumps(render_3d_prop(args.code, args.out, view=args.view), indent=2))
        elif args.cmd == "anime-impact":
            res = apply_anime_impact(args.path, args.out, args.t, freeze_sec=args.freeze, zoom=args.zoom)
            print(json.dumps(res, indent=2))
        return
    if FastMCP is None:
        raise SystemExit("fastmcp is not installed; run with --cli or install fastmcp.")
    mcp.run()


if __name__ == "__main__":
    main()
