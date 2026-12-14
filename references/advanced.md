# 演示效果、项目模板和长期偏好

所有项目文件写入可写工作区。默认保留静态阅读效果，只有用户需要时才配置动效。预览确认和旧稿修改范围仍由 SKILL.md 约束。

## 放映与时间线核对

参考 tests/presentation.json。页面可设置 transitionEffect，effect 为 fade、push 或 wipe，speed 为 slow、med、fast。不要占用描述内容衔接的 transition 字段。animations 为按点击顺序排列的数组，每项指定目标元素 id 和效果，可选 100 至 5000 毫秒的 duration。

```json
{
  "transitionEffect": {"effect":"fade","speed":"med"},
  "animations": [
    {"target":"bars","effect":"wipe","duration":650},
    {"target":"highlight","effect":"fade","duration":500}
  ]
}
```

- 编辑器选中元素设置出现、淡入或擦除，可提前、推后或取消。每个元素仅支持一次入场，视频播放器的播放时间线单独保留。「预览动效」自动演示本页；「演示」中点击、空格或右箭头逐步播放，左箭头回到上一页。系统减少动效设置会缩短预览时长。浏览器只是近似模拟，PDF 始终为静态画面。
- 新稿写入 PowerPoint 原生切换和点击序列。旧稿局改不重建动画，按原始形状编号模拟可识别的入场。复杂触发器、运动路径、媒体控制和部分兼容格式不模拟。保留源稿，使用 PowerPoint 复核实际播放。
- 执行 python scripts/motion.py output.pptx 可检查对象引用和时间节点编号。局改时追加 --original old.pptx，比对各页 timing 与 transition 的规范化 XML 摘要。结构变化或悬空引用会返回非零退出码。导出报告的 motion 字段记录检查与警告。

## 项目设计与评分

可选主题新增 field-review（现场复盘）、data-brief（数据简报）、seminar（人文讲堂）。其 DESIGN.md 记录来源及复用边界。原有主题及母版的权利范围不变。选型仍为三组，以项目 theme 为首选，按华沿经典、华沿现代、科研工程顺序补足，工作台可切换其他主题。

每次预览生成 design.json。编辑器在页面下方展示全稿和单页评分，展开后点击某项可定位目标。修改后重新生成预览更新评分。正式 QA 的 design 字段保留相同依据。分数是规则检查结果，不能衡量叙事质量、真实性或艺术水准。

每页从 100 分起，最低为 0，全稿取各页平均值，保留一位小数。每个元素按命中项累加扣分：

| 检查项 | 条件 | 分值 |
|---|---|---|
| 标题对齐 | 非封面标题与同主题最常用左上坐标任一轴偏离超过 6px，并列时取最先出现值 | 8 |
| 标题字号 | 非封面标题偏离主题超过 4px | 5 |
| 辅助小字 | 小于 16px，已计入标题字号的对象不重复扣 | 4 |
| 字体 | 显式字体不属于主题中、英、数学字体 | 5 |
| 文字对比度 | 按相对亮度比，普通字低于 4.5，大字（24px 或 19px 粗体）低于 3 | 10 |
| 标题色 | 无显式填充的非封面标题偏离主色 | 4 |
| 图表单位 | 缺少 unit | 5 |

仅检查已建模的文字、矩形和椭圆文本及图表单位。图片背景不推断真实亮度，品牌封面未指定填充时跳过对比度。局改模型不完整，跳过评分。允许有理由的例外，不以分数阻止交付。

## 从历史稿创建项目模板

仅使用有权复用的可信 16:9 PPTX。输出目录须为新目录。提取需要 LibreOffice 和 pdftoppm。以下页码从 1 开始，可按任意顺序选择样页。

```bash
python scripts/extract_template.py extract reference.pptx slides/my-template
python scripts/extract_template.py create slides/my-template slides/new-project --pages 1 3 6
python scripts/project.py preview slides/new-project/deck.json
```

1. 提取原生母版、版式、主题和嵌入的品牌图片，按源页收集元素坐标、常用显式字体、字号、配色。master.pptx 仅含版式背景样页，patterns.json 保存不含原文的槽位。检查模板中可能存在的固定文字、商标、其他母版和版权信息。源稿中的整页截图、浮动页脚和图片不自动升级为品牌母版。不要直接公开模板。
2. 第一条命令可追加 --no-render，仅供结构检查。没有版式背景时不可生成完整预览。模板使用局部 template/ 目录，不覆盖全局主题。调整 tokens.json 请在创建项目之前完成。
3. 创建后的文字槽位需要填写内容。图片、表格和图表的槽位记录 slotType，使用真实素材及 rows 替换。复杂组合、图表数据、备注、动画和视频不作为模板内容继承。按内容规范补充 claim、evidence、transition，再预览。单次项目只用该套母版，切换母版版式后核对遮挡。移动项目时携带整个 template/ 目录。模板变化会使原有确认失效。

## 长期偏好

按用户授权记录必要反馈。工作区 feedback.json 为数组，每项使用 round 标识轮次，feedback 为用户原意，scope 为 page 或 once 的局部要求会跳过。可识别的主题、图表数值标签、原图适配、动效、框线和主图大小见 scripts/preferences.py 的 RULES。只提炼至少两个不同轮次一致的方向；存在冲突时提示人工取舍，不自动选边。规则未识别时按原意与用户讨论，不代为同意。

```json
[
  {"round":1,"feedback":"图片不要裁剪，显示数值"},
  {"round":2,"feedback":"完整显示图片，显示数据标签"}
]
```

先执行 python scripts/preferences.py suggest feedback.json --out proposal.json。仅展示候选、轮次和影响范围，等待用户明确同意保存哪些字段。候选文件不会写入长期配置。不要把普通修改、预览通过或默认选项视为长期授权。

```bash
python scripts/preferences.py commit proposal.json --store private/settings.json --confirmed 用户确认的候选编号 --keys fit labels
python scripts/preferences.py apply deck.json --store private/settings.json --out preferred.json
python scripts/preferences.py undo private/settings.json
```

保存、撤销均只操作指定设置文件；撤销回到上次保存前，不回改已交付项目。只将 defaults 和历史变更写入设置，不保存反馈原文。编号用于防止误用版本，不能代替对话授权。新建草稿时按授权应用，已有明确主题请设置 themeConfirmed 为 true。显式元素属性与锁定页优先。框线、主图大小和无动画等要求写入 designHints，编排时采用，避免自动缩放或删除已有内容。不要把用户设置打入安装包。浏览器「保存偏好」导出的项目风格 JSON 仍是独立的单项目功能。
