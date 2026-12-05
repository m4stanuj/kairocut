# KairoCut — Agent Instructions

Read `SKILL.md` and `stack.json` before executing video workflows.
- Always expose and prefer `mcp/video_director_server.py` (MCP or `--cli` mode) for `probe_media`, `download_media`, `detect_silences`, `detect_beats`, `remove_silence`, `burn_subtitles`, `extract_frame`, `build_contact_sheet`, and `transcribe_words`.
- Follow the **Snapshot-First** rule: generate `build_contact_sheet` / `extract_frame` before final render, and keep 9:16 captions out of top `250px` and bottom `420px`.
- Default video encoding: `libx264 -preset fast` + `aac` (broadly compatible across CPUs and GPUs without hardware VCN).
