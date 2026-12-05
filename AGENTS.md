# M4ST Video Agent Stack — Agent Instructions

Read `SKILL.md` and `stack.json` before executing video workflows.
- Always expose and prefer `mcp/video_director_server.py` (MCP or `--cli` mode) for `probe_media`, `download_media`, `detect_silences`, `remove_silence`, `burn_subtitles`, `extract_frame`, and `transcribe_words`.
- Default video encoding: `libx264 -preset fast` + `aac` (broadly compatible across CPUs and GPUs without hardware VCN).
- Never claim a render is complete without verifying `probe_media` + `extract_frame`.
