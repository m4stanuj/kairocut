---
name: kairocut
description: KairoCut unified router for the 12+ repo AI Video Production Studio + 5 viral style recipes (beat-transition-edit, spotify-lyric-card, red-rap-captions, podcast-shorts-safezone, documentary-paint-reel).
---

# KairoCut — Universal AI Video Director

1. **Read `stack.json`** first to locate tools, encoding defaults (`libx264 -preset fast`), and style recipes (`skills/`).
2. **Enforce 9:16 Safe Zone:** On vertical `1080x1920` reels/shorts, keep all captions and graphics out of the **top `250px`** and **bottom `420px`** (`safe_zone_9x16=True`).
3. **Snapshot-First QA (Never Render Blind):**
   - Always run `build_contact_sheet(video_path, "preview_sheet.png")` or `extract_frame(...)` and inspect visually before final high-res export.
4. **Pick Pipeline / Style Recipe:**
   - **Beat-synced cuts:** `skills/beat-transition-edit` + `detect_beats()`
   - **Spotify glassmorphic lyric reel:** `skills/spotify-lyric-card` + `transcribe_words(engine="whisperx")`
   - **High-contrast rap captions:** `skills/red-rap-captions`
   - **Podcast → Shorts:** `skills/podcast-shorts-safezone` + `download_media()` + `remove_silence()`
   - **Documentary / painted storyteller:** `skills/documentary-paint-reel` + `edge-tts`
   - **3D / Motion scenes:** `remotion-*` + `motion-skills` + `threejs-skills-*` + `hyperframes`
