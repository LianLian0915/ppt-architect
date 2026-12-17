# 项目操作手册

真实应用、设备和场景先按 [公开实景流程](web_photos.md) 查找、核验并嵌入照片。用户实拍优先，明确区分外部参考与项目证据。

示例命令从技能根目录运行，项目路径替换为独立的可写目录。需要 Python 3.10+ 和 requirements.txt 所列依赖。不要在技能目录内写项目。无脚本环境按 SKILL.md 执行对话和视觉确认，清楚标记不可用能力。

## 输入

新稿与重构先按 [主动策划](planning.md) 收敛内容主线和论证图，再执行 audit 和语义复核。使用 tests/planning-story.json 与 [内容审阅](content_review.md)。tests/demo.json 用来测试编辑器，tests/story.json 演示占位场景，不能作为成稿。仿照 tests/planning-story.json 编写 story.json，运行 python scripts/layouts.py slides/job/story.json 初始化同目录 deck.json，已存在时不会覆盖。输入与输出都采用 UTF-8。不把示例数据带入真实项目。

- deck.json 必填 theme 和 slides。主题值 huayan-classic、huayan-modern、research-engineering、consulting。单页可用 theme 覆盖。slides 中每页含稳定 id、elements，另可有 cover、notes、locked、background。页面 ID 不随排序改变。
- 元素至少有唯一 id、type 和逻辑像素 x/y/w/h。文字用 text，role 为 title 时跟随主题标题。可设 color、fill、size、font、bold、align、line。rect、ellipse 可带文字，arrow 为水平向右连接线。image 的 src 使用项目内相对 PNG/JPEG 路径或内嵌 data URI，fit 为 contain 或 cover。video 无 src 时为占位框，有 src 时嵌入项目内的 MP4。建议提供宽高比 ratio 与 PNG/JPEG 数据 URI 的 poster，浏览器选取视频时自动提取。
- table 和 chart 用 rows 二维数组。图表首行是系列名，首列为类别，余项为真实数值，kind 为 bar 或 line。表格和图表可用相同 dataId 关联，编辑器会同步未锁定页的同源数据。导出前核对锁定页及未关联数据。formula 需提供纯数学命名空间的 omml 和预览用 text。复杂数学排版在正式稿中复核。
- 用户反馈及授权范围写入 decisions.md，单页意见不升级为长期偏好。样张或编辑器下载的偏好文件含 theme 与按页 ID 的 overrides。浏览器中使用「导入偏好」，或在制作前应用于对应未锁定页。只有用户明确要求时才持久化到用户偏好目录。

单一规划稿迁移模板时保留规划，合并含规划的多份稿件后需根据新目标重建 planning。旧项目可继续原流程。使用 layouts.py 或从历史母版新建时自动设置 planningRequired。手写新 deck.json 也应设为 true。无审阅或摘要过期时仍可生成诊断预览，但不能批准交付。

## 整稿复核与偏好

从 story.json 初始化时，audit 与 layouts.py 使用同一份 preferences/default.json。省略主题时采用华沿经典，未指定的图片和图表分别补 fit=contain 与 labels=true。既有动画和显式配置保留。新稿默认不添加动画。其他设计偏好写入 designHints 供助手编排。可覆盖 maxNarrativeLinesPerBox、fit、labels 等字段。浏览器导入偏好只切换主题和逐页样式，数值标签可在图表属性单独切换。直接手写 deck.json 时按同样偏好编排。

打开“内容审阅”中的“连读标题与主线”，检查各页的角色与过渡。旧规划稿若提示 arcMissing，先按 [策划规范](planning.md) 补全主线并重审。流程图、标题和结尾要表达同一判断。审阅记录、反馈和源路径不放进正式稿。

## 难点图解

按 [图解规范](visual_explanation.md) 从材料提炼视觉关系。在 story.json 中可以混用传统布局页和 visual 页，用同一个 audit 和 layouts.py 命令。可将 tests/visual-story.json 复制到独立目录体验两页案例。

## 细节编辑与配图检查

新建稿可使用 [可编辑框架与子项](visual_explanation.md) 中的 framework、gallery 和 items。生成后通过内容审阅查看独立配图与图解页数，检查是否连续多页只有文字或小卡片。预览可新增卡片、单独修改子项、切换形状和表格样式。正式 PPTX 中每个子项均可独立选择，复杂折线和文字标签需在移动模块后核对。

## 选型和预览

1. 内容确认后将封面、原理、案例三页放在选型用 JSON 前三页，运行 python scripts/project.py samples slides/job/sample-input.json。发送 samples/vNNN/index.html，说明点击样张放大，下载偏好只代表选型。按主题编排不同的图文比例、视觉重心和对齐方式，元素可参考 tests/demo.json 的 variants 定义各主题位置和样式。已指定模板时省略。
2. 在编辑器导入样张下载的偏好并下载修改稿，或将所选 variants 中的位置、颜色和字号覆盖到对应元素。应用用户选择至完整 deck.json，运行 python scripts/project.py preview slides/job/deck.json。需要前后对照可追加 --compare slides/job/previews/v001/deck.json。旧稿局部模式自动与 original.json 比较。提供 previews/vNNN/index.html 和版本号，等待确认。
3. HTML 可离线打开。双击文字定位编辑框；点图片可替换，拖动右下角缩放。图表每行一条记录，列用 | 分隔。拖动缩略图排序。锁页保护内容，若前一版已锁定，先仅解锁并另存一次预览，再改动。版式重排会重置正文几何，复杂图解请手调或撤销。
4. 编辑后点击「下载修改稿」。浏览器不会自动覆盖本地文件。ChatGPT 用户可回传 JSON，Antigravity 可读取授权目录内下载稿。用最新文件在同一项目目录重新执行 preview，保留前版，列出变更。预览 HTML 内含完整素材及可选对照稿，分享前核对范围。不得从样张直接导出。
5. 收到用户对当前完整预览明确授权后才执行以下命令。版本替换为 project.json 记录值，路径使用当前预览输入。确认记录用于防误操作，不提供身份认证。

```bash
python scripts/project.py approve slides/job/deck.json --confirmed-version v001
python scripts/export_pptx.py slides/job/deck.json
python scripts/render_preview.py slides/job/output/v001.pptx --out slides/job/output/check.png
```

正式文件和 QA 报告保存在 output/。如需 PDF 和逐页差异，见下方交付复核。导出后审阅真实渲染，报告未验证项并保留项目快照。无持久会话时交付项目目录压缩包，至少含最新自包含页面数据、确认记录、设计决定、预览与修改记录；局改还需 source.pptx 和 original.json。跨设备恢复后重新核对版本、字体和预览。

## 编辑和恢复

- 浏览器点「打开草稿」读取工作台下载的自包含 JSON。支持 File System Access 的浏览器可用「同步到本地」，确认文件位置后自动写入修改稿。请使用独立草稿文件，避免覆盖已确认快照。受限环境使用下载回传，不假设 ChatGPT 能看到本地文件。
- Shift 多选元素，按首个对象对齐，选择两个对象可添加连线。点击节点修改标签、方向和折返高度。移动节点后连线根据边界重算。在图形密集页面检查交叉与标签遮挡。
- 图片四边按百分比裁剪，完整模式保留选中范围，覆盖模式再按容器比例居中裁剪。视频会嵌入 HTML 与 PPTX，注意附件大小。PDF 中仅检查静态画面。
- 公式可逐个编辑符号，或修改纯数学命名空间的 OMML，浏览器转 MathML 呈现分数、上下标、根式、矩阵和括号。复杂节点提示降级，仍需核对 Office 渲染。
- python scripts/history.py slides/job 列出各版变更字段、锁页及授权。追加 --restore v001 新建 restored-v001.json 和待确认预览，不覆盖原稿，保留当前锁定页。解锁需要单独生成一次预览。
- python scripts/templates.py source.pptx --out signals.json 检查主题色、实际颜色、字体、版式、媒体指纹和候选主题。建议值需结合品牌要求核实。python scripts/templates.py a/deck.json b/deck.json --theme huayan-modern --out merged/deck.json 迁移或合并完整项目，应用元素 variants，拒绝锁页换肤、页 ID 重复和同源数据冲突。旧稿局改 JSON 无法代表完整项目，禁止以它重建全稿。

## 交付复核

仅在批准且导出 QA 通过后运行 python scripts/delivery.py slides/job/deck.json。需要 LibreOffice、Poppler（pdftoppm、pdffonts）、可选 fontconfig，以及 Playwright 与 Chrome 或 Chromium。没有浏览器时追加 --pdf-only 跳过网页截图对比。脚本核对 PPTX 摘要与 PDF 页数，输出同名 PDF、逐页 PNG、左右对比图、像素差异、字体匹配和视频哈希。像素差异只用于定位，不能证明正确。公式、字体和视频播放以目标端复核为准。

## 按需扩展

[进阶操作](advanced.md) 包含历史模板的创建与复用、动效预览及保留检查、七种内置风格、长期偏好确认和逐项设计评分。
