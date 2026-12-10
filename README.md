# PPT Architect Skill v12（咨询级无“AI味”演示文稿技能包 · Antigravity / Codex）

专为 **Google Antigravity (agy)** 与 **OpenAI Codex CLI** 设计的工程化 Agent Skill。采用**渐进式披露架构**（`SKILL.md` 瘦身至 4KB 级核心路由 + 按需加载 `references/` 规范），内置 **旧 PPTX 深度解构脚本（`inspect_pptx.py`）**、**升级版表格/图表防重叠 QA 门禁（`qa_check_pptx.py`）**、**4 套咨询级主题色板**与 **9 种高频版式母版**。

---

## 目录结构

```text
ppt-architect/
├── SKILL.md                        # 核心入口与六大铁律（< 5 KB，低 Token 占用）
├── install.sh                      # macOS / Linux 一键安装脚本（Antigravity / Codex）
├── install.ps1                     # Windows PowerShell 一键安装脚本（Antigravity / Codex）
├── README.md                       # 安装、主题色板与常用唤醒示例用语库
├── references/
│   ├── route_rewrite.md            # 路由 A：旧 PPTX 深度解构、母版克隆与安全合并改写规范
│   ├── route_new_deck.md           # 路由 B：新方案 SCQA 规划、分级信息密度与 9 版式编排规范
│   └── visual_and_charts.md        # 主动生图配额、4 套主题色板字典与 PPTX 卡片容器保真规范
├── assets/
│   └── template.html               # 标准 1280×720 (16:9) 演示母版（支持 4 套主题切换 + 9 种版式）
└── scripts/
    ├── inspect_pptx.py             # 旧 PPTX 主题色、字体、母版版式与形状坐标深度解析脚本
    ├── qa_check_pptx.py            # PPTX 交付前形状/表格/图表防重叠、越界与字体一致性检查脚本
    └── render_preview.py           # 可选无头渲染逐页缩略图网格（Contact Sheet）视觉验收脚本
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

## 二、 v12 核心升级亮点

1. **渐进式披露瘦身（节省 70%+ 常驻上下文）**：
   - 入口 `SKILL.md` 精简为 4KB 核心路由与铁律，仅在改写旧 PPTX 时加载 `route_rewrite.md`，仅从零新建时加载 `route_new_deck.md`，大幅提升长对话推理稳定性。
2. **旧 PPTX 深度解构脚本（`scripts/inspect_pptx.py`）**：
   - 自动抽取旧 `.pptx` 的画布尺寸、可用母版版式索引、`theme1.xml` 主题色板、字体分布及每页文字密集度警告，支持基于原母版克隆重构而保留企业页眉/Logo。
3. **全面升级 QA 门禁（`scripts/qa_check_pptx.py` + `render_preview.py`）**：
   - 新增对**表格（`shape.has_table`）逐行单元格换行高度估算**与**原生图表（`shape.has_chart`）碰撞检测**，彻底拦截表格撑高压盖页脚的问题；若本机装有 LibreOffice，还可一键生成缩略图拼接网格 `preview_grid.png`。
4. **4 套可切换主题色板（`assets/template.html` 按 `T` 键实时切换）**：
   - 内置 `navy`（深海咨询蓝）、`industrial`（工业钛灰橙）、`medical`（医疗青绿）、`executive`（金融墨金）四套对比度校验色板，HTML 与 PPTX 导出双端同步。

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
