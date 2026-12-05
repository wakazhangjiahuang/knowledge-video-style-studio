#!/usr/bin/env bash
set -euo pipefail

# Single-video serial render helper (8GB RAM safe, uppercase HTTPS_PROXY ready)
PROJECT_DIR="${1:-./render_project}"
OUT_MP4="${2:-./output.mp4}"

if [ ! -d "$PROJECT_DIR" ]; then
  echo "Project directory not found: $PROJECT_DIR" >&2
  exit 1
fi

echo "[1/2] Rendering with HyperFrames CLI (serial mode)..."
(cd "$PROJECT_DIR" && npx -y hyperframes@latest render -o "$OUT_MP4")

echo "[2/2] Running independent ffprobe QA Gate B..."
python3 "$(dirname "$0")/verify_video.py" "$OUT_MP4"
