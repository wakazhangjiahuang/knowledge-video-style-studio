#!/usr/bin/env python3
"""Build a private ChatGPT plugin from the shared skill and canonical knowledge."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def build(output):
    manifest = ROOT / "adapters/plugin.json"
    plugin = json.loads(manifest.read_text(encoding="utf-8"))
    slug = plugin["name"]
    folder = f"skills/{slug}"
    files = {
        "plugin.json": manifest,
        f"{folder}/SKILL.md": ROOT / "adapters/SKILL.md",
        f"{folder}/references/style_spec_template.md": ROOT / "adapters/references/style_spec_template.md",
        f"{folder}/references/workbench-handoff.md": ROOT / "adapters/references/workbench-handoff.md",
        f"{folder}/references/shotbook_schema.json": ROOT / "schemas/shotbook.schema.json",
        f"{folder}/references/example_magazine_collage_style.md": ROOT / "templates/magazine_collage/style_spec.md",
        f"{folder}/references/capsule_list_style.md": ROOT / "templates/capsule_list/style_spec.md",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as bundle:
        for path, source in files.items():
            bundle.write(source, f"{slug}/{path}")
    return len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Output ZIP path")
    file = parser.parse_args().output
    print(f"{file}: {build(file)} files")
