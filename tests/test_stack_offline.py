"""Offline unit tests for KairoCut manifest, SFX pack, B-roll fetcher, templates, and quickstart demo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "demos"))
sys.path.insert(0, str(ROOT / "mcp"))

import quickstart_demo  # noqa: E402
import video_director_server as vds  # noqa: E402


def test_quickstart_demo_offline() -> None:
    result = quickstart_demo.run_demo()
    assert result["status"] == "ok"
    assert result["stack"]["style_recipes_count"] >= 6
    assert result["sfx_pack"]["count"] == 5
    assert result["broll_fetcher"]["pexels_key_guard"] is True


def test_list_sfx_pack_has_bundled_wavs() -> None:
    pack = vds.list_sfx_pack()
    names = {Path(p).name for p in pack["files"]}
    assert {"click.wav", "impact.wav", "pop.wav", "riser.wav", "whoosh.wav"}.issubset(names)


def test_json_configs_valid() -> None:
    for rel in ("stack.json", ".claude-plugin/plugin.json", "mcp_config.example.json"):
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        assert isinstance(data, dict)
