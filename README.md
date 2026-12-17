# PPT Architect 0.22.0

用多轮对话把工作材料、实验记录或旧 PPT 整理成一份能讲清判断和依据的演示稿。适用于技术评审、科研汇报、年度复盘和方案决策。支持 ChatGPT、Google Antigravity 和 Codex。

**[下载 ChatGPT 插件](https://github.com/LianLian0915/ppt-architect/releases/download/v0.22.0/ppt-architect-chatgpt.zip)** · **[下载 Antigravity / Codex 技能包](https://github.com/LianLian0915/ppt-architect/releases/download/v0.22.0/ppt-architect-antigravity.zip)** · [版本说明与校验文件](https://github.com/LianLian0915/ppt-architect/releases/tag/v0.22.0)

## 一份 PPT 怎样完成

![从材料到可编辑演示稿。先分析听众和材料，比较三条内容主线并选择方向。建立论证图与大纲，经角色质疑和读者测试后确认内容。比较样张、修改完整预览，确认当前版本后导出 PPTX 并逐页复核。](assets/workflow.png)

**内容主线决定讲什么，视觉样张决定怎么呈现。** 有明确方向时可直接讨论大纲，已有模板时可沿用原风格。旧稿局改只处理授权范围，并提供受影响页面的对照。

如果质疑改变了结论，先回到内容讨论。预览后有修改，就用最新版本重新预览。**只有明确同意当前完整预览，才会生成正式 PPTX 或 PDF。** 选择样张、下载或回传编辑稿均不代表最终确认。

## 先串起全稿，再安排页面

年报和决策汇报默认采用**总分总**。先给出核心问题和初步判断，各章分别证明一个条件，最后汇总依据、限制与行动。技术探索可用**起承转合**。例如从响应慢的疑问出发，拆分排队和计算时间，发现三个模拟请求中排队都更久，因此先复测排队再决定是否扩容。

在预览里展开「内容审阅 → 连读标题与主线」，可以检查各页为何出现，以及它们如何支撑结论。新规划稿从三页起检查主线覆盖、页序、标题、承接和首尾回应。忠实整理和局改保留指定结构。旧规划稿若缺少主线，按[策划指南](references/planning.md)补充后重新审阅。

默认采用[华沿经典与图表优先的排版偏好](preferences/default.json)，完整显示图片、突出关键数值、关闭动效，说明文字尽量两行。内部标记、汇报自述、空泛话术和修订记录在交付前检查，真实限制保留在页面上。

## 公式与长段落如何变成主图

[双页算例](tests/visual-story.json) 用原生柱形图和可编辑分式说明每件为什么节省 30 元，再用流程图解释首件为什么多等 10 分钟。按下方本地体验流程，将示例文件替换为 `tests/visual-story.json` 即可查看。

助手负责提炼难点、核对参数并选择配图。脚本根据结构化输入生成原生图表和流程图，插图生成取决于当前环境。预览时只看标题和主图，检查能否复述同一结论。详见[难点图解与数学表达](references/visual_explanation.md)。

## 使用公开实景照片

新稿和整稿重构时，助手优先用项目实拍。缺少合适素材时，默认通过宿主的搜索能力补充可用的公开照片，并标注外部来源。离线预览和 PPTX 内嵌图片，署名和来源见预览、讲稿备注与 photo-sources.json。搜索与下载取决于当前环境，脚本本身不会在导出时联网。说“只用附件”或设置 designHints.webPhotos 为 off 即可关闭。详见[实景素材指南](references/web_photos.md)。

## 框架图与卡片怎样编辑

框架图可以按模块、子项、文字标签和连接线分别导出。短列表拆成独立卡片，支持圆角、胶囊、对角圆角、切角和直角。表格保留可编辑单元格，可选择圆角底板、斑马纹、简线或经典样式。圆角底板可独立移动。

正文达到四页时，默认建议约 70% 的页面有图解，约 30% 的正文页有独立配图。两种目标可调整。预览中打开「内容审阅 → 配图覆盖」查看缺口。[查看框架和双图对照的写法](references/visual_explanation.md)。

## 先试一句话

上传材料后，可以直接发送下面任一请求。

**主动策划 · 默认模式**

> 我要向研发负责人汇报这个项目，争取下一阶段的试验资源。先给三条不同的汇报主线，比较各自的收益、代价和证据缺口。推荐一条，等我选定再写大纲。

**忠实整理 · 保留原意与结构**

> 保留原稿顺序和术语，只改第 5 到 8 页。检查表格和结论是否一致，指出有疑问的地方，先给修改前后对照。

**深度研究 · 明确授权后查证外部材料**

> 可以查阅公开论文和官方资料。请找出与当前判断相反的证据，标明出处、日期和适用条件，区分外部结果与本项目实测数据。

只想审阅时，可以要求“只给问题清单、涉及页码和修改建议，先不做新稿”。

## 如何检查论证

以[响应时间复盘案例](tests/planning-story.json)为例，三个模拟请求的排队时间都超过了计算时间。服务负责人可以讨论是否先复测，运维人员关心扩容条件，开发人员则需要定位计时盲区。三条主线使用同一份材料，却要回答不同的问题。

三个样本不足以证明线上普遍存在积压。案例把建议收窄到**先按并发数和请求类型复测，再决定是否扩容**，并给出继续排查的判据。

| 检查对象 | 审阅时要回答的问题 |
| --- | --- |
| 开场与结尾 | 结论是否回答了听众最初的问题？ |
| 判断与证据 | 哪些是事实、计算和推断？什么反例会改变结论？ |
| 问题与方案 | 哪个环节解决哪个问题？模块之间传递什么？ |
| 实验与指标 | 样本、基准、条件和单位一致吗？结果能推广到哪里？ |
| 风险与应对 | 有哪些替代解释？如何区分？还剩哪些风险？ |
| 行动与验收 | 如何验证下一步有效？如果失败怎么办？ |

助手从两到三个相关角色提出质疑，再从观众可见的页面复述主张、证据和下一步。没有独立读者时标记为自审。新想法先作为建议讨论，确认后再写入正文。

预览中的「内容审阅」可展开标题主线、论证图、证据与反证、待验证项、拓展建议和评分依据。逻辑、洞察与设计分别评分。内容变更后，旧审阅失效。**脚本检查结构和部分常见错误，语义判断由当前助手完成。** 分数不能证明事实真实，也不能替代用户确认。

## 安装与更新

| 环境 | 操作 |
| --- | --- |
| ChatGPT | 工作区支持 Plugin Creator 时，上传上方 ChatGPT ZIP 并请求注册为私有插件。其他方式见 [ChatGPT 接入指南](https://github.com/LianLian0915/ppt-architect/blob/v0.22.0/chatgpt/README_CHATGPT.md)。 |
| Antigravity | 解压技能包，保留 `ppt-architect/SKILL.md` 层级。在解压后的 ppt-architect 目录运行 `bash install.sh --agy`。 |
| Codex | 使用同一个技能包，运行 `bash install.sh --codex`。 |
| Windows PowerShell | 在技能目录运行 `.\install.ps1 -Target agy` 或 `.\install.ps1 -Target codex`。 |

仅安装到当前项目时，从项目根目录运行安装脚本并指定 `--project` 或 `-Target project`。不指定安装范围时默认安装到两个用户目录。更新前备份自定义模板。已安装的旧版不会随仓库发布自动更新。

ChatGPT 可用的文件处理、脚本执行和渲染能力取决于会话环境。缺少工具时仍可进行内容讨论与人工复核，未执行的检查会明确标出。需要本地 MCP 或独立网页面板时，使用源码仓库中的[交互审阅面板](https://github.com/LianLian0915/ppt-architect/tree/v0.22.0/review)。

## 本地体验完整预览

在仓库或解压后的技能根目录运行。需要 Python 3.10+，建议使用虚拟环境。以下命令使用合成案例和已有的示例审阅记录，不生成正式 PPTX。

```bash
python3 -m pip install -r requirements.txt
mkdir -p slides/example
cp tests/planning-story.json slides/example/story.json
python3 scripts/project.py audit slides/example/story.json
python3 scripts/layouts.py slides/example/story.json
python3 scripts/project.py preview slides/example/deck.json
```

首次运行后打开 `slides/example/previews/v001/index.html`。已有 deck.json 时请直接对最新文件运行 audit 和 preview，避免重复初始化。真实项目需要重新编写策划和审阅记录。

| 文件 | 用途 |
| --- | --- |
| `content-review.json`、`argument-map.json` | 查看问题位置、审阅状态和论证依赖 |
| `reader.json` | 仅含可见文字、表格等内容的读者测试材料，图像与空间关系需看完整预览 |
| `deck.json` | 保存可续作页面、素材、策划和审阅记录 |
| `previews/vNNN/` | 保存每版 HTML、页面快照、内容审阅、设计评分和修改记录 |

在浏览器中编辑后点击「下载修改稿」，将最新 JSON 回传给助手或放回项目目录重新审阅。HTML 可能包含原始素材、审阅意见和对照稿，分享前请核对敏感信息。

## 设计、编辑与交付

- **视觉选型**　内置华沿经典、华沿现代、科研工程、咨询、现场复盘、数据简报和人文讲堂七套主题。未指定风格时，用相同内容比较三套样张。查看[华沿示例](assets/templates/huayan-classic/style-board.png)和 [18 种布局](references/route_new_deck.md)。
- **可编辑对象**　新稿支持原生文字、表格、图表、连接线、公式以及媒体。旧 PPTX 局改仅支持部分文字，复杂对象需用原生工具复核。
- **历史模板与反馈**　可从可信的 16:9 PPTX 提取母版与版式。长期偏好逐项确认后保存，可撤销。详见[进阶操作](references/advanced.md)。
- **正式交付**　确认后按[操作手册](references/workflow.md)导出并检查遮挡、越界、字体和媒体。缩略图复核需要 LibreOffice、pdftoppm 和 Pillow。浏览器动效模拟无法代替 PowerPoint 或 WPS 实机检查。

## 开发与验证

在完整源码仓库中运行以下命令。两个安装包输出到 `dist/`，不含独立审阅服务器和开发测试脚本。

```bash
python3 -m unittest discover -s tests
python3 chatgpt/build_plugin.py
python3 chatgpt/build_plugin.py --check
python3 chatgpt/build_plugin.py --target antigravity
python3 chatgpt/build_plugin.py --target antigravity --check
```

[策划与论证](references/planning.md) · [内容审阅](references/content_review.md) · [设计原则](DESIGN.md) · [旧稿修改边界](references/route_rewrite.md) · [已知限制与待办](TODOList.md)
