"""
KairoCut Offline Quickstart Demo (Zero API Keys, Zero GPU)
Exercises stack.json, mcp/video_director_server.py, mcp/broll_fetcher.py, and templates/
completely offline. If ffmpeg/ffprobe are available, also runs a synthetic probe + contact-sheet check.

Run: python demos/quickstart_demo.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))

import broll_fetcher  # noqa: E402
import video_director_server as vds  # noqa: E402


def verify_stack_manifest() -> dict[str, Any]:
    """Load stack.json and verify all referenced style recipe directories exist."""
    stack_path = ROOT / "stack.json"
    stack = json.loads(stack_path.read_text(encoding="utf-8"))
    missing_recipes = [r for r in stack.get("style_recipes", []) if not (ROOT / r).exists()]
    if missing_recipes:
        raise FileNotFoundError(f"Missing style_recipes in stack.json: {missing_recipes}")
    assert stack["safe_zone_9x16"] == vds.REEL_SAFE_ZONE, "REEL_SAFE_ZONE mismatch with stack.json"
    return {
        "name": stack["name"],
        "version": stack["version"],
        "style_recipes_count": len(stack["style_recipes"]),
        "pipeline_stages": list(stack["pipeline"].keys()),
        "safe_zone_9x16": stack["safe_zone_9x16"],
    }


def verify_broll_fetcher_offline() -> dict[str, Any]:
    """Exercise broll_fetcher helpers offline without network calls."""
    slug = broll_fetcher._slugify("Cyberpunk Tokyo Rainy Night 4K!")
    had_key = os.environ.pop("PEXELS_API_KEY", None)
    key_guard_ok = False
    try:
        try:
            broll_fetcher.fetch_pexels_media("city", Path(tempfile.gettempdir()) / "kairocut_unused")
        except RuntimeError:
            key_guard_ok = True
    finally:
        if had_key is not None:
            os.environ["PEXELS_API_KEY"] = had_key
    if not key_guard_ok:
        raise AssertionError("Expected RuntimeError when PEXELS_API_KEY is unset.")
    return {"slug_sample": slug, "pexels_key_guard": key_guard_ok}


def verify_templates() -> dict[str, Any]:
    """Verify bundled templates exist and expose expected presets/constants."""
    anime_md = ROOT / "templates" / "anime-impact-edit" / "TEMPLATE.md"
    editorial_tsx = ROOT / "templates" / "editorial-reel" / "EditorialComponents.tsx"
    if not anime_md.exists() or not editorial_tsx.exists():
        raise FileNotFoundError("Expected template files missing under templates/.")
    anime_text = anime_md.read_text(encoding="utf-8")
    editorial_text = editorial_tsx.read_text(encoding="utf-8")
    assert "apply_anime_impact" in anime_text
    assert "SAFE_ZONE_9X16" in editorial_text
    return {
        "anime_impact_template": str(anime_md.relative_to(ROOT)),
        "editorial_reel_tsx": str(editorial_tsx.relative_to(ROOT)),
    }


def optional_ffmpeg_smoke() -> dict[str, Any]:
    """Run a probe + contact-sheet check if ffmpeg/ffprobe are present."""
    try:
        ffmpeg = vds._find_bin("ffmpeg")
        vds._find_bin("ffprobe")
    except FileNotFoundError:
        return {"ffmpeg_available": False, "note": "Skipped media probe (ffmpeg/ffprobe not in PATH)."}

    with tempfile.TemporaryDirectory(prefix="kairocut-quickstart-") as tmp_dir:
        tmp = Path(tmp_dir)
        sample_mp4 = ROOT / "demo" / "demo_final.mp4"
        sheet = tmp / "quickstart_sheet.png"
        if sample_mp4.exists():
            meta = vds.probe_media(str(sample_mp4))
            cs = vds.build_contact_sheet(str(sample_mp4), output_image=str(sheet), cols=2, rows=2)
            return {
                "ffmpeg_available": True,
                "source": "demo/demo_final.mp4",
                "duration_sec": meta["duration_sec"],
                "contact_sheet_bytes": cs["size_bytes"],
            }

        clip = tmp / "quickstart.mp4"
        try:
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=#0f172a:s=320x240:d=0.6",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=frequency=440:duration=0.6",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "ultrafast",
                    "-c:a",
                    "aac",
                    str(clip),
                ],
                check=True,
                capture_output=True,
            )
        except subprocess.CalledProcessError:
            return {"ffmpeg_available": True, "note": "ffmpeg lacks lavfi/libx264; skipped synthetic clip."}
        meta = vds.probe_media(str(clip))
        cs = vds.build_contact_sheet(str(clip), output_image=str(sheet), cols=2, rows=2)
        return {
            "ffmpeg_available": True,
            "source": "synthetic",
            "duration_sec": meta["duration_sec"],
            "contact_sheet_bytes": cs["size_bytes"],
        }


def run_demo() -> dict[str, Any]:
    """Execute the full offline quickstart verification."""
    sfx = vds.list_sfx_pack()
    pipelines = vds.list_openmontage_pipelines()
    return {
        "status": "ok",
        "stack": verify_stack_manifest(),
        "sfx_pack": {"count": len(sfx["files"]), "files": [Path(f).name for f in sfx["files"]]},
        "openmontage_pipelines_count": len(pipelines["pipelines"]),
        "broll_fetcher": verify_broll_fetcher_offline(),
        "templates": verify_templates(),
        "media_smoke": optional_ffmpeg_smoke(),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
