"""
KairoCut Self-Contained Multi-Style E2E Demo
Generates a 4-style showcase clip (Safe-Zone Shorts, Neon Beat-Sync, Spotify Lyric Card, Red Rap)
with a 1.0s silent pause -> detects beats -> removes silence -> burns captions -> builds 2x2 contact sheet.
Run: python scripts/demo.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))

import video_director_server as vds  # noqa: E402


def main() -> None:
    demo_dir = ROOT / "demo"
    demo_dir.mkdir(exist_ok=True)
    ffmpeg = vds._find_bin("ffmpeg")

    raw_mp4 = demo_dir / "demo_raw.mp4"
    cut_mp4 = demo_dir / "demo_cut.mp4"
    final_mp4 = demo_dir / "demo_final.mp4"
    srt_path = demo_dir / "demo_sample.srt"
    preview_png = demo_dir / "demo_preview.png"
    sheet_png = demo_dir / "demo_contact_sheet.png"

    # Build 4 visual style segments (0.9s each) + 1.0s silent pause in the middle (4.6s raw -> 3.6s cut)
    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "color=c=#0f172a:s=1280x720:d=0.9",
            "-f", "lavfi", "-i", "color=c=#09090b:s=1280x720:d=1.0",
            "-f", "lavfi", "-i", "color=c=#052e16:s=1280x720:d=0.9",
            "-f", "lavfi", "-i", "color=c=#1e1b4b:s=1280x720:d=0.9",
            "-f", "lavfi", "-i", "color=c=#450a0a:s=1280x720:d=0.9",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=0.9",
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=1.0",
            "-f", "lavfi", "-i", "sine=frequency=554:duration=0.9",
            "-f", "lavfi", "-i", "sine=frequency=659:duration=0.9",
            "-f", "lavfi", "-i", "sine=frequency=880:duration=0.9",
            "-filter_complex",
            (
                "[0:v][1:v][2:v][3:v][4:v]concat=n=5:v=1:a=0[vbase];"
                "[5:a][6:a][7:a][8:a][9:a]concat=n=5:v=0:a=1[a];"
                "[a]asplit[a1][a2];"
                "[a1]showwaves=s=1280x240:mode=cline:colors=#38bdf8[sw];"
                "[vbase][sw]overlay=0:240[v]"
            ),
            "-map", "[v]", "-map", "[a2]",
            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
            str(raw_mp4),
        ],
        check=True,
        capture_output=True,
    )

    srt_path.write_text(
        "1\n00:00:00,000 --> 00:00:00,900\n[Style 1] Safe-Zone Shorts\n\n"
        "2\n00:00:00,900 --> 00:00:01,800\n[Style 2] Spotify Lyric Card\n\n"
        "3\n00:00:01,800 --> 00:00:02,700\n[Style 3] Neon Beat-Sync\n\n"
        "4\n00:00:02,700 --> 00:00:03,600\n[Style 4] Red Rap Kinetic\n",
        encoding="utf-8",
    )

    before = vds.probe_media(str(raw_mp4))
    beats = vds.detect_beats(str(raw_mp4))
    cut_res = vds.remove_silence(str(raw_mp4), str(cut_mp4), noise_db=-35.0, min_duration=0.4)
    final_res = vds.burn_subtitles(str(cut_mp4), str(srt_path), str(final_mp4))
    frame_res = vds.extract_frame(str(final_mp4), timestamp_sec=0.45, output_image=str(preview_png))
    sheet_res = vds.build_contact_sheet(str(final_mp4), output_image=str(sheet_png), cols=2, rows=2)

    summary = {
        "before_duration_sec": before["duration_sec"],
        "silences_removed": cut_res["silences_removed"],
        "after_duration_sec": final_res["meta"]["duration_sec"],
        "beats_detected": len(beats.get("beat_times_sec", [])),
        "preview_png": str(preview_png),
        "preview_bytes": frame_res["size_bytes"],
        "contact_sheet_png": str(sheet_png),
        "contact_sheet_bytes": sheet_res["size_bytes"],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
