## ChatGPT 私有插件运行适配（优先于下面的原环境路径和工具假设）

- 本插件为可移植的技能包，包含本目录的 `references/`、`assets/template.html` 和 `scripts/`，原仓库 ChatGPT 专属指令保存在 `references/chatgpt-gpt-instructions.md` 和 `references/chatgpt-custom-instructions.md`。按需读取其设计与运行细节；其中的旧路径、工具名称及安装步骤不是当前环境能力的证明。
- 首先判断当前用户实际需要的交付范围：如果只要求大纲，就只交付大纲；要求完整 PPT 时才继续排版与生成。优先使用当前可用的演示文稿、图像、文件和代码执行能力。不得假设可以访问本机或固定 `/mnt/data/` 路径；输出到当前会话授权的可写位置。
- Python 源码作为辅助参考提供，不自动执行、不自动安装依赖。仅在用户任务授权、环境可用且已审查代码及输入/输出路径时使用；否则用当前环境提供的文稿生成和检查工具，或基于同等逻辑自行实现静态检查。原生 PPTX、HTML 渲染或图像生成不可用时，明确说明限制，提供可行的中间成果，不虚构文件或检测结果。
- GitHub 原仓库的本地 FastMCP 服务没有在此私有插件中部署；不要声称 `inspect_pptx_tool`、`qa_check_pptx_tool` 或 `render_preview_tool` 已连接。仅在实际检查通过时报告通过；几何检查不能替代逐页视觉核对。原始示例数值只作版式示意，不可作为用户的工作事实。
