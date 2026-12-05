"""
M4ST Video Director — Unified All-in-One MCP Server & CLI
Connects any AI agent (Antigravity, Claude Code, Codex, OpenCode) to:
yt-dlp, ffmpeg/ffprobe, faster-whisper / whisperX, edge-tts, and frame verification.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    from fastmcp import FastMCP
except ImportError:  # Fallback so CLI mode works even without fastmcp installed
    FastMCP = None  # type: ignore

DEFAULT_KDENLIVE_BIN = Path(
    os.environ.get(
        "KDENLIVE_BIN",
        str(Path.home() / ".gemini/antigravity-ide/scratch/tools/kdenlive/kdenlive-26.08.3_standalone/bin"),
    )
)


def _find_bin(name: str) -> str:
    hit = shutil.which(name)
    if hit:
        return hit
    ext = ".exe" if os.name == "nt" else ""
    cand = DEFAULT_KDENLIVE_BIN / f"{name}{ext}"
    if cand.exists():
        return str(cand)
    if name == "whisperx":
        wx = Path.home() / ".gemini/antigravity-ide/scratch/mcp-servers/whisperx-env/.venv/Scripts/whisperx.exe"
        if wx.exists():
            return str(wx)
    raise FileNotFoundError(f"Required binary '{name}' not found in PATH or default M4ST tools directory.")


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
        "video": {"codec": v.get("codec_name"), "width": v.get("width"), "height": v.get("height"), "fps": v.get("r_frame_rate")} if v else None,
        "audio": {"codec": a.get("codec_name"), "sample_rate": a.get("sample_rate"), "channels": a.get("channels")} if a else None,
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
        [ffmpeg, "-i", str(p), "-af", f"silencedetect=noise={noise_db}dB:d={min_duration}", "-f", "null", "-"],
        check=False,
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


def remove_silence(media_path: str, output_path: str, noise_db: float = -35.0, min_duration: float = 0.4) -> dict[str, Any]:
    """Trim silent segments and re-encode cleanly with CPU libx264 (-preset fast)."""
    ffmpeg = _find_bin("ffmpeg")
    meta = probe_media(media_path)
    total = meta["duration_sec"]
    silences = detect_silences(media_path, noise_db=noise_db, min_duration=min_duration)
    keep: list[tuple[float, float]] = []
    cur = 0.0
    for s in silences:
        if s["start"] - cur > 0.05:
            keep.append((cur, s["start"]))
        cur = s["end"]
    if total - cur > 0.05:
        keep.append((cur, total))
    out_p = Path(output_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if not silences or not keep:
        shutil.copy2(media_path, out_p)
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
    cmd = [ffmpeg, "-y", "-i", str(Path(media_path).resolve()), "-filter_complex", ";".join(parts)]
    if has_v:
        cmd += ["-map", "[outv]", "-c:v", "libx264", "-preset", "fast", "-threads", "16"]
    if has_a:
        cmd += ["-map", "[outa]", "-c:a", "aac", "-b:a", "192k"]
    cmd.append(str(out_p))
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)
    return {"output": str(out_p), "silences_removed": len(silences), "kept_segments": len(keep), "meta": probe_media(str(out_p))}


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


def burn_subtitles(video_path: str, srt_path: str, output_path: str) -> dict[str, Any]:
    """Burn SRT subtitles into video with libx264 (-preset fast)."""
    ffmpeg = _find_bin("ffmpeg")
    out_p = Path(output_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    srt_escaped = str(Path(srt_path).expanduser().resolve()).replace("\\", "/").replace(":", "\\:")
    subprocess.run(
        [
            ffmpeg, "-y", "-i", str(Path(video_path).resolve()),
            "-vf", f"subtitles='{srt_escaped}'",
            "-c:v", "libx264", "-preset", "fast", "-threads", "16", "-c:a", "copy", str(out_p),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=300,
    )
    return {"output": str(out_p), "meta": probe_media(str(out_p))}


def transcribe_words(media_path: str, engine: str = "whisperx", model: str = "small", language: str | None = None, output_dir: str = "transcripts") -> dict[str, Any]:
    """Run word-level transcription via whisperx CLI (or faster-whisper fallback)."""
    out_dir = Path(output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    p = Path(media_path).expanduser().resolve()
    if engine == "whisperx":
        wx = _find_bin("whisperx")
        cmd = [wx, str(p), "--model", model, "--output_dir", str(out_dir), "--output_format", "all", "--compute_type", "int8"]
        if language:
            cmd += ["--language", language]
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=600)
        return {"engine": "whisperx", "output_dir": str(out_dir), "files": sorted(x.name for x in out_dir.glob(f"{p.stem}.*"))}
    raise ValueError(f"Unsupported engine '{engine}'. Use 'whisperx' or m4st-audio MCP.")


if FastMCP is not None:
    mcp = FastMCP("m4st-video-director")
    mcp.tool()(probe_media)
    mcp.tool()(download_media)
    mcp.tool()(detect_silences)
    mcp.tool()(remove_silence)
    mcp.tool()(extract_frame)
    mcp.tool()(burn_subtitles)
    mcp.tool()(transcribe_words)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        import argparse
        ap = argparse.ArgumentParser(prog="m4st-video-director")
        ap.add_argument("--cli", action="store_true")
        sub = ap.add_subparsers(dest="cmd", required=True)
        p_probe = sub.add_parser("probe"); p_probe.add_argument("path")
        p_sil = sub.add_parser("silences"); p_sil.add_argument("path")
        p_cut = sub.add_parser("cut-silence"); p_cut.add_argument("path"); p_cut.add_argument("out")
        p_frm = sub.add_parser("frame"); p_frm.add_argument("path"); p_frm.add_argument("out"); p_frm.add_argument("--t", type=float, default=0.5)
        args = ap.parse_args()
        if args.cmd == "probe":
            print(json.dumps(probe_media(args.path), indent=2))
        elif args.cmd == "silences":
            print(json.dumps(detect_silences(args.path), indent=2))
        elif args.cmd == "cut-silence":
            print(json.dumps(remove_silence(args.path, args.out), indent=2))
        elif args.cmd == "frame":
            print(json.dumps(extract_frame(args.path, args.t, args.out), indent=2))
        return
    if FastMCP is None:
        raise SystemExit("fastmcp is not installed; run with --cli or install fastmcp.")
    mcp.run()


if __name__ == "__main__":
    main()
