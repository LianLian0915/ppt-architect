"""Build a project-local master from a trusted 16:9 PPTX without carrying over its slides."""
import argparse
import hashlib
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from lxml import etree as ET
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

from project import digest, read, save, themes

BASE_FILES=('master.pptx','tokens.json','layouts.json')


def signature(folder):
    h=hashlib.sha256()
    for name in BASE_FILES:
        h.update((folder/name).read_bytes())
    for f in sorted(folder.glob('layout-*.png')):
        h.update(f.read_bytes())
    return h.hexdigest()


def master_file(base):
    return base/'template'/'master.pptx'


def project_style(deck,base):
    folder=base/'template'
    if signature(folder)!=deck['templateHash']:
        raise ValueError('模板与项目记录不符，请重新创建项目或恢复模板')
    style=read(folder/'tokens.json')
    pages=read(folder/'layouts.json')
    for s in deck['slides']:
        if s.get('theme',deck['theme'])!='project':
            raise ValueError('提取的母版需在独立项目内使用')
        if not 0<=s.get('masterLayout',0)<len(pages):
            raise ValueError('不存在此母版版式')
    return style


def mode(values,default):
    return Counter(values).most_common(1)[0][0] if values else default


def collect(prs):
    sizes,heads,fonts,latin,colors,inks,backgrounds=[],[],[],[],[],[],[]
    pages=[]
    for i,slide in enumerate(prs.slides):
        slots=[]
        for shape in slide.shapes:
            if None in (shape.left,shape.top,shape.width,shape.height):
                continue
            x,y,w,h=[round(amt*unit/limit,2) for amt,unit,limit in zip(
                [shape.left,shape.top,shape.width,shape.height],[1280,720,1280,720],
                [prs.slide_width,prs.slide_height]*2)]
            if min(x,y)<0 or min(w,h)<1 or x+w>1280 or y+h>720:
                continue
            kind='image' if shape.shape_type==MSO_SHAPE_TYPE.PICTURE else (
                'chart' if shape.has_chart else 'table' if shape.has_table else 'text')
            if kind=='text' and (not shape.has_text_frame or not shape.text.strip()):
                continue
            title=kind=='text' and w>480 and (y<95 or (i==0 and not slots and y<200))
            if kind=='text' and shape.shape_type==MSO_SHAPE_TYPE.AUTO_SHAPE:
                kind='rect'
            slot=dict(x=x,y=y,w=w,h=h,type=kind)
            if title:
                slot['role']='title'
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    if paragraph.alignment is not None:
                        slot.setdefault('align',{1:'left',2:'center',3:'right'}.get(int(paragraph.alignment),'left'))
                    for run in paragraph.runs:
                        font=run.font
                        if font.bold is not None:
                            slot.setdefault('bold',font.bold)
                        if font.size:
                            size=round(font.size.pt/0.75)
                            if 10<=size<=90:
                                (heads if title else sizes).append(size)
                                slot.setdefault('size',size)
                        if font.name and not font.name.startswith('+'):
                            latin.append(font.name)
                        for east in run._r.findall('.//{*}ea'):
                            value=east.get('typeface','')
                            if value and not value.startswith('+'):
                                fonts.append(value)
                        for color in run._r.findall('.//{*}srgbClr'):
                            code=color.get('val','')
                            if re.fullmatch('[a-fA-F0-9]{6}',code):
                                value='#'+code.upper()
                                slot.setdefault('color',value)
                                if value!='#FFFFFF':
                                    (colors if title else inks).append(value)
            for fill in shape._element.findall('./{*}spPr/{*}solidFill/{*}srgbClr'):
                code=fill.get('val','')
                if re.fullmatch('[a-fA-F0-9]{6}',code):
                    slot['fill']='#'+code.upper()
                    if min(bytes.fromhex(code))>205:
                        backgrounds.append(slot['fill'])
            slots.append(slot)
        cover=i==0 and any(e.get('role')=='title' and e['y']>=95 for e in slots)
        pages.append(dict(sourcePage=i+1,cover=cover,layoutPart=str(slide.slide_layout.part.partname),slots=slots))
    style=themes()['research-engineering'].copy()
    style.update(name='项目母版',brand=True,font=mode(fonts,mode(latin,style['font'])),
                 latin=mode(latin,style['latin']),size=mode(sizes,style['size']),
                 title=mode(heads,style['title']),primary=mode(colors,style['primary']),
                 text=mode(inks,style['text']),surface=mode(backgrounds,style['surface']))
    return style,pages


def clean_master(prs,used_parts):
    # Keep only master, layout, theme and artwork relationships. No notes, OLE,
    # author records, slide content, linked files, thumbnails or embedded data.
    for entry in list(prs.slides._sldIdLst):
        prs.slides._sldIdLst.remove(entry)
    allowed={RT.SLIDE_MASTER,RT.SLIDE_LAYOUT,RT.THEME,RT.IMAGE,RT.TABLE_STYLES}
    for rel in list(prs.part.package._rels.values()):
        if rel.reltype!=RT.OFFICE_DOCUMENT:
            prs.part.package._rels.pop(rel.rId)
    for part in list(prs.part.package.iter_parts()):
        for rel in list(part.rels.values()):
            if rel.reltype not in allowed or rel.is_external or (part==prs.part and rel.reltype==RT.IMAGE):
                part.rels.pop(rel.rId)
    for tag in list(prs._element):
        if ET.QName(tag).localname not in {'sldMasterIdLst','sldIdLst','sldSz','notesSz','defaultTextStyle'}:
            prs._element.remove(tag)
    used=[]
    for m,master in enumerate(prs.slide_masters):
        for j,layout in enumerate(master.slide_layouts):
            if str(layout.part.partname) in used_parts:
                used.append(dict(master=m,layout=j,part=str(layout.part.partname)))
                s=prs.slides.add_slide(layout)
                for ph in list(s.placeholders):
                    s.shapes._spTree.remove(ph._element)
    return used


def extract(source,out,render=True):
    if out.exists():
        raise FileExistsError(out)
    with ZipFile(source) as z:
        if any(n.lower().endswith('vbaproject.bin') for n in z.namelist()):
            raise ValueError('不支持包含宏的参考稿')
    prs=Presentation(str(source))
    if abs(prs.slide_width/prs.slide_height-16/9)>.005 or not len(prs.slides):
        raise ValueError('只支持含页面的 16:9 源文件')
    style,pages=collect(prs)
    layouts=clean_master(prs,{s["layoutPart"] for s in pages})
    if not layouts:
        raise ValueError('无可用版式')
    for page in pages:
        part=page.pop('layoutPart')
        page['masterLayout']=next(i for i,l in enumerate(layouts) if l['part']==part)
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp)
        folder=tmp/'template'
        folder.mkdir()
        prs.save(str(folder/'master.pptx'))
        save(folder/'layouts.json',layouts)
        save(folder/'tokens.json',style)
        save(folder/'patterns.json',pages)
        if render:
            run=['libreoffice','-env:UserInstallation='+(tmp/'lo').resolve().as_uri(),'--headless',
                 '--convert-to','pdf','--outdir',str(tmp),str(folder/'master.pptx')]
            subprocess.run(run,check=True,timeout=150)
            subprocess.run(['pdftoppm','-png','-scale-to','1280',str(tmp/'master.pdf'),str(tmp/'bg')],
                           check=True,timeout=120)
            images=sorted(tmp.glob('bg-*.png'))
            if len(images)!=len(layouts):
                raise ValueError('母版渲染数量不一致')
            for i,image in enumerate(images):
                image.rename(folder/f'layout-{i}.png')
        save(folder/'source.json',dict(sha256=digest(source.read_bytes()),scope='仅供当前项目使用，分发前核对母版和素材权限',rendered=render))
        folder.rename(out)


def create(template,out,selection):
    pages=read(template/'patterns.json')
    if not selection or min(selection)<1 or max(selection)>len(pages):
        raise ValueError('需要有效的原稿页码')
    if out.exists():
        raise FileExistsError(out)
    out.mkdir(parents=True)
    folder=out/'template'
    shutil.copytree(template,folder)
    slides=[]
    for i,n in enumerate(selection,1):
        p=pages[n-1]
        elements=[]
        for j,slot in enumerate(p['slots']):
            e=dict(slot,id=f'item{j+1}')
            if e['type'] not in ('text','rect'):
                e.update(slotType=e['type'],type='rect',align='center')
            e['text']='待填写 · '+slot['type']
            elements.append(e)
        slides.append(dict(id=f'P{i}',cover=p.get('cover',False),masterLayout=p['masterLayout'],elements=elements))
    save(out/'deck.json',dict(theme='project',templateHash=signature(folder),
                              editorialReview='strict',planningRequired=True,slides=slides))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['extract','create'])
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--pages',nargs='+',type=int,default=[1])
    parser.add_argument('--no-render',action='store_true')
    args=parser.parse_args()
    if args.action=='extract':
        extract(args.source,args.out,not args.no_render)
    else:
        create(args.source,args.out,args.pages)
