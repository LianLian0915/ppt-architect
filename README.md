# PPT Architect

PPT Architect 是一套面向技术汇报、科研报告和方案评审的演示文稿工作流。它根据文档、数据或已有 PPTX 组织逐页内容，使用 HTML 母版预览版式，并可按需导出可编辑的 PowerPoint 文件。

## 功能

| 功能 | 说明 |
| --- | --- |
| 新建演示 | 先整理关键数据、结论和证据，再选择适合每页的图表或版式。 |
| 改写旧稿 | 读取源 PPTX 的母版、主题色和字体，按需沿用现有设计体系。 |
| HTML 排版 | 提供 16:9 母版、五套主题（默认科技战略蓝），以及指标卡、树状关系图、流程图、战略路线图和决策页。 |
| PPTX 检查 | 检查元素重叠、画布越界、表格溢出和字体一致性，并提示缺少图表或配图的内容页。 |
| 共用审阅台 | ChatGPT 和 Antigravity 共用同一面板，可按页预览结构和定位问题，也可选取网页作为排版参考。 |

## 安装和接入

### Antigravity 和 Codex CLI

从仓库根目录运行对应的安装脚本。默认安装到两端的用户技能目录。

**macOS / Linux**

```bash
bash install.sh
```

用 `--agy` 或 `--codex` 仅安装到指定平台，用 `--project` 安装到当前项目。可通过 `AGY_SKILLS_DIR` 和 `CODEX_HOME` 指定安装位置。

**Windows PowerShell**

```powershell
.\install.ps1
```

用 `-Target agy`、`-Target codex` 或 `-Target project` 指定安装范围。可用 `-AgySkillsDir` 和 `-CodexSkillsDir` 覆盖默认路径。

### ChatGPT

[ChatGPT 接入指南](chatgpt/README_CHATGPT.md)介绍私有插件、Custom GPT 和本地 MCP 三种接入方式。构建私有技能包需要 Python 3.10+。

```bash
python3 chatgpt/build_plugin.py
python3 chatgpt/build_plugin.py --check
```

构建产物为 `dist/ppt-architect-chatgpt.zip`。

### 共用审阅台

在浏览器打开 [review/panel.html](review/panel.html) 可试用示例。[双端接入指南](review/README.md)提供 Antigravity App 本地插件配置和 ChatGPT 自定义 MCP 连接步骤。

面板中的「网页模板与排版参考」支持按场景选择内置版式，或粘贴具体模板网页。生成的排版说明可以发到当前对话，也可以复制后手动使用。

## 使用示例

- **科研汇报**：使用 `ppt-architect`，根据 `paper_notes.md` 和 `eval_results.csv` 制作组会汇报。先列出实验对照与关键结论，再用图表展示结果，输出 HTML 预览和可编辑 PPTX。
- **改写旧稿**：使用 `ppt-architect`，基于 `old_deck.pptx` 和 `new_requirements.md` 更新技术评审材料。沿用原稿的字体和色板，重新组织内容，并检查版式是否重叠或越界。

打开 [HTML 演示母版](assets/template.html) 后，可用左右方向键翻页、`N` 查看演讲备注、`T` 切换主题。需要 PDF 时，可在浏览器打印对话框中选择「另存为 PDF」，启用背景图形并将边距设为无。

## 命令行工具

安装 PPTX 解析依赖后，可以独立运行以下工具。

```bash
python3 -m pip install python-pptx

python3 scripts/inspect_pptx.py slides/source.pptx --json-out slides/inspect_report.json
python3 scripts/qa_check_pptx.py slides/deck.pptx --expected-font "微软雅黑"
python3 scripts/render_preview.py slides/deck.pptx --out slides/preview_grid.png
```

视觉密度检查默认输出建议。加上 `--strict-visual` 后，这类提示也会让检查返回失败。缩略图预览另需 LibreOffice、`pdftoppm` 和 Pillow。
