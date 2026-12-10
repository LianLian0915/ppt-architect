# PPT Architect Skill（咨询级无“AI味”演示文稿技能包 · Antigravity / Codex）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的标准化 Agent Skill。通过固化 **“先规划大纲与主动生图配额 → 批量生成透明背景视觉资产 → 先 HTML 排版定稿 → 导出可编辑原生矢量 PPTX → 强制防重叠 QA 门禁”** 的工程化流水线，彻底消除纯文字/大表格堆叠的“AI 模板味”以及合并旧方案时的元素重叠与格式割裂问题。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md                  # Agent 技能核心指令（含主动生图配额、多环境调度与 QA 门禁）
├── install.sh                # macOS / Linux 一键安装脚本（Antigravity / Codex）
├── install.ps1               # Windows PowerShell 一键安装脚本（Antigravity / Codex）
├── README.md                 # 安装与使用说明文档
├── assets/
│   └── template.html         # 标准 1280×720 (16:9) 极简咨询风 HTML 演示母版（含目录与透明配图容器）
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

---

## 二、 核心强化规范说明

1. **主动生图美化配额（Proactive Visual Generation）**：
   - 总页数 `≥ 6 页` 时，默认在大纲阶段自动规划 **2~4 张配图位**（1 张封面主视觉 + 2~3 张内页透明背景概念插画），用于打散纯文字页或替换旧 PPT 的繁琐大表格。
   - **Antigravity (agy)** 自动调用内置 **Nano Banana 3** 生成透明背景、无文字、锁定 Hex 色值与参考图画风的配图存入 `./slides/assets/`；**Codex CLI** 优先调用已挂载的生图 MCP/API，未配置时自动降级为高质感内联 `<svg>` 概念图示。
2. **强制先 HTML 后 PPTX 与防重叠 QA 门禁（`scripts/qa_check_pptx.py`）**：
   - 先基于 `template.html` 完成 `1280×720` HTML 排版与逐页自检，再按需用 `python-pptx` 导出含原生可编辑矢量图表（`add_chart()`）的 `.pptx`，交付前必须跑通 `qa_check_pptx.py` 确认 `0 重叠、0 越界、全篇字体统一`。
3. **强制全局目录页（≥ 5 页）与全局字体强统一**：
   - 第 2 页固定为全局目录页（Agenda），全篇字体家族、字号阶梯与色板强制对齐；改写旧 `.pptx` 时先提取原格式规范并清理旧残留元素。

---

## 三、 日常唤醒示例

* **新方案生成（自动触发主动生图配额）**：
  > “使用 `ppt-architect` 技能，读取 `docs/plan.md` 和 `results/benchmark.csv`，制作一份 10 页汇报，先出 HTML 定稿再导出可编辑 `.pptx` 并跑 QA 检查。”
* **旧 PPTX 改写翻新**：
  > “使用 `ppt-architect` 技能，改写重构 `old_deck.pptx`，提取原有字体与色板，补全全局目录，用透明配图和指标卡打散原本的文字墙和大表格，通过防重叠 QA 后交付。”
