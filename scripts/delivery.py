"""Generate PDF from a confirmed PPTX and audit against the matching offline preview."""
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from PIL import Image,ImageChops,ImageStat
from project import check,digest,read,save,themes


def run(*cmd):
    return subprocess.run(cmd,check=True,timeout=180,capture_output=True,text=True).stdout


def capture(html,out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'))
        p=browser.new_page(viewport={'width':1280,'height':720})
        p.goto(html.resolve().as_uri(),timeout=90000)
        p.evaluate("""() => {
          document.querySelector('header').hidden=true;
          document.querySelector('header').style.display='none';
          document.getElementById('app').style.display='none';
          for (const s of deck.slides) picture(document.getElementById('print'),s,theme(s))
        }""")
        p.evaluate('document.fonts.ready')
        for i,slide in enumerate(p.locator('#print .viewport').all(),1):
            slide.screenshot(path=str(out/f'preview-{i}.png'))
        browser.close()


def deliver(path,compare=True):
    state,deck=check(path,'approved')
    out=path.parent/'output'
    base=out/state['version']
    ppt=base.with_suffix('.pptx')
    qa=read(base.with_suffix('.qa.json'))
    if qa['issues'] or qa.get('sha256')!=digest(ppt.read_bytes()):
        raise ValueError('正式文件发生变化或存在排版问题')
    folder=out/(state['version']+'-review')
    folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        run('libreoffice','-env:UserInstallation='+Path(tmp).resolve().as_uri(),'--headless',
            '--convert-to','pdf','--outdir',tmp,str(ppt.resolve()))
        pdf=Path(tmp)/ppt.with_suffix('.pdf').name
        run('pdftoppm','-png','-scale-to','1280',str(pdf),str(Path(tmp)/'page'))
        pages=sorted(Path(tmp).glob('page-*.png'),key=lambda f:int(f.stem.split('-')[-1]))
        if len(pages)!=len(deck['slides']):
            raise ValueError('PDF 页数不一致')
        if compare:
            capture(path.parent/'previews'/state['version']/'index.html',folder)
        report={'pages':[],'embeddedVideos':[],'fonts':{},'pdfFonts':[],'comparison':compare}
        fonts=run('pdffonts',str(pdf))
        report['pdfFonts']=[re.sub('^[A-Z]{6}\\+','',line.split()[0]) for line in fonts.splitlines()[2:] if line.strip()]
        for name in sorted(set(qa['fonts'])):
            resolved=run('fc-match','-f','%{family}',name) if shutil.which('fc-match') else None
            report['fonts'][name]=dict(systemMatch=resolved,possibleSubstitution=resolved is None or
                                        name.casefold() not in resolved.casefold())
        with ZipFile(ppt) as z:
            media={digest(z.read(n)):n for n in z.namelist() if n.startswith('ppt/media/')}
            report['media']=list(media.values())
        for i,(page,s) in enumerate(zip(pages,deck['slides']),1):
            native=Image.open(page).convert('RGB').resize((1280,720))
            native.save(folder/f'pdf-{i}.png')
            item=dict(page=i,id=s['id'])
            if compare:
                preview=Image.open(folder/f'preview-{i}.png').convert('RGB').resize(native.size)
                diff=ImageChops.difference(native,preview)
                item['meanAbsPixelDifference']=round(sum(ImageStat.Stat(diff).mean)/3,3)
                diff.save(folder/f'diff-{i}.png')
                pair=Image.new('RGB',(2560,720))
                pair.paste(preview);pair.paste(native,(1280,0));pair.save(folder/f'pair-{i}.png')
            for e in s['elements']:
                if e['type']=='video' and e.get('src'):
                    import base64
                    key=digest(base64.b64decode(e['src'].split(',')[1]))
                    if key not in media:
                        raise ValueError(f'第 {i} 页视频缺失或内容不一致')
                    report['embeddedVideos'].append(dict(page=i,part=media[key],playback='需在目标播放器验证'))
            report['pages'].append(item)
        save(folder/'report.json',report)
        dest=base.with_suffix('.pdf')
        with dest.open('xb') as f:
            f.write(pdf.read_bytes())
        print(dest,folder)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('deck',type=Path)
    parser.add_argument('--pdf-only',action='store_true')
    args=parser.parse_args()
    deliver(args.deck,not args.pdf_only)
