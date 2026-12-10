# PPT Architect Skill（咨询级无“AI味”演示文稿技能包）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的标准化 Agent Skill。通过固化“行动标题（Action Title）+ 电报体字数限制 + 高留白 16:9 现代网格母版 + 全矢量可编辑图表规范”工作流，彻底消除大模型制作 PPT 时常见的套话泛滥与廉价模板感。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md              # Agent 技能核心指令与四阶段工作流规范（含全矢量图表铁律）
├── install.sh            # macOS / Linux 一键安装脚本
├── install.ps1           # Windows PowerShell 一键安装脚本
├── README.md             # 安装与使用说明文档
└── assets/
    └── template.html     # 标准 1280×720 (16:9) 极简咨询风 HTML 演示母版
```

---

## 一、 快速安装

解压本技能包并进入 `ppt-architect` 目录后，按操作系统执行对应安装脚本：

### 1. macOS / Linux
```bash
chmod +x install.sh

# 默认：同时全局安装到 Antigravity (~/.gemini/antigravity/skills) 和 Codex (~/.codex/skills)
./install.sh

# 仅安装到 Antigravity
./install.sh --agy

# 仅安装到 Codex
./install.sh --codex

# 仅安装到当前项目仓库 (.agent/skills 与 .codex/skills)
./install.sh --project
```

### 2. Windows (PowerShell)
```powershell
# 默认：同时全局安装到 Antigravity 和 Codex
.\install.ps1

# 仅安装到 Antigravity
.\install.ps1 -Target agy

# 仅安装到 Codex
.\install.ps1 -Target codex

# 仅安装到当前项目仓库
.\install.ps1 -Target project
```

---

## 二、 在 agy / Codex 中的使用方式

安装完成后，新建或重启对话，直接通过自然语言调用即可：

### 场景 1：默认生成现代 HTML 演示工程（全矢量 SVG 图表）
> “使用 `ppt-architect` 技能，读取工作区里的 `docs/architecture.md` 和 `results/benchmark.csv`，为我生成一份 10 页的技术架构评审演示文稿，输出为 `slides/review.html`。”

### 场景 2：直接生成可在 Office 中二次编辑原生矢量图表的 `.pptx`
> “使用 `ppt-architect` 技能，读取 `results/benchmark.csv`，为我生成一份可编辑的 `slides/review.pptx`，要求所有数据图表使用原生可编辑矢量图表。”

### 场景 3：从零规划商业/立项汇报（触发意图对齐）
> “调用 `ppt-architect`，帮我准备一份面向管理层的产线自动化改造立项汇报。”
> *(Agent 会先向你提出 3~4 个澄清问题确认听众、核心结论、指标与交付格式偏好，确认后再输出逐页脚本并生成页面。)*

### 场景 4：局部迭代修改单页版式或矢量图表
> “按 `ppt-architect` 规范，把 `slides/review.html` 的第 3 页拆成两页，左侧放系统架构 SVG 图，右侧只保留 3 个核心指标，其他页面保持不变。”

---

## 三、 全矢量图表修改与二次编辑说明

本技能包已禁用静态 PNG/JPG 位图插表，确保两种交付形态均可无损修改矢量图表：

1. **HTML 交付模式（默认）**：
   - 所有图表均由**内联 `<svg>`** 或 **ECharts (`renderer: 'svg'`)** 生成，支持直接通过对话修改节点坐标、样式与数据。
   - 若需在设计软件或 Office 中精修，可将 `<svg>...</svg>` 保存为 `.svg` 文件，拖入 **Figma、Illustrator、PowerPoint 或 WPS** 后右键选择 **“转换为形状”**，即可拆解为独立矢量元素编辑。
2. **`.pptx` 交付模式**：
   - 数据图表强制通过 `python-pptx` 原生 `add_chart()` 接口生成，在 PowerPoint / WPS 中打开后可直接右键 **“编辑数据”** 修改数值与样式。
   - 架构图与流程图优先由原生矢量形状或独立 `.svg` 嵌入生成，同样支持在 Office 中直接拆解拖拽。

---

## 四、 内置 HTML 母版（`assets/template.html`）快捷键与 PDF 导出

- **演示快捷键**：`→` / `空格` 下一页，`←` 上一页，**`N` 键**呼出或隐藏当前页演讲者备注（Speaker Notes）。
- **无损导出 16:9 PDF**：在 Chrome / Edge 中打开生成的 HTML 文件，按 `Ctrl+P`（macOS 为 `Cmd+P`），目标打印机选择 **“另存为 PDF”**，勾选 **“背景图形”**，边距选 **“无”**，即可获得像素级精准的 16:9 高清 PDF。
