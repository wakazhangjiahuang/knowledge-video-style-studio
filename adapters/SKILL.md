---
name: knowledge-video-style-studio
description: 为知识分享和口播视频从参考素材提取可复用 Markdown 风格，并将新口播稿、资料和风格转为动态 SHOTBOOK 分镜。用于接收知识口播工作台交接包、回传可导入的风格和分镜、生成 HyperFrames 渲染代码或检查已有 MP4 的客观指标。
---

# 知识口播风格与分镜

仓库为 `wakazhangjiahuang/knowledge-video-style-studio`。优先查找当前工作目录中的仓库。MCP 可用时用 `list_style_templates` 和 `get_style_spec` 读取当前本地模板，或按用户给定 ID 从 `templates/<style_id>/style_spec.md` 读取全文。提交或推送按当轮用户范围执行。

## 从参考视频提取风格

1. 用仓库 `scripts/analyze_video.py` 取得分辨率、帧率、切点、音画时长和音量指标。缺少可直接检查的图片时，可运行 `scripts/gpt_video_preprocess.py` 生成关键帧拼图与测量 JSON。结合可见证据判断色板、层级、安全区、A/B-roll 分工和卡型。证据不足的镜头动效标记待核。
2. 按风格规格书体例输出 Markdown。个人安装使用 [内置体例](references/style_spec_template.md)，仓库使用 `adapters/references/style_spec_template.md`。固定视觉规格、相对动效、避坑条件和卡型菜单，保留镜头先后、绝对秒数、卡片数量及具体文案的自由度。
3. 用另一段约 20 秒的脚本判断规格能否独立选卡和编排。有权入库时，通过 `save_style_template` 或工作台保存到 `templates/<style_id>/style_spec.md`。

## 从脚本和风格编排视频

1. 读取 SHOTBOOK 数据契约。个人安装内置 `references/shotbook_schema.json`，仓库对应 `schemas/shotbook.schema.json`。接受完整交接包或明示的模板、口播稿和资料。分镜卡型由并列、对比、数据高亮、隐喻等语义决定。
2. 原始口播稿作为字幕文字真值。使用 ASR 对齐时间，保留精确触发词；尚无音频时间戳时用 `start_ms: null` 和 `end_ms: null`。核对前保持 `ground_truth_script_aligned: false`。
3. 保留项目、风格和镜头 ID，保留 `script_text`、`source_notes`、素材引用、画布及音频字段。输出 `SHOTBOOK.json`。按需产出 HyperFrames 兼容的 HTML/CSS/JS，单条渲染，优先 2D。需要新风格一并回传时输出完整交接包。
4. 有成片时使用 `verify_video_output` 或仓库 `scripts/verify_video.py`。汇报实际检查的平均帧率、音轨、音画时长差、电平和可选字幕相似度。字幕逐字一致及逐帧恒定需要对应证据。

## 工作台往返

[交接契约](references/workbench-handoff.md) 定义 `knowledge-video-handoff.json`。接收时读入完整 `style.content` 和 `shotbook`，核对风格 ID 一致。处理后产出可由工作台导入的同版 JSON 或独立 SHOTBOOK；保留用户的原文、源引用及消耗到的扩展字段，说明媒体是否随包另交。
