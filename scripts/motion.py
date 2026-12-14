"""Small supported PresentationML subset. Keep foreign timing trees intact on edits."""
import argparse
import hashlib
import json
from itertools import count
from pathlib import Path
from lxml import etree as ET
from pptx import Presentation

P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
TRANSITIONS = ('fade', 'push', 'wipe')
EFFECTS = {'appear': (1, ''), 'fade': (10, 'fade'), 'wipe': (22, 'wipe(right)')}


def validate_motion(page):
    elements = {e['id']: e for e in page['elements']}
    seen = set()
    for step in page.get('animations', []):
        target = step['target']
        if target not in elements or target in seen:
            raise ValueError(f"{page['id']} 动画目标不存在或重复 {target}")
        if elements[target]['type'] == 'video':
            raise ValueError('视频播放不支持附加入场动画')
        seen.add(target)


def child(parent, tag, **attrs):
    return ET.SubElement(parent, P+tag, {k: str(v) for k,v in attrs.items()})


def insert(slide, name, before):
    element = ET.Element(P+name)
    root = slide._element
    pos = next((i for i,n in enumerate(root) if n.tag in {P+t for t in before}),len(root))
    root.insert(pos,element)
    return element


def apply_motion(slide, page, shape_ids):
    transition = page.get('transitionEffect')
    if transition:
        tr = insert(slide,'transition',('timing','extLst'))
        tr.set('spd',transition.get('speed','med'))
        kind = transition['effect']
        child(tr,kind,**({} if kind=='fade' else {'dir':'l'}))
    if not page.get('animations'):
        return
    timing = slide._element.find(P+'timing')
    if timing is None:
        timing = insert(slide,'timing',('extLst',))
    ids = count(1+max([int(n.get('id')) for n in timing.iter(P+'cTn')] or [0]))
    # add_movie() creates a root containing video timing. Reuse it.
    root = timing.find('./'+P+'tnLst/'+P+'par/'+P+'cTn')
    if root is None:
        root=child(child(child(timing,'tnLst'),'par'),'cTn',id=next(ids),dur='indefinite',restart='never',nodeType='tmRoot')
    children=root.find(P+'childTnLst')
    if children is None:
        children=child(root,'childTnLst')
    seq=child(children,'seq',concurrent=1,nextAc='seek')
    main=child(seq,'cTn',id=next(ids),dur='indefinite',nodeType='mainSeq')
    items=child(main,'childTnLst')

    def group(parent,delay,**kwargs):
        n=child(child(parent,'par'),'cTn',id=next(ids),fill='hold',**kwargs)
        child(child(n,'stCondLst'),'cond',delay=delay)
        return child(n,'childTnLst')

    def behavior(parent, duration, target):
        b=child(parent,'cBhvr')
        n=child(b,'cTn',id=next(ids),dur=duration,fill='hold')
        child(child(n,'stCondLst'),'cond',delay=0)
        child(child(b,'tgtEl'),'spTgt',spid=target)
        return b

    for step in page['animations']:
        sid=shape_ids[step['target']]
        preset,fx=EFFECTS[step['effect']]
        block=group(group(group(items,'indefinite'),0),0,presetID=preset,presetClass='entr',
                    presetSubtype=8 if preset==22 else 0,nodeType='clickEffect')
        show=child(block,'set')
        b=behavior(show,1,sid)
        child(child(b,'attrNameLst'),'attrName').text='style.visibility'
        child(child(show,'to'),'strVal',val='visible')
        if fx:
            behavior(child(block,'animEffect',transition='in',filter=fx),step.get('duration',450),sid)
    for tag,event in [('prevCondLst','onPrev'),('nextCondLst','onNext')]:
        cond=child(child(seq,tag),'cond',evt=event,delay=0)
        child(child(cond,'tgtEl'),'sldTgt')


def inspect_slide(slide):
    tree=slide._element
    ids={n.get('id') for n in tree.iter(P+'cNvPr')}
    timing=tree.find(P+'timing')
    tr=tree.find(P+'transition')
    warnings=[]
    result={'animations':[], 'warnings':warnings}
    if tr is not None:
        kind=ET.QName(tr[0]).localname if len(tr) else 'cut'
        if kind in TRANSITIONS:
            result['transitionEffect']={'effect':kind,'speed':tr.get('spd','med')}
            if tr[0].get('dir','l')!='l':
                warnings.append('切换方向仅近似预览')
        else:
            warnings.append('保留未模拟的切换 '+kind)
        if tr.get('advTm') is not None:
            warnings.append('自动换页时间仅在原生放映中生效')
    if timing is not None:
        missing=sorted({n.get('spid','') for n in timing.iter(P+'spTgt')}-ids)
        if missing:
            warnings.append('动画引用缺失对象 '+','.join(missing))
        names=[n.get('id') for n in timing.iter(P+'cTn')]
        if len(set(names))!=len(names):
            warnings.append('重复时间节点编号')
        for n in timing.iter(P+'cTn'):
            if n.get('presetClass') is None:
                continue
            target=n.find('.//'+P+'spTgt')
            fx=next((k for k,(v,_) in EFFECTS.items() if str(v)==n.get('presetID')),None)
            if target is None or fx is None or n.get('presetClass')!='entr':
                warnings.append('保留未模拟的效果 '+str(n.get('presetID')))
                continue
            animation=n.find('.//'+P+'animEffect/'+P+'cBhvr/'+P+'cTn')
            duration=animation.get('dur','450') if animation is not None else '450'
            result['animations'].append(dict(target=target.get('spid'),effect=fx,
                duration=int(duration) if duration.isdigit() else 450))
        if not result['animations']:
            warnings.append('存在媒体播放或复杂时间线，仅核对原始结构')
    if tree.findall('.//{*}AlternateContent'):
        warnings.append('含备用格式，需在 PowerPoint 复核')
    parts=[ET.tostring(n,method='c14n',exclusive=True) for n in tree.iter()
           if n.tag in (P+'transition',P+'timing')]
    result['signature']=hashlib.sha256(b''.join(parts)).hexdigest()
    return result


def audit(file, original=None, deck=None):
    slides=Presentation(str(file)).slides
    source=Presentation(str(original)).slides if original else None
    issues=[]
    report=[]
    for i,slide in enumerate(slides):
        item=inspect_slide(slide)
        item['page']=i+1
        report.append(item)
        if source is not None:
            if i>=len(source) or item['signature']!=inspect_slide(source[i])['signature']:
                issues.append(f'第 {i+1} 页原始时间线或切换发生变化')
        elif deck:
            page=deck['slides'][i]
            mapping={str(shape.shape_id):shape.name for shape in slide.shapes}
            actual=[(mapping.get(a['target']),a['effect'],a['duration']) for a in item['animations']]
            expected=[(a['target'],a['effect'],450 if a['effect']=='appear' else a.get('duration',450))
                      for a in page.get('animations',[])]
            tr=page.get('transitionEffect')
            if tr:
                tr={'speed':'med',**tr}
            if actual!=expected or item.get('transitionEffect')!=tr:
                issues.append(f'第 {i+1} 页放映设置与预览不符')
        issues.extend(f'第 {i+1} 页 {w}' for w in item['warnings'] if w.startswith(('动画引用缺失','重复时间')))
    if source is not None and len(slides)!=len(source):
        issues.append('原稿页数改变')
    return {'pages':report,'issues':issues}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('file',type=Path)
    parser.add_argument('--original',type=Path)
    args=parser.parse_args()
    result=audit(args.file,args.original)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(bool(result['issues']))
