#!/usr/bin/env python3
"""Local-First Interactive Web Workbench Server (http://127.0.0.1:8787)."""
import json
import os
import subprocess
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATES_DIR = os.path.join(REPO_ROOT, "templates")
WORKBENCH_HTML = os.path.join(os.path.dirname(__file__), "index.html")
SHOTBOOK_FILE = os.path.join(REPO_ROOT, "workspace_shotbook.json")
VERIFY_SCRIPT = os.path.join(REPO_ROOT, "scripts", "verify_video.py")

class WorkbenchHandler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(204, b"")

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            with open(WORKBENCH_HTML, "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if parsed.path == "/api/templates":
            os.makedirs(TEMPLATES_DIR, exist_ok=True)
            data = []
            for sid in sorted(os.listdir(TEMPLATES_DIR)):
                p = os.path.join(TEMPLATES_DIR, sid, "style_spec.md")
                if os.path.isfile(p):
                    with open(p, encoding="utf-8") as f:
                        content = f.read()
                    data.append({"style_id": sid, "content": content})
            return self._send(200, json.dumps({"templates": data}, ensure_ascii=False).encode())
        if parsed.path == "/api/shotbook":
            if os.path.isfile(SHOTBOOK_FILE):
                with open(SHOTBOOK_FILE, "rb") as f:
                    return self._send(200, f.read())
            return self._send(200, json.dumps({"shots": []}).encode())
        self._send(404, json.dumps({"error": "Not found"}).encode())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        parsed = urlparse(self.path)

        if parsed.path == "/api/templates":
            sid = "".join(c for c in payload.get("style_id", "") if c.isalnum() or c in ("-", "_"))
            if not sid:
                return self._send(400, json.dumps({"error": "Invalid style_id"}).encode())
            tdir = os.path.join(TEMPLATES_DIR, sid)
            os.makedirs(tdir, exist_ok=True)
            with open(os.path.join(tdir, "style_spec.md"), "w", encoding="utf-8") as f:
                f.write(payload.get("content", ""))
            return self._send(200, json.dumps({"status": "saved", "style_id": sid}).encode())

        if parsed.path == "/api/shotbook":
            with open(SHOTBOOK_FILE, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            return self._send(200, json.dumps({"status": "saved", "path": "workspace_shotbook.json"}).encode())

        if parsed.path == "/api/verify":
            mp4 = payload.get("mp4_path", "")
            if not mp4 or not os.path.isfile(mp4):
                return self._send(400, json.dumps({"error": "MP4 file not found"}).encode())
            proc = subprocess.run([sys.executable, VERIFY_SCRIPT, mp4], capture_output=True, text=True)
            return self._send(200, proc.stdout.encode() if proc.stdout else json.dumps({"error": proc.stderr}).encode())

        if parsed.path == "/api/git-sync":
            msg = payload.get("message", "chore: update style templates and shotbook")
            subprocess.run(["git", "add", "."], cwd=REPO_ROOT, check=False)
            c = subprocess.run(["git", "commit", "-m", msg], cwd=REPO_ROOT, capture_output=True, text=True)
            return self._send(200, json.dumps({"commit_stdout": c.stdout, "commit_stderr": c.stderr}, ensure_ascii=False).encode())

        self._send(404, json.dumps({"error": "Not found"}).encode())

def main():
    port = int(os.environ.get("WORKBENCH_PORT", "8787"))
    url = f"http://127.0.0.1:{port}"
    print(f"Knowledge Video Workbench running at: {url}")
    HTTPServer(("127.0.0.1", port), WorkbenchHandler).serve_forever()

if __name__ == "__main__":
    main()
