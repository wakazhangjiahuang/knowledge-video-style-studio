# 阶段 A · 参考片与风格规格

[打开阶段 A](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/workbench/) · [下载阶段 A 工具包](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/downloads/stage-a-style-kit.zip)

## 先取得可回查的证据

准备一条参考视频、可选字体和目标画幅。Gemini 路线读取音视频，并用 ffprobe 核对原文件数据。GPT 路线先用本地工具提取关键帧与参数，再结合有时间戳的字幕阅读。

```sh
python3 phase-a/analyze_video.py --help
python3 phase-a/gpt_video_preprocess.py --help
```

两条路线都以 [提取协议](../core/extractor_protocol.md) 和 [规格书模板](../adapters/references/style_spec_template.md) 为准。规格书记录 HEX、字阶、安全区、相对动效和与语义对应的卡型。时间点和镜头数量由阶段 B 的新稿及实测音轨确定。

## 独立验证门 A

1. 新建没有历史上下文的窗口，输入规格书和陌生约 20 秒口播稿。
2. 核对能否仅凭规格书输出符合 [SHOTBOOK 契约](../schemas/shotbook.schema.json) 的分镜和可渲染 HTML。缺失的实测时间以空值交接。
3. 保存风格到 `templates/<style_id>/style_spec.md`，在主仓库运行 `python3 scripts/build_registry.py`。对照源稿记录已验证与待补证据。

已有[米白网格试跑样例](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/workbench/?style=cream_grid_workflow_test)含参考观察、标准规格、四镜头分镜和交接包。阶段 A ZIP 附文字档案与提取工具，原始样片可从线上风格档案查看。
