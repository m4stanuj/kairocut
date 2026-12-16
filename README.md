# KairoCut

**Cut on the cue. Check the frame.** KairoCut gives coding agents local video tools over MCP and a Python CLI. Detect quiet gaps and audio hits, trim dead air, burn timed captions, and check a contact sheet before export.

[![CI](https://github.com/m4stanuj/kairocut/actions/workflows/ci.yml/badge.svg)](https://github.com/m4stanuj/kairocut/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

<div align="center">
  <img src="assets/kairocut-demo.gif" alt="KairoCut Pipeline & Showcase Motion Preview" width="95%" />
</div>

## Watch the demos

Click a thumbnail to open its MP4. Use the before and after pairs to compare framing, captions, and pacing.

### Lyric, motion, and comic edits

| Arz Kiya Hai | Khat | Parvah Nahi |
| --- | --- | --- |
| [<img src="demo/featured/arz-kiya-hai.png" width="240" alt="Arz Kiya Hai">](demo/featured/arz-kiya-hai.mp4) | [<img src="demo/featured/khat.png" width="240" alt="Khat">](demo/featured/khat.mp4) | [<img src="demo/featured/parvah-nahi.png" width="240" alt="Parvah Nahi">](demo/featured/parvah-nahi.mp4) |
| [Open MP4](demo/featured/arz-kiya-hai.mp4?raw=true) · Landscape cuts and timed lyric overlays | [Open MP4](demo/featured/khat.mp4?raw=true) · Paint strokes and Hindi lyrics | [Open MP4](demo/featured/parvah-nahi.mp4?raw=true) · Animated footage with weather doodles |

| India’s Got Latent | Afsos | Dooron Dooron |
| --- | --- | --- |
| [<img src="demo/featured/comic-reel.png" width="135" alt="India’s Got Latent">](demo/featured/comic-reel.mp4) | [<img src="demo/featured/afsos.png" width="240" alt="Afsos">](demo/featured/afsos.mp4) | [<img src="demo/featured/dooron-dooron.png" width="240" alt="Dooron Dooron">](demo/featured/dooron-dooron.mp4) |
| [Open MP4](demo/featured/comic-reel.mp4?raw=true) · Comic-panel reactions and captions | [Open MP4](demo/featured/afsos.mp4?raw=true) · Red silhouettes and sparse lyric cues | [Open MP4](demo/featured/dooron-dooron.mp4?raw=true) · Low-light silhouettes and lyric timing |

### Before and after

| Clip | Before | After |
| --- | --- | --- |
| **CarryisLive**<br>Facecam crop and gameplay split | [<img src="demo/featured/carry-before.png" width="135" alt="CarryisLive before">](demo/featured/carry-before.mp4)<br>[Open MP4](demo/featured/carry-before.mp4?raw=true) | [<img src="demo/featured/carry-after.png" width="135" alt="CarryisLive after">](demo/featured/carry-after.mp4)<br>[Open MP4](demo/featured/carry-after.mp4?raw=true) |
| **IShowSpeed**<br>Vertical reaction crop and active-word captions | [<img src="demo/featured/speed-before.png" width="135" alt="IShowSpeed before">](demo/featured/speed-before.mp4)<br>[Open MP4](demo/featured/speed-before.mp4?raw=true) | [<img src="demo/featured/speed-after.png" width="135" alt="IShowSpeed after">](demo/featured/speed-after.mp4)<br>[Open MP4](demo/featured/speed-after.mp4?raw=true) |
| **Total Gaming**<br>Reframed gameplay, title, and captions | [<img src="demo/featured/ajju-before.png" width="135" alt="Total Gaming before">](demo/featured/ajju-before.mp4)<br>[Open MP4](demo/featured/ajju-before.mp4?raw=true) | [<img src="demo/featured/ajju-after.png" width="135" alt="Total Gaming after">](demo/featured/ajju-after.mp4)<br>[Open MP4](demo/featured/ajju-after.mp4?raw=true) |

See the [demo index](REFERENCE-VIDEOS.md) for all 12 clips and their media credits. The [generated showcase](demo/showcase) is available for testing the renderer locally.

## Why and how it works

Agents need timestamps and frames they can inspect. KairoCut exposes those directly so an agent can check the cut, diagnose framing, and review subtitle placement before handoff.

<div align="center">
  <img src="assets/kairocut-pipeline.svg" alt="KairoCut 4-Stage Video Pipeline" width="95%" />
</div>

```mermaid
flowchart LR
    A[Probe Media] --> B[Detect Beats / Silences / WhisperX Cues]
    B --> C[Cut Silence & Safe-Zone 9:16 Subtitles]
    C --> D[Contact Sheet & Frame Inspection]
    D --> E[CPU H.264 Export]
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
| `generate_voiceover` / `fetch_broll` | `edge-tts` neural narration & Pexels/Pixabay stock B-roll acquisition |
| `list_sfx_pack` / `mix_sfx` | 48 kHz editorial SFX pack listing & timeline audio mixing |
| `generate_sfx` | Procedural CPU SFX synthesis (`earshot`, zero ML weights) |
| `render_3d_prop` | Watertight `.glb` / studio `.png` 3D props (`sculta-3d` WASM) |
| `apply_anime_impact` | Single-frame invert flash + punch-in zoom (`templates/anime-impact-edit`) |
| `render_remotion_composition` / `list_openmontage_pipelines` | Remotion React render & OpenMontage 12-pipeline discovery |

| Built-in tool | Requires |
| --- | --- |
| Probe, silence detection/cut, frames and contact sheets | FFmpeg and FFprobe |
| Subtitle burn-in | FFmpeg built with libass |
| Beat analysis | FFmpeg. Optional librosa adds the musical beat tracker. |
| URL input | Optional yt-dlp |
| Word transcription and alignment | Optional WhisperX and its language/model assets |
| MCP transport | Optional FastMCP |

The [skill catalog](skills) includes workflows for beat transitions, lyric cards, kinetic captions, portrait shorts, and illustrated stories. Those are agent recipes. The tools above and the runnable gallery are shipped in the repo.

## Run it locally

Use Python 3.12 and put FFmpeg and FFprobe on PATH. Use an FFmpeg build with libass for the subtitle demo. These commands work from the checkout root.

```sh
git clone https://github.com/m4stanuj/kairocut.git
cd kairocut
pip install -e ".[dev]"             # Or: pip install -r requirements.txt
.\scripts\verify.ps1               # Windows binary + skill check (Linux/macOS: bash scripts/install.sh)
python demos/quickstart_demo.py    # Offline-safe quickstart (zero API keys, zero GPU)
python scripts/demo.py             # Generates 4-style demo + contact sheet PNG (requires ffmpeg)
pytest -v                          # Automated E2E clip + beat + silence + contact-sheet test
```

Use the CLI on your own media. It runs without FastMCP.

```sh
python mcp/video_director_server.py --cli probe input.mp4
python mcp/video_director_server.py --cli beats soundtrack.wav
python mcp/video_director_server.py --cli cut-silence input.mp4 cut.mp4
python mcp/video_director_server.py --cli normalize-loudness cut.mp4 mastered.mp4 --lufs -14
python mcp/video_director_server.py --cli reframe-9x16 mastered.mp4 portrait.mp4
python mcp/video_director_server.py --cli contact-sheet portrait.mp4 preview.png
python mcp/video_director_server.py --cli burn-subtitles portrait.mp4 captions.srt final.mp4 --safe-zone-9x16
python mcp/video_director_server.py --cli sfx
python mcp/video_director_server.py --cli mix-sfx final.mp4 out.wav --events '[{"sfx":"pop","ms":250}]'
```

### 18 FastMCP Studio Tools

In addition to core probe/cue/cut/caption verification, the unified server exposes M4ST production tools directly over FastMCP:
- **Core Analysis & Cutting:** `probe_media`, `download_media`, `detect_silences`, `detect_beats`, `remove_silence`, `extract_frame`, `build_contact_sheet`, `burn_subtitles`, `transcribe_words`
- **Creator Reframe & Mastering:** `normalize_loudness` (`-14 LUFS`), `reframe_portrait_split` (`9:16` vertical reframe with ambient blurred backdrop)
- **SFX, B-Roll & Multi-Engine Bridges:** `list_sfx_pack`, `mix_sfx` (bundled 48 kHz WAVs under `assets/sfx/`), `fetch_broll` (`broll_fetcher.py`), `generate_voiceover`, `gemini_media`, `list_openmontage_pipelines`, `render_remotion_composition`

Use the safe-zone flag for a 9:16 input with short subtitle cues and check it against your target platform overlay. Write captions against the cut, since trimming changes the timeline.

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
| **13** | **Earshot** *(MIT)* | [`Leonxlnx/earshot`](https://github.com/Leonxlnx/earshot) | CPU-only procedural SFX synthesis (`generate_sfx`, zero ML weights) |
| **14** | **Sculta** *(GPL-3.0-or-later, external CLI/WASM)* | [`wrong-nebula/sculta`](https://github.com/wrong-nebula/sculta) | Optional external `npx sculta-3d` 3D prop/GLB renderer (`render_3d_prop`, not bundled in KairoCut MIT code) |
| **+** | **M4ST Studio Integrations** | Kdenlive/MLT (`melt`), `edge-tts`, MakeMyClip *(MIT)*, OpenMontage *(AGPLv3)* | Timeline NLE rendering, neural voice synthesis & Anime Impact presets |

Install FastMCP into the Python environment you want your client to launch. The [example JSON](mcp_config.example.json) shows the stdio server command. Use an absolute path to the script and the matching Python interpreter when configuring your client.

```sh
python -m pip install fastmcp
codex mcp add kairocut -- python /absolute/path/to/kairocut/mcp/video_director_server.py
```

For Claude Code, the local plugin manifest lives in [.claude-plugin/plugin.json](.claude-plugin/plugin.json). External motion editors and companion repositories are listed in [credits](CREDITS.md).

**Agent prompt to try**

> Probe my 9:16 clip. Find pauses longer than 0.4 seconds, generate a cut in a new file, and show a contact sheet. Retiming matters, so use the cut timeline when adding my SRT. Give me the final MP4 and its duration.

## Verify

```sh
python -m pip install fastmcp pillow pytest ruff
ruff check mcp scripts tests
python -m pytest -q
```

See [credits and media provenance](CREDITS.md) and the [MIT license](LICENSE). Maintained by [Mast Anuj](https://github.com/m4stanuj).
