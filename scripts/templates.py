"""Inspect a source presentation or migrate and merge editable v0.15+ decks."""
import argparse
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from pptx import Presentation
from project import themes,save,snapshot,digest,validate
from inspect_pptx import extract_theme_info
from rewrite import identify


def inspect(path):
    prs=Presentation(str(path))
    palette,theme_fonts=extract_theme_info(path)
    fonts=Counter()
    colors=Counter()
    layouts=Counter()
    media=[]
    for slide in prs.slides:
        layouts[slide.slide_layout.name]+=1
        for shape in slide.shapes:
            for tag in shape._element.iter():
                if tag.get('typeface'):
                    fonts[tag.get('typeface')]+=1
                if str(tag.tag).endswith('}srgbClr'):
                    colors['#'+tag.get('val','').upper()]+=1
    with ZipFile(path) as src:
        for name in src.namelist():
            if name.startswith('ppt/media/'):
                media.append(dict(name=name,sha256=digest(src.read(name))))
    match=identify(path)
    candidates={}
    for key,t in themes().items():
        candidates[key]=dict(brand=bool(t['brand'] and match!='inherit'),
            primary=t['primary'] in colors or t['primary'] in palette.values(),
            font=t['font'] in fonts,latin=t['latin'] in fonts)
    ranking=sorted(candidates,key=lambda k:sum(candidates[k].values()),reverse=True)
    return dict(master=match,layouts=layouts,fonts=fonts,colors=colors,palette=palette,
                themeFonts=theme_fonts,media=media,signals=candidates,
                suggested=ranking[0] if sum(candidates[ranking[0]].values())>=2 else 'inherit')


def migrate(paths,target,out):
    if out.exists():
        raise FileExistsError(out)
    styles=themes()
    new=dict(theme=target,slides=[])
    conflicts=[]
    ids=set()
    shared={}
    for path in paths:
        deck=snapshot(path)
        if deck.get('source') or deck['theme']=='project':
            raise ValueError('旧稿局改数据不完整，禁止整稿迁移')
        for s in deck['slides']:
            pid=s['id']
            if pid in ids:
                conflicts.append(f'重复页 ID {pid}')
            ids.add(pid)
            old=s.get('theme',deck['theme'])
            if s.get('locked') and old!=target:
                conflicts.append(f'锁定页 {pid} 不可换肤')
            for e in s['elements']:
                key=e.get('dataId')
                if key:
                    if key in shared and e.get('rows')!=shared[key]:
                        conflicts.append(f'同源数据不一致 {key} {pid}')
                    shared[key]=e.get('rows')
                if s.get('locked') or old==target:
                    continue
                for field in ['font','size','color','fill']:
                    for token in {'font':['font','latin','math'],'size':['size','title'],
                                  'color':['primary','text'],'fill':['surface','primary']}[field]:
                        if e.get(field)==styles[old][token]:
                            e[field]=styles[target][token]
                            break
                for k,v in e.get('variants',{}).get(target,{}).items():
                    if k in ('x','y','w','h','size','align','fill','color'):
                        e[k]=v
            if 'theme' in s:
                s['theme']=target
            new['slides'].append(s)
        if deck.get('planningRequired') or 'planning' in deck:
            new['planningRequired'] = True
            if len(paths) == 1 and 'planning' in deck:
                new['planning'] = deck['planning']
        if deck.get('editorialReview')=='strict':
            new['editorialReview']='strict'
    if conflicts:
        raise ValueError('；'.join(conflicts))
    out.parent.mkdir(parents=True,exist_ok=True)
    save(out,validate(new,out.parent))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('paths',nargs='+',type=Path)
    p.add_argument('--theme',choices=themes())
    p.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    if args.theme:
        migrate(args.paths,args.theme,args.out)
    else:
        if args.out.exists():
            raise FileExistsError(args.out)
        save(args.out,[inspect(path) for path in args.paths])
