# M4ST Video Director (`m4st-video-agent-stack`)

[![CI](https://github.com/m4stanuj/m4st-video-agent-stack/actions/workflows/ci.yml/badge.svg)](https://github.com/m4stanuj/m4st-video-agent-stack/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)

**Plug one MCP + Plugin + Skill stack into any coding agent** (**Antigravity**, **Claude Code**, **Codex**, **OpenCode**) and turn it into an end-to-end **AI Video Production Studio** — download footage, generate word-level transcripts, cut silences, build Shorts/Reels, animate 3D/Motion graphics, render, and visually verify frames.

---

## Pipeline Architecture

```mermaid
flowchart LR
    A["Input: URL / Footage / Script"] --> B["Acquire: yt-dlp"]
    B --> C["Transcribe: faster-whisper + whisperX"]
    C --> D["Rough Cut: ghost-editor + makemyclip + remove_silence"]
    D --> E["Motion & 3D: Remotion (15) + Three.js (13) + motion-skills + hyperframes"]
    E --> F["Shorts & Auto: claude-shorts + openmontage + video-toolkit"]
    F --> G["Finish & Verify: ffmpeg-skill + kdenlive + ffprobe + extract_frame"]
```

## What's Inside
- **Unified MCP Server & CLI ([`mcp/video_director_server.py`](mcp/video_director_server.py)):**
  - `probe_media` (`ffprobe` JSON metadata)
  - `download_media` (`yt-dlp`)
  - `detect_silences` & `remove_silence` (`ffmpeg silencedetect` + `libx264` trim/concat)
  - `transcribe_words` (`whisperx` forced alignment / `faster-whisper`)
  - `burn_subtitles` (SRT burn-in)
  - `extract_frame` (PNG frame export for visual QA)
- **Plugin & Agent Discovery:** `.claude-plugin/plugin.json`, `SKILL.md`, `AGENTS.md`, `stack.json`, `mcp_config.example.json`.
- **12+ Integrated Open-Source Skills & Tools:** `yt-dlp`, `faster-whisper`, `whisperX`, `kajisho5/ffmpeg-skill`, `kurbaitaev/ghost-editor`, `agricidaniel/claude-shorts`, `heygen-com/hyperframes`, `remotion-dev/skills` (15), `iart-ai/motion-skills`, `cloudai-x/threejs-skills` (13), `digitalsamba/claude-code-video-toolkit`, `zhuyansen/awesome-claude-video-skills`, `kdenlive-studio`, `makemyclip`, `openmontage`.

---

## Quickstart

### 1. Install Skills & Verify Local Tools
**Windows (PowerShell):**
```powershell
.\scripts\install.ps1
.\scripts\verify.ps1
```
**Linux / macOS:**
```bash
bash scripts/install.sh
```

### 2. Connect as MCP Server (Any Agent)
Copy [`mcp_config.example.json`](mcp_config.example.json) into your `mcp_config.json` (or install via `.claude-plugin/plugin.json`), pointing Python to `mcp/video_director_server.py` (with `fastmcp` installed).

### 3. Or Run Directly via CLI
```bash
python mcp/video_director_server.py --cli probe path/to/video.mp4
python mcp/video_director_server.py --cli cut-silence raw.mp4 clean.mp4
python mcp/video_director_server.py --cli frame clean.mp4 preview.png --t 0.5
```

### 4. Run Automated E2E Smoke Test
```bash
pytest -v
```
Generates a synthetic 2.2s `.mp4` with a silent gap, probes it, removes silence, and verifies extracted PNG frame output.
