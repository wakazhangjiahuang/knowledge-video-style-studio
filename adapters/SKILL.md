---
name: knowledge-video-style-studio
description: Two-phase knowledge talking-head video workflow. Phase A extracts a reusable pure-Markdown style template (style_spec.md) from any uploaded reference video without locking absolute timestamps or card counts. Phase B takes a new talking-head script, source materials, and a style_spec.md to generate a dynamic SHOTBOOK.json, HyperFrames HTML/CSS motion code, and ffprobe QA checks. Use when the user uploads a reference video to make a reusable video style template, wants to produce a talking-head knowledge video in a matched style, or asks to verify rendered video specs and subtitle alignment.
allowed-tools: execute_bash view_file write_to_file google:show_file
---
# knowledge-video-style-studio

Turn any reference short video into a reusable pure-Markdown style specification (Phase A), and dynamically compile new talking-head scripts plus source materials into matched-style `SHOTBOOK.json` plans, HyperFrames code, and verified outputs (Phase B).

## When to Use

- The user uploads a reference video and asks to extract a reusable style template or prompt specification.
- The user provides a new talking-head script, source materials, and a style template (`style_spec.md`) to plan or generate a knowledge video.
- The user asks to audit a rendered talking-head video for FPS constancy, A/V sync drift, loudness, scene pacing, or subtitle fidelity against the original script.

## Phase A: Reference Video to Reusable Style Template

Follow these steps when the user uploads a reference video to create a reusable template:

1. Run `scripts/analyze_video.py <video_path>` using `execute_bash` to extract objective metrics (resolution, FPS, video/audio duration, A/V drift, loudness, scene-cut timestamps, and average visual pacing).
2. Inspect the uploaded video directly to identify its color palette (HEX), typography hierarchy, safe zones (face/eye clearance and bottom subtitle margin), A/B-roll switching rhythm, and recurring visual card archetypes.
3. Read `references/style_spec_template.md` and compile a standalone pure-Markdown `style_spec.md` file.
4. Keep visual tokens, safe zones, relative motion delays (for example `+60ms`, `+150ms`), and pitfalls fixed, while keeping absolute timestamps, card counts (`N`), shot order, and copy strictly unfixed so Phase B adapts to any future script.
5. Verify Gate A mentally and structurally: confirm a cold-start agent with zero prior chat context could use this `style_spec.md` alone on a 20-second unseen script without asking for missing visual rules.

## Phase B: Dynamic Script + Sources to Matched Video Plan

Follow these steps when the user supplies a new script, source materials, and a `style_spec.md`:

1. Read `references/shotbook_schema.json` and the target `style_spec.md`.
2. Enforce the audio-first rule: confirm whether the user supplied a complete audio/video track or intends to synthesize speech via external TTS. Never lock absolute shot times before audio timestamps exist; if audio is not yet uploaded, output relative beat anchors tied to exact spoken trigger keywords.
3. Treat the user's original script as the single ground truth for subtitles (`CER = 0%`). Instruct local `faster-whisper` runs to supply millisecond timestamps only, aligned back onto the original script text.
4. Dynamically choose card archetypes and item counts (`N`) from the `style_spec.md` menu based on each paragraph's logical structure (parallel points, contrast, data highlight, or metaphor).
5. Output `SHOTBOOK.json` plus clean HyperFrames-compatible HTML/CSS/JS component code (2D canvas/CSS preferred for 8GB RAM safety, single-render serial execution).
6. If the user uploads a rendered MP4 for verification, run `scripts/verify_video.py <mp4_path>` (with `--script` and `--srt` when provided) and report objective pass/fail results.

## Gotchas

- Never hardcode absolute timestamps from a reference video into a Phase A `style_spec.md`; record only relative pacing ranges and internal stagger delays.
- Never trust raw ASR text for Chinese proper nouns or English acronyms; always align timestamps back to the user's ground-truth script.
- On 8GB RAM machines, instruct local HyperFrames renders to run one video at a time using 2D math/CSS rather than concurrent 3D WebGL canvases.
- Always remind the user to run `/clear` (or open a fresh session) between visual coding and sound/BGM mixing, and to `git commit` after each approved visual pass.
