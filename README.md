# KairoCut (`m4stanuj/kairocut`)

[![CI](https://github.com/m4stanuj/kairocut/actions/workflows/ci.yml/badge.svg)](https://github.com/m4stanuj/kairocut/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![MCP Ready](https://img.shields.io/badge/MCP-FastMCP-22d3ee)

> **Kairos** *(the exact decisive beat)* + **Cut** — One plug-and-play **MCP + Plugin + Skill Stack** that turns **any coding agent** (`Antigravity`, `Claude Code`, `Codex`, `OpenCode`) into an end-to-end **AI Video Production Studio**.

Download footage, align word-level Hinglish/English captions, detect music beats, remove dead silences, compose 5+ viral reel/lyric styles, enforce Instagram 9:16 safe zones, and **inspect a 2×2 contact sheet before rendering**.

---

## Live Multi-Style Demo & Contact-Sheet QA (`python scripts/demo.py`)

Running `python scripts/demo.py` automatically builds a 4-style showcase video with a 1.0s silent pause, detects audio beats, cuts the silence (`4.6s → 3.6s`), burns safe-positioned subtitles, and generates this **Snapshot-First 2×2 Contact Sheet**:

![KairoCut 4-Style Contact Sheet](demo/demo_contact_sheet.png)

Single verified frame preview (`extract_frame`):

![KairoCut Single Frame Preview](demo/demo_preview.png)

---

## Why KairoCut Exists
Out of the box, coding agents only write code. When asked to edit video, they break in four places:
1. **No Acquisition / Ear:** Cannot fetch B-roll (`yt-dlp`) or align effects/captions to the exact spoken word (`faster-whisper` + `whisperX`).
2. **Blind Renders:** Agents run `ffmpeg`, get `exit code 0`, and ship broken videos with dead gaps, occluded text, or black frames. KairoCut enforces **`build_contact_sheet` + `extract_frame` + `probe_media`** before every final export.
3. **Instagram / Shorts UI Overlap:** Text placed at the top or bottom gets covered by Reel buttons and captions. KairoCut encodes explicit **9:16 Safe Margins** (clear top **`250px`** and bottom **`420px`** on `1080×1920`).
4. **Hardware Encoder Crashes:** Laptops without hardware VCN encoders (e.g., AMD Radeon RX 6500M) crash on NVENC/AMF flags. KairoCut defaults to crash-proof **`libx264 -preset fast -threads 16`**.

---

## How It Works Under the Hood

```mermaid
flowchart LR
    A["1. Input: URL / Clip / MP3 / Script"] --> B["2. Acquire: yt-dlp"]
    B --> C["3. Ear & Beat: faster-whisper / whisperX + detect_beats"]
    C --> D["4. Rough Cut: remove_silence + ghost-editor + makemyclip"]
    D --> E["5. Style & 3D: 5 Style Recipes + Remotion (15) + Three.js (13) + Motion"]
    E --> F["6. Snapshot-First QA: build_contact_sheet (2x2) + extract_frame"]
    F --> G["7. Final Render: Safe-Zone 9:16 + libx264 + ffprobe"]
```

### Included MCP Tools ([`mcp/video_director_server.py`](mcp/video_director_server.py))
| Tool | Purpose |
| :--- | :--- |
| `probe_media` | `ffprobe` JSON metadata (duration, fps, codecs, resolution) |
| `download_media` | `yt-dlp` video or audio acquisition |
| `detect_silences` / `remove_silence` | `ffmpeg silencedetect` + smooth `trim`/`atrim` concat |
| `detect_beats` | `librosa` BPM/beats with zero-dep `ffmpeg` RMS peak fallback |
| `transcribe_words` | `whisperX` forced `wav2vec2` word alignment |
| `burn_subtitles` | Styled SRT burn-in with `safe_zone_9x16=True` support |
| `build_contact_sheet` | **Snapshot-First QA** — tiles 4 evenly spaced frames into one PNG |
| `extract_frame` | Single-frame PNG export for visual inspection |

### Built-in Style Recipes (`skills/`)
- [`skills/beat-transition-edit`](skills/beat-transition-edit/SKILL.md) — Beat-synced cuts + Ken Burns zoom + contact sheet
- [`skills/spotify-lyric-card`](skills/spotify-lyric-card/SKILL.md) — Glassmorphic Spotify card + word-synced lyrics
- [`skills/red-rap-captions`](skills/red-rap-captions/SKILL.md) — High-contrast crimson kinetic typography on beat hits
- [`skills/podcast-shorts-safezone`](skills/podcast-shorts-safezone/SKILL.md) — Long-form → 9:16 Shorts with top 250px / bottom 420px clearance
- [`skills/documentary-paint-reel`](skills/documentary-paint-reel/SKILL.md) — Illustrated storyteller reels + `edge-tts` Hindi/English narration

---

## Quickstart

### 1. Clone, Run Demo & Verify
```powershell
git clone https://github.com/m4stanuj/kairocut.git
cd kairocut
.\scripts\verify.ps1        # Windows binary + skill check (Linux/macOS: bash scripts/install.sh)
python scripts/demo.py      # Generates 4-style demo + contact sheet PNG
pytest -v                   # Automated E2E clip + beat + silence + contact-sheet test
```

### 2. Plug into Any AI Agent
- **Claude Code / Plugin Loaders:** Point to `.claude-plugin/plugin.json` (`kairocut`).
- **Antigravity / Codex / OpenCode:** Merge [`mcp_config.example.json`](mcp_config.example.json) into your `mcp_config.json` (with `fastmcp` installed).
- **Zero-MCP CLI Mode:**
  ```bash
  python mcp/video_director_server.py --cli probe demo/demo_final.mp4
  python mcp/video_director_server.py --cli beats demo/demo_final.mp4
  python mcp/video_director_server.py --cli contact-sheet demo/demo_final.mp4 sheet.png
  ```

---

## Credits, Inspiration & Upstream Ecosystem

KairoCut unifies the work of these incredible open-source creators and vibe-editing pioneers:

- **Vibe-Editing Workflow & Style Inspiration:** **[Priyaansh (`@aansh.ai` / `priyaanshai.vercel.app`)](https://priyaanshai.vercel.app/)** — for pioneering the *Snapshot-First QA*, *9:16 Instagram safe-zone margins*, *beat-synced CapCut/Remotion recipes*, and *AI lyric/documentary video workflows* in the creator ecosystem.

| # | Upstream Project | Creator / Repo | Role in KairoCut |
| :-: | :--- | :--- | :--- |
| **01** | **yt-dlp** | [`yt-dlp/yt-dlp`](https://github.com/yt-dlp/yt-dlp) | Reference video & audio acquisition |
| **02** | **Whisper & faster-whisper** | [`openai/whisper`](https://github.com/openai/whisper) · [`SYSTRAN/faster-whisper`](https://github.com/SYSTRAN/faster-whisper) | Fast multilingual speech-to-text (incl. Hindi/Hinglish) |
| **03** | **WhisperX** | [`m-bain/whisperX`](https://github.com/m-bain/whisperX) | Forced `wav2vec2` word-level alignment |
| **04** | **FFmpeg Skill** | [`kajisho5/ffmpeg-skill`](https://github.com/kajisho5/ffmpeg-skill) | 41 agentic FFmpeg trim, crop, loudness & check tools |
| **05** | **Ghost Editor** | [`kurbaitaev/ghost-editor`](https://github.com/kurbaitaev/ghost-editor) | Talking-head reel recipes & templates |
| **06** | **Claude Shorts** | [`agricidaniel/claude-shorts`](https://github.com/agricidaniel/claude-shorts) | Long-form video to vertical Shorts |
| **07** | **Hyperframes** | [`heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes) | Programmatic frame & composition engine |
| **08** | **Remotion Skills** | [`remotion-dev/skills`](https://github.com/remotion-dev/skills) | 15 official React-based video, caption & render skills |
| **09** | **Motion Skills** | [`iart-ai/motion-skills`](https://github.com/iart-ai/motion-skills) | Motion design, Manim, GSAP & kinetic typography |
| **10** | **Three.js Skills** | [`cloudai-x/threejs-skills`](https://github.com/cloudai-x/threejs-skills) | 13 modular WebGL/R3F 3D shaders, lighting & animation skills |
| **11** | **Claude Code Video Toolkit** | [`digitalsamba/claude-code-video-toolkit`](https://github.com/digitalsamba/claude-code-video-toolkit) | Script, AI voiceover, music & render pipeline |
| **12** | **Awesome Claude Video Skills** | [`zhuyansen/awesome-claude-video-skills`](https://github.com/zhuyansen/awesome-claude-video-skills) | Curated directory of 590+ security-graded video repos |
| **+** | **M4ST Studio Integrations** | Kdenlive/MLT (`melt`), `edge-tts`, MakeMyClip, OpenMontage | Timeline NLE rendering & neural voice synthesis |

---

## License
MIT — see [`LICENSE`](LICENSE). Built & maintained by **[Mast Anuj (`@m4stanuj`)](https://github.com/m4stanuj)**.
