# 项目操作手册

示例命令从技能根目录运行，项目路径替换为独立的可写目录。需要 Python 3.10+ 和 requirements.txt 所列依赖。不要在技能目录内写项目。无脚本环境按 SKILL.md 执行对话和视觉确认，清楚标记不可用能力。

## 输入

以 tests/demo.json 为页面数据例子。也可以仿照 tests/story.json 编写 story.json，运行 python scripts/layouts.py slides/job/story.json 初始化同目录 deck.json，已存在时不会覆盖。输入与输出都采用 UTF-8。不把示例数据带入真实项目。

- deck.json 必填 theme 和 slides。主题值 huayan-classic、huayan-modern、research-engineering、consulting。单页可用 theme 覆盖。slides 中每页含稳定 id、elements，另可有 cover、notes、locked、background。页面 ID 不随排序改变。
- 元素至少有唯一 id、type 和逻辑像素 x/y/w/h。文字用 text，role 为 title 时跟随主题标题。可设 color、fill、size、font、bold、align、line。rect、ellipse 可带文字，arrow 为水平向右连接线。image 的 src 使用项目内相对 PNG/JPEG 路径或内嵌 data URI，fit 为 contain 或 cover。video 是留空用的可编辑框，嵌入真实视频需另用支持媒体的工具。
- table 和 chart 用 rows 二维数组。图表首行是系列名，首列为类别，余项为真实数值，kind 为 bar 或 line。表格和图表可用相同 dataId 关联，编辑器会同步未锁定页的同源数据。导出前核对锁定页及未关联数据。formula 需提供纯数学命名空间的 omml 和预览用 text。复杂数学排版在正式稿中复核。
- 用户反馈及授权范围写入 decisions.md，单页意见不升级为长期偏好。样张或编辑器下载的偏好文件含 theme 与按页 ID 的 overrides。浏览器中使用「导入偏好」，或在制作前应用于对应未锁定页。只有用户明确要求时才持久化到用户偏好目录。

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

正式文件和 QA 报告保存在 output/。原生 PDF 需要在确认后通过 LibreOffice 或 PowerPoint 另存。导出后审阅真实渲染，报告未验证项并保留项目快照。无持久会话时交付项目目录压缩包，至少含最新自包含页面数据、确认记录、设计决定、预览与修改记录；局改还需 source.pptx 和 original.json。跨设备恢复后重新核对版本、字体和预览。
