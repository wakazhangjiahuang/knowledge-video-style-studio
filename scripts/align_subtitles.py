#!/usr/bin/env python3
"""Compare the delivery subtitle text with its approved script."""
import argparse
import difflib
import json
import re

TIMECODE = re.compile(r"^\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->")


def clean(text):
    return "".join(char for char in text.lower() if char.isalnum())


def subtitle_text(srt_text):
    lines = [line.strip() for line in srt_text.lstrip("\ufeff").splitlines()]
    return "\n".join(
        line for index, line in enumerate(lines)
        if line and not TIMECODE.match(line)
        and not (line.isascii() and line.isdecimal() and index + 1 < len(lines)
                 and TIMECODE.match(lines[index + 1]))
    )


def edit_distance(source, target):
    previous = list(range(len(target) + 1))
    for position, char in enumerate(source, 1):
        row = [position]
        for index, other in enumerate(target):
            row.append(min(previous[index + 1] + 1,
                           row[index] + 1,
                           previous[index] + (char != other)))
        previous = row
    return previous[-1]


def diff_script_and_srt(script_text, srt_text):
    body = subtitle_text(srt_text)
    truth, hypothesis = clean(script_text), clean(body)
    edits = edit_distance(truth, hypothesis)
    cer = edits / len(truth) if truth else None
    return {
        "character_edits": edits,
        "cer": cer,
        "cer_approx": cer,
        "similarity_ratio": difflib.SequenceMatcher(None, truth, hypothesis).ratio(),
        "passed_zero_typo_gate": bool(truth and hypothesis and edits == 0),
        "diff_preview": list(difflib.unified_diff(
            script_text.splitlines(), body.splitlines(),
            fromfile="ground_truth_script", tofile="srt_text", lineterm=""
        ))[:40],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--script", required=True)
    parser.add_argument("--srt", required=True)
    args = parser.parse_args()
    with open(args.script, encoding="utf-8") as source, open(args.srt, encoding="utf-8-sig") as srt:
        print(json.dumps(diff_script_and_srt(source.read(), srt.read()), ensure_ascii=False, indent=2))
