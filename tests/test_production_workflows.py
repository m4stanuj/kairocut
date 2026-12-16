from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "mcp" / "video_director_server.py"
sys.path.insert(0, str(SERVER.parent))

import video_director_server as vds


def test_safe_zone_cli_on_windows_style_filename(tmp_path):
    source = tmp_path / "source clip.mp4"
    output = tmp_path / "final clip.mp4"
    captions = tmp_path / "cut's [01], captions.srt"
    captions.write_text(
        "1\n00:00:00,000 --> 00:00:01,000\nPreview before export.\n", encoding="utf-8"
    )
    subprocess.run(
        [
            vds._find_bin("ffmpeg"),
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=black:s=540x960:d=1",
            "-c:v",
            "libx264",
            str(source),
        ],
        check=True,
        capture_output=True,
    )

    cli = subprocess.run(
        [
            sys.executable,
            str(SERVER),
            "--cli",
            "burn-subtitles",
            str(source),
            str(captions),
            str(output),
            "--safe-zone-9x16",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert json.loads(cli.stdout)["safe_zone_9x16"]
    screenshot = tmp_path / "frame.png"
    vds.extract_frame(str(output), 0.5, str(screenshot))
    with Image.open(screenshot) as frame:
        changed = ImageChops.difference(
            frame.convert("RGB"), Image.new("RGB", frame.size)
        )
        bounds = changed.getbbox()
    assert bounds
    left, top, right, bottom = bounds
    assert 0 < left < right < 540
    assert 125 <= top < bottom <= 750


def test_beat_fallback_detects_score_onsets(monkeypatch):
    # Force the dependency-free engine even if librosa is installed locally.
    monkeypatch.setitem(sys.modules, "librosa", None)
    result = vds.detect_beats(str(ROOT / "demo" / "showcase" / "beat.mp4"))
    hits = result["beat_times_sec"]
    assert len(hits) == 12
    assert all(abs(t - i / 2) <= 0.04 for i, t in enumerate(hits))


def test_stdio_lists_tools_and_probes_media():
    async def exercise():
        transport = PythonStdioTransport(script_path=SERVER, python_cmd=sys.executable, env=dict(os.environ))
        async with Client(transport) as client:
            tools = {tool.name for tool in await client.list_tools()}
            assert {
                "probe_media",
                "burn_subtitles",
                "detect_beats",
                "build_contact_sheet",
            } <= tools
            result = await client.call_tool(
                "probe_media",
                {"media_path": str(ROOT / "demo" / "showcase" / "portrait.mp4")},
            )
            assert not result.is_error
            assert result.structured_content["video"]["height"] == 960

    asyncio.run(exercise())


def test_cli_probe_showcase_beat_clip():
    cli = subprocess.run(
        [
            sys.executable,
            str(SERVER),
            "--cli",
            "probe",
            str(ROOT / "demo" / "showcase" / "beat.mp4"),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    probed = json.loads(cli.stdout)
    assert probed["video"]["width"] > 0
    assert probed["duration_sec"] > 5.0


def test_stdio_registers_expanded_eighteen_tools():
    async def check_tools():
        transport = PythonStdioTransport(script_path=SERVER, python_cmd=sys.executable, env=dict(os.environ))
        async with Client(transport) as client:
            tools = {tool.name for tool in await client.list_tools()}
            assert {
                "normalize_loudness",
                "reframe_portrait_split",
                "fetch_broll",
                "list_sfx_pack",
                "mix_sfx",
                "gemini_media",
                "generate_voiceover",
                "list_openmontage_pipelines",
                "render_remotion_composition",
            } <= tools
            assert len(tools) >= 18

    asyncio.run(check_tools())


def test_sfx_loudnorm_and_portrait_reframe(tmp_path):
    pack = vds.list_sfx_pack()
    assert len(pack["files"]) == 5

    raw_clip = tmp_path / "landscape.mp4"
    subprocess.run(
        [
            vds._find_bin("ffmpeg"),
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=navy:s=640x360:d=1",
            "-f",
            "lavfi",
            "-i",
            "sine=f=440:d=1",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            str(raw_clip),
        ],
        check=True,
        capture_output=True,
    )

    norm_out = tmp_path / "norm.mp4"
    norm_res = vds.normalize_loudness(str(raw_clip), str(norm_out))
    assert norm_res["target_lufs"] == -14.0
    assert norm_res["meta"]["audio"]["sample_rate"] == "48000"

    reframed = tmp_path / "portrait_9x16.mp4"
    ref_res = vds.reframe_portrait_split(str(raw_clip), str(reframed), width=540, height=960)
    assert ref_res["meta"]["video"]["width"] == 540
    assert ref_res["meta"]["video"]["height"] == 960

    mixed_wav = tmp_path / "mixed.wav"
    sfx_res = vds.mix_sfx(str(raw_clip), [{"sfx": "pop", "ms": 200, "gain_db": -8}], str(mixed_wav))
    assert sfx_res["events_mixed"] == 1
    assert mixed_wav.stat().st_size > 1000
