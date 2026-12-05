---
name: spotify-lyric-card
description: Render glassmorphic Spotify-style lyric reels with particle/waveform motion and whisperX word-level timing.
---

# Spotify Lyric Card Recipe
1. Align song vocals word-by-word via `transcribe_words(audio_path, engine="whisperx")`.
2. Build a Remotion / Hyperframes 1080x1920 dark glassmorphic Spotify card with track progress bar and animated particles.
3. Highlight the active spoken word in sync with `word_timestamps`, staying inside safe margins (top `250px`, bottom `420px` clear).
4. Render a 4-frame contact sheet (`build_contact_sheet`) before exporting final MP4 (`libx264 -preset fast`).
