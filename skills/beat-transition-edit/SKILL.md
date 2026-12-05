---
name: beat-transition-edit
description: Cut clips & photos on exact music beats/drops (detect_beats), preserve slow zoom continuity, enforce 9:16 safe margins, and show a 2x2 contact sheet before final render.
---

# Beat-Transition Edit Recipe
1. Run `detect_beats(song_path)` to extract BPM and exact hit timestamps.
2. Cut/alternate input video clips and photos on beat hits, keeping a smooth Ken Burns slow zoom per photo.
3. Enforce Instagram 9:16 (`1080x1920`) safe margins (no text inside top `250px` or bottom `420px`).
4. **Snapshot-First QA:** Run `build_contact_sheet(draft_mp4, "preview_sheet.png")` and verify visually before final render.
