# PPT Architect Skill（咨询级无“AI味”演示文稿技能包 · Antigravity / Codex）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的标准化 Agent Skill。通过固化 **“先生成 HTML 排版定稿 → 再转化输出可编辑原生矢量 PPTX → 最后强制执行防重叠与视觉 QA 门禁检查”** 的五步流水线，结合“强制全局目录页 + 全局字体/格式强统一 + 全矢量可编辑图表”，彻底消除合并或改写旧方案时常见的元素重叠、格式割裂与“AI 模板味”。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md                  # Antigravity / Codex Agent 技能核心指令与五步流水线
├── install.sh                # macOS / Linux 一键安装脚本（Antigravity / Codex）
├── install.ps1               # Windows PowerShell 一键安装脚本（Antigravity / Codex）
├── README.md                 # 安装与使用说明文档
├── assets/
│   └── template.html         # 标准 1280×720 (16:9) 极简咨询风 HTML 演示母版（内置全局目录页）
└── scripts/
    └── qa_check_pptx.py      # PPTX 交付前几何重叠、画布越界与字体一致性自动化检测脚本
```

---

## 一、 快速安装（Antigravity 与 Codex CLI）

解压本技能包并进入 `ppt-architect` 目录后，按操作系统执行对应安装脚本：

### 1. macOS / Linux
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

### 2. Windows (PowerShell)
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

> **自定义路径与只读目录提示**：
> - 如需指定其他 Antigravity 技能目录，可在 macOS/Linux 下传入 `AGY_SKILLS_DIR=/你的路径 ./install.sh --agy`，或在 Windows 下传入 `-AgySkillsDir "你的路径"`。
> - 若遇到技能目录只读（如受限沙盒）导致持久化安装失败，可将本目录直接放入当前项目工作区的 `.codex/skills/ppt-architect/` 或 `.agent/skills/ppt-architect/`，或在对话中直接引用本仓库的 `SKILL.md` 执行。

---

## 二、 核心强化规范说明

1. **强制五步流水线（先 HTML 后 PPTX）**：先读取资料与对齐意图 → 输出含目录的逐页脚本（`outline.md`） → 基于 `assets/template.html` 生成 `1280×720` HTML 并做逐页排版自检 → 按需用 `python-pptx` 导出含原生可编辑矢量图表的 `.pptx` → 交付前执行防重叠与格式 QA 检查。
2. **强制全局目录页（总页数 ≥ 5 页）**：第 2 页固定为目录页（Agenda），列出 3~5 个一级逻辑章节编号（`01`、`02`、`03`…）并与正文页顶部角标严格对应。
3. **全局字体与格式强统一**：全篇字体家族、字号阶梯（主标题 `26–28pt`、角标 `11–12pt`、正文 `16–18pt`、页脚 `10–11pt`）、页边距与配色强制锁定一致；基于旧 `.pptx` 改写时先提取原格式并全篇统一。
4. **防重叠安全合并与交付前 QA 门禁（`scripts/qa_check_pptx.py`）**：合并旧页时先清理旧残留元素，严格划分页眉、主体内容区与页脚边界，交付 `.pptx` 前必须跑通几何碰撞与越界扫描，确认 `0 重叠、0 越界` 后再交付。

---

## 三、 在 agy / Codex 中的使用方式

* **合并/改写旧方案**：
  > “使用 `ppt-architect` 技能，合并旧 PPT 与新方案文档，统一全篇字体与配色，补全第 2 页全局目录，先生成 HTML 排版优化，自检后再导出可编辑 `.pptx` 并运行防重叠 QA 检查。”
* **新方案生成**：
  > “使用 `ppt-architect` 规范，根据方案文档与数据生成一份 10 页汇报。第 2 页为全局目录，控制单页字数并减少纯文字/大表格堆叠，先出 HTML 定稿，再导出原生矢量图表的 `.pptx` 并通过 QA 门禁。”

---

## 四、 内置 HTML 母版与手动 QA 检测命令

- **HTML 演示快捷键**：`→` / `空格` 下一页，`←` 上一页，**`N` 键**呼出或隐藏当前页演讲者备注（Speaker Notes）。
- **无损导出 16:9 PDF**：在 Chrome / Edge 中打开 HTML，按 `Ctrl+P` / `Cmd+P` 选择 **“另存为 PDF”**，勾选 **“背景图形”**，边距选 **“无”**。
- **手动运行 PPTX 防重叠与字体检测**：
  ```bash
  python3 ~/.gemini/config/skills/ppt-architect/scripts/qa_check_pptx.py slides/merged.pptx --expected-font "微软雅黑"
  ```
