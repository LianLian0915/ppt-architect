"""Deterministic argument checks. Only the host reviewer supplies semantic judgments."""
import hashlib
import json
import re
from graphlib import TopologicalSorter, CycleError
from pathlib import Path

import jsonschema
from storyline import check_arc

WEIGHTS = {
    'logic': dict(thesis=15, continuity=15, support=20, fit=15, rigor=15, completeness=10, action=10),
    'insight': dict(problem=20, value=20, alternatives=20, integration=15, feasibility=15, audience=10),
}


def visible(deck):
    """Text-only reader packet. Do not copy notes, source paths or expected answers."""
    result = []
    for page in deck['slides']:
        items = [{k: e[k] for k in ('type', 'text', 'rows', 'unit') if k in e}
                 for e in page['elements']]
        items.extend({'text': link['label']} for link in page.get('links', []) if link.get('label'))
        result.append(items)
    return result


def digest(deck):
    plan = {k: v for k, v in deck['planning'].items() if k != 'review'}
    data = json.dumps([plan, deck['slides']], ensure_ascii=False, sort_keys=True, allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def scope_warning(statement, evidence):
    # Narrow warnings for legacy drafts, never treat a regex match as semantic proof.
    if re.search(r'不能|无法|不足以|尚未|不建议|是否|暂缓|不可|不应|未能|待验证', statement):
        return
    if (re.search(r'全面上线|全量上线|所有.{0,8}产线.{0,8}(?:部署|推广)|全面部署|可投入生产', statement)
            and re.search(r'训练|loss|损失函数', evidence, re.I)
            and not re.search(r'通过验收|独立测试通过|现场验证通过', evidence)):
        return '训练记录无法单独支持上线决策，请核对独立验证、适用范围和验收标准'
    if (re.search(r'TCP.{0,12}mm|mm.{0,12}TCP', statement, re.I)
            and re.search(r'px|像素', evidence, re.I) and not re.search('真值|实测', evidence)):
        return '像素重复性不能直接证明 TCP 精度，请核对标定、位姿与独立真值试验'


def audit(deck, issues):
    pages = {p['id']: p for p in deck['slides']}
    first = next(iter(pages))

    def flag(code, message, page=first):
        issues.append(dict(page=page, code=code, message=message))

    plan = deck.get('planning')
    if plan is None:
        if deck.get('planningRequired'):
            flag('planning', '新稿需补齐内容策划和论证图')
        return dict(status='未启用', scores=None)
    schema = Path(__file__).resolve().parents[1]/'schemas/planning.schema.json'
    jsonschema.Draft7Validator(json.loads(schema.read_text(encoding='utf-8'))).validate(plan)
    routes = plan.get('routes', [])
    if routes:
        for key in ('id', 'thesis', 'path'):
            if len({re.sub(r'\s+', '', r[key]) for r in routes}) != 3:
                flag('routes', '三条主线需有不同的编号、主张与论证路径')
                break
        if plan['selected'] not in {r['id'] for r in routes} and not plan.get('fixedReason'):
            flag('selection', '请指定选中的主线或记录组合理由')
    if plan['mode'] != 'faithful' and not plan['ideas']:
        flag('ideas', '提出可检验的替代解释或备选方案')

    nodes = {n['id']: n for n in plan['nodes']}
    if len(nodes) != len(plan['nodes']):
        flag('duplicateNode', '论证节点 ID 重复')
    check_arc(plan, pages, nodes, flag)
    graph = {k: n.get('needs', []) for k, n in nodes.items()}
    users = {k: set() for k in nodes}
    for key, deps in graph.items():
        for dep in deps:
            if dep not in nodes:
                flag('dangling', f'{key} 引用了不存在的 {dep}', nodes[key]['page'])
            else:
                users[dep].add(key)
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as err:
        flag('cycle', '循环论证 ' + ' → '.join(err.args[1]))

    types = {n['type'] for n in nodes.values()}
    for kind in ('question', 'conclusion'):
        if kind not in types:
            flag('structure', '缺少核心问题或结论节点 '+kind)
    # A linked but unrelated pair is just as easy to miss as an isolated node.
    connected = set()
    queue = [k for k,n in nodes.items() if n['type']=='conclusion']
    while queue:
        key = queue.pop()
        if key in connected:
            continue
        connected.add(key)
        queue.extend(users[key])
        queue.extend(d for d in graph[key] if d in nodes)
    mapped = {n['page'] for n in nodes.values()}
    for pid, page in pages.items():
        if pid not in mapped and not page.get('cover') and page.get('layout') not in ('T02','T18'):
            flag('unmapped', '正文页没有对应论证节点', pid)

    for key, n in nodes.items():
        pid, kind = n['page'], n['type']
        deps = [nodes[d] for d in graph[key] if d in nodes]
        inputs = {d['type'] for d in deps}
        outputs = {nodes[d]['type'] for d in users[key]}

        def require(ok, code, message):
            if not ok:
                flag(code, key+' · '+message, pid)

        require(pid in pages, 'page', '引用的页面不存在')
        require(key in connected and (deps or outputs), 'orphan', '节点未连接到结论')
        if kind in ('evidence', 'counter'):
            require(n.get('source'), 'source', '补充可定位出处')
            require(n.get('kind') in ('fact','external','computed'), 'provenance', '注明事实、外部验证或计算')
            if n.get('kind') == 'computed':
                require(n.get('formula'), 'formula', '写明计算过程和口径')
            if kind == 'counter':
                require(n.get('response') and 'claim' in outputs, 'counter', '关联受影响判断，并解释反证如何改变边界')
        if kind == 'question':
            require('conclusion' in outputs, 'unanswered', '结论未回应开场问题')
        if kind == 'conclusion':
            require('question' in inputs and inputs & {'claim','action','hypothesis'}, 'closure', '关联问题和有依据的判断或待验证方案')
        if kind == 'problem':
            require('solution' in outputs, 'solution', '问题缺少对应方案')
        if kind == 'solution':
            require('problem' in inputs, 'problem', '方案没有对应问题')
        if kind == 'risk':
            require('mitigation' in outputs, 'risk', '风险缺少应对措施')
        if kind == 'mitigation':
            require('risk' in inputs, 'mitigation', '应对措施没有对应风险')
        if kind in ('action', 'hypothesis'):
            require('test' in outputs, 'verification', '缺少验证动作和验收口径')
        if kind == 'test':
            require(inputs & {'action','hypothesis'} and n.get('criterion') and n.get('conditions'),
                    'test', '注明验证对象、条件及可观察的判据')
        if kind == 'claim':
            require(n.get('kind') != 'proposal', 'proposal', '建议不能当作已验证判断')
            evidence = [d for d in deps if d['type']=='evidence']
            require(evidence, 'unsupported', '判断缺少直接证据，或改为待验证假设')
            if n.get('kind') == 'inference':
                require(n.get('conditions'), 'inference', '写明推断成立的前提')
            if n.get('metric') or n.get('unit') or n.get('baseline'):
                fields = ('metric','unit','conditions','baseline')
                require(all(n.get(k) for k in fields) and any(
                    all(d.get(k)==n[k] for k in fields) for d in evidence),
                    'mismatch', '未找到指标、单位、条件和基准一致的直接证据')
            warning = scope_warning(n['text'], ' '.join(d['text'] for d in evidence))
            if warning:
                flag('scopeJump', warning, pid)

    result = dict(status='待审阅', digest=digest(deck), scores=None)
    review = plan.get('review')
    if not review or review['digest'] != result['digest']:
        result['status'] = '内容已变更，待复核' if review else '待语义审阅'
        flag('pending', result['status'])
        return result
    for f in review['findings']:
        if f['page'] not in pages or f['role'] not in review['roles']:
            flag('reviewRef', '质疑记录引用了未知页面或角色')
        if f['status']=='open':
            flag('challenge', f['concern']+' → '+f['fix'], f['page'])
    if any(not any(f['role']==r for f in review['findings']) for r in review['roles']):
        flag('roles', '每个审阅角色需记录具体追问和处理结果')
    result['status'] = '有待处理项' if issues else '已记录审阅'
    result['scores'] = {group: round(sum(review[group][k]['points']*w for k,w in weights.items())/100, 1)
                        for group, weights in WEIGHTS.items()}
    return result
