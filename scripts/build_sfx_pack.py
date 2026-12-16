"""Generate a zero-dependency 48 kHz broadcast SFX pack using FFmpeg."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


def resolve_ffmpeg() -> str:
    """Locate ffmpeg binary from PATH, FFMPEG_BIN, or KDENLIVE_BIN."""
    hit = shutil.which("ffmpeg")
    if hit:
        return hit
    env_ffmpeg = os.environ.get("FFMPEG_BIN", "").strip()
    if env_ffmpeg and Path(env_ffmpeg).exists():
        return env_ffmpeg
    kdenlive_bin = os.environ.get("KDENLIVE_BIN", "").strip()
    if kdenlive_bin:
        ext = ".exe" if os.name == "nt" else ""
        cand = Path(kdenlive_bin) / f"ffmpeg{ext}"
        if cand.exists():
            return str(cand)
    raise FileNotFoundError("ffmpeg not found in PATH. Set FFMPEG_BIN or KDENLIVE_BIN.")


def build_sfx_pack(out_dir: Path) -> list[Path]:
    """Generate 5 essential editorial SFX WAVs (48 kHz stereo)."""
    ffmpeg = resolve_ffmpeg()
    out_dir.mkdir(parents=True, exist_ok=True)

    specs: list[tuple[str, str]] = [
        (
            "whoosh.wav",
            ("anoisesrc=d=0.25:c=pink:r=48000,bandpass=f=900:w=1200,"
            "afade=t=in:ss=0:d=0.07,afade=t=out:st=0.11:d=0.14,volume=0.8"),
        ),
        (
            "pop.wav",
            ("sine=f=520:d=0.08:r=48000,afade=t=in:ss=0:d=0.005,"
            "afade=t=out:st=0.02:d=0.06,volume=0.7"),
        ),
        (
            "click.wav",
            ("anoisesrc=d=0.05:c=white:r=48000,highpass=f=2200,"
            "afade=t=out:st=0.005:d=0.045,volume=0.6"),
        ),
        (
            "riser.wav",
            ("anoisesrc=d=0.90:c=pink:r=48000,bandpass=f=650:w=900,"
            "afade=t=in:ss=0:d=0.75,afade=t=out:st=0.82:d=0.08,volume=0.75"),
        ),
        (
            "impact.wav",
            ("sine=f=68:d=0.35:r=48000,lowpass=f=180,"
            "afade=t=in:ss=0:d=0.008,afade=t=out:st=0.06:d=0.29,volume=0.9"),
        ),
    ]

    created: list[Path] = []
    for filename, lavfi in specs:
        target = out_dir / filename
        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", lavfi, "-ar", "48000", "-ac", "2", str(target)],
            check=True,
            capture_output=True,
        )
        created.append(target)
    return created


if __name__ == "__main__":
    sfx_dir = Path(__file__).resolve().parents[1] / "assets" / "sfx"
    files = build_sfx_pack(sfx_dir)
    for f in files:
        print(f"OK: {f} ({f.stat().st_size} bytes)")
