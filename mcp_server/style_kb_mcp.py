#!/usr/bin/env python3
"""Lightweight zero-dependency stdio MCP Server (style-kb-mcp) for Knowledge Video Style KB."""
import json
import subprocess
import sys
from pathlib import Path

from style_store import ROOT, save_style, style_path, style_records

VERIFY_SCRIPT = ROOT / "scripts" / "verify_video.py"

TOOLS = [
    {
        "name": "list_style_templates",
        "description": "List all available style templates stored in the local repository checkout.",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_style_spec",
        "description": "Read the full pure-Markdown style_spec.md for a given style_id.",
        "inputSchema": {
            "type": "object",
            "required": ["style_id"],
            "properties": {"style_id": {"type": "string", "description": "Folder name under templates/"}}
        }
    },
    {
        "name": "save_style_template",
        "description": "Save or update a pure-Markdown style_spec.md into templates/<style_id>/style_spec.md.",
        "inputSchema": {
            "type": "object",
            "required": ["style_id", "md_content"],
            "properties": {
                "style_id": {"type": "string"},
                "md_content": {"type": "string"}
            }
        }
    },
    {
        "name": "verify_video_output",
        "description": "Measure video frame timing, audio duration difference and integrated LUFS. Compare delivery subtitles when both the approved script and SRT are supplied.",
        "inputSchema": {
            "type": "object",
            "required": ["mp4_path"],
            "properties": {
                "mp4_path": {"type": "string"},
                "script_path": {"type": "string"},
                "srt_path": {"type": "string"}
            }
        }
    }
]

def call_tool(name: str, args: dict) -> dict:
    if name == "list_style_templates":
        return {"templates": [{key: value for key, value in record.items() if key != "content"}
                              for record in style_records()]}

    if name == "get_style_spec":
        sid = args["style_id"]
        return {"style_id": sid, "content": style_path(sid).read_text(encoding="utf-8")}

    if name == "save_style_template":
        return save_style(args["style_id"], args["md_content"])

    if name == "verify_video_output":
        video = Path(args["mp4_path"]).expanduser().resolve()
        cmd = [sys.executable, str(VERIFY_SCRIPT), str(video)]
        if args.get("script_path"):
            cmd += ["--script", args["script_path"]]
        if args.get("srt_path"):
            cmd += ["--srt", args["srt_path"]]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        try:
            return json.loads(proc.stdout)
        except Exception:
            return {"passed": False, "stdout": proc.stdout, "stderr": proc.stderr}

    return {"error": f"Unknown tool: {name}"}

def handle_message(msg: dict):
    req_id = msg.get("id")
    method = msg.get("method")
    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "style-kb-mcp", "version": "1.0.0"}
            }
        }
    if req_id is None:
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params", {})
        try:
            res = call_tool(params.get("name", ""), params.get("arguments", {}))
        except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
            res = {"error": str(exc)}
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {"isError": "error" in res, "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]}
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            resp = handle_message(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
