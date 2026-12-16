"""Summarize repeated feedback. Saving a long-term preference is a separate, explicit action."""
import argparse
import re
from collections import defaultdict
from pathlib import Path
from project import digest, dump, read, save, snapshot, themes

RULES = (
    ('theme', 'huayan-modern', r'华沿现代|现代技术风'),
    ('theme', 'huayan-classic', r'华沿经典|经典蓝白'),
    ('theme', 'research-engineering', r'科研工程|科研图解'),
    ('theme', 'field-review', r'现场复盘风|现场复盘模板'),
    ('theme', 'data-brief', r'数据简报风|数据简报模板'),
    ('theme', 'seminar', r'人文讲堂风|人文讲堂模板'),
    ('theme', 'consulting', r'咨询风|商业咨询'),
    ('labels', False, r'不要数值标签|隐藏数值|去掉数据标签'),
    ('labels', True, r'显示数值|标出数值|加上数据标签|显示数据标签'),
    ('fit', 'contain', r'保留完整图片|图片不要裁剪|原图完整|完整显示图片'),
    ('fit', 'cover', r'图片铺满|图片裁剪填充'),
    ('motion', 'none', r'不要动画|取消动画|关闭动效'),
    ('motion', 'fade', r'淡入切换|淡入动画|淡入效果'),
    ('framing', 'open', r'少用框|减少边框|不要这么多框|减少卡片'),
    ('framing', 'panels', r'增加分区框|保留卡片'),
    ('figure', 'large', r'放大主图|图片太小|放大图片|主图放大'),
)


def suggest(rounds):
    votes=defaultdict(lambda:defaultdict(set))
    for index,row in enumerate(rounds,1):
        message=row['feedback']
        if row.get('scope') in ('page','once') or re.search(r'仅本次|仅这次|仅这一页|只改第|第\s*\d+\s*页|这页',message):
            continue
        for key,value,pattern in RULES:
            match=re.search(pattern,message)
            if match and not re.search(r'(?:不要|不用|别|禁止|取消|不再)$',message[:match.start()]):
                votes[key][value].add(str(row.get('round',index)))
    result={'candidates':{},'conflicts':[]}
    for key,options in votes.items():
        if len(options)>1:
            result['conflicts'].append(key)
            continue
        value,ids=next(iter(options.items()))
        if len(ids)>=2:
            result['candidates'][key]=dict(value=value,rounds=sorted(ids))
    result['id']=digest(dump(result).encode())[:16]
    return result


def confirmed(store):
    return read(store) if store.exists() else {'defaults':{},'history':[]}


def commit(store,proposal,approval,keys):
    current=confirmed(store)
    content={k:v for k,v in proposal.items() if k!='id'}
    if not keys or approval!=proposal['id'] or approval!=digest(dump(content).encode())[:16]:
        raise ValueError('请先确认最新候选编号和具体字段')
    changed={}
    for key in keys:
        item=proposal['candidates'][key]
        value=item['value']
        if (key,value) not in [(k,v) for k,v,_ in RULES] or key in proposal['conflicts'] or len(set(item['rounds']))<2:
            raise ValueError('无效偏好')
        if current['defaults'].get(key)!=value:
            changed[key]=value
    if not changed:
        raise ValueError('没有新的偏好')
    current['history'].append(dict(id=approval,previous=current['defaults'].copy(),changes=changed))
    current['defaults'].update(changed)
    store.parent.mkdir(parents=True,exist_ok=True)
    save(store,current)


def undo(store):
    current=confirmed(store)
    if not current['history']:
        raise ValueError('没有可撤销记录')
    current['defaults']=current['history'].pop()['previous']
    save(store,current)


def draft_defaults(deck):
    """Fill omitted options only when creating a fresh story."""
    if deck.get('source') or deck.get('theme') == 'project':
        return deck
    defaults = read(Path(__file__).resolve().parents[1]/'preferences/default.json')
    deck.setdefault('theme', defaults['theme'])
    hints = deck.setdefault('designHints', {})
    for key,value in defaults.items():
        if key not in ('theme','overrides','labels','fit'):
            hints.setdefault(key,value)
    table_number=0
    for page in deck['slides']:
        if page.get('locked'):
            continue
        for e in page['elements']:
            if e['type']=='rect':
                e.setdefault('geometry',hints['cardGeometry'])
            if e['type']=='table':
                style=hints['tableStyle']
                if style=='auto':
                    style=('soft','striped','minimal')[table_number%3]
                e.setdefault('tableStyle',style)
                table_number+=1
            if e['type']=='chart':
                e.setdefault('labels',hints.get('labels',defaults['labels']))
            if e['type']=='image':
                e.setdefault('fit',hints.get('fit',defaults['fit']))
    return deck


def apply(deck,defaults):
    if deck.get('source') or deck['theme']=='project':
        raise ValueError('旧稿和项目母版不应用全局默认值')
    if 'theme' in defaults and defaults['theme'] in themes() and not deck.get('themeConfirmed'):
        for page in deck['slides']:
            if not page.get('locked'):
                page.setdefault('theme',defaults['theme'])
    for page in deck['slides']:
        if page.get('locked'):
            continue
        if defaults.get('motion')=='fade':
            page.setdefault('transitionEffect',dict(effect='fade'))
        for e in page['elements']:
            if e['type']=='chart' and 'labels' in defaults:
                e.setdefault('labels',defaults['labels'])
            if e['type']=='image' and 'fit' in defaults:
                e.setdefault('fit',defaults['fit'])
    # These are drafting instructions. Resizing existing objects automatically can cause collisions.
    deck.setdefault('designHints',{}).update({k:v for k,v in defaults.items() if k in ['framing','figure','motion']})
    return deck


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['suggest','commit','undo','apply'])
    p.add_argument('file',type=Path)
    p.add_argument('--store',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--confirmed')
    p.add_argument('--keys',nargs='+')
    a=p.parse_args()
    if a.action in ('suggest','apply'):
        if not a.out or a.out.exists():
            p.error('使用 --out 指向新文件')
        if a.action=='apply' and not a.store:
            p.error('指定 --store')
        data=suggest(read(a.file)) if a.action=='suggest' else apply(snapshot(a.file),confirmed(a.store)['defaults'])
        save(a.out,data)
        if a.action=='suggest':
            print(dump(data))
    elif a.action=='commit':
        if not a.store or a.store.resolve()==a.file.resolve():
            p.error('单独指定 --store')
        commit(a.store,read(a.file),a.confirmed,a.keys)
    else:
        undo(a.file)
