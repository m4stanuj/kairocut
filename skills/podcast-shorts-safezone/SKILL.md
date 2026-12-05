---
name: podcast-shorts-safezone
description: Turn long-form podcasts/streams into vertical 9:16 Shorts/Reels with silence removal, safe-zone captions, and contact-sheet verification.
---

# Podcast Shorts (9:16 Safe-Zone) Recipe
1. Acquire source via `download_media(url)` and trim dead air via `remove_silence()`.
2. Transcribe with `faster-whisper` or `whisperX` (`transcribe_words`).
3. Crop/reframe to `1080x1920` and burn captions using `burn_subtitles(..., safe_zone_9x16=True)` (clears top `250px` & bottom `420px`).
4. Verify with `probe_media()` + `build_contact_sheet()` before delivering final MP4.
