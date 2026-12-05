#!/usr/bin/env python3
"""Lightweight zero-dependency stdio MCP Server (style-kb-mcp) for Knowledge Video Style KB."""
import json
import os
import sys
import subprocess

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATES_DIR = os.path.join(REPO_ROOT, "templates")
VERIFY_SCRIPT = os.path.join(REPO_ROOT, "scripts", "verify_video.py")

TOOLS = [
    {
        "name": "list_style_templates",
        "description": "List all available style templates stored in the GitHub knowledge base.",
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
        "description": "Run QA Gate B (ffprobe 60fps constancy, A/V sync drift, loudness, optional script diff) on an MP4.",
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
        os.makedirs(TEMPLATES_DIR, exist_ok=True)
        items = []
        for entry in sorted(os.listdir(TEMPLATES_DIR)):
            spec = os.path.join(TEMPLATES_DIR, entry, "style_spec.md")
            if os.path.isfile(spec):
                with open(spec, "r", encoding="utf-8") as f:
                    first_line = f.readline().strip().lstrip("# ")
                items.append({"style_id": entry, "title": first_line, "path": f"templates/{entry}/style_spec.md"})
        return {"templates": items}

    if name == "get_style_spec":
        sid = os.path.basename(args["style_id"])
        spec = os.path.join(TEMPLATES_DIR, sid, "style_spec.md")
        if not os.path.isfile(spec):
            return {"error": f"Style template not found: {sid}"}
        with open(spec, "r", encoding="utf-8") as f:
            return {"style_id": sid, "content": f.read()}

    if name == "save_style_template":
        sid = "".join(c for c in args["style_id"] if c.isalnum() or c in ("-", "_"))
        if not sid:
            return {"error": "Invalid style_id"}
        target_dir = os.path.join(TEMPLATES_DIR, sid)
        os.makedirs(target_dir, exist_ok=True)
        spec = os.path.join(target_dir, "style_spec.md")
        with open(spec, "w", encoding="utf-8") as f:
            f.write(args["md_content"])
        return {"status": "saved", "style_id": sid, "path": f"templates/{sid}/style_spec.md"}

    if name == "verify_video_output":
        cmd = [sys.executable, VERIFY_SCRIPT, args["mp4_path"]]
        if args.get("script_path"):
            cmd += ["--script", args["script_path"]]
        if args.get("srt_path"):
            cmd += ["--srt", args["srt_path"]]
        proc = subprocess.run(cmd, capture_output=True, text=True)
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
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params", {})
        res = call_tool(params.get("name", ""), params.get("arguments", {}))
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]}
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
