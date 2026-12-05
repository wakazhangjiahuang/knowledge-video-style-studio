# ChatGPT 使用知识口播风格工作台

在 ChatGPT 选择「知识口播风格工作台」私有插件。把工作台导出的 `knowledge-video-handoff.json` 发到对话，或直接给口播稿、资料和要选用的风格。插件内置 `magazine_collage`（商业杂志半调拼贴）与 `capsule_list`（磨砂玻璃胶囊列表）。

## 直接启动

> 按我给的口播稿和资料编排知识口播视频。使用 {{风格 ID／附件内的风格}}。卡型依据每段口播的语义来选，字幕逐字沿用原稿，无音频时间码的镜头先留空。交付可导回工作台的 JSON。

已有交接包时，用这条更短的启动词。

> 读取这份交接包，只改 {{要修改的镜头或风格}}。保留项目与镜头 ID、原稿、素材引用和未涉及的字段，回传可导入的完整交接包。

## 交付与继续编辑

- 提取风格时，提供关键帧或截图。有切点与时间码时一并附上。输出 `style_spec.md`，保留可复用的画面规格、相对节奏、卡型与安全区。
- 编排新稿时，输出 `SHOTBOOK.json`。要保留完整风格一起转交时，选择 `knowledge-video-handoff.json`。引用到的音频、图片和视频文件随项目另交。
- 把 JSON 导入「Skill 交接 → 导入交接包或 SHOTBOOK.json」。[打开工作台](https://wakazhangjiahuang.github.io/knowledge-video-style-studio/)
- 本地版用于写入模板、调用 stdio MCP 或执行成片探测。ChatGPT 中的风格提取、有证据的分镜编排和文件往返可直接使用附件完成。
