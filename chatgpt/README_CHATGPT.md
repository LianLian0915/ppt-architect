# ChatGPT 桌面版 / Custom GPT 接入指南（旁路隔离版）

本目录（`chatgpt/`）为 **ChatGPT 桌面版（macOS / Windows）与网页端** 的独立旁路适配包，与 `SKILL.md`、`install.sh` 等 **Google Antigravity (agy) / OpenAI Codex CLI** 核心文件完全隔离，不会对 `agy` 或 `Codex` 产生任何修改或上下文干扰。

---

如需在对话中交互式审阅 PPTX，请参阅[共用审阅台的 ChatGPT 接入步骤](../review/README.md#chatgpt)。

## 方式零（推荐）：使用 ChatGPT 私有插件（Plugin Creator）

1. 若维护者已上传，在 [GitHub Releases](https://github.com/LianLian0915/ppt-architect/releases) 下载 `ppt-architect-chatgpt.zip`；否则从仓库根目录运行 Python 3.10+：

   ```bash
   python chatgpt/build_plugin.py
   python chatgpt/build_plugin.py --check
   ```

   产物位于 `dist/ppt-architect-chatgpt.zip`，构建器只打包明确列出的文件，并验证 ZIP、清单、技能入口和内容完整性，不会启动 MCP 服务或执行 PPTX 工具脚本。
2. 在 ChatGPT 中启用 Plugin Creator（需要账户和当前工作区支持该能力），将 ZIP 附件交给它，并输入：

   > 请使用 Plugin Creator 将附件注册为我的私有 ChatGPT 插件，验证技能文件，并返回插件入口；不要公开发布。

3. 注册成功后，打开返回的真实插件链接，按界面提示使用。每位用户各自注册；安装包可以分发，但个人私有插件链接不是公共安装链接。

**维护者**：修改根目录 `SKILL.md`、参考文档或模板后重新运行构建器。ChatGPT 专属运行适配放在 `chatgpt/plugin/runtime-adapter.md`，插件名称、描述和版本放在 `chatgpt/plugin/plugin.json`。更新发布时同步提高清单版本，并将生成 ZIP 上传为 GitHub Release 资产。不要上传整个仓库作为插件 ZIP，也不要将个人插件 ID、令牌或本地 MCP 地址写入包。

**运行限制**：这一方式是技能型插件，使用 ChatGPT 当前会话中可用的文稿、图像和文件处理能力。三个 Python 脚本作为参考源码随包提供，未部署远程 MCP 服务，也不保证任何特定账户可以执行 Python、生成 PPTX 或完成图像渲染。只有实际执行且成功的检查才能报告通过。若需要直接访问本机文件或使用本机渲染工具，须另行配置下面的本地 MCP 模式，并确认客户端对此模式的支持。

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
