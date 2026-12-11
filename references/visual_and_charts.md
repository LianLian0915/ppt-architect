# 视觉资产配额、主题色板与 PPTX 高保真导出规范

---

## 一、 五套内置主题色板（Pluggable Theme Tokens）

HTML 母版（`assets/template.html`）通过 `<html data-theme="...">` 切换主题（浏览器预览按 `T` 键可循环预览），导出 `.pptx` 时使用完全对应的 Hex 色值：

| 主题 ID | 适用场景 | 主文本色 (`--text-primary`) | 强调色 (`--accent`) | 浅强调背景 (`--accent-soft`) | 卡片底色 (`--slide-bg-subtle`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`strategy`**（默认） | 年度战略、技术路线与决策评审 | `#10233D` | `#075CCB` | `#EAF2FE` | `#F5F8FC` |
| **`navy`** | 通用商业咨询、企业数字化、综合汇报 | `#1E293B` | `#0F4C81` | `#E0F2FE` | `#F8FAFC` |
| **`industrial`** | 工业制造、机器视觉、自动化产线、硬科技 | `#18181B` | `#C2410C` | `#FFEDD5` | `#FAFAFA` |
| **`medical`** | 医疗健康、生物医药、科研实验与新能源 | `#1E293B` | `#0F766E` | `#CCFBF1` | `#F8FAFC` |
| **`executive`** | 高管战略董事会、融资路演、金融投研 | `#1C1917` | `#A16207` | `#FEF3C7` | `#FAFAF9` |

`strategy` 采用深蓝封面与决策页、白底内页、蓝色标题竖线和通栏页脚。紫色与绿色标识不同阶段或技术模块。字号以清晰的无衬线字体为主，优先使用 Noto Sans SC 或微软雅黑。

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
   - 若无生图工具，优雅降级为**内置高精内联 `<svg>` 概念图 + 总分导图 + Micro-UI 进度条指标卡**，并在交付汇报中说明。

---

## 三、 PPTX 导出高保真规范（卡片容器 + 肘形箭头 + 原生统计图表）

在步骤 4 编写 `python-pptx` 脚本将 HTML 定稿转为 `.pptx` 时，必须严格遵守以下映射规则：

1. **卡片容器高保真还原（命名规范联动 QA 脚本）**：
   - 严禁在白底上只放裸文本框！每个 KPI 卡片、导图节点、泳道步骤卡、对比卡片与矩阵象限，必须先绘制底层矩形容器（填充 `#F8FAFC`、`1pt` 边框 `#E2E8F0`）并命名为 **`CardBG_<页码>_<序号>`**，再在顶部绘制 `3pt` 高的强调色装饰条命名为 **`AccentBar_<页码>_<序号>`**，随后将标题与正文文本框置于容器内边距（内缩 `0.18 in`）之中。
2. **总分思维导图与流程箭头导出（原生连接线）**：
   - 导出**总-分思维导图**或**横向流程流**时，调用 `slide.shapes.add_connector(MSO_CONNECTOR.ELBOW, x1, y1, x2, y2)` 或 `MSO_CONNECTOR.STRAIGHT` 绘制连接线，设置线宽 `1.75pt`、主题强调色，并通过 XML `<a:tailEnd type="triangle"/>` 添加箭头末端，同时将连接线命名为 **`Connector_<页码>_<序号>`**。需随卡片移动时，另用 `begin_connect()` 和 `end_connect()` 将两端绑定到指定形状的连接点。
3. **原生可编辑统计图表（严禁静态 PNG 插表）**：
   - 数据图表一律调用 `slide.shapes.add_chart()`（如 `XL_CHART_TYPE.COLUMN_CLUSTERED`、`LINE_MARKERS`、`DOUGHNUT`、`BAR_CLUSTERED`）写入真实 `CategoryChartData`，设置数据标签与主题色填充，确保在 PowerPoint / WPS 中可右键“编辑数据”。
4. **透明配图等比插入与全篇字体锁定**：
   - 调用 `slide.shapes.add_picture(img_path, left, top, width=...)` 时**只传 `width` 或 `height` 其中一个参数**，防止图片拉伸变形。
   - 遍历 `prs.slides` 所有 `shape.text_frame`（含 `shape.table` 单元格与 `shape.chart` 坐标轴/图例），显式设置 `font.name` 为全篇统一字体；将三段式演讲备注写入 `slide.notes_slide.notes_text_frame.text`。
