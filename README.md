# PPT Architect 0.17.0

[下载 0.17.0 双平台安装包](https://github.com/LianLian0915/ppt-architect/releases/tag/v0.17.0)。已知限制和后续计划见 [TODOList](TODOList.md)。
制作或修改技术汇报时，先确认大纲，再比较设计样张，完整预览经用户确认后才生成正式文稿。支持华沿经典、华沿现代、科研工程、咨询、现场复盘、数据简报与人文讲堂。已有模板或局部修改可跳过选型。

- [工作流程与数据格式](references/workflow.md) · [设计原则](DESIGN.md) · [18 种布局](references/route_new_deck.md) · [旧稿修改边界](references/route_rewrite.md)
- [华沿代表页](assets/templates/huayan-classic/style-board.png) · [页面示例](tests/demo.json) · [版式输入示例](tests/story.json)
- 包内包含品牌母版及样例。发布前确认素材使用范围。原始交付 ZIP 无需随包分发。

## P2 进阶功能

[进阶操作](references/advanced.md) 说明原生动效与时间线核对、历史母版提取、长期偏好确认和撤销、设计一致性评分。用 [演示示例](tests/presentation.json) 生成预览，第 2 页包含按步播放以及一处刻意设置的标题色偏差。

## 内容质量

新稿先读 [内容审阅](references/content_review.md)。[分析型示例](tests/analysis-story.json) 展示基于资料的有向架构和重点图表。使用 scripts/layouts.py 生成新稿默认严格检查，旧稿和兼容样例保留建议模式。完整预览目录内 review.json 记录逐页问题，changes.json 记录改动。编辑器、模板迁移、版本恢复和 PDF 验收见 [工作手册](references/workflow.md)。

## 本地试用

Python 3.10+，建议在虚拟环境中安装依赖。以下只生成交互预览。

```bash
python3 -m pip install -r requirements.txt
mkdir -p slides/demo
cp tests/demo.json slides/demo/deck.json
python3 scripts/project.py samples slides/demo/deck.json
python3 scripts/project.py preview slides/demo/deck.json
```

在浏览器打开输出路径，修改后下载 JSON，再按工作流程生成新预览。离线工作台用于新建稿和项目数据，已有 PPTX 的自动局改仅支持部分文字，复杂对象需借助原生工具。测试运行 python3 -m unittest discover -s tests；可选 python3 tests/browser.py slides/demo 需 Playwright 和 Chrome，在独立测试目录运行。

## 安装到 Antigravity 或 Codex

使用 bash install.sh --agy 或 bash install.sh --codex，--project 安装到当前项目，默认同时安装到两个用户目录。可用 AGY_SKILLS_DIR 和 CODEX_HOME 覆盖路径。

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

## 验收

导出器报告几何冲突、越界和显式字体问题。缩略图检查需 LibreOffice、pdftoppm 和 Pillow。几何脚本无法验证所有公式、动画和媒体播放。交付前对照正式渲染逐页复核。

## 生成分发包

```bash
python3 chatgpt/build_plugin.py
python3 chatgpt/build_plugin.py --check
python3 chatgpt/build_plugin.py --target antigravity
python3 chatgpt/build_plugin.py --target antigravity --check
```

两个包均写入 dist/。Antigravity 可解压到技能根目录，保留 ppt-architect/SKILL.md 的层级。分发包不包含独立审阅服务器和开发测试脚本。
