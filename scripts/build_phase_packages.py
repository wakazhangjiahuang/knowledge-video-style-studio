#!/usr/bin/env python3
"""Build reproducible, separately deployable A and B downloads from this checkout."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = ROOT / "downloads"
PAGES = "https://wakazhangjiahuang.github.io/knowledge-video-style-studio/"
SHARED = [
    "schemas/shotbook.schema.json", "adapters/references/workbench-handoff.md",
]
STYLE_FILES = sorted(
    path.relative_to(ROOT).as_posix()
    for path in (ROOT / "templates").rglob("*") if path.is_file() and path.suffix in {".md", ".json"}
)
A_FILES = [
    *SHARED, *STYLE_FILES, "phase-a/README.md", "phase-a/analyze_video.py",
    "phase-a/gpt_video_preprocess.py", "core/extractor_protocol.md",
    "adapters/references/style_spec_template.md",
]
B_MODULES = sorted(
    path.relative_to(ROOT).as_posix()
    for path in (ROOT / "phase-b").glob("0[1-6]_*/*")
    if path.is_file() and path.suffix in {".sh", ".py", ".md", ".json"}
)
B_FILES = [
    *SHARED, *STYLE_FILES, *B_MODULES, "phase-b/README.md",
    "phase-b/01_input_and_asr_alignment/samples/script.md",
    "phase-b/01_input_and_asr_alignment/samples/sources.md",
    "phase-b/04_hyperframes_renderer/starter_composition/index.html",
    "phase-b/UPSTREAM_GITHUB_SOURCES.md", "core/producer_protocol.md",
    "index.html", "pipeline/index.html", "workbench/index.html", "workbench/app.js",
    "workbench/markdown.js", "workbench/styles.css", "workbench/jiyu-theme.css",
    "workbench/pipeline.css", "workbench/server.py", "scripts/build_registry.py",
    "scripts/align_subtitles.py", "scripts/verify_video.py", "scripts/render_hyperframes.sh",
    "mcp_server/style_store.py", "mcp_server/style_kb_mcp.py", "mcp_server/mcp.json",
    ".gitignore", "requirements.txt",
]


def build(name, files, production=False):
    with TemporaryDirectory() as directory:
        kit = Path(directory)
        for path in files:
            dest = kit / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, dest)
        stage = "b" if production else "a"
        readme = f"# 阶段 {stage.upper()} 独立下载\n\n完整操作见 [阶段说明](phase-{stage}/README.md)。\n"
        if production:
            readme += "\n运行 `python3 workbench/server.py` 后打开 http://127.0.0.1:8787/pipeline/。\n"
        (kit / "README.md").write_text(readme, encoding="utf-8")
        if production:
            config = json.loads((ROOT / "workbench.config.json").read_text(encoding="utf-8"))
            for evidence in config["style_evidence"].values():
                evidence["videos"] = [video for video in evidence.get("videos", []) if "youtube_id" in video]
            (kit / "workbench.config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
            subprocess.run([sys.executable, "scripts/build_registry.py"], cwd=kit, check=True)
            for path in ("index.html", "pipeline/index.html", "workbench/index.html"):
                page = kit / path
                text = page.read_text(encoding="utf-8")
                for relative in ('./downloads/', '../downloads/'):
                    text = text.replace(f'href="{relative}', f'href="{PAGES}downloads/')
                page.write_text(text, encoding="utf-8")
            guide = kit / "phase-b/README.md"
            guide.write_text(guide.read_text(encoding="utf-8").replace(
                "(reference/phase_b_deployment_bundle.zip)",
                "(https://github.com/wakazhangjiahuang/knowledge-video-style-studio/blob/main/phase-b/reference/phase_b_deployment_bundle.zip)"
            ), encoding="utf-8")
        target = DOWNLOADS / name
        with ZipFile(target, "w", ZIP_DEFLATED, compresslevel=9) as bundle:
            for file in sorted(path for path in kit.rglob("*") if path.is_file() and "__pycache__" not in path.parts):
                info = ZipInfo(file.relative_to(kit).as_posix())
                info.compress_type = ZIP_DEFLATED
                info.external_attr = (0o100755 if file.suffix == ".sh" else 0o100644) << 16
                bundle.writestr(info, file.read_bytes())
        return target


if __name__ == "__main__":
    DOWNLOADS.mkdir(exist_ok=True)
    for package in (
        build("stage-a-style-kit.zip", A_FILES),
        build("stage-b-production-kit.zip", B_FILES, production=True),
    ):
        print(f"{package.name} {package.stat().st_size} bytes")
