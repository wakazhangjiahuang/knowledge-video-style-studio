#!/usr/bin/env bash
set -euo pipefail

project_dir="${1:-./render_project}"
output="$(python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).resolve())' "${2:-./output.mp4}")"
if [[ ! -d "$project_dir" ]]; then
  echo "Project directory not found: $project_dir" >&2
  exit 1
fi
(cd "$project_dir" && npx -y hyperframes@latest render -o "$output")
python3 "$(dirname "$0")/verify_video.py" "$output"
