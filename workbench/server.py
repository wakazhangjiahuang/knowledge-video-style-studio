#!/usr/bin/env python3
"""Local HTTP workbench. The GitHub Pages version runs without this process."""
import json
import os
import re
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcp_server.style_store import ROOT, save_style, write_text
from scripts.build_registry import build_registry, template_asset, template_library

WORKBENCH = ROOT / "workbench"
SHOTBOOK = ROOT / "workspace_shotbook.json"
VERIFY_SCRIPT = ROOT / "scripts" / "verify_video.py"
ASSETS = {
    "index.html": "text/html",
    "app.js": "text/javascript",
    "styles.css": "text/css",
    "jiyu-theme.css": "text/css",
    "markdown.js": "text/javascript",
    "pipeline.css": "text/css",
    "templates.json": "application/json",
}


class WorkbenchHandler(BaseHTTPRequestHandler):
    def send_data(self, code, body, content_type):
        self.send_response(code)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, code, value):
        self.send_data(code, json.dumps(value, ensure_ascii=False).encode("utf-8"), "application/json")

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        if path == "/api/templates":
            return self.send_json(200, {"schema_version": 1, "mode": "local", "templates": template_library()})
        if path.startswith("/templates/"):
            return self.serve_template_asset(path)
        if path == "/api/shotbook":
            data = json.loads(SHOTBOOK.read_text(encoding="utf-8")) if SHOTBOOK.exists() else {"shots": []}
            return self.send_json(200, data)
        public = {
            "/": ("index.html", "text/html"),
            "/index.html": ("index.html", "text/html"),
            "/pipeline/": ("pipeline/index.html", "text/html"),
            "/pipeline/index.html": ("pipeline/index.html", "text/html"),
            "/downloads/knowledgevideopipelinearchitecturea4.pdf": ("downloads/knowledgevideopipelinearchitecturea4.pdf", "application/pdf"),
            "/downloads/stage-a-style-kit.zip": ("downloads/stage-a-style-kit.zip", "application/zip"),
            "/downloads/stage-b-production-kit.zip": ("downloads/stage-b-production-kit.zip", "application/zip"),
        }
        if path in public:
            file, content_type = public[path]
            if (ROOT / file).is_file():
                return self.send_data(200, (ROOT / file).read_bytes(), content_type)
            return self.send_json(404, {"error": "请从项目主页下载此文件。"})
        asset = path.removeprefix("/workbench/") if path.startswith("/workbench/") else path.lstrip("/")
        asset = asset or "index.html"
        if asset in ASSETS:
            return self.send_data(200, (WORKBENCH / asset).read_bytes(), ASSETS[asset])
        self.send_json(404, {"error": "路径不存在。"})

    def do_HEAD(self):
        self.do_GET()

    def serve_template_asset(self, path):
        try:
            asset = template_asset(path.lstrip("/"))
        except ValueError:
            return self.send_json(404, {"error": "找不到模板资料。"})
        content_type = {".md": "text/markdown", ".json": "application/json"}.get(asset.suffix.lower())
        if content_type:
            return self.send_data(200, asset.read_bytes(), content_type)
        if asset.suffix.lower() != ".mp4":
            return self.send_json(404, {"error": "此文件类型暂不可用。"})
        size = asset.stat().st_size
        start, end = 0, size - 1
        range_value = self.headers.get("Range")
        if range_value:
            match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_value)
            if not match or not any(match.groups()):
                return self.unsatisfiable_range(size)
            first, last = match.groups()
            if first:
                start = int(first)
                end = min(int(last), end) if last else end
            else:
                start = max(size - int(last), 0)
            if start > end:
                return self.unsatisfiable_range(size)
        remaining = end - start + 1
        self.send_response(206 if range_value else 200)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Content-Length", str(remaining))
        if range_value:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if self.command == "HEAD":
            return
        try:
            with asset.open("rb") as reader:
                reader.seek(start)
                while remaining:
                    chunk = reader.read(min(128 * 1024, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def unsatisfiable_range(self, size):
        self.send_response(416)
        self.send_header("Content-Range", f"bytes */{size}")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        host = self.headers.get("Host")
        port = self.server.server_port
        allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        if host not in allowed_hosts or (origin and origin != f"http://{host}"):
            return self.send_json(403, {"error": "此操作仅供本地工作台使用。"})
        if self.headers.get_content_type() != "application/json":
            return self.send_json(415, {"error": "请求需要使用 JSON。"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4_000_000:
                raise ValueError("请求正文为空或大于 4 MB。")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("请求正文必须为 JSON 对象。")
            self.apply_change(urlsplit(self.path).path, data)
        except (KeyError, TypeError, ValueError) as exc:
            self.send_json(400, {"error": str(exc)})
        except (OSError, subprocess.SubprocessError) as exc:
            self.send_json(500, {"error": str(exc)})

    def apply_change(self, path, data):
        if path == "/api/templates":
            return self.send_json(200, save_style(data["style_id"], data["content"]))
        if path == "/api/shotbook":
            if not isinstance(data.get("shots"), list):
                raise ValueError("分镜文件缺少 shots 数组。")
            write_text(SHOTBOOK, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
            return self.send_json(200, {"status": "saved", "path": SHOTBOOK.name})
        if path == "/api/verify":
            mp4 = Path(data["mp4_path"]).expanduser().resolve()
            if mp4.suffix.lower() != ".mp4" or not mp4.is_file():
                raise ValueError("找不到所选 MP4 文件。")
            proc = subprocess.run([sys.executable, str(VERIFY_SCRIPT), "--", str(mp4)],
                                  capture_output=True, text=True, timeout=120)
            if proc.stdout:
                return self.send_json(200, json.loads(proc.stdout))
            return self.send_json(422, {"error": proc.stderr.strip() or "无法读取成片。"})
        if path == "/api/git-sync":
            message = data.get("message", "chore: update style templates").strip()
            if not message:
                raise ValueError("请填写提交说明。")
            build_registry()
            paths = ["templates", "workbench/templates.json"]
            subprocess.run(["git", "add", "--", *paths], cwd=ROOT, check=True, timeout=20)
            result = subprocess.run(["git", "commit", "-m", message, "--", *paths], cwd=ROOT,
                                    capture_output=True, text=True, timeout=20)
            status = 200 if result.returncode == 0 else 409
            self.send_json(status, {"message" if status == 200 else "error": (result.stdout + result.stderr).strip()})
            return
        self.send_json(404, {"error": "路径不存在。"})


if __name__ == "__main__":
    port = int(os.environ.get("WORKBENCH_PORT", "8787"))
    with ThreadingHTTPServer(("127.0.0.1", port), WorkbenchHandler) as server:
        print(f"Knowledge Video Workbench running at http://127.0.0.1:{port}", flush=True)
        server.serve_forever()
