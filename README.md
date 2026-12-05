# OmniCut (`m4stanuj/omnicut`)

[![CI](https://github.com/m4stanuj/omnicut/actions/workflows/ci.yml/badge.svg)](https://github.com/m4stanuj/omnicut/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![MCP Ready](https://img.shields.io/badge/MCP-FastMCP-22d3ee)

**One plugin + MCP + skill stack that gives ANY coding agent (`Antigravity`, `Claude Code`, `Codex`, `OpenCode`) eyes, ears, and hands for end-to-end AI Video Production.**

Download footage, generate word-level Hinglish/English timestamps, remove dead silences, cut talking-head reels, compose 3D/Motion graphics, build vertical Shorts, render safely on CPU/GPU, and **visually inspect frames before claiming done**.

---

## Live Demo Output (`python scripts/demo.py`)

Below is an actual frame rendered by `scripts/demo.py` (which creates a 3.6s 720p clip with a 1.2s silent middle gap, detects and trims the silence, burns [`demo/demo_sample.srt`](demo/demo_sample.srt) captions, and extracts the QA PNG frame):

![OmniCut Rendered Frame Preview](demo/demo_preview.png)

```bash
python scripts/demo.py
# -> Probed 3.6s raw clip -> removed 1 silence -> rendered 2.4s captioned MP4 -> extracted 1280x720 preview PNG
```

---

## Why OmniCut Exists (The 4 Failure Modes It Solves)
Out of the box, coding agents only write code. When asked to edit video, they fail in four predictable ways:
1. **No Acquisition / Ear:** They can't grab reference footage (`yt-dlp`) or align captions to exact spoken words (`faster-whisper` + `whisperX`).
2. **Blind Edits (Hallucinated Renders):** Agents run `ffmpeg`, see `exit code 0`, and declare success — even if the video has black frames, desynced audio, or cut-off captions. OmniCut enforces **`probe_media` + `extract_frame`** on every render.
3. **Hardware Crashes on Laptop GPUs:** Many laptops (e.g., AMD Radeon RX 6500M Navi 24) lack a hardware VCN encoder block. OmniCut defaults to crash-proof **`libx264 -preset fast -threads 16`** instead of failing on missing NVENC/AMF hardware encoders.
4. **Fragmented Tooling:** Instead of configuring 12 separate repos manually, OmniCut exposes **one unified FastMCP server & CLI** + **`SKILL.md` router** + **`stack.json`** manifest.

---

## How It Works Under the Hood

```mermaid
flowchart LR
    A["1. Input: URL / Raw Clip / Script"] --> B["2. Acquire: yt-dlp"]
    B --> C["3. Ear: faster-whisper / whisperX"]
    C --> D["4. Rough Cut: remove_silence + ghost-editor + makemyclip"]
    D --> E["5. Motion & 3D: Remotion (15) + Three.js (13) + motion-skills + hyperframes"]
    E --> F["6. Shorts & Auto: claude-shorts + openmontage + video-toolkit"]
    F --> G["7. Finish & QA: ffmpeg-skill + kdenlive + ffprobe + extract_frame"]
```

### Smart Tool Routing (Inside `mcp/video_director_server.py` & `SKILL.md`)
- **`faster-whisper` vs `whisperX`:** Use `faster-whisper` for fast daily SRTs (`4x` faster, low RAM); escalate to **`whisperX`** (`wav2vec2` forced phoneme alignment) when building **word-by-word karaoke / Hinglish captions**.
- **Deterministic Silence Removal (`remove_silence`):** Uses `ffmpeg silencedetect` to find pauses, builds exact `trim` + `atrim` filtergraphs (`setpts=PTS-STARTPTS`), and concats smoothly with `aac` audio.
- **Dual Mode (MCP + `--cli`):** Works natively as an MCP server (`fastmcp`) **and** as a zero-MCP CLI (`python mcp/video_director_server.py --cli ...`) so agents without MCP support can still drive the entire pipeline.

---

## Copy-Paste Prompt Cookbook (For Any Agent)

1. **Silence Cut + Captions:**
   > *"Use OmniCut to remove all pauses >0.4s from `raw.mp4`, transcribe word-level captions with whisperX, burn them in, probe duration, and show me a preview frame."*
2. **Podcast → Viral Vertical Shorts:**
   > *"Download `<YouTube URL>` via `download_media`, find the top 3 high-energy 45s moments, crop to `1080x1920`, and add animated `remotion-captions`."*
3. **Talking-Head Reel:**
   > *"Take `talking_head.mp4`, apply `ghost-editor` pacing + `makemyclip` retake removal, normalize loudness, and render with `libx264 -preset fast`."*
4. **3D / Motion Product Intro:**
   > *"Combine `threejs-skills` + `motion-skills` + `remotion-render` to build a 10s 1080p 60fps product reveal MP4 and verify frame `5.0s`."*
5. **One-Sentence Explainer Video:**
   > *"Use `claude-code-video-toolkit` / `openmontage` + `edge-tts` (`en-IN-PrabhatNeural`) to turn this script into a finished captioned video."*

---

## Quickstart

### 1. Clone & Verify
```powershell
git clone https://github.com/m4stanuj/omnicut.git
cd omnicut
.\scripts\verify.ps1        # Windows binary + skill health check
python scripts/demo.py      # Run live E2E synthetic clip demo
pytest -v                   # Run automated CI test suite
```
*(On Linux/macOS, run `bash scripts/install.sh` first.)*

### 2. Connect to Any AI Agent
- **Claude Code / Plugin Loaders:** Point to `.claude-plugin/plugin.json` (`omnicut`).
- **Antigravity / Codex / OpenCode:** Merge [`mcp_config.example.json`](mcp_config.example.json) into your `mcp_config.json` (with `fastmcp` installed).
- **Direct CLI:**
  ```bash
  python mcp/video_director_server.py --cli probe demo/demo_final.mp4
  python mcp/video_director_server.py --cli cut-silence raw.mp4 clean.mp4
  python mcp/video_director_server.py --cli frame clean.mp4 preview.png --t 0.5
  ```

---

## Credits, Inspiration & Upstream Ecosystem

OmniCut stands on the shoulders of these phenomenal open-source projects and creators. Full credit goes to every original author:

| # | Upstream Project | Creator / Repo | Role in OmniCut |
| :-: | :--- | :--- | :--- |
| **01** | **yt-dlp** | [`yt-dlp/yt-dlp`](https://github.com/yt-dlp/yt-dlp) | Reference video & audio acquisition from URLs |
| **02** | **Whisper & faster-whisper** | [`openai/whisper`](https://github.com/openai/whisper) · [`SYSTRAN/faster-whisper`](https://github.com/SYSTRAN/faster-whisper) | Multilingual speech-to-text (incl. Hindi/Hinglish) |
| **03** | **WhisperX** | [`m-bain/whisperX`](https://github.com/m-bain/whisperX) | Forced `wav2vec2` word-level timestamps for karaoke captions |
| **04** | **FFmpeg Skill** | [`kajisho5/ffmpeg-skill`](https://github.com/kajisho5/ffmpeg-skill) | 41 agentic FFmpeg trim, crop, loudness & check tools |
| **05** | **Ghost Editor** | [`kurbaitaev/ghost-editor`](https://github.com/kurbaitaev/ghost-editor) | Talking-head reel recipes & style templates |
| **06** | **Claude Shorts** | [`agricidaniel/claude-shorts`](https://github.com/agricidaniel/claude-shorts) | Long-form video to vertical Shorts with captions |
| **07** | **Hyperframes** | [`heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes) | Programmatic video frames & composition |
| **08** | **Remotion Skills** | [`remotion-dev/skills`](https://github.com/remotion-dev/skills) | 15 official React-based video, caption, map & render skills |
| **09** | **Motion Skills** | [`iart-ai/motion-skills`](https://github.com/iart-ai/motion-skills) | Motion design, Manim, GSAP & kinetic typography skills |
| **10** | **Three.js Skills** | [`cloudai-x/threejs-skills`](https://github.com/cloudai-x/threejs-skills) | 13 modular WebGL/R3F 3D shaders, lighting & animation skills |
| **11** | **Claude Code Video Toolkit** | [`digitalsamba/claude-code-video-toolkit`](https://github.com/digitalsamba/claude-code-video-toolkit) | Script, AI voiceover, music & render workflow |
| **12** | **Awesome Claude Video Skills** | [`zhuyansen/awesome-claude-video-skills`](https://github.com/zhuyansen/awesome-claude-video-skills) | Curated directory of 590+ security-graded video repos |
| **+** | **M4ST Studio Integrations** | Kdenlive/MLT (`melt`), `edge-tts`, MakeMyClip, OpenMontage | Timeline NLE rendering & neural voice synthesis |

*Inspired by `@aansh.ai`'s 12-repo AI video editing roundup and unified into a single verified, hardware-safe MCP + plugin stack by [Mast Anuj (`@m4stanuj`)](https://github.com/m4stanuj).*

---

## License
MIT — see [`LICENSE`](LICENSE). All upstream repositories retain their respective open-source licenses.
