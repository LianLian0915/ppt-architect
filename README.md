# PPT Architect Skill（咨询级无“AI味”演示文稿技能包）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的标准化 Agent Skill。通过固化 **“先生成 HTML 排版定稿 → 再转化输出可编辑原生矢量 PPTX → 最后强制执行防重叠与视觉 QA 门禁检查”** 的五步流水线，彻底消除合并或改写旧方案时常见的元素重叠、格式割裂、缺少目录导航与交付前未核验的问题。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md                  # Agent 技能核心指令（含防重叠安全铁律与交付前强制 QA 门禁）
├── install.sh                # macOS / Linux 一键安装脚本
├── install.ps1               # Windows PowerShell 一键安装脚本
├── README.md                 # 安装与使用说明文档
├── assets/
│   └── template.html         # 标准 1280×720 (16:9) 极简咨询风 HTML 演示母版（内置全局目录页）
└── scripts/
    └── qa_check_pptx.py      # PPTX 交付前几何重叠、画布越界与字体一致性自动化检测脚本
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

1. **防重叠与安全合并铁律（Anti-Overlap & Safe Merge）**：
   - 合并或重构旧 `.pptx` 页面时，严禁在保留旧残留框的同时叠加新元素；所有页面严格按互不侵犯的页眉、内容区、页脚安全边界布局，元素间留足安全间距，超载内容自动拆页。
2. **交付前强制 QA 门禁检查（`scripts/qa_check_pptx.py`）**：
   - 在输出最终 `.pptx` 后，Agent 必须自动运行 `qa_check_pptx.py` 扫描全篇每一页的形状边界框与文本预估高度，检测**元素重叠、文本溢出越界、以及字体不一致**问题；一旦发现任何冲突必须原地修复并重新跑通检查，确认 `0 重叠、0 越界` 后才允许交付。
3. **强制全局目录页（Mandatory Agenda / TOC）与全局字体锁定**：
   - 总页数 `≥ 5 页` 时第 2 页固定为全局目录页；全篇所有页面、表格与原生图表强制锁定同一字体家族、字号阶梯与配色规范。

---

## 三、 在 agy / Codex 中的使用方式

### 场景 1：合并或修改旧方案（自动防重叠 + 统一字体 + QA 检查）
> “使用 `ppt-architect` 技能，合并 `old_deck.pptx` 和 `new_plan.md`，保持原模板字体与配色，补全全局目录页，先生成 HTML 排版优化，再导出 `slides/merged.pptx` 并执行交付前防重叠与视觉检查。”

### 场景 2：从零规划并生成全流程交付物
> “使用 `ppt-architect` 技能，读取 `docs/architecture.md` 和 `results/benchmark.csv`，先出 HTML 排版定稿，再导出含原生矢量图表的 `slides/review.pptx`。”

---

## 四、 内置 HTML 母版与手动 QA 检测命令

- **HTML 演示快捷键**：`→` / `空格` 下一页，`←` 上一页，**`N` 键**呼出或隐藏当前页演讲者备注（Speaker Notes）。
- **无损导出 16:9 PDF**：在 Chrome / Edge 中打开 HTML，按 `Ctrl+P` / `Cmd+P` 选择 **“另存为 PDF”**，勾选 **“背景图形”**，边距选 **“无”**。
- **手动运行 PPTX 防重叠与字体检测**：
  ```bash
  python3 scripts/qa_check_pptx.py slides/merged.pptx --expected-font "微软雅黑"
  ```
