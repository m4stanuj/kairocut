---
name: red-rap-captions
description: High-contrast kinetic crimson/dark rap & hype lyric typography synced to exact spoken words and bass hits.
---

# Red Rap Kinetic Captions Recipe
1. Extract word timings (`whisperX`) + bass/beat peaks (`detect_beats`).
2. Use bold condensed display typography on dark `#09090b` with `#ef4444` accent word pops landing on beat hits.
3. Keep all visual pops `0.1s` fade-out and verify 3 snapshots via `extract_frame` / `build_contact_sheet`.
