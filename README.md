# PPT Architect Skill（咨询级无“AI味”演示文稿技能包）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的标准化 Agent Skill。通过固化“行动标题（Action Title）+ 电报体字数限制 + 高留白 16:9 现代网格母版 + 本地真实数据图表闭环”工作流，彻底消除大模型制作 PPT 时常见的套话泛滥与廉价模板感。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md              # Agent 技能核心指令与四阶段工作流规范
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

### 场景 1：结合本地项目文档与数据自动生成
> “使用 `ppt-architect` 技能，读取工作区里的 `docs/architecture.md` 和 `results/benchmark.csv`，为我生成一份 10 页的技术架构评审演示文稿，输出为 `slides/review.html`。”

### 场景 2：从零规划商业/立项汇报（触发意图对齐）
> “调用 `ppt-architect`，帮我准备一份面向管理层的产线自动化改造立项汇报。”
> *(Agent 会先向你提出 3~4 个澄清问题确认听众、核心结论与指标，确认后再输出逐页脚本并生成页面。)*

### 场景 3：局部迭代修改单页版式
> “按 `ppt-architect` 规范，把 `slides/review.html` 的第 3 页拆成两页，左侧放系统架构 SVG 图，右侧只保留 3 个核心指标，其他页面保持不变。”

---

## 三、 内置 HTML 母版（`assets/template.html`）特性说明

`template.html` 已内置以下生产级演示能力，可直接用浏览器打开预览：

1. **严格 16:9 比例锁定与自适应缩放**：画布锁定 `1280px × 720px`，无论在笔记本小屏还是 4K 外接显示器上均等比居中缩放，文字绝不溢出折行。
2. **四种高频咨询级版式**：
   - 深色高对比封面页（`.slide.dark`）
   - 三栏大字核心指标卡（`.grid-3` + `.kpi-card`）
   - 45/55 左文右图架构拆解页（`.grid-45-55` + 内联 SVG 容器）
   - 极简对比与行动路线表（`.clean-table`）
3. **演示快捷键**：
   - `→` / `空格` / `PageDown`：下一页
   - `←` / `PageUp`：上一页
   - `N` 键：呼出 / 隐藏当前页的**演讲者备注（Speaker Notes）**
4. **一键无损导出 16:9 PDF**：
   - 在 Chrome / Edge 中打开生成的 HTML 文件，按 `Ctrl+P`（macOS 为 `Cmd+P`），目标打印机选择 **“另存为 PDF”**，勾选 **“背景图形”**，边距选 **“无”**，即可获得像素级精准的 16:9 高清 PDF 演示文稿。
