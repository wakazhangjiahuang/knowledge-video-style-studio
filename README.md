# Knowledge Video Style Studio (SSOT 知识库 + MCP + 独立交互工作台)

一套可跨 **Gemini / GPT / Codex / WorkBuddy / Claude Code / Antigravity** 复用的知识口播自动化工程仓库：
- **阶段 A（建模）**：1 条参考视频 -> 纯自然语言风格模版 `templates/<id>/style_spec.md`（不锁死时间轴、卡片数与文案）
- **中枢层（SSOT + MCP）**：GitHub 知识库 + 零依赖 stdio MCP 服务（`mcp_server/style_kb_mcp.py`）
- **阶段 B（生产 + 交互工作台）**：口播稿（字幕真值）+ 资料源 -> 动态 `SHOTBOOK.json` + 本地交互网页工作台（`http://127.0.0.1:8787`）+ HyperFrames 60fps 渲染 + `ffprobe` 硬验

## 目录结构

```text
├── core/                      # 阶段 A / B 核心协议
├── templates/                 # 纯自然语言风格知识库（预置 2 套实测样板）
├── schemas/                   # 动态 SHOTBOOK JSON Schema
├── adapters/                  # 跨宿主薄适配层（SKILL.md / gpt_instructions.md）
├── mcp_server/                # 自建轻量 MCP 服务 (style-kb-mcp) 与 mcp.json 模板
├── workbench/                 # 独立网页交互工作台（index.html + Local-First server.py）
└── scripts/                   # ffprobe 分析、字幕原稿对齐、验证门 B 与渲染脚本
```

## 一键启动独立网页工作台

```bash
python3 workbench/server.py
# 浏览器打开：http://127.0.0.1:8787
```

## 一键测试 MCP 服务

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n' | python3 mcp_server/style_kb_mcp.py
```
