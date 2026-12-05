#!/usr/bin/env python3
"""Extract objective media specs, scene cuts, and loudness from a reference video."""
import argparse
import json
import re
import subprocess
import sys

def analyze(video_path: str, scene_threshold: float = 0.35) -> dict:
    probe_raw = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size,bit_rate:stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,duration,sample_rate,channels",
        "-of", "json", video_path
    ], text=True)
    probe = json.loads(probe_raw)
    v_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), {})

    sc = subprocess.run(
        ["ffmpeg", "-i", video_path, "-vf", f"select='gt(scene,{scene_threshold})',showinfo", "-f", "null", "-"],
        capture_output=True, text=True
    )
    cuts = [round(float(x), 3) for x in re.findall(r"pts_time:([0-9.]+)", sc.stderr)]

    vol = subprocess.run(
        ["ffmpeg", "-i", video_path, "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True
    )
    mean_db = re.search(r"mean_volume:\s*([-0-9.]+)\s*dB", vol.stderr)
    max_db = re.search(r"max_volume:\s*([-0-9.]+)\s*dB", vol.stderr)

    v_dur = float(v_stream.get("duration") or probe.get("format", {}).get("duration") or 0)
    a_dur = float(a_stream.get("duration") or 0) if a_stream else 0.0
    segment_count = len(cuts) + 1
    avg_pacing = round(v_dur / segment_count, 2) if segment_count else 0

    return {
        "video_path": video_path,
        "resolution": f"{v_stream.get('width', 0)}x{v_stream.get('height', 0)}",
        "r_frame_rate": v_stream.get("r_frame_rate"),
        "avg_frame_rate": v_stream.get("avg_frame_rate"),
        "video_duration_sec": round(v_dur, 3),
        "audio_duration_sec": round(a_dur, 3),
        "av_drift_ms": round(abs(v_dur - a_dur) * 1000, 1) if a_stream else None,
        "has_audio": bool(a_stream),
        "mean_volume_db": float(mean_db.group(1)) if mean_db else None,
        "max_volume_db": float(max_db.group(1)) if max_db else None,
        "scene_cuts_sec": cuts,
        "segment_count": segment_count,
        "avg_segment_sec": avg_pacing,
    }

def main():
    p = argparse.ArgumentParser(description="Analyze reference video metrics via ffprobe/ffmpeg")
    p.add_argument("video", help="Path to MP4 video")
    p.add_argument("--threshold", type=float, default=0.35, help="Scene cut threshold (default 0.35)")
    args = p.parse_args()
    print(json.dumps(analyze(args.video, args.threshold), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
