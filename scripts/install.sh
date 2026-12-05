#!/usr/bin/env bash
set -euo pipefail
SKILLS_DIR="${HOME}/.gemini/config/skills"
mkdir -p "$SKILLS_DIR"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

REPOS=(
  "ffmpeg-skill|https://github.com/kajisho5/ffmpeg-skill.git"
  "ghost-editor|https://github.com/kurbaitaev/ghost-editor.git"
  "claude-shorts|https://github.com/agricidaniel/claude-shorts.git"
  "hyperframes|https://github.com/heygen-com/hyperframes.git"
  "motion-skills|https://github.com/iart-ai/motion-skills.git"
  "threejs-skills|https://github.com/cloudai-x/threejs-skills.git"
  "claude-code-video-toolkit|https://github.com/digitalsamba/claude-code-video-toolkit.git"
  "awesome-claude-video-skills|https://github.com/zhuyansen/awesome-claude-video-skills.git"
)

for entry in "${REPOS[@]}"; do
  name="${entry%%|*}"
  url="${entry#*|}"
  if [ ! -d "$SKILLS_DIR/$name" ]; then
    git clone --depth 1 -q "$url" "$TMP_DIR/$name"
    mkdir -p "$SKILLS_DIR/$name"
    cp -r "$TMP_DIR/$name"/* "$SKILLS_DIR/$name"/ 2>/dev/null || true
    echo "Installed $name"
  else
    echo "Already present: $name"
  fi
done
echo "Done. Ensure yt-dlp, ffmpeg, ffprobe, and fastmcp are installed in your Python env."
