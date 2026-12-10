# PPT Architect Skill（咨询级无“AI味”演示文稿技能包）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的标准化 Agent Skill。通过固化 **“先生成 HTML 排版定稿与逐页自检 → 再转化输出可编辑原生矢量 PPTX”** 的强制流水线，并内置**强制全局目录页（Agenda）**与**全篇字体/字号/配色强统一规范**，彻底消除大模型制作 PPT 时常见的格式割裂、缺少目录导航与廉价模板感。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md              # Agent 技能核心指令与强制五步流水线（含全局字体锁定与强制目录规范）
├── install.sh            # macOS / Linux 一键安装脚本
├── install.ps1           # Windows PowerShell 一键安装脚本
├── README.md             # 安装与使用说明文档
└── assets/
    └── template.html     # 标准 1280×720 (16:9) 极简咨询风 HTML 演示母版（内置全局目录页版式）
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

> **沙盒 / 只读目录提示**：若在部分云端沙盒或受限环境中遇到技能目录只读（如无法写入 `/home/agent`）导致持久化安装失败，可将本目录直接放入当前项目工作区的 `.codex/skills/ppt-architect/` 或 `.agent/skills/ppt-architect/`，或在对话中直接引用本仓库的 `SKILL.md` 执行；技能已内置降级指引，会将所有中间与最终产物输出到当前可写工作目录。

---

## 二、 核心强化规范说明

1. **强制全局目录页（Mandatory Agenda / TOC）**：
   - 凡总页数 **≥ 5 页**的演示文稿，**第 2 页固定为全局目录页**，清晰列出 3~5 个一级逻辑章节编号（`01`、`02`、`03`…），并与后续正文页顶部角标严格一一对应。
2. **全局字体与视觉格式强统一（Global Style Lock）**：
   - 全篇所有页面、文本框、表格单元格与原生图表的字体家族、字号阶梯（主标题 `26–28pt`、角标 `11–12pt`、正文 `16–18pt`、页脚 `10–11pt`）与页边距强制锁定一致。
   - 若基于已有 `.pptx` 模板或文档改写，系统会先提取原文件的主体字体、字号与色板并全篇强制对齐，杜绝跨页字体跳变。
3. **强制五步流水线（先 HTML 后 PPTX）**：
   - 读取资料与意图对齐 → 输出含目录的逐页脚本（`outline.md`） → 生成 `1280×720` HTML 并完成逐页排版与格式一致性自检 → 按需导出含原生可编辑矢量图表的 `.pptx` → 最终核对汇报。

---

## 三、 在 agy / Codex 中的使用方式

### 场景 1：先出 HTML 排版定稿，再导出可编辑 PPTX
> “使用 `ppt-architect` 技能，读取工作区里的 `docs/architecture.md` 和 `results/benchmark.csv`，先生成并优化 `slides/deck.html` 排版，再导出可编辑的 `slides/deck.pptx`。”

### 场景 2：基于已有模板整合内容并强制统一全篇格式
> “使用 `ppt-architect` 技能，读取当前目录的 `template.pptx` 和需求文档，保持原模板的字体与色板规范，补全全局目录页，先出 HTML 预览优化后再导出 `slides/final.pptx`。”

### 场景 3：局部迭代修改单页版式或矢量图表
> “按 `ppt-architect` 规范，修改 `slides/deck.html` 的第 4 页布局并同步更新 `slides/deck.pptx`。”

---

## 四、 内置 HTML 母版（`assets/template.html`）快捷键与 PDF 导出

- **演示快捷键**：`→` / `空格` 下一页，`←` 上一页，**`N` 键**呼出或隐藏当前页演讲者备注（Speaker Notes）。
- **无损导出 16:9 PDF**：在 Chrome / Edge 中打开生成的 HTML 文件，按 `Ctrl+P`（macOS 为 `Cmd+P`），目标打印机选择 **“另存为 PDF”**，勾选 **“背景图形”**，边距选 **“无”**，即可获得像素级精准的 16:9 高清 PDF。
