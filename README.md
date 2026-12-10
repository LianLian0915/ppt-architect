# PPT Architect Skill v11（咨询级无“AI味”演示文稿技能包 · Antigravity / Codex）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的标准化 Agent Skill。在保持轻量化与零重依赖优势的基础上，内置 **9 种咨询级高频版式**、**分级信息密度与三段式卡片结构**、**微视觉组件（Micro-UI）与内置 SVG 图表骨架**、**主动生图配额**以及 **PPTX 卡片容器高保真导出与防重叠 QA 门禁**。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md                  # Agent 技能核心指令（v11：含 9 种版式、分级密度、卡片保真与 QA 门禁）
├── install.sh                # macOS / Linux 一键安装脚本（Antigravity / Codex）
├── install.ps1               # Windows PowerShell 一键安装脚本（Antigravity / Codex）
├── README.md                 # 安装、版式一览与常用唤醒示例用语库
├── assets/
│   └── template.html         # 标准 1280×720 (16:9) 演示母版（内置 9 种版式、Micro-UI 与 SVG 图表）
└── scripts/
    └── qa_check_pptx.py      # PPTX 交付前几何重叠、容器溢出与字体一致性自动化检测脚本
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

> **沙盒 / 只读目录提示**：若遇到技能目录只读（如受限容器无法写入全局目录）导致持久化安装失败，可将本目录直接放入当前项目工作区的 `.codex/skills/ppt-architect/` 或 `.agent/skills/ppt-architect/`，或在对话中直接引用本仓库的 `SKILL.md` 执行；技能已内置降级指引，会将所有中间与最终产物输出到当前可写工作目录。

---

## 二、 v11 核心升级与内置版式库

1. **9 种咨询级高频版式（`assets/template.html`）**：
   - ① 深色封面/封底、② 全局目录（Agenda，≥5 页强制包含）、③ 章节过渡页（Section Divider）、④ 三栏 KPI 大字卡 + Micro-UI 进度条、⑤ 45/55 左文右图（三段式结构列表 + 透明配图/SVG）、⑥ 新旧方案双栏对比卡（Before vs. After）、⑦ 全宽 SVG 柱状对比图 + 底部三要点条、⑧ 四阶段横向泳道流程卡（Swimlane）、⑨ 2×2 四象限优先级矩阵与极简决策表。
2. **分级信息密度与三段式卡片（拒绝内容单薄）**：
   - 区分高管路演模式（50~75 字/页）与技术评审模式（90~140 字/页）；卡片严格遵循“核心论点 + 数据/机制 + 工程/业务影响”三段式结构，并辅以底部高光总结栏（`Takeaway Bar`）。
3. **PPTX 卡片容器高保真与智能 QA 门禁（`scripts/qa_check_pptx.py`）**：
   - 导出 `.pptx` 时同步绘制底层卡片矩形（`CardBG_*`）与顶部强调色条（`AccentBar_*`），避免沦为白底黑字毛坯房；`qa_check_pptx.py` 自动识别卡片嵌套层级，严格拦截同级元素碰撞、文本溢出卡片底边与字体不统一。
4. **实战级三段式演讲者备注（按 `N` 键查看）**：
   - 每页备注均包含：① 30 秒口播串词、② 底层实验/业务细节支撑、③ 评审追问 Q&A 预案。

---

## 三、 常用示例用语库（Prompt Cookbook，可直接复制使用）

### 场景 1：新方案 / 技术汇报从零生成（全流程 + 主动生图）
> “使用 `ppt-architect` 技能，读取 `docs/plan.md` 和 `results/benchmark.csv`，制作一份 10 页的技术方案立项汇报（信息密度按技术评审模式，轮换使用 KPI 卡、双栏对比卡、泳道流程与 2×2 矩阵版式）。第 2 页固定为全局目录，调用生图能力为封面和核心场景页生成透明背景极简 3D 哑光配图（画面无文字），数据页使用原生矢量图表。先输出并自检 `slides/deck.html`，再导出带卡片容器的 `slides/deck.pptx` 并跑通 QA 检查。”

### 场景 2：旧 PPTX 视觉翻新与去“AI 味”改写
> “使用 `ppt-architect` 技能，改写重构 `old_deck.pptx`。先提取原文件的字体、字号与品牌色板并全篇统一锁定，补全第 2 页全局目录；把原本文字过密或大表格堆叠的页面，用指标卡、Before/After 对比卡和透明背景概念配图重新设计，先在 `slides/revamp.html` 中完成排版自检，再导出 `slides/revamp.pptx` 并执行 QA 门禁。”

### 场景 3：多份旧方案合并与结构重组（防重叠 + 自动拆页）
> “调用 `ppt-architect` 技能，将 `v1_proposal.pptx` 与 `new_requirements.md` 合并为一份 12 页的完整汇报。清理旧页残留形状，内容超载的页面自动拆分，严格控制每页留白与边界间距，先出 HTML 定稿再导出 `slides/merged.pptx`，确保 `qa_check_pptx.py` 检测 0 重叠、0 越界。”

### 场景 4：定向唤醒生图美化指定页面 & 锁定画风一致性
* **批量指定页码生图替换文字墙**：
  > “按 `ppt-architect` 规范优化 `slides/deck.html`：第 4、6、8 页内容偏单薄，请为这三页各生成 1 张透明背景的极简扁平矢量插画（主色 `#0F4C81`、辅色 `#E2E8F0`、严禁出现任何文字），存入 `slides/assets/` 并改为左文右图布局，同步更新 `.pptx`。”
* **参考首图锁定全套画风**：
  > “参考 `slides/assets/slide_01_cover.png` 的材质、光影和配色风格，为第 5 页生成一个‘多节点边缘协同’的透明背景概念插画，保存到 `slides/assets/slide_05_collab.png` 并替换右侧占位框。”

### 场景 5：资料已齐全，跳过反问一步到位出稿
> “使用 `ppt-architect` 技能，基于当前目录的 `README.md` 和 `metrics.json` 直接生成 8 页路演汇报（跳过澄清提问，直接输出 `outline.md`、生成配图、构建 `slides/pitch.html` 并导出通过 QA 检查的 `slides/pitch.pptx`）。受众为投资人，核心结论聚焦降本 45% 与交付周期缩短一半。”

### 场景 6：局部单页版式微调与双端同步
> “遵循 `ppt-architect` 规范，把 `slides/deck.html` 的第 5 页拆分为两页（一页放三栏 KPI 大字卡，一页放全宽 SVG 柱状对比图 + 底部三要点条），其他页面版式与字体保持不变，修改后重新导出 `slides/deck.pptx` 并执行 QA 校验。”

---

## 四、 内置 HTML 母版快捷键与手动 QA 命令

- **HTML 演示快捷键**：`→` / `空格` 下一页，`←` 上一页，**`N` 键**呼出或隐藏当前页三段式演讲者备注（Speaker Notes）。
- **无损导出 16:9 PDF**：在 Chrome / Edge 中打开 HTML，按 `Ctrl+P` / `Cmd+P` 选择 **“另存为 PDF”**，勾选 **“背景图形”**，边距选 **“无”**。
- **手动运行 PPTX 防重叠与字体检测**：
  ```bash
  python3 ~/.gemini/config/skills/ppt-architect/scripts/qa_check_pptx.py slides/merged.pptx --expected-font "微软雅黑"
  ```
