"""Compile an assistant-authored visual explanation into editable slide elements."""
import re
from lxml import etree
from equations import bounds
from cards import framework


def compose_visual(page):
    v=page['visual']
    if 'blocks' in page or 'elements' in page or 'links' in page:
        raise ValueError('visual 自行生成页面，请移除重复的 blocks、elements 和 links')
    elements=[]
    slide={k:val for k,val in page.items() if k not in ('visual','title','subtitle')}
    slide['elements']=elements
    slide['needsVisual']=True

    def add(key,x,y,w,h,**props):
        elements.append({**props,'id':key,'type':props.get('type','text'),'x':x,'y':y,'w':w,'h':h})

    add('title',63,35,1154,55,role='title',text=page['title'])
    if page.get('subtitle'):
        add('subtitle',63,96,1154,46,role='subtitle',text=page['subtitle'])
    kind=v['kind']
    if kind=='gallery':
        pictures=v['pictures']
        if len(pictures) not in (2,3) or any(not p.get('src') or not p.get('caption') for p in pictures):
            raise ValueError('对照图需要两到三张独立图片，每张需提供 src 和 caption')
        gap=24
        width=(1154-gap*(len(pictures)-1))//len(pictures)
        for i,pic in enumerate(pictures):
            x=63+i*(width+gap)
            extra={'webPhoto':pic['webPhoto']} if 'webPhoto' in pic else {}
            add(f'picture{i+1}',x,158,width,306,type='image',src=pic['src'],fit=pic.get('fit','contain'),**extra)
            caption=('外部实景 · ' if extra else '')+pic['caption']
            add(f'caption{i+1}',x,474,width,62,text=caption,size=22,align='center',bold=True)
        add('takeaway',63,548,1154,88,text=v['takeaway'],size=28,align='center',bold=True,color='#102F83')
    elif kind=='framework':
        framework(v,elements,slide)
        add('takeaway',63,530,1154,88,text=v['takeaway'],size=28,align='center',bold=True,color='#102F83')
    elif kind=='process':
        steps=v['steps']
        if not 2<=len(steps)<=4 or 'formula' in v or not 0<=v.get('focus',0)<len(steps):
            raise ValueError('流程主图需要 2–4 个步骤，公式请另配图表或示意图')
        if any(not step.get('output','').strip() for step in steps[:-1]):
            raise ValueError('逐步写明传递对象或触发条件')
        gap=122
        width=(1154-gap*(len(steps)-1))//len(steps)
        slide['links']=[]
        for i,step in enumerate(steps):
            x=63+i*(width+gap)
            key=f'step{i+1}'
            add(key,x,215,width,126,type='rect',role='node',text=step['name'],align='center',
                geometry=step.get('geometry','pill'),size=27,bold=True,**({'fill':'#102F83','color':'#FFFFFF'} if i==v.get('focus',0) else {}))
            add(key+'-detail',x,352,width,100,text=step['detail'],size=21,align='center')
            if i:
                slide['links'].append({'from':f'step{i}','to':key,'label':steps[i-1]['output'],
                                       'w':gap-10,'x':x-gap+5,'y':235})
        add('takeaway',63,495,1154,100,text=v['takeaway'],size=30,align='center',bold=True,color='#102F83')
    elif kind in ('chart','image'):
        main=dict(v['main'],type=kind)
        if kind=='image' and not main.get('src'):
            raise ValueError('缺少主图，请先生成或选取真实素材')
        if not v.get('meaning','').strip() or not v.get('takeaway','').strip():
            raise ValueError('请写明图解含义和结论')
        if kind=='chart':
            main.setdefault('insight',v['takeaway'])
        if kind=='image' and 'webPhoto' in main:
            photo=main['webPhoto']
            add('main',63,160,706,422,**main)
            add('photo-credit',63,588,706,64,role='credit',text='外部实景 · '+photo['author']+' · '+photo['license'],
                size=17,align='center')
        else:
            add('main',63,160,706,460,**main)
        if 'formula' in v:
            add('equation',793,168,424,160,**{'size':42,'align':'center','color':'#102F83',
                                           **v['formula'],'type':'formula'})
        add('meaning',798,335 if 'formula' in v else 200,415,126,text=v['meaning'],size=23)
        add('takeaway',798,470 if 'formula' in v else 365,415,137,text=v['takeaway'],
            size=28,color='#102F83',bold=True)
    else:
        raise ValueError('visual.kind 应为 gallery、framework、process、chart 或 image')
    return slide


def review_visual(page,warn):
    elements=page['elements']
    prose=[e.get('text','') for e in elements if e['type']=='text' and e.get('role')!='title']
    weights=[len(re.sub(r'\s','',text)) for text in prose]
    dense=max(weights,default=0)>=90 or sum(weights)>=170
    formulas=[e for e in elements if e['type']=='formula']
    if any(re.search(r'\\(?:frac|sqrt|sum|begin|int|left|hat)\b|\$\$[^$]+\$\$',text) for text in prose):
        warn('mathMarkup','将公式源码转换成可编辑 OMML，并用主图说明变量关系')
    for e in formulas:
        root=etree.fromstring(e['omml'].encode(),etree.XMLParser(resolve_entities=False,no_network=True))
        if bounds(e,root)['size']<26:
            warn('mathSize','公式 '+e['id']+' 按当前空间估算小于 26 px，请放大公式区或拆解推导')
    if not (dense or formulas or page.get('needsVisual')):
        return
    visuals=[e for e in elements if e['type'] in ('chart','image','table') or
             (e['type']=='video' and e.get('poster'))]
    prominent=any(e['w']>=540 and e['h']>=270 for e in visuals)
    if len([e for e in visuals if e['type']=='image' and e['w']>=340 and e['h']>=240])>=2:
        prominent=True
    linked={link[k] for link in page.get('links',[]) for k in ('from','to')}
    nodes=[e for e in elements if e['id'] in linked]
    if len(nodes)>=2:
        prominent |= (max(e['x']+e['w'] for e in nodes)-min(e['x'] for e in nodes)>=640 or
                      max(e['y']+e['h'] for e in nodes)-min(e['y'] for e in nodes)>=330)
    if not prominent:
        warn('mainVisual','先生成主图。定量关系用原生图表，机制用带方向的示意图，空间结构用配图。')
    if dense:
        warn('denseCopy','提炼一句可见结论，把长段落转成图中的关系、标注和讲稿。')
    if formulas and not any(text.strip() for text in prose):
        warn('mathMeaning','补一句通俗解释，点明变量变化带来的实际影响')


def coverage(deck):
    """Count substantial illustrations separately from editable charts and diagrams."""
    import math
    hints=deck.get('designHints',{})
    if deck.get('source') or (deck.get('planning') or {}).get('mode')=='faithful':
        return None
    content=[p for p in deck['slides'] if not p.get('cover') and p.get('layout') not in ('T02','T18')]
    external=[]
    images=[]
    visuals=[]
    candidates=[]
    for p in content:
        els=p['elements']
        def large(e):
            return e['w']*e['h']>=1280*720*.1 and min(e['w'],e['h'])>=140
        image=any(e['type']=='image' and e.get('src') and large(e) for e in els)
        diagram=bool(p.get('links'))
        chart=any(e['type']=='chart' and large(e) for e in els)
        if any(e['type']=='image' and 'webPhoto' in e for e in els):
            external.append(p['id'])
        if image:
            images.append(p['id'])
        if image or chart or diagram:
            visuals.append(p['id'])
        if not (image or chart or diagram or p.get('locked')):
            candidates.append(p['id'])
    n=len(content)
    return dict(pages=n,external=external,images=images,visuals=visuals,candidates=candidates,
                imageGoal=math.ceil(n*hints.get('targetImageShare',.3)) if n>=4 else 0,
                visualGoal=math.ceil(n*hints.get('targetVisualShare',.7)) if n>=4 else 0)
