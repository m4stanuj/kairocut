"""
OmniCut Self-Contained E2E Demo
Generates a 3.6s synthetic clip with a silent pause -> cuts silence -> burns SRT captions -> extracts demo_preview.png.
Run: python scripts/demo.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))

import video_director_server as vds


def main() -> None:
    demo_dir = ROOT / "demo"
    demo_dir.mkdir(exist_ok=True)
    ffmpeg = vds._find_bin("ffmpeg")

    raw_mp4 = demo_dir / "demo_raw.mp4"
    cut_mp4 = demo_dir / "demo_cut.mp4"
    final_mp4 = demo_dir / "demo_final.mp4"
    srt_path = demo_dir / "demo_sample.srt"
    preview_png = demo_dir / "demo_preview.png"

    # 1. Create a 3.6s dark-slate clip with live audio waveform + middle 1.2s silent gap
    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "color=c=#0f172a:s=1280x720:d=3.6",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=1.1",
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=1.2",
            "-f", "lavfi", "-i", "sine=frequency=660:duration=1.3",
            "-filter_complex",
            (
                "[1:a][2:a][3:a]concat=n=3:v=0:a=1[a];"
                "[a]asplit[a1][a2];"
                "[a1]showwaves=s=1280x220:mode=cline:colors=#38bdf8[sw];"
                "[0:v][sw]overlay=0:250[v]"
            ),
            "-map", "[v]", "-map", "[a2]",
            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
            str(raw_mp4),
        ],
        check=True,
        capture_output=True,
    )

    before = vds.probe_media(str(raw_mp4))
    cut_res = vds.remove_silence(str(raw_mp4), str(cut_mp4), noise_db=-35.0, min_duration=0.4)
    final_res = vds.burn_subtitles(str(cut_mp4), str(srt_path), str(final_mp4))
    frame_res = vds.extract_frame(str(final_mp4), timestamp_sec=0.5, output_image=str(preview_png))

    summary = {
        "before_duration_sec": before["duration_sec"],
        "silences_removed": cut_res["silences_removed"],
        "after_duration_sec": final_res["meta"]["duration_sec"],
        "preview_png": str(preview_png),
        "preview_bytes": frame_res["size_bytes"],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
