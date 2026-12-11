# ChatGPT 桌面版 / Custom GPT 接入指南（旁路隔离版）

本目录（`chatgpt/`）为 **ChatGPT 桌面版（macOS / Windows）与网页端** 的独立旁路适配包，与 `SKILL.md`、`install.sh` 等 **Google Antigravity (agy) / OpenAI Codex CLI** 核心文件完全隔离，不会对 `agy` 或 `Codex` 产生任何修改或上下文干扰。

---

## 方式一：配置 Custom GPT（零本地环境，云端多端同步）

1. 打开 ChatGPT 桌面版或网页端，进入 **Explore GPTs → Create（创建自定义 GPT）**。
2. **粘贴系统指令**：打开本目录下的 `GPT_INSTRUCTIONS.md`，将全文复制粘贴到 **Instructions** 文本框中（已精简控制在 8,000 字符安全上限内，合并了核心铁律、4 套主题色板与五步流水线）。
3. **开启能力与上传知识库文件**：
   - 在 **Capabilities** 中勾选 **Code Interpreter & Data Analysis（代码解释器与数据分析）**（必须开启，否则无法运行校验脚本与生成 `.pptx`）。
   - 点击 **Upload files** 上传以下 3 个文件至 Knowledge：
     - `../assets/template.html`
     - `../scripts/inspect_pptx.py`
     - `../scripts/qa_check_pptx.py`
4. 保存后即可直接拖入旧 `.pptx` 或需求文档使用。

---

## 方式二：挂载本地 MCP 插件（直接读写本机目录与调用本机字体）

如果你希望 ChatGPT 桌面版直接访问本机文件夹并运行本地 Python 环境：

1. 安装依赖：
   ```bash
   pip install mcp python-pptx
   ```
2. 打开 ChatGPT 桌面版 **设置（Settings）→ 连接器 / 开发者模式（MCP Servers）**，添加如下配置（将 `/path/to/ppt-architect` 替换为你的实际解压路径）：
   ```json
   {
     "mcpServers": {
       "ppt-architect": {
         "command": "python3",
         "args": [
           "/path/to/ppt-architect/chatgpt/mcp_server.py"
         ]
       }
     }
   }
   ```
3. 同时建议将 `GPT_INSTRUCTIONS.md` 粘贴至 ChatGPT 的 **Custom Instructions（自定义指令）** 中，模型即可在对话中自动调用 `inspect_pptx_tool`、`qa_check_pptx_tool` 与 `render_preview_tool` 完成本地闭环。
