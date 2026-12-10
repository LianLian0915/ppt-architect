# 视觉资产配额、主题色板与 PPTX 高保真导出规范

---

## 一、 四套内置咨询级主题色板（Pluggable Theme Tokens）

HTML 母版（`assets/template.html`）通过 `<html data-theme="...">` 切换主题（浏览器预览按 `T` 键可循环预览），导出 `.pptx` 时使用完全对应的 Hex 色值：

| 主题 ID | 适用场景 | 主文本色 (`--text-primary`) | 强调色 (`--accent`) | 浅强调背景 (`--accent-soft`) | 卡片底色 (`--slide-bg-subtle`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`navy`**（默认） | 通用商业咨询、企业数字化、综合汇报 | `#1E293B` | `#0F4C81` | `#E0F2FE` | `#F8FAFC` |
| **`industrial`** | 工业制造、机器视觉、自动化产线、硬科技 | `#18181B` | `#C2410C` | `#FFEDD5` | `#FAFAFA` |
| **`medical`** | 医疗健康、生物医药、新能源与环保科技 | `#1E293B` | `#0F766E` | `#CCFBF1` | `#F8FAFC` |
| **`executive`** | 高管战略董事会、融资路演、金融投研 | `#1C1917` | `#A16207` | `#FEF3C7` | `#FAFAF9` |

*(注：若改写旧 `.pptx`，优先使用 `inspect_pptx.py` 提取的原文件主题色板覆盖上述预设。)*

---

## 二、 主动生图美化配额与提示词模板

1. **配额规则**：凡总页数 **≥ 6 页**的新方案或旧 PPTX 改写，在 `outline.md` 中主动规划 **2~4 张配图位**（1 张封面主视觉 + 2~3 张内页透明背景概念插画），用于打散文字墙或替代繁琐大表格。
2. **四大铁律**：
   - 内页插画必须声明 **`on a transparent background`**（透明通道 PNG）或纯白底，拒绝矩形底色“贴膏药”。
   - 画面严格禁字：**`no text, no letters, no numbers, no labels, no watermarks`**。
   - 锁定画风（推荐 `minimalist matte 3D isometric illustration` 或 `minimalist flat vector illustration`）与当前主题的精确 Hex 色值；首图生成后，后续配图引用首图作为参考图锁定材质与光影一致。
   - 统一落盘至 `./slides/assets/`（如 `slide_01_cover.png`、`slide_05_arch.png`）。
3. **Antigravity (Nano Banana 3) 标准提示词示例**：
   > `Minimalist matte 3D isometric illustration of [主题隐喻，如: industrial edge computing sensor node and optical lens], clean geometric forms, soft studio lighting, color palette strictly #0F4C81 deep navy blue and #E2E8F0 cool light gray, isolated on a transparent background, no text, no letters, no numbers, no labels.`
4. **Codex CLI 调度策略**：
   - 若环境已配置生图 MCP 工具或生图 API（`GEMINI_API_KEY` / `OPENAI_API_KEY`），直接调用生成并存入 `./slides/assets/`；
   - 若无生图工具，优雅降级为**内置高精内联 `<svg>` 概念图 + Micro-UI 进度条指标卡**，并在交付汇报中说明。

---

## 三、 PPTX 导出高保真规范（杜绝“白底黑字毛坯房”）

在步骤 4 编写 `python-pptx` 脚本将 HTML 定稿转为 `.pptx` 时，必须严格遵守以下映射规则：

1. **卡片容器高保真还原（命名规范联动 QA 脚本）**：
   - 不要只在白底上放裸文本框！每个 KPI 卡片、泳道步骤卡、对比卡片与矩阵象限，必须先绘制底层矩形容器（填充 `#F8FAFC`、`1pt` 边框 `#E2E8F0`）并命名为 **`CardBG_<页码>_<序号>`**，再在顶部绘制 `3pt` 高的强调色装饰条命名为 **`AccentBar_<页码>_<序号>`**，随后将标题与正文文本框置于容器内边距（内缩 `0.2 in`）之中。
   - 遵循 `CardBG_*` / `AccentBar_*` / `Divider_*` 命名规范后，`scripts/qa_check_pptx.py` 会自动识别父子包裹关系，既不会误报容器与内部文字重叠，又能精准捕获文字向下溢出容器底边的 Bug。
2. **原生可编辑矢量图表（严禁静态 PNG 插表）**：
   - 数据图表一律调用 `slide.shapes.add_chart()`（如 `XL_CHART_TYPE.COLUMN_CLUSTERED`、`LINE`、`DOUGHNUT`）写入真实 `CategoryChartData`，设置数据标签与主题色填充，确保在 PowerPoint / WPS 中可右键“编辑数据”。
   - 复杂架构图优先用 `python-pptx` 原生矢量形状（`MSO_SHAPE.ROUNDED_RECTANGLE` + 连接线）或独立 `.svg` 矢量文件嵌入。
3. **透明配图等比插入**：
   - 调用 `slide.shapes.add_picture(img_path, left, top, width=...)` 时**只传 `width` 或 `height` 其中一个参数**，让 `python-pptx` 自动按原始宽高比缩放，严禁同时传宽高导致图片拉伸变形。
4. **全篇字体与备注锁定**：
   - 遍历 `prs.slides` 所有 `shape.text_frame`（含 `shape.table` 单元格与 `shape.chart` 坐标轴/图例），显式设置 `font.name` 为全篇统一字体；将三段式演讲备注写入 `slide.notes_slide.notes_text_frame.text`。
