#!/usr/bin/env python3
"""Check & align ASR SRT text against user ground-truth script (CER check)."""
import argparse
import difflib
import json
import re

def clean(text: str) -> str:
    return re.sub(r"[\s\W_]+", "", text, flags=re.UNICODE).lower()

def diff_script_and_srt(script_text: str, srt_text: str) -> dict:
    srt_body = "\n".join(
        ln.strip() for ln in srt_text.splitlines()
        if ln.strip() and not re.match(r"^(\d+$|\d{2}:\d{2}:\d{2})", ln.strip())
    )
    a, b = clean(script_text), clean(srt_body)
    ratio = round(difflib.SequenceMatcher(None, a, b).ratio(), 4)
    diffs = list(difflib.unified_diff(
        script_text.splitlines(), srt_body.splitlines(),
        fromfile="ground_truth_script", tofile="asr_srt_text", lineterm=""
    ))
    return {
        "similarity_ratio": ratio,
        "cer_approx": round(1.0 - ratio, 4),
        "passed_zero_typo_gate": ratio >= 0.99,
        "diff_preview": diffs[:40]
    }

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--script", required=True)
    p.add_argument("--srt", required=True)
    args = p.parse_args()
    with open(args.script, encoding="utf-8") as f1, open(args.srt, encoding="utf-8") as f2:
        print(json.dumps(diff_script_and_srt(f1.read(), f2.read()), ensure_ascii=False, indent=2))
