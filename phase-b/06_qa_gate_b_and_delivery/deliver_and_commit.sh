#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" != 3 ]]; then
  echo "Usage: deliver_and_commit.sh <output.mp4> <approved-script.md> <subtitles.srt>" >&2
  exit 2
fi
module_dir="$(dirname "$0")"
python3 "$module_dir/verify_video.py" "$1" --script "$2" --srt "$3"
python3 "$module_dir/extract_safety_frames.py" "$1" --out-dir ./qa_frames
echo "Automated measurements passed. Review the safety frames and final video before approval and Git archiving."
