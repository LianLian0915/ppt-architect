"""Conservative legacy edits. Preserve all parts except explicitly edited slide XML."""
import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from lxml import etree
from pptx import Presentation
from motion import inspect_slide
from project import digest, save, MASTER, image_uri

DRAW = '{http://schemas.openxmlformats.org/drawingml/2006/main}'


def identify(file):
    with ZipFile(file) as src, ZipFile(MASTER/'master.pptx') as ref:
        ids = {digest(ref.read('ppt/media/image%d.png'%i)) for i in [1,3]}
        matches = [f for f in src.namelist() if f.startswith('ppt/media/') and f.endswith('.png')
                   and digest(src.read(f)) in ids]
        return 'huayan-classic' if matches else 'inherit'


def import_file(file, folder, pages):
    folder.mkdir(parents=True,exist_ok=False)
    raw = file.read_bytes()
    prs = Presentation(BytesIO(raw))
    if not pages or min(pages)<1 or max(pages)>len(prs.slides):
        raise ValueError('请明确指定有效的目标页码')
    (folder/'source.pptx').write_bytes(raw)
    detected = identify(file)
    slides=[]
    for number,s in enumerate(prs.slides,1):
        els=[]
        skipped=[]
        for shape in s.shapes:
            if None in [shape.left,shape.top,shape.width,shape.height] or min(shape.width,shape.height)<=0:
                skipped.append(shape.name)
                continue
            x,y,w,h=[round(v*dim/total,3) for v,dim,total in [
                (shape.left,1280,prs.slide_width),(shape.top,720,prs.slide_height),
                (shape.width,1280,prs.slide_width),(shape.height,720,prs.slide_height)]]
            if x<0 or y<0 or x+w>1280.01 or y+h>720.01:
                skipped.append(shape.name)
                continue
            e=dict(id=str(shape.shape_id),x=x,y=y,w=w,h=h)
            if shape.has_text_frame and shape.text.strip():
                runs=[r for p in shape.text_frame.paragraphs for r in p.runs]
                e.update(type='text',text=shape.text)
                if runs and runs[0].font.size:
                    e['size']=max(6,min(200,round(runs[0].font.size.pt/0.75,2)))
                if len(runs)!=1 or shape.text!=runs[0].text:
                    e['readonly']=True
            elif shape.shape_type==13 and shape.image.ext in ['jpg','jpeg','png']:
                e.update(type='image',src=image_uri(shape.image.blob),readonly=True)
            else:
                skipped.append(shape.name)
                continue
            els.append(e)
        motion=inspect_slide(s)
        motion['animations']=[a for a in motion['animations'] if a['target'] in {e['id'] for e in els}]
        slides.append(dict(originalMotion=motion,id=f'P{number}',elements=els,locked=number not in pages,
                           cover=detected!='inherit' and s.slide_layout.name=='封面',
                           omitted=skipped,part=str(s.part.partname)[1:]))
    deck=dict(theme=detected if detected!='inherit' else 'research-engineering',
              slides=slides,source=digest(raw),pages=sorted(pages))
    save(folder/'original.json',deck)
    save(folder/'deck.json',deck)
    print('模板识别',detected,'局部文字预览，未呈现对象见 omitted。')


def changes(folder,deck):
    from project import read
    original = read(folder/'original.json')
    raw=(folder/'source.pptx').read_bytes()
    if digest(raw)!=original['source'] or len(deck['slides'])!=len(original['slides']):
        raise ValueError('原稿或页数已变化')
    patches={}
    for i,(old,new) in enumerate(zip(original['slides'],deck['slides']),1):
        if i not in original['pages'] and old!=new:
            raise ValueError('超出指定页码')
        for a,b in zip(old['elements'],new['elements']):
            if not a.get('readonly') and a['text']!=b.get('text'):
                if not b.get('text') or '\n' in b['text']:
                    raise ValueError('仅支持非空单段文字')
                patches.setdefault(old['part'],{})[a['id']]=(a['text'],b['text'])
                a['text']=b['text']
    if original!=deck:
        raise ValueError('局部模式仅支持指定页的单一文字段修改')
    return raw,patches


def apply(folder,deck,out):
    raw,patches=changes(folder,deck)
    with ZipFile(BytesIO(raw)) as src, ZipFile(out,'x') as dst:
        for info in src.infolist():
            data=src.read(info)
            if info.filename in patches:
                tree=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True))
                for sid,(old,new) in patches[info.filename].items():
                    nodes=tree.xpath('./p:cSld/p:spTree/p:sp[p:nvSpPr/p:cNvPr/@id=$sid]/p:txBody/a:p/a:r/a:t',
                        namespaces={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':DRAW[1:-1]},sid=sid)
                    if len(nodes)!=1 or nodes[0].text!=old:
                        raise ValueError('目标已改变，停止替换')
                    nodes[0].text=new
                data=etree.tostring(tree,xml_declaration=True,encoding='UTF-8',standalone=True)
            dst.writestr(info,data)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('pages',type=int,nargs='+')
    args=parser.parse_args()
    import_file(args.source,args.folder,args.pages)
