---
name: beat-transition-edit
description: Cut clips and photos on musical cues, preserve slow zoom continuity, and review a 9:16 draft before export.
---

# Beat-Transition Edit Recipe
1. Run `detect_beats(song_path)` to get candidate hit times. Librosa reports a tempo estimate. The FFmpeg fallback reports energy onsets without a tempo estimate. Listen and move cuts to the best frames around the strongest hits.
2. Cut/alternate input video clips and photos on beat hits, keeping a smooth Ken Burns slow zoom per photo.
3. Enforce Instagram 9:16 (`1080x1920`) safe margins (no text inside top `250px` or bottom `420px`).
4. **Snapshot-First QA:** Run `build_contact_sheet(draft_mp4, "preview_sheet.png")` and verify visually before final render.
5. To render the original example, run `python scripts/showcase.py --scene beat`.
