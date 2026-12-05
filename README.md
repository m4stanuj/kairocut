# M4ST Video Agent Stack (All-in-One AI Video Production Studio)

Turn any coding agent (**Antigravity**, **Claude Code**, **Codex**, **OpenCode**) into an end-to-end **AI Video Production Studio** — from downloading footage and word-level transcription to talking-head cuts, animated captions, 3D/Motion graphics, and final FFmpeg/Remotion rendering.

---

## Architecture

```text
Input (URL / Raw Footage / Script)
  ├─► 1. Acquire      : yt-dlp
  ├─► 2. Transcribe   : faster-whisper (fast CPU/GPU) + whisperX (word-level karaoke alignment)
  ├─► 3. Rough Cut    : makemyclip (silence/retake removal) + ghost-editor (talking-head styles)
  ├─► 4. Motion & 3D  : Remotion (15 skills) + Three.js (13 skills) + motion-skills + hyperframes
  ├─► 5. Shorts/Reels : claude-shorts + openmontage (13 YAML pipelines) + claude-code-video-toolkit
  └─► 6. Finish/Render: ffmpeg-skill (41 tools) + kdenlive-studio (melt.exe) + edge-tts
```

## Included 12+ Core Components
1. **`yt-dlp/yt-dlp`** — Download reference footage, audio, and B-roll from any URL.
2. **`faster-whisper` (`m4st-audio`)** — Fast speech-to-text with `word_timestamps=True` + `edge-tts` voiceovers.
3. **`m-bain/whisperX`** — Forced `wav2vec2` phoneme alignment for millisecond-exact Hinglish/English karaoke captions.
4. **`kajisho5/ffmpeg-skill`** — 41-tool FFmpeg suite (probe, trim, crop, loudness, subtitle burn, render).
5. **`kurbaitaev/ghost-editor`** — Talking-head reel editor with reusable templates, styles, and recipes.
6. **`agricidaniel/claude-shorts`** — Long-form video to vertical Shorts with animated captions.
7. **`heygen-com/hyperframes`** — Programmatic video frames & composition toolkit.
8. **`remotion-dev/skills` (15 skills)** — Captions, maps, markup, motion graphics, Studio, and headless render.
9. **`iart-ai/motion-skills`** — Motion design choreography and animation patterns.
10. **`cloudai-x/threejs-skills` (13 skills)** — Shaders, lighting, R3F, postprocessing, geometry, and animation.
11. **`digitalsamba/claude-code-video-toolkit`** — Script, AI voice, music, and render from one prompt.
12. **`zhuyansen/awesome-claude-video-skills`** — Curated index of 590+ security-graded video skills.

## Quickstart (Windows)
```powershell
# 1. Verify local binaries & environments
.\scripts\verify.ps1

# 2. Install/update missing tools (yt-dlp, whisperx, skills)
.\scripts\install.ps1
```

## Hardware Notes
- Optimized for **Windows 11 + AMD Ryzen / CPU `libx264` (`-preset fast -threads 16`)** (safe even on GPUs without a hardware VCN encoder like Radeon RX 6500M).
- Read `SKILL.md` and `stack.json` in any AI agent to auto-discover all tools and pipelines.
