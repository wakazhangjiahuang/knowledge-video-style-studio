# 知识口播风格库与交互工作台

工作台用于从完整风格规格选定卡型、编排知识口播分镜，并把当前风格、口播原文、资料引用和分镜交给 Codex Skill。内置 `capsule_list` 和 `magazine_collage` 两套模板。

| 入口 | 可以完成 |
| --- | --- |
| ChatGPT 私有插件 | 从参考资料提取风格、从口播稿编排分镜、读写可下载的交接文件 |
| GitHub 网页工作台 | 检索和预览风格，编辑、编排与导入导出，检查文本字幕字符错误率 |
| Python 本地工作台 | 网页功能，本地保存模板与分镜草稿，检查 MP4 指标，提交风格模板 |
| `style-kb-mcp` | 列出、读取、保存模板，运行成片质检 |

## 本地启动

需要 Python 3.9+。调用视频工具时另需 `ffmpeg` 和 `ffprobe`，ASR 与 HyperFrames 按项目需要配置。

```bash
git clone https://github.com/wakazhangjiahuang/knowledge-video-style-studio.git
cd knowledge-video-style-studio
python3 workbench/server.py
```

打开 [本地工作台](http://127.0.0.1:8787/)。模板接口为 [API](http://127.0.0.1:8787/api/templates)。

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n' | python3 mcp_server/style_kb_mcp.py
codex mcp add style-kb-mcp -- python3 "$PWD/mcp_server/style_kb_mcp.py"
codex mcp get style-kb-mcp
```

其他支持 stdio 的客户端可使用 [mcp.json](mcp_server/mcp.json)，将脚本参数改为本机绝对路径。Editroom 配置只适用于安装了 Editroom 的 Apple Silicon Mac。

## 使用和维护

1. 在风格库搜索卡型、风格或色板，选择模板后预览、编辑、下载 Markdown 或带入分镜。
2. 输入项目标识、口播原文与资料引用，逐镜填写卡型和触发词。音频未对齐时可留空两个时间点。导出分镜或在「Skill 交接」下载完整交接包。
3. 用 Codex `$knowledge-video-style-studio` 读取交接包。将处理后的 JSON 导回同一页面继续编辑。媒体文件按实际引用另交。详见[交接契约](adapters/references/workbench-handoff.md)。
4. 源模板在 [templates/](templates/)。提交修改前运行 `python3 scripts/build_registry.py` 生成静态索引，再运行 `python3 scripts/build_registry.py --check`。本地工作台的「提交模板到本地 Git」也会重建索引。确认差异后将 `main` 推送到 GitHub。

GitHub Pages 使用 **Deploy from a branch → main → /(root)**。网站入口为 [GitHub 网页工作台](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/)。网页的编辑结果通过文件交接，本地服务负责写盘与成片校验。

## 在 ChatGPT 或 Codex 使用

ChatGPT 选择「知识口播风格工作台」插件并上传口播原文、资料或网页交接包。两套预置模板随插件提供。详见 [ChatGPT 使用说明](adapters/gpt_instructions.md)。

Codex 使用 `$knowledge-video-style-studio`。两端的任务规则来自 [同一份 Skill](adapters/SKILL.md)，并共用仓库模板和 SHOTBOOK 契约。发布插件更新时，从仓库运行 `python3 scripts/build_plugin.py /path/to/knowledge-video-style-studio.zip`，再更新已有插件。
