"""Compile an assistant-authored visual explanation into editable slide elements."""
import re
from lxml import etree
from equations import bounds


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
    if kind=='process':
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
                size=27,bold=True,**({'fill':'#102F83','color':'#FFFFFF'} if i==v.get('focus',0) else {}))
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
        add('main',63,160,706,460,**main)
        if 'formula' in v:
            add('equation',793,168,424,160,**{'size':42,'align':'center','color':'#102F83',
                                           **v['formula'],'type':'formula'})
        add('meaning',798,335 if 'formula' in v else 200,415,126,text=v['meaning'],size=23)
        add('takeaway',798,470 if 'formula' in v else 365,415,137,text=v['takeaway'],
            size=28,color='#102F83',bold=True)
    else:
        raise ValueError('visual.kind 应为 process、chart 或 image')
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
