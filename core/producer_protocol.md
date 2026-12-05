# 阶段 B 核心生产协议（SSOT）
1. 声先于画：先获取完整音频轨并用 `faster-whisper` 切出毫秒时间戳。
2. 字幕真值对齐：以用户《口播稿原文》为准做对齐，通过 `scripts/align_subtitles.py` 校验（CER <= 1%）。
3. 动态选卡编排：通过 `style-kb-mcp` 读取 `style_spec.md`，按口播语义动态选配卡型生成 `SHOTBOOK.json`。
4. 确定性渲染与验证：单条串行调用 HyperFrames（8GB 内存优先 2D），完成后跑 `scripts/verify_video.py` 验收并 `git commit`。
