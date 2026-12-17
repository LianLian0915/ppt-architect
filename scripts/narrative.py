"""Review the actual content, separately from geometry and style."""
import re
from visual import review_visual,coverage
from storyline import check_copy
from planning import audit, scope_warning
from collections import Counter


def review(deck):
    issues = []
    outline = []
    known = set()
    for page in deck['slides']:
        els = page['elements']
        title = next((e.get('text','') for e in els if e.get('role')=='title'),'')
        body = ' '.join(e.get('text','') for e in els if e.get('role')!='title')
        intent = page.get('intent','')
        pid = page['id']
        def warn(code,message):
            issues.append(dict(page=pid,code=code,message=message))
        if not deck.get('source') and not page.get('locked') and (
                deck.get('planningRequired') or deck.get('planning') or deck.get('editorialReview')=='strict'):
            check_copy(page,warn)
        if any(e.get('webPhoto') for e in els) and '外部实景' not in body:
            warn('photoCredit','为外部实景添加可见图注，避免被误认为本项目照片')
        outline.append(dict(page=pid,title=title,claim=page.get('claim',''),
                            evidence=page.get('evidence',''),transition=page.get('transition','')))
        if page.get('cover') or deck.get('source') or page.get('layout') in ['T02','T18']:
            if not deck.get('source') and '待填写' in title+body:
                warn('placeholder','请填写模板槽位')
            continue
        if (deck.get('planningRequired') or deck.get('planning') or page.get('needsVisual') or deck.get('editorialReview')=='strict') and not (
                page.get('locked') or (deck.get('planning') or {}).get('mode')=='faithful'):
            review_visual(page,warn)
        warning = scope_warning(title+' '+page.get('claim',''), page.get('evidence','')+' '+body)
        if warning:
            warn('scopeJump', warning)
        if not title.strip():
            warn('title','为本页写出要解释的问题或可验证的判断')
        if title and title in known:
            warn('repeat','与前页标题相同，明确新增信息或合并')
        if known and not page.get('transition'):
            warn('transition','说明上一页的哪个结果引出了本页问题')
        known.add(title)
        if re.search(r'待补|待填写|待提供|待确认|新文字|TODO|TBD|XX%',title+body,re.I):
            warn('placeholder','仍有占位内容，补充依据、标明待验证事项或删去')
        if re.search('全面赋能|大幅提升|显著优化|高效协同|智能化升级|形成闭环',title+body):
            warn('vague','用具体对象、处理动作、比较基准和可观测结果替换泛化表述')
        if not page.get('claim') and not page.get('question'):
            warn('purpose','缺少本页要回答的问题或明确判断')
        if not page.get('evidence') and intent not in ('plan','question'):
            warn('evidence','注明可定位的来源和口径，证据不足时改写为待验证问题')
        charts = [e for e in els if e['type']=='chart']
        if not charts and not any(e['type'] in ('image','video','table','formula') for e in els) and not page.get('links'):
            if not body.strip() or (len(body.strip())<34 and not deck.get('planning')):
                warn('thin','补充实际机制、观察或约束，也可并入上下页')
            if len(re.findall(r'\d+(?:\.\d+)?(?:%|ms|次|秒|件|个)',body))>=3:
                warn('buried','多组数字埋在正文中，检查是否可按同一口径绘制原生图表')
        for c in charts:
            if not c.get('unit') or not c.get('source',page.get('evidence')):
                warn('scope','图表需要单位、样本范围及数据出处')
            if 'focus' not in c and not c.get('highlights') and not c.get('balanced'):
                warn('focus','选定关键系列或类别，同等重要时标记 balanced')
            if not c.get('insight'):
                warn('chart','说明主要差值、趋势或异常以及它影响的判断')
            if any(e.get('rows')==c['rows'] and e['type']=='table' for e in els):
                warn('duplicate','表格与图表内容完全相同，优先把空间留给差异和适用边界')
        if page.get('links'):
            for points,link,box in links_for(page):
                if box and (box['x']<0 or box['y']<0 or box['x']+box['w']>1280 or box['y']+box['h']>720):
                    warn('label','关系文字超出页面，请调整 x、y 或 w')
                for e in els:
                    x,y=e['x'],e['y']
                    right,bottom=x+e['w'],y+e['h']
                    if box and box['x']<right and box['x']+box['w']>x and box['y']<bottom and box['y']+box['h']>y:
                        warn('label','关系文字遮挡 '+e['id']+'，调整标签位置')
                    for (u,v),(a,b) in zip(points,points[1:]):
                        if min(u,a)<right and max(u,a)>x and min(v,b)<bottom and max(v,b)>y:
                            warn('crossing','连线穿过 '+e['id']+'，调整节点或路径')
                            break
        if intent in ('architecture','framework','process','tree') or page.get('layout') in ('T08','T11') or re.search('系统架构|架构图|框架图|技术框架|架构设计|总体架构|系统框架|数据流|技术路线|处理流程',title):
            links=page.get('links',[])
            nodes={e['id'] for e in els if e.get('role')=='node' or (e['type']=='rect' and e.get('role')!='item')}
            if links and (intent in ('architecture','framework') or re.search('框架图|架构图',title)) and len(nodes)<2:
                warn('flatFramework','把主要模块和文字拆成至少两个可独立编辑的节点，不要把框架压成整图')
            if not links:
                warn('flow','缺少有向关系，明确输入、处理、输出或分支条件')
            else:
                touched={a[k] for a in links for k in ('from','to')}
                if nodes-touched:
                    warn('isolated','存在未连接模块：'+'、'.join(sorted(nodes-touched)))
                if not any(a.get('label') for a in links):
                    warn('handoff','标明关键连线传递的数据、触发条件或反馈')
    planning = audit(deck, issues)
    return dict(planning=planning,coverage=coverage(deck),outline=outline,issues=issues,counts=dict(Counter(i['code'] for i in issues)))


def route(a,b,link):
    """Orthogonal paths in logical coordinates, including backwards feedback."""
    x,y=a['x']+a['w']/2,a['y']+a['h']/2
    u,v=b['x']+b['w']/2,b['y']+b['h']/2
    if link.get('viaY') is not None:
        z=link['viaY']
        return [(x,y+a['h']/2*(1 if z>y else -1)),(x,z),(u,z),(u,v+b['h']/2*(1 if z>v else -1))]
    if abs(x-u)>=(a['w']+b['w'])/2:
        sign=1 if u>x else -1
        x+=sign*a['w']/2
        u-=sign*b['w']/2
        m=(x+u)/2
        return [(x,y),(u,v)] if y==v else [(x,y),(m,y),(m,v),(u,v)]
    sign=1 if v>y else -1
    y+=sign*a['h']/2
    v-=sign*b['h']/2
    m=(y+v)/2
    return [(x,y),(u,v)] if x==u else [(x,y),(x,m),(u,m),(u,v)]


def links_for(page):
    lookup={e['id']:e for e in page['elements']}
    for i,link in enumerate(page.get('links',[])):
        if link['from']==link['to'] or not all(link[k] in lookup for k in ['from','to']):
            raise ValueError(f"{page['id']} 连接线端点无效")
        points=route(lookup[link['from']],lookup[link['to']],link)
        if link.get('label'):
            a,b=points[0],points[-1]
            middle=link.get('viaY',(a[1]+b[1])/2)
            offset=0 if a[1]==b[1] else 79
            box=dict(type='text',id=f'link-label-{i}',text=link['label'],
                     x=(a[0]+b[0])/2-70+offset,y=middle-34,w=140,h=30,
                     size=17,align='center',color=link.get('color','#36547A'))
            box.update({k:link[k] for k in ('x','y','w') if k in link})
        else:
            box=None
        yield points,link,box
