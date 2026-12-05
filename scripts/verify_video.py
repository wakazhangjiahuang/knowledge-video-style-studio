#!/usr/bin/env python3
"""Measure media delivery checks with FFmpeg and compare optional final subtitles."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import subprocess
import sys

from align_subtitles import diff_script_and_srt


def probe(video_path, *arguments):
    output = subprocess.check_output(
        ["ffprobe", "-v", "error", *arguments, "-of", "json", str(video_path)], text=True
    )
    return json.loads(output)


def inspect_frames(video_path, stream, expected_fps):
    frames = probe(video_path, "-select_streams", "v:0", "-show_frames",
                   "-show_entries", "frame=best_effort_timestamp").get("frames", [])
    try:
        timestamps = [int(frame["best_effort_timestamp"]) for frame in frames]
        clock = Fraction(stream["time_base"])
        expected_ticks = 1 / (Fraction(str(expected_fps)) * clock)
        rate = Fraction(stream["avg_frame_rate"])
    except (KeyError, ValueError, ZeroDivisionError):
        return {"frame_count": len(frames), "fps": None, "intervals_passed": False}
    allowed = {math.floor(expected_ticks), math.ceil(expected_ticks)} - {0}
    intervals_passed = len(timestamps) >= 2 and all(
        next_pts - pts in allowed for pts, next_pts in zip(timestamps, timestamps[1:])
    )
    return {"frame_count": len(frames), "fps": float(rate), "intervals_passed": intervals_passed}


def duration(stream):
    try:
        return Fraction(stream["duration_ts"]) * Fraction(stream["time_base"])
    except (KeyError, ValueError, ZeroDivisionError):
        try:
            return Fraction(stream["duration"])
        except (KeyError, ValueError, ZeroDivisionError):
            return None


def measure_lufs(video_path):
    process = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(video_path), "-map", "0:a:0",
         "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    match = re.search(r'\{\s*"input_i".*?\}', process.stderr, re.DOTALL)
    if process.returncode or not match:
        return None
    loudness = float(json.loads(match.group())["input_i"])
    return loudness if math.isfinite(loudness) else None


def verify(video_path, expected_fps=60.0, max_drift_ms=80.0, script_path=None, srt_path=None):
    video_path = Path(video_path).resolve()
    metadata = probe(video_path, "-show_streams",
                     "-show_entries", "stream=codec_type,time_base,avg_frame_rate,duration_ts,duration")
    streams = metadata.get("streams", [])
    video = next((stream for stream in streams if stream["codec_type"] == "video"), None)
    audio = next((stream for stream in streams if stream["codec_type"] == "audio"), None)
    if video is None:
        return {"passed": False, "error": "Missing video stream"}

    frames = inspect_frames(video_path, video, expected_fps)
    correct_rate = frames["fps"] is not None and abs(frames["fps"] - expected_fps) <= 0.005
    checks = [
        {"name": "fps_constancy", "passed": correct_rate and frames["intervals_passed"],
         "actual": frames["fps"], "expected": expected_fps,
         "frame_count": frames["frame_count"], "intervals_passed": frames["intervals_passed"]},
        {"name": "audio_stream_present", "passed": audio is not None,
         "actual": audio is not None, "expected": True},
    ]
    if audio is not None:
        video_duration, audio_duration = duration(video), duration(audio)
        has_duration = video_duration is not None and audio_duration is not None
        difference = abs(video_duration - audio_duration) * 1000 if has_duration else None
        lufs = measure_lufs(video_path)
        checks.extend([
            {"name": "av_sync_drift_ms", "passed": difference is not None and difference < Fraction(str(max_drift_ms)),
             "actual": round(float(difference), 3) if difference is not None else None,
             "expected": f"< {max_drift_ms} ms"},
            {"name": "integrated_loudness_lufs", "passed": lufs is not None and -18 <= lufs <= -14,
             "actual": lufs, "expected": "-16 ± 2 LUFS"},
        ])

    subtitles_tested = bool(script_path and srt_path)
    if subtitles_tested:
        script = Path(script_path).read_text(encoding="utf-8-sig")
        srt = Path(srt_path).read_text(encoding="utf-8-sig")
        result = diff_script_and_srt(script, srt)
        checks.append({
            "name": "subtitle_ground_truth_match", "passed": result["passed_zero_typo_gate"],
            "actual": result["cer"], "character_edits": result["character_edits"],
            "expected": "CER = 0 after removing punctuation, whitespace, and case differences",
        })
    return {
        "video_path": str(video_path), "passed": all(check["passed"] for check in checks),
        "checks": checks, "subtitles_tested": subtitles_tested, "manual_review_required": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", help="Rendered MP4 path")
    parser.add_argument("--fps", type=float, default=60.0)
    parser.add_argument("--max-drift-ms", type=float, default=80.0)
    parser.add_argument("--script", help="Approved narration script")
    parser.add_argument("--srt", help="Delivery subtitle file")
    args = parser.parse_args()
    if bool(args.script) != bool(args.srt):
        parser.error("--script and --srt must be provided together")
    result = verify(args.video, args.fps, args.max_drift_ms, args.script, args.srt)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
