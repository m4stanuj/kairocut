"""End-to-end synthetic clip smoke test for KairoCut Video Director."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))

import video_director_server as vds  # noqa: E402


def test_synthetic_clip_e2e(tmp_path: Path) -> None:
    ffmpeg = vds._find_bin("ffmpeg")
    raw_mp4 = tmp_path / "sample.mp4"
    cut_mp4 = tmp_path / "cut.mp4"
    frame_png = tmp_path / "frame.png"
    sheet_png = tmp_path / "sheet.png"

    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "color=c=blue:s=320x240:d=2.2",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=0.6",
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=0.8",
            "-f", "lavfi", "-i", "sine=frequency=660:duration=0.8",
            "-filter_complex", "[1:a][2:a][3:a]concat=n=3:v=0:a=1[a]",
            "-map", "0:v", "-map", "[a]",
            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
            str(raw_mp4),
        ],
        check=True,
        capture_output=True,
    )

    meta = vds.probe_media(str(raw_mp4))
    assert meta["duration_sec"] >= 2.0
    assert meta["video"]["width"] == 320
    assert meta["audio"]["codec"] == "aac"

    beats = vds.detect_beats(str(raw_mp4))
    assert "beat_times_sec" in beats

    silences = vds.detect_silences(str(raw_mp4), noise_db=-35.0, min_duration=0.4)
    assert len(silences) >= 1

    res = vds.remove_silence(str(raw_mp4), str(cut_mp4), noise_db=-35.0, min_duration=0.4)
    assert res["silences_removed"] >= 1
    assert res["meta"]["duration_sec"] < meta["duration_sec"]

    frm = vds.extract_frame(str(cut_mp4), timestamp_sec=0.2, output_image=str(frame_png))
    assert frm["size_bytes"] > 100

    cs = vds.build_contact_sheet(str(cut_mp4), output_image=str(sheet_png), cols=2, rows=2)
    assert cs["size_bytes"] > 200

    impact_mp4 = tmp_path / "impact.mp4"
    imp = vds.apply_anime_impact(str(cut_mp4), str(impact_mp4), impact_time_sec=0.3, freeze_sec=0.12, zoom=1.18)
    assert imp["meta"]["duration_sec"] > 0.5


def test_optional_earshot_sfx(tmp_path: Path) -> None:
    try:
        vds._find_earshot()
    except FileNotFoundError:
        pytest.skip("earshot CLI not installed on this runner")
    sfx_wav = tmp_path / "click.wav"
    sfx = vds.generate_sfx("ui click", str(sfx_wav))
    assert sfx["size_bytes"] > 1000


def test_optional_sculta_3d_prop(tmp_path: Path) -> None:
    if not (shutil.which("npx") or shutil.which("npx.cmd")):
        pytest.skip("npx not installed on this runner")
    prop_glb = tmp_path / "prop.glb"
    prop = vds.render_3d_prop("prop = box(1, 1, 1)", str(prop_glb))
    assert prop["size_bytes"] > 500
