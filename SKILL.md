---
name: m4st-video-agent-stack
description: Unified router for the 12-repo M4ST AI Video Production Stack (yt-dlp, faster-whisper, whisperX, ffmpeg-skill, ghost-editor, claude-shorts, hyperframes, Remotion, motion-skills, threejs-skills, claude-code-video-toolkit, kdenlive-studio).
---

# M4ST Video Agent Stack — Universal Agent Router

1. **Read `stack.json`** first to locate installed binaries (`yt-dlp`, `ffmpeg`, `ffprobe`, `whisperx`) and skill directories.
2. **Select Pipeline by Goal:**
   - **Download footage / B-roll:** `yt-dlp`
   - **Fast transcript / SRT / TTS:** `m4st-audio` (`faster-whisper` + `edge-tts`)
   - **Millisecond-exact karaoke / Hinglish word alignment:** `whisperx`
   - **Talking-head reels:** `ghost-editor` + `makemyclip`
   - **Long video → vertical Shorts:** `claude-shorts` + `remotion-captions`
   - **Motion graphics / 3D scenes:** `remotion-*` + `motion-skills` + `threejs-skills-*` + `hyperframes`
   - **End-to-end script → render:** `claude-code-video-toolkit` / `openmontage`
   - **Final cut, loudness, burn-in, encode:** `ffmpeg-skill` / `kdenlive-studio` (`libx264 -preset fast`)
3. **Always Verify Output:** Probe rendered `.mp4` with `ffprobe` and inspect duration, resolution, audio stream, and a sample frame before reporting done.
