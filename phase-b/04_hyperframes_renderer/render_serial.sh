#!/usr/bin/env bash
set -euo pipefail

module_dir="$(cd "$(dirname "$0")" && pwd)"
exec bash "$module_dir/../../scripts/render_hyperframes.sh" "${1:-$module_dir/starter_composition}" "${2:-./output_60fps.mp4}"
