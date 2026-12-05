# 知识口播视频生产工作台

阶段 A 负责参考片取证、风格规格和冷启动验证。阶段 B 接收新稿和真实音轨，完成分镜、渲染、验证门 B。两阶段共用 `templates/`、SHOTBOOK 契约和本地桥接服务。

| 阶段 | 网页入口 | 源码与独立下载 |
| --- | --- | --- |
| A · 参考片与风格规格 | [风格工作台](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/workbench/) | [阶段 A 文件](phase-a/) · [下载 A 工具包](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/downloads/stage-a-style-kit.zip) |
| B · 动态口播生产 | [生产工作台](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/pipeline/) | [阶段 B 文件](phase-b/) · [下载 B 生产包](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/downloads/stage-b-production-kit.zip) |
| 共享 | [项目首页](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/) | [A4 架构图](downloads/knowledgevideopipelinearchitecturea4.pdf) · [交接契约](adapters/references/workbench-handoff.md) · [SHOTBOOK Schema](schemas/shotbook.schema.json) |

## 本地启动

需要 Python 3.9+。调用视频工具时另需 `ffmpeg` 和 `ffprobe`，ASR 与 HyperFrames 按项目需要配置。

```bash
git clone https://github.com/wakazhangjiahuang/knowledge-video-style-studio.git
cd knowledge-video-style-studio
python3 workbench/server.py
```

打开 [本地首页](http://127.0.0.1:8787/)、[阶段 A](http://127.0.0.1:8787/workbench/) 或 [阶段 B](http://127.0.0.1:8787/pipeline/)。模板接口为 [API](http://127.0.0.1:8787/api/templates)。

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n' | python3 mcp_server/style_kb_mcp.py
codex mcp add style-kb-mcp -- python3 "$PWD/mcp_server/style_kb_mcp.py"
codex mcp get style-kb-mcp
```

其他支持 stdio 的客户端可使用 [mcp.json](mcp_server/mcp.json)，将脚本参数改为本机绝对路径。Editroom 配置只适用于安装了 Editroom 的 Apple Silicon Mac。

## 样例、标准文件与原稿

风格档案使用技域模板的主题。网页按风格 ID 展示标准 Markdown、对应样片和源稿，支持播放、在线阅读和下载。

- [商业杂志半调拼贴风](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/workbench/?style=magazine_collage) 对应《AI 剪辑真相》原视频及[样例观察稿](templates/magazine_collage/examples/ai-editing-truth/source.md)。
- [磨砂玻璃胶囊列表风](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/workbench/?style=capsule_list) 保留[字体动画提示词原稿](templates/capsule_list/sources/字体动画提示词.md)及标准风格规格。
- [米白网格流程演示](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/workbench/?style=cream_grid_workflow_test) 对应 PandaTalk 的 YouTube 参考视频、标准风格规格、四个抽检时间点，以及四镜头试跑分镜、交接包和验收数据。

新增样片时，把 MP4 或源稿存入 `templates/<style_id>/examples/<sample_id>/`，在 [workbench.config.json](workbench.config.json) 的 `style_evidence` 将视频的 `document_id` 对应到 Markdown 源稿。YouTube 样片填写 `youtube_id`，分镜与交接附件填写 `downloads`，再重建索引。

## 使用和维护

1. 从阶段 A 选择或编辑规格，点击「将当前风格带入阶段 B」。需要跨机器时使用导出文件。
2. 在阶段 B 页面导入交接文件或输入新稿，使用真实音轨对齐。时间缺失的镜头可按关键词交接，等素材齐备后填写。
3. 在「动态分镜」导出 SHOTBOOK 或完整交接包。用 Codex `$knowledge-video-style-studio` 处理后，导回阶段 B，或在阶段 A 接收回传并核对风格。媒体文件随引用单独交付。
4. 提交新模板前运行 `python3 scripts/build_registry.py`。更新独立下载包时运行 `python3 scripts/build_phase_packages.py`。下载包中的公共模板为构建时快照，主仓库的 `templates/` 是源文件。

GitHub Pages 使用 **Deploy from a branch → main → /(root)**。网站入口为 [项目首页](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/)。网页的编辑结果通过文件交接，本地服务负责写盘与成片校验。

## 在 ChatGPT 或 Codex 使用

ChatGPT 选择「知识口播风格工作台」插件并上传口播原文、资料或网页交接包。两套预置模板随插件提供。详见 [ChatGPT 使用说明](adapters/gpt_instructions.md)。

Codex 使用 `$knowledge-video-style-studio`。两端的任务规则来自 [同一份 Skill](adapters/SKILL.md)，并共用仓库模板和 SHOTBOOK 契约。发布插件更新时，从仓库运行 `python3 scripts/build_plugin.py /path/to/knowledge-video-style-studio.zip`，再更新已有插件。
