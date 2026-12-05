"""The shared on-disk store for workbench and MCP style specifications."""
import os
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"


def style_path(style_id):
    if not isinstance(style_id, str) or not re.fullmatch(r"[\w-]{1,80}", style_id):
        raise ValueError("风格 ID 只能包含字母、数字、下划线和连字符（最多 80 字）。")
    path = TEMPLATES / style_id / "style_spec.md"
    if not path.resolve().is_relative_to(TEMPLATES.resolve()):
        raise ValueError("风格路径超出模板目录。")
    return path


def style_records():
    records = []
    for path in sorted(TEMPLATES.glob("*/style_spec.md")):
        style_id = path.parent.name
        content = style_path(style_id).read_text(encoding="utf-8")
        title = next((line.lstrip("# ").strip() for line in content.splitlines() if line.startswith("# ")), style_id)
        records.append({
            "style_id": style_id,
            "title": title,
            "path": path.relative_to(ROOT).as_posix(),
            "content": content,
        })
    return records


def write_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                     dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(content)
            handle.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def save_style(style_id, content):
    path = style_path(style_id)
    if not isinstance(content, str) or not content.strip():
        raise ValueError("风格 Markdown 不能为空。")
    write_text(path, content)
    return {"status": "saved", "style_id": style_id, "path": path.relative_to(ROOT).as_posix()}
