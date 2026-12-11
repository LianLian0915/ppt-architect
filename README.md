# PPT Architect Skill v13（咨询级无“AI味”演示文稿技能包 · Antigravity / Codex / ChatGPT 旁路隔离版）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的工程化 Agent Skill，同时通过独立旁路目录 `chatgpt/` 提供 **ChatGPT 私有插件、Custom GPT 与本地 MCP** 三种接入方式，确保各平台互不污染。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md                        # Antigravity / Codex 核心入口与六大铁律（< 5 KB，低 Token 占用）
├── install.sh                      # macOS / Linux 一键安装脚本（Antigravity / Codex，不复制 chatgpt/）
├── install.ps1                     # Windows PowerShell 一键安装脚本（Antigravity / Codex）
├── README.md                       # 总览安装指南、主题色板对照表与常用唤醒用语库
├── references/                     # 渐进式披露参考规范（按需加载）
│   ├── route_rewrite.md            # 路由 A：旧 PPTX 深度解构、母版克隆与安全合并改写规范
│   ├── route_new_deck.md           # 路由 B：新方案 SCQA 规划、分级信息密度与 9 版式编排规范
│   └── visual_and_charts.md        # 主动生图配额、4 套主题色板字典与 PPTX 卡片容器保真规范
├── assets/
│   └── template.html               # 标准 1280×720 (16:9) 演示母版（支持 4 套主题切换 + 9 种版式）
├── scripts/                        # 通用 Python CLI 工具集
│   ├── inspect_pptx.py             # 旧 PPTX 主题色、字体、母版版式与形状坐标深度解析脚本
│   ├── qa_check_pptx.py            # 交付前形状/表格/图表防重叠、越界与字体一致性检查脚本
│   └── render_preview.py           # 可选无头渲染逐页缩略图网格（Contact Sheet）视觉验收脚本
└── chatgpt/                        # ChatGPT 桌面版独立旁路适配包（完全隔离，不影响 agy/Codex）
    ├── GPT_INSTRUCTIONS.md         # 8000 字符内扁平化合并指令（适配 Custom GPT / Custom Instructions）
    ├── mcp_server.py               # ChatGPT 桌面版本地 FastMCP 插件入口脚本
    ├── README_CHATGPT.md           # 三种 ChatGPT 接入方式
    ├── build_plugin.py             # 构建并验证 ChatGPT 私有插件 ZIP
    └── plugin/
        ├── plugin.json             # Agent Plugins 1.0 清单
        └── runtime-adapter.md      # ChatGPT 运行环境适配规则
```

---

## 一、 快速安装

### 1. Google Antigravity (agy) 与 OpenAI Codex CLI
解压本技能包并进入 `ppt-architect` 目录后，按操作系统执行对应安装脚本（`chatgpt/` 目录不会混入 `agy` 或 `Codex` 技能目录）：

#### macOS / Linux
```bash
chmod +x install.sh

# 默认：同时全局安装到 Antigravity (~/.gemini/config/skills/ppt-architect) 和 Codex (~/.codex/skills/ppt-architect)
./install.sh

# 仅安装到 Antigravity
./install.sh --agy

# 仅安装到 Codex
./install.sh --codex

# 仅安装到当前项目仓库 (.agent/skills 与 .codex/skills)
./install.sh --project
```

#### Windows (PowerShell)
```powershell
# 默认：同时全局安装到 Antigravity (~/.gemini/config/skills/ppt-architect) 和 Codex (~/.codex/skills/ppt-architect)
.\install.ps1

# 仅安装到 Antigravity
.\install.ps1 -Target agy

# 仅安装到 Codex
.\install.ps1 -Target codex

# 仅安装到当前项目仓库
.\install.ps1 -Target project
```

### 2. ChatGPT 桌面版 / Custom GPT
请直接参阅 **`chatgpt/README_CHATGPT.md`**：
- **ChatGPT 私有插件（推荐）**：从 GitHub Releases 获取 `ppt-architect-chatgpt.zip`（若维护者已上传），或用 Python 3.10+ 执行 `python chatgpt/build_plugin.py` 构建。然后在支持 Plugin Creator 的 ChatGPT 账户中上传 ZIP 并请求注册为自己的私有插件。仓库 URL 不是插件安装链接，私有插件也不会自动对其他用户可见。
- **Custom GPT 模式**：将 `chatgpt/GPT_INSTRUCTIONS.md` 粘贴至 Instructions，开启 Code Interpreter 并上传 `assets/template.html`、`scripts/inspect_pptx.py`、`scripts/qa_check_pptx.py`。
- **本地 MCP 插件模式**：在 ChatGPT 桌面版 MCP 配置中接入 `chatgpt/mcp_server.py`，即可直接扫描本机文件夹并运行 QA 门禁。

---

### 3. ChatGPT 与 Antigravity 共用审阅台

[在浏览器查看示例](review/panel.html)，或按[双端接入指南](review/README.md)启用插件。两端可从模板库选取网页排版参考，将制作说明发到对话，也可查看 PPTX 页面结构并定位排版问题。

## 二、 核心能力与升级亮点

1. **渐进式披露瘦身（`SKILL.md` + `references/`）**：入口文件仅 4KB 级核心路由与铁律，按需加载改写或新建规范，节省 70%+ 常驻上下文。
2. **旧 PPTX 深度解构脚本（`scripts/inspect_pptx.py`）**：自动抽取旧 `.pptx` 画布尺寸、母版版式索引、`theme1.xml` 主题色板、字体分布及每页文字密集度警告。
3. **全面升级 QA 门禁（`scripts/qa_check_pptx.py` + `render_preview.py`）**：支持**表格（`shape.has_table`）逐行换行高度估算**、**原生图表（`shape.has_chart`）碰撞检测**以及 `CardBG_*` 卡片容器嵌套识别。
4. **4 套可切换主题色板（`assets/template.html` 按 `T` 键实时切换）**：内置 `navy`（深海咨询蓝）、`industrial`（工业钛灰橙）、`medical`（医疗青绿）、`executive`（金融墨金）四套对比度校验色板。

---

## 三、 常用示例用语库（Prompt Cookbook，可直接复制使用）

### 场景 1：新方案 / 技术汇报从零生成（全流程 + 主题色 + 主动生图）
> “使用 `ppt-architect` 技能，读取 `docs/plan.md` 和 `results/benchmark.csv`，制作一份 10 页的技术方案立项汇报（采用 `industrial` 工业钛灰橙主题、技术评审信息密度）。第 2 页固定为全局目录，调用生图能力为封面和核心场景页生成透明背景极简 3D 哑光配图（画面无文字），数据页使用原生矢量图表。先输出并自检 `slides/deck.html`，再导出带卡片容器的 `slides/deck.pptx` 并跑通 QA 检查。”

### 场景 2：旧 PPTX 深度解构与去“AI 味”翻新
> “使用 `ppt-architect` 技能，先运行 `inspect_pptx.py` 解析 `old_deck.pptx` 的母版字体与色板，保留企业母版页眉并补全第 2 页全局目录；把原本文字过密或大表格堆叠的页面，用指标卡、Before/After 对比卡和透明背景概念配图重新设计，先在 `slides/revamp.html` 中完成排版自检，再导出 `slides/revamp.pptx` 并执行 QA 门禁。”

### 场景 3：多份旧方案合并与结构重组（防重叠 + 自动拆页）
> “调用 `ppt-architect` 技能，将 `v1_proposal.pptx` 与 `new_requirements.md` 合并为一份 12 页的完整汇报。清理旧页残留形状，内容超载的页面自动拆分，严格控制每页留白与边界间距，先出 HTML 定稿再导出 `slides/merged.pptx`，确保 `qa_check_pptx.py` 检测 0 重叠、0 越界。”

### 场景 4：定向唤醒生图美化指定页面 & 锁定画风一致性
> “按 `ppt-architect` 规范优化 `slides/deck.html`：第 4、6、8 页内容偏单薄，请参考 `slides/assets/slide_01_cover.png` 的材质与配色，为这三页各生成 1 张透明背景的极简 3D 哑光插画（严禁出现任何文字），存入 `slides/assets/` 并改为左文右图布局，同步更新 `.pptx`。”

---

## 四、 内置母版快捷键与独立命令行工具

- **HTML 演示快捷键**：`→` / `空格` 下一页，`←` 上一页，**`N` 键**查看三段式演讲备注，**`T` 键**循环切换 4 套主题色板。
- **无损导出 16:9 PDF**：在 Chrome / Edge 中打开 HTML，按 `Ctrl+P` / `Cmd+P` 选择 **“另存为 PDF”**，勾选 **“背景图形”**，边距选 **“无”**。
- **独立运行分析与 QA 脚本**：
  ```bash
  # 1. 解构旧 PPTX 结构与色板
  python3 ~/.gemini/config/skills/ppt-architect/scripts/inspect_pptx.py old_deck.pptx --json-out inspect.json

  # 2. 运行交付前碰撞、表格溢出与字体一致性 QA 门禁
  python3 ~/.gemini/config/skills/ppt-architect/scripts/qa_check_pptx.py slides/merged.pptx --expected-font "微软雅黑"

  # 3. 生成逐页缩略图网格（需本机安装 LibreOffice）
  python3 ~/.gemini/config/skills/ppt-architect/scripts/render_preview.py slides/merged.pptx --out preview_grid.png
  ```
