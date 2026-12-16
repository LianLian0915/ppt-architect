"""Generate compact, individually editable PowerPoint shapes from card groups."""
import math
import re
import unicodedata

BULLET = re.compile(r'^(?:[•●▪◆·]|[-*]\s+|\d+[.)、]\s*)\s*')


def lines(text,size,width):
    def units(row):
        return sum(1 if unicodedata.east_asian_width(c) in 'WF' else .56 for c in row)
    return sum(max(1,math.ceil(units(row)*size/max(1,width))) for row in text.split('\n'))


def split_items(e,layout):
    if 'items' in e:
        items=e['items']
        if not isinstance(items,list) or not items or not all(isinstance(t,str) and t.strip() for t in items):
            raise ValueError('items 需要非空的子项文字列表')
        return e.get('text','').strip(),items
    if e.get('split') is False or layout not in ('T03','T04','T06','T17'):
        return None
    rows=[r.strip() for r in e.get('text','').splitlines() if r.strip()]
    if len(rows)<2:
        return None
    heading='' if BULLET.match(rows[0]) else rows.pop(0)
    if len(rows)<2 or not (all(BULLET.match(r) for r in rows) or e.get('split') or
                           (heading and len(heading)<=16 and all(len(r)<=24 for r in rows))):
        return None
    return heading,[BULLET.sub('',r) for r in rows]


def expand(e,layout):
    if e['type'] not in ('text','rect') or e.get('role') in ('title','subtitle','footer'):
        return [e]
    group=split_items(e,layout)
    if not group:
        if (e['type']=='rect' and layout in ('T03','T04','T06','T17') and
                e.get('text','').strip() and e.get('split') is not False):
            size=e.get('size',22)
            h=min(e['h'],max(72,math.ceil(lines(e['text'],size,e['w']-34)*size*1.35)+28))
            return [dict(e,y=e['y']+(e['h']-h)/2,h=h)]
        return [e]
    heading,items=group
    x,y,w,h=[e[k] for k in 'xywh']
    across=w>780 and h<240
    gap=12
    title_h=68 if heading else 0
    title_w=min(232,w*.24) if heading else 0
    cw=(w-title_w-gap*(len(items)-1+bool(heading)))/len(items) if across else w
    size=e.get('itemSize',21)
    heights=[max(56,math.ceil(lines(t,size,cw-34)*size*1.35)+24) for t in items]
    if heading and lines(heading,e.get('size',24),(title_w if across else w)-28)>1:
        title_h=92
    total=max([title_h,*heights]) if across else title_h+sum(heights)+gap*(len(items)-1+bool(heading))
    if total>h or cw<100:
        raise ValueError(f"{e['id']} 子项超出槽位，请精简、分栏或拆页")
    y+=int((h-total)/2) if layout!='framework' else 0
    parts=[]
    if heading:
        head={k:v for k,v in e.items() if k not in ('items','itemSize','split','itemShape')}
        head.update(type='rect',text=heading,w=title_w if across else w,h=total if across else title_h,
                    y=y,align='center',bold=True,size=e.get('size',24),geometry=e.get('geometry','round'))
        head.setdefault('fill','#102F83')
        head.setdefault('color','#FFFFFF')
        parts.append(head)
        if across:
            x+=title_w+gap
        else:
            y+=title_h+gap
    for i,(text,height) in enumerate(zip(items,heights)):
        key=e['id'] if not heading and not i else f"{e['id']}-item{i+1}"
        parts.append(dict(id=key,type='rect',role='item',text=text,x=x,y=y,w=cw,h=total if across else height,
                          geometry=e.get('itemShape','round'),align='center',size=size))
        if across:
            x+=cw+gap
        else:
            y+=height+gap
    return parts


def framework(v,elements,slide):
    groups=v['groups']
    if not 2<=len(groups)<=4:
        raise ValueError('框架图每行需要 2–4 个模块')
    gap=100
    width=(1154-gap*(len(groups)-1))//len(groups)
    slide['links']=[]
    slide['intent']='architecture'
    for i,group in enumerate(groups):
        if not group.get('name','').strip():
            raise ValueError('框架模块需要名称')
        x=63+i*(width+gap)
        card=dict(id=f'module{i+1}',type='rect',role='node',text=group['name'],items=group['items'],
                  x=x,y=180,w=width,h=335,geometry=group.get('geometry','round'),
                  itemShape=group.get('itemShape','round'))
        elements.extend(expand(card,'framework'))
        if i:
            output=groups[i-1].get('output','').strip()
            if not output or lines(output,17,gap-6)>1:
                raise ValueError('相邻模块需要简短的传递对象或条件，复杂分支请使用自定义 links')
            slide['links'].append({'from':f'module{i}','to':card['id'],'label':output,
                                   'w':gap-4,'x':x-gap+2,'y':177})
