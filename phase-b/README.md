# 阶段 B · 动态口播生产

[打开阶段 B](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/pipeline/) · [下载阶段 B 生产包](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/downloads/stage-b-production-kit.zip)

在仓库根目录或解压根目录运行 `python3 workbench/server.py`，打开 http://127.0.0.1:8787/pipeline/。Windows 可用 `py -3 workbench/server.py`。GitHub Pages 可编排分镜与交接，本地桥接可保存草稿、探测成片。字幕对齐需 faster-whisper，渲染需 Node 与 HyperFrames。

| 流程 | 输入与动作 | 输出与验收 |
| --- | --- | --- |
| [01 输入与 ASR](01_input_and_asr_alignment/) | 导入确认稿、素材说明和完整音轨，跑词级时间戳 | JSON、SRT；按实际波形听校，原稿与 ASR 段数不同时逐句复核 |
| [02 动态分镜与混音](02_dynamic_shotbook_engine/) | 选风格、按新稿语义选卡、用关键词锚定音轨；画面锁定后再混音 | 可交接草稿允许空时间；提交渲染前补全实测起止并检查每镜 |
| [03 本地工作台](03_local_web_workbench/) | 调整镜头并导出交接包或 SHOTBOOK，回到 A 核对风格 | 复用 [同一交接契约](../adapters/references/workbench-handoff.md) |
| [04 主渲染](04_hyperframes_renderer/) | 确认 HyperFrames composition 后单条串行执行 | 架构交付目标 60 fps，渲染产物继续进门 B |
| [05 可选精修](05_editroom_mcp_optional/) | Apple Silicon Mac 可按实际安装环境配置 Editroom；对齐整数帧 | 保留音轨与可编辑工程，精修后重验成片 |
| [06 验证门 B](06_qa_gate_b_and_delivery/) | 指定成片、确认稿与交付 SRT，运行质检和抽帧 | 零字符差异、恒定 60 fps，音画时长差 <80 ms，-16±2 LUFS，再人工检查眼部与底部安全区 |

```sh
python3 phase-b/02_dynamic_shotbook_engine/shotbook_validator.py SHOTBOOK.json
bash phase-b/06_qa_gate_b_and_delivery/deliver_and_commit.sh output.mp4 approved-script.md subtitles.srt
```

字幕差异按字符编辑距离计算，忽略标点、空白和大小写。-16±2 LUFS 作为仓库 `target_lufs` 与架构响度要求的量测口径。独立核对截帧和最终成片后，将 MP4、SRT、SHOTBOOK、风格、截帧和检查结果一同归档。

[上游工程索引](UPSTREAM_GITHUB_SOURCES.md) · [原始部署包](reference/phase_b_deployment_bundle.zip)
