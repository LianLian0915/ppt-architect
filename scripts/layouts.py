"""Position ordered content blocks without overwriting hand-edited slides."""
import argparse
from pathlib import Path
from cards import expand
from project import read,save,validate

# Coordinates in 1280 × 720 logical pixels. Title and subtitle are separate.
def grid(cols,rows,y=158,h=482):
    return [[63+i%cols*1178//cols,y+i//cols*(h+20)//rows,1178//cols-24,(h+20)//rows-20]
            for i in range(cols*rows)]


SLOTS = {
    'T01':[[64,100,1152,75],[64,184,1152,50],[64,244,1152,42]],
    'T02':grid(1,4), 'T03':grid(3,1), 'T04':grid(4,1),
    'T05':grid(2,1,h=365)+[[63,548,1154,88]],
    'T06':grid(2,1), 'T07':[[63,158,675,475],[765,158,450,222],[765,408,450,225]],
    'T08':[[63+414*j,194+256*i,326,146] for i in range(2) for j in (range(3) if not i else reversed(range(3)))], 'T09':grid(3,1,h=324)+grid(3,1,508,125),
    'T10':grid(1,1), 'T11':[[63,194,225,222],[442,194,396,222],[992,194,225,222],[63,520,1154,108]],
    'T12':grid(2,1,h=325)+[[63,505,1152,126]],
    'T13':[[63,158,665,320],[752,158,464,320]]+grid(2,1,502,130),
    'T14':[[63,165,420,430],[513,193,704,396],[63,616,1154,52]],
    'T15':[[63,173,564,317.25],[653,173,564,317.25]]+grid(2,1,513,119),
    'T16':[[63,158,760,475],[850,158,365,475]],
    'T17':grid(1,3),'T18':grid(1,5)
}


def compose(page):
    if 'visual' in page:
        from visual import compose_visual
        return compose_visual(page)
    key=page['layout']
    slots=SLOTS[key]
    blocks=page['blocks']
    if not 0<len(blocks)<=len(slots):
        raise ValueError(f'{key} 需要 1 至 {len(slots)} 个内容块，超量请拆页')
    cover=key=='T01'
    elements=[]
    if not cover:
        elements.append(dict(id='title',role='title',type='text',x=63,y=35,w=1154,h=55,text=page['title']))
        if page.get('subtitle'):
            elements.append(dict(id='subtitle',role='subtitle',type='text',x=63,y=100,w=1154,h=40,text=page['subtitle']))
    for i,(block,(x,y,w,h)) in enumerate(zip(blocks,slots)):
        e=dict(id=f'block{i+1}',type='text',x=x,y=y,w=w,h=h)
        if cover:
            e.update(align='center',color='#FFFFFF',role='title' if i==0 else 'subtitle')
        if key in ['T08','T11']:
            e.update(type='rect',role='node',align='center',line=1.28)
            if key=='T11' and i==1:
                e.update(fill='#102F83',color='#FFFFFF',bold=True)
        e.update(block)
        elements.append(e)
    if key=='T08' and 'links' not in page:
        nodes=elements[-len(blocks):]
        page=dict(page,links=[{'from':a['id'],'to':b['id'],'label':block.get('output','')}
                              for a,b,block in zip(nodes,nodes[1:],blocks)])
    if not cover and not page.get('locked'):
        elements=[part for e in elements for part in expand(e,key)]
    return {**{k:v for k,v in page.items() if k not in ['title','subtitle','blocks']},
            'cover':cover,'elements':elements}


def prepare(deck):
    from preferences import draft_defaults
    deck.setdefault('editorialReview','strict')
    deck['planningRequired']=True
    deck['slides']=[compose(s) for s in deck['slides']]
    return draft_defaults(deck)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('story',type=Path)
    args=parser.parse_args()
    target=args.story.with_name('deck.json')
    if target.exists():
        parser.error('已有 deck.json，请在新项目内创建草稿')
    deck=prepare(read(args.story))
    save(target,validate(deck,target.parent))
