# 知识口播工作台交接

从阶段 B「动态分镜」导出 `knowledge-video-handoff.json`。该文件是 UTF-8 JSON。

| 字段 | 要求 |
| --- | --- |
| `schema_version` | 整数 `1` |
| `style.style_id` | 必须等于 `shotbook.style_id` |
| `style.content` | 风格 Markdown 全文 |
| `shotbook` | 完整 SHOTBOOK 对象，含 `script_text`、`source_notes`、画布、音频和镜头。镜头可含 `payload`、`note` 或扩展字段 |

引用到的源视频、音频、图片和字体随项目另交。绝对路径只适用于创建该路径的主机。跨主机交接可用相对路径，并带上对应文件。

回传时保留原有 ID 和原稿，在阶段 B「输入与交接」导入文件继续编辑。也可在阶段 A「接收阶段 B 回传」核对该次风格和镜头，再带入阶段 B。导入动作恢复当前浏览器会话，入库在风格库手动保存；本地分镜草稿保存至 `workspace_shotbook.json`。GitHub 网页可连续导入、编辑、导出，多次会话之间以已下载文件为依据。
