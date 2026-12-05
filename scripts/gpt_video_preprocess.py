#!/usr/bin/env python3
"""Preprocess a reference MP4 into GPT-friendly evidence: contact_sheet.jpg + metrics.json."""
import argparse
import json
import os
import re
import subprocess

def preprocess(video_path: str, out_dir: str, cols: int = 4, fps_sample: float = 0.75):
    os.makedirs(out_dir, exist_ok=True)
    probe_raw = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,avg_frame_rate,duration",
        "-of", "json", video_path
    ], text=True)
    probe = json.loads(probe_raw)
    v = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})

    sc = subprocess.run(
        ["ffmpeg", "-i", video_path, "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"],
        capture_output=True, text=True
    )
    cuts = [round(float(x), 3) for x in re.findall(r"pts_time:([0-9.]+)", sc.stderr)]

    sheet_path = os.path.join(out_dir, "contact_sheet.jpg")
    subprocess.run([
        "ffmpeg", "-y", "-i", video_path,
        "-vf", f"fps={fps_sample},scale=360:-1,tile={cols}x4",
        "-frames:v", "1", sheet_path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    metrics = {
        "resolution": f"{v.get('width', 0)}x{v.get('height', 0)}",
        "fps": v.get("avg_frame_rate"),
        "duration_sec": round(float(probe.get("format", {}).get("duration", 0)), 3),
        "scene_cuts_sec": cuts,
        "avg_segment_sec": round(float(probe.get("format", {}).get("duration", 0)) / (len(cuts) + 1), 2)
    }
    metrics_path = os.path.join(out_dir, "metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    print(f"Done! Upload these 2 files to ChatGPT/Codex:\n  - {sheet_path}\n  - {metrics_path}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", help="Reference MP4 path")
    p.add_argument("--out", default="./gpt_phase_a_input", help="Output folder")
    args = p.parse_args()
    preprocess(args.video, args.out)
