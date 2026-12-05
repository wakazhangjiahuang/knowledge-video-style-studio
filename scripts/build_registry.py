#!/usr/bin/env python3
"""Build the static workbench library from templates and their source files."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcp_server.style_store import ROOT, TEMPLATES, style_records, write_text

MANIFEST = ROOT / "workbench" / "templates.json"
CONFIG = ROOT / "workbench.config.json"


def template_asset(path):
    asset = (ROOT / path).resolve()
    if not asset.is_relative_to(TEMPLATES.resolve()) or not asset.is_file():
        raise ValueError(f"找不到模板资料文件或文件不在 templates 目录内：{path}")
    return asset


def template_library():
    evidence = json.loads(CONFIG.read_text(encoding="utf-8")).get("style_evidence", {})
    records = style_records()
    unknown = set(evidence).difference(record["style_id"] for record in records)
    if unknown:
        raise ValueError(f"资料所用的风格 ID 不存在：{', '.join(sorted(unknown))}")
    for record in records:
        entry = evidence.get(record["style_id"], {})
        documents = [
            {**item, "content": template_asset(item["path"]).read_text(encoding="utf-8")}
            for item in entry.get("documents", [])
        ]
        doc_ids = {document["id"] for document in documents}
        if len(doc_ids) != len(documents) or "standard" in doc_ids:
            raise ValueError(f"风格 {record['style_id']} 的文档 ID 重复或保留。")
        videos = entry.get("videos", [])
        for item in videos:
            if template_asset(item["path"]).suffix.lower() != ".mp4" or item["document_id"] not in doc_ids:
                raise ValueError(f"视频缺少有效 MP4 或对应源稿：{item['path']}")
        record["documents"] = documents
        record["videos"] = videos
    return records


def build_registry(check=False):
    records = template_library()
    data = json.dumps({"schema_version": 1, "templates": records}, ensure_ascii=False, indent=2) + "\n"
    if check:
        if not MANIFEST.is_file() or MANIFEST.read_text(encoding="utf-8") != data:
            raise SystemExit("模板索引已过期。运行 python3 scripts/build_registry.py")
    else:
        write_text(MANIFEST, data)
    return len(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    print(f"{build_registry(parser.parse_args().check)} 个模板")
