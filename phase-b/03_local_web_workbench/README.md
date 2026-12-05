# 03 本地生产工作台

从仓库根目录或阶段 B 解压目录运行 `python3 workbench/server.py`，打开 http://127.0.0.1:8787/pipeline/。

生产界面在仓库的 `pipeline/`。两阶段共用 `workbench/server.py`、`templates/` 和 SHOTBOOK 交接文件。输入、镜头编辑、下载交接包和字幕文本校对可在静态页面操作。本地成片检测需要 ffmpeg 与 ffprobe。
