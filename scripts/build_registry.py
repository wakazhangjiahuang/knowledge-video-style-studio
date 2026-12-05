#!/usr/bin/env python3
"""Build the static workbench's template manifest from the Markdown source files."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcp_server.style_store import ROOT, style_records, write_text

MANIFEST = ROOT / "workbench" / "templates.json"


def build_registry(check=False):
    records = style_records()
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
