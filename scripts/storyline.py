"""Review audience-facing text and the ordered spine of a planned presentation."""
import re
from itertools import groupby

PATTERNS = {
    '总分总': ['总起','分述','总结'],
    '起承转合': ['起','承','转','合'],
}
COPY_RULES = [
    ('auditTag', r'待核实|待审阅|待补充|内部审计|内部复核|审阅意见|(?:【|\[)(?:待确认|待验证|TODO|审计|内部)[^】\]]*[】\]]',
     '移走内部标记，正文说明已知边界或具体待测条件'),
    ('metaCopy', r'本(?:页|张|次汇报|次演示|份报告|份PPT|PPT)(?:主要|将|旨在|用于|重点|展示|介绍|说明|围绕|讲述)|接下来(?:我|我们)?将(?:介绍|展示|汇报)',
     '直接陈述观察、判断或行动，删去汇报自述'),
    ('filler', r'提供(?:有力|强大|坚实|重要|有效)?支撑|支撑材料|(?:数据|技术|能力|方案|业务|项目|底层|核心|XX)支撑(?:$|[：:，。\s])',
     '写清谁采取了什么行动、产生了什么结果'),
    ('draftCopy', r'(?:上一版|上个版本|前一稿|旧稿|原稿|前稿|本稿修订|新版汇报|初稿相比|较上版)',
     '与旧稿的编辑差异只放修改记录，业务对比请写明具体基线'),
    ('rawTag', r'```|(?:^|\s)(?:/mnt/|/home/|[A-Z]:\\)|(?:【|\[|_)(?:20\d{2}[-_/]?\d{2}[-_/]?\d{2})(?:】|\]|_|$)|\{\{[^}]+\}\}|\b[\w-]+\.(?:json|py|pptx)\b',
     '清理文件名、路径、日期标签和模板代码，保留真实业务日期'),
]


def visible_strings(page):
    for e in page['elements']:
        if e['type'] in ('text','rect','ellipse'):
            yield e.get('text','')
        for row in e.get('rows',[]):
            yield from (x for x in row if isinstance(x,str))
    for link in page.get('links',[]):
        yield link.get('label','')


def check_copy(page, warn):
    for code, pattern, message in COPY_RULES:
        for value in visible_strings(page):
            match = re.search(pattern,value,re.I|re.M)
            if match:
                warn(code, message+'（'+match.group(0).strip()[:18]+'）')
                break


def check_arc(plan, pages, nodes, flag):
    ids = [pid for pid,p in pages.items() if p.get('layout') not in ('T02','T18')]
    arc = plan.get('arc')
    if not arc:
        if len(ids)>=3 and plan['mode']!='faithful':
            flag('arcMissing','请用总分总或起承转合串起全稿，逐页指定主线节点')
        return
    beats = arc['beats']
    stages = [stage for stage,_ in groupby(b['stage'] for b in beats)]
    if stages != PATTERNS[arc['pattern']]:
        flag('arcOrder','叙事阶段应依次为 '+' → '.join(PATTERNS[arc['pattern']]))
    path = [nodes.get(b['node']) for b in beats]
    if any(n is None for n in path):
        flag('arcNode','主线引用了不存在的论证节点')
        return
    if [n['page'] for n in path] != ids:
        flag('arcPages','主线需按实际页序覆盖每页一次，跳过目录和文献')
    start,end = path[0],path[-1]
    if start['type']!='question' or end['type']!='conclusion' or start['id'] not in end.get('needs',[]):
        flag('arcAnswer','结尾必须直接回应开篇的核心问题',end['page'])
    # Follow prerequisites backwards. A side branch sharing a source need not support the ending.
    support = set()
    queue = [end['id']]
    while queue:
        key = queue.pop()
        if key in support or key not in nodes:
            continue
        support.add(key)
        queue.extend(nodes[key].get('needs',[]))
    seen = set()
    for i,(beat,n) in enumerate(zip(beats,path)):
        pid = n['page']
        if pid not in pages:
            continue
        if n['id'] not in support:
            flag('arcDetour','本页主张没有参与最终结论，请补充论证关系或移至补充材料',pid)
        title = next((e.get('text','') for e in pages[pid]['elements'] if e.get('role')=='title'),'')
        if beat['anchor'].strip() not in title:
            flag('arcTitle','标题未体现本页主线，核对标题原句和论证节点',pid)
        if i:
            bridge = re.sub(r'[\W_]+','',beat.get('bridge',''))
            if not bridge or bridge in seen or bridge in ('承上启下','接下来','然后','下一页','继续介绍'):
                flag('arcBridge','说明上一页的发现为什么引出这一页，避免重复过渡',pid)
            seen.add(bridge)
