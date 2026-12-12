# PPT Architect 共用审阅台

在浏览器打开 [panel.html](panel.html) 可试用示例。审阅台把页面结构放在深蓝画布上，右侧显示排版问题，窄屏将问题移到预览下方。点击问题可定位对应页面。预览配色仅作用于示意图，源文件由审阅台只读处理。

界面根据实际 PPTX 的页面比例、元素位置和部分文字绘制结构示意。每页最多显示 24 个形状。检查范围包括元素碰撞、越界、估算内容溢出和显式字体。视觉密度提示在问题列表中标为「视觉建议」。需要核对实际渲染时可使用 `scripts/render_preview.py`。

两端都加载同一份 HTML，文件选择器会把所选 PPTX 发送到当前连接的 MCP 服务。支持 5 MiB 以内、最多 60 页的文件。

## 从网上选取排版参考

1. 展开「网页模板与排版参考」，按商务、数据或技术筛选。卡片里的缩略图展示对应的内置版式规则。需要外部实例时，打开 [Slidesgo 商务模板](https://slidesgo.com/business)、[Microsoft PowerPoint 模板库](https://powerpoint.cloud.microsoft/create/en/presentation-templates/) 或 [Slidev 主题库](https://sli.dev/resources/theme-gallery) 浏览具体作品。
2. 在「全部」或「技术」中点选「科技战略蓝」，可预览母版的封面、三阶段路线图与评审决策页。填写主题并生成排版说明后，点击「发到对话中制作」即可按该主题制作可编辑 PPTX。
3. 选择其他内置版式，或粘贴具体作品或公开网页的链接，也可组合使用。填写制作主题后生成排版说明。嵌入面板可将说明发到当前对话，浏览器演示和不支持发送的客户端可复制后粘贴。
4. 由当前对话的网页工具读取参考页面，提炼网格、配色和图文比例，再生成逐页方案和可编辑 PPTX。若页面需要登录或无法读取，可以在对话中提供截图或有权使用的模板文件。下载使用第三方模板时以原站授权与署名要求为准。

## Antigravity App

在仓库根目录运行以下命令。Python 3.10+ 的 `python3` 需能被 Antigravity 找到，且应与安装依赖时使用的解释器一致。Windows 上若只有 `python` 命令，请把 `mcp_config.json` 中的 `command` 改为对应解释器。

```bash
python3 -m pip install -r review/requirements.txt
agy plugin validate . --strict
agy plugin install .
```

在 Antigravity App 2.34.0+ 启用插件，发起「打开 PPT Architect 审阅面板」。本地 stdio 服务会接收在面板里选中的文件。命令行和 IDE 可使用现有 CLI 检查任意授权的本地 PPTX。

```bash
python3 scripts/qa_check_pptx.py slides/review.pptx
```

## ChatGPT

在部署环境中安装同一套依赖并启动 HTTP 服务。

```bash
python3 -m pip install -r review/requirements.txt
python3 review/server.py --http
```

该命令在回环地址 `127.0.0.1:8000` 提供 Streamable HTTP 的 `/mcp` 端点。通过已有的受控 HTTPS 网关发布此端点，保留上游回环 Host 和 MCP 请求头。网关应配置访问控制、文件上传请求体限制和速率限制。ChatGPT 内置连接采用工作区支持的身份验证方式。不要将个人或企业文件交给未经授权的部署。

在 ChatGPT 的 Plugins 中添加自定义 MCP 服务器，填写其可访问的 HTTPS `/mcp` URL，然后启用插件并发起「打开 PPT Architect 审阅面板」。此接入需要工作区允许添加自定义 MCP 服务器。私有技能 ZIP 可以并行使用，审阅台由 MCP 连接提供。

- [OpenAI MCP 服务与自定义界面](https://developers.openai.com/plugins/build/app-quickstart)
- [Google Antigravity MCP Apps](https://antigravity.google/docs/mcp-apps/)
