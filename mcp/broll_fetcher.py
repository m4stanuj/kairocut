"""Archival & Stock B-roll fetcher: Wikimedia Commons (zero-key) + Pexels (optional key)."""

from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = "M4ST-KairoCut/1.2 (https://github.com/m4stanuj/kairocut)"


def _slugify(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_")[:48] or "asset"


def _fetch_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest: Path) -> Path:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=45) as resp:
        dest.write_bytes(resp.read())
    return dest


def fetch_wikimedia_images(query: str, out_dir: Path, limit: int = 4) -> list[dict[str, Any]]:
    """Fetch archival/editorial images from Wikimedia Commons without any API key."""
    out_dir.mkdir(parents=True, exist_ok=True)
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": query,
            "gsrlimit": str(max(limit * 2, 6)),
            "prop": "imageinfo",
            "iiprop": "url|mime|size",
            "format": "json",
        }
    )
    data = _fetch_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = list((data.get("query") or {}).get("pages", {}).values())
    saved: list[dict[str, Any]] = []
    slug = _slugify(query)

    for page in pages:
        if len(saved) >= limit:
            break
        info = (page.get("imageinfo") or [{}])[0]
        url = info.get("url")
        mime = info.get("mime", "")
        width = info.get("width", 0)
        if not url or not mime.startswith("image/") or mime == "image/svg+xml" or width < 600:
            continue
        ext = ".png" if "png" in mime else ".jpg"
        dest = out_dir / f"{slug}_{len(saved) + 1}{ext}"
        _download_file(url, dest)
        saved.append(
            {
                "source": "wikimedia",
                "title": page.get("title"),
                "width": width,
                "height": info.get("height"),
                "path": str(dest),
            }
        )
    return saved


def fetch_pexels_media(
    query: str,
    out_dir: Path,
    media_type: str = "video",
    limit: int = 3,
) -> list[dict[str, Any]]:
    """Fetch HD stock videos or photos from Pexels (requires PEXELS_API_KEY)."""
    api_key = os.environ.get("PEXELS_API_KEY")
    if not api_key:
        raise RuntimeError("PEXELS_API_KEY is not set in environment.")
    out_dir.mkdir(parents=True, exist_ok=True)
    q = urllib.parse.urlencode({"query": query, "per_page": str(limit)})
    endpoint = (
        f"https://api.pexels.com/videos/search?{q}"
        if media_type == "video"
        else f"https://api.pexels.com/v1/search?{q}"
    )
    data = _fetch_json(endpoint, headers={"Authorization": api_key})
    slug = _slugify(query)
    saved: list[dict[str, Any]] = []

    if media_type == "video":
        for idx, item in enumerate(data.get("videos", [])[:limit], 1):
            files = sorted(
                item.get("video_files", []),
                key=lambda f: f.get("width") or 0,
                reverse=True,
            )
            hd = next((f for f in files if (f.get("width") or 0) <= 1920), files[0] if files else None)
            if not hd or not hd.get("link"):
                continue
            dest = out_dir / f"{slug}_{idx}.mp4"
            _download_file(hd["link"], dest)
            saved.append({"source": "pexels_video", "width": hd.get("width"), "path": str(dest)})
    else:
        for idx, item in enumerate(data.get("photos", [])[:limit], 1):
            src = (item.get("src") or {}).get("large2x") or (item.get("src") or {}).get("original")
            if not src:
                continue
            dest = out_dir / f"{slug}_{idx}.jpg"
            _download_file(src, dest)
            saved.append({"source": "pexels_photo", "width": item.get("width"), "path": str(dest)})
    return saved


def fetch_broll_assets(
    query: str,
    out_dir: Path,
    source: str = "auto",
    media_type: str = "image",
    limit: int = 4,
) -> list[dict[str, Any]]:
    """Fetch B-roll from Pexels (when key present) or Wikimedia Commons (zero-key)."""
    chosen = source
    if chosen == "auto":
        chosen = "pexels" if (os.environ.get("PEXELS_API_KEY") and media_type == "video") else "wikimedia"
    if chosen == "pexels":
        return fetch_pexels_media(query, out_dir, media_type=media_type, limit=limit)
    return fetch_wikimedia_images(query, out_dir, limit=limit)
