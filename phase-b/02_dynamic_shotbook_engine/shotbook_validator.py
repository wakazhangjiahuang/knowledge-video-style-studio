#!/usr/bin/env python3
"""Check SHOTBOOK draft structure and timing before the local render."""
import argparse
import json
import math
from pathlib import Path
import sys


def validate_shotbook(path, require_timing=False):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {"passed": False, "errors": ["SHOTBOOK must be a JSON object."]}
    errors = []
    for key in ("project_id", "style_id"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(f"{key} must be text.")
    canvas, audio, shots = (data.get(key) for key in ("canvas", "audio", "shots"))
    if not isinstance(canvas, dict):
        errors.append("canvas is required.")
    elif any(type(canvas.get(key)) is not int or canvas[key] < 1 for key in ("width", "height", "fps")):
        errors.append("canvas width, height and fps must be positive integers.")
    duration = audio.get("duration_sec") if isinstance(audio, dict) else None
    if type(duration) not in (int, float) or not math.isfinite(duration) or duration < 0:
        errors.append("audio.duration_sec must be a non-negative number.")
        duration = 0
    if require_timing and (duration <= 0 or not isinstance(audio.get("source_path"), str)
                           or not audio["source_path"].strip()):
        errors.append("Render checks require measured audio duration and an audio source.")
    if not isinstance(shots, list) or not shots:
        return {"passed": False, "errors": errors + ["shots must be a non-empty array."]}

    seen = set()
    previous_end = 0
    intervals = []
    for index, shot in enumerate(shots, 1):
        if not isinstance(shot, dict):
            errors.append(f"Shot {index} must be an object.")
            continue
        shot_id = shot.get("shot_id")
        if not isinstance(shot_id, str) or not shot_id.strip() or shot_id in seen:
            errors.append(f"Shot {index} needs a unique ID.")
        else:
            seen.add(shot_id)
        if shot.get("role") not in ("A-roll", "B-roll", "Overlay"):
            errors.append(f"Shot {index} needs a supported role.")
        for key in ("archetype", "trigger_keyword"):
            if not isinstance(shot.get(key), str) or not shot[key].strip():
                errors.append(f"Shot {index} needs {key}.")
        if not isinstance(shot.get("payload"), dict):
            errors.append(f"Shot {index} needs a payload object.")
        start, end = shot.get("start_ms"), shot.get("end_ms")
        if start is None and end is None and not require_timing:
            continue
        if type(start) is not int or type(end) is not int or not 0 <= start < end:
            errors.append(f"Shot {index} needs an increasing integer millisecond range.")
            continue
        if start < previous_end:
            errors.append(f"Shot {index} overlaps or is out of order.")
        if duration and end > round(duration * 1000):
            errors.append(f"Shot {index} ends after the measured audio duration.")
        previous_end = end
        intervals.append((end - start) / 1000)
    return {
        "passed": not errors, "shot_count": len(shots), "timed_shots": len(intervals),
        "avg_shot_sec": round(sum(intervals) / len(intervals), 2) if intervals else None,
        "errors": errors,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shotbook")
    parser.add_argument("--require-timing", action="store_true")
    args = parser.parse_args()
    result = validate_shotbook(args.shotbook, args.require_timing)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["passed"] else 1)
