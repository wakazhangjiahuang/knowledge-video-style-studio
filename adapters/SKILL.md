---
name: knowledge-video-style-studio
description: 从参考素材提取可复用的知识口播视频风格，或用新口播稿、资料和风格编排动态 SHOTBOOK。用于插画、Procreate 和 AI 知识视频的风格提取、分镜编排、工作台交接包往返，以及有工具时的渲染代码和成片指标校验。
---

# 知识口播风格与分镜

先判断本轮要提取风格、编排新视频、修改交接包，还是核验成片。输入齐备时直接产出。仓库为 `wakazhangjiahuang/knowledge-video-style-studio`。[打开知识口播工作台](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/)

## 读取本轮资料

- 首选用户本轮提供的交接包、风格全文和口播原稿。处理已有交接包时保留包内当前风格，除非用户要求更换。
- 内置 `magazine_collage`（商业杂志半调拼贴风，`references/example_magazine_collage_style.md`）和 `capsule_list`（磨砂玻璃胶囊列表风，`references/capsule_list_style.md`）。仓库原文件位于 `templates/<style_id>/style_spec.md`。有仓库工作目录或已连接的 `style-kb-mcp` 时可按 ID 查原文件或调用 `list_style_templates`、`get_style_spec`。用户指定的其他模板可读取本轮附件或授权链接。
- ChatGPT 对话可以直接读附件、使用内置模板并回传文件。没有终端、MCP、视频解析或文件生成工具时，沿用相同数据契约。文件生成工具缺席时，交付完整 UTF-8 JSON 或 Markdown，并标明保存文件名。

## 从参考素材提取风格

1. 可用仓库的 `scripts/analyze_video.py` 读取视频客观指标，或用 `scripts/gpt_video_preprocess.py` 生成关键帧拼图与测量 JSON。只有 MP4 且当前宿主无法提取证据时，说明需要关键帧、切点数据和可用的字幕或时间码。能核对的视觉规则先做，缺证据的缓动、帧率和切点标为待核。
2. 按 [风格规格书体例](references/style_spec_template.md) 写完整 Markdown，记录画布、色板、字阶、安全区、相对动效、A/B-roll 分工、卡型和避坑条件。镜头绝对时间、卡片数和原样片文案由新项目决定。
3. 用另一段约 20 秒的口播脚本试选卡型，确认规格可独立复用。取得入库授权时可在本地工作台保存规格，或调用已连接的 `save_style_template`。

## 从脚本编排或修改分镜

1. 按 SHOTBOOK 契约（安装包内的 `references/shotbook_schema.json`，仓库的 `schemas/shotbook.schema.json`） 核对风格、口播稿与资料。保留口播稿原文作为字幕文字真值。ASR 提供时间，字幕文字回对原稿。
2. 逐段按语义选择风格内的卡型。并列观点、对比、结论和操作步骤各用与内容匹配的画面。每镜的 `trigger_keyword` 应逐字对应原稿。缺已测音频时，`start_ms`、`end_ms` 为 `null`，`ground_truth_script_aligned` 为 `false`。
3. 保留未要求修改的项目、风格和镜头 ID、音频与画布字段、原稿、资料引用、镜头 `payload` 及扩展字段。按本轮需求交付可导入的 `SHOTBOOK.json`，或带风格全文的 `knowledge-video-handoff.json`。
4. 用户需要渲染时可产出 HyperFrames 兼容的 HTML/CSS/JS。有成片和探测能力时用 `verify_video_output` 或 `scripts/verify_video.py`。汇报实际测得的帧间隔、平均帧率、音轨、音画时长差、LUFS 与字幕字符差异。缺少字幕、截帧或人工审核时，逐项注明待补的证据。

## 工作台往返

按 [交接契约](references/workbench-handoff.md) 处理 `knowledge-video-handoff.json`。改过风格或从已有交接包继续时，回传完整同版包，并校验 `style.style_id == shotbook.style_id`。保留媒体引用，列出仍需要随项目交付的媒体文件。给出导回入口「Skill 交接 → 导入交接包或 SHOTBOOK.json」。本地保存、GitHub 提交与发布以当轮授权及宿主能力为准。
