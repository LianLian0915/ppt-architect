"""Render a confirmed revision into editable PowerPoint objects."""
import argparse
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

from project import MASTER, check, formula, themes, save
from qa_check_pptx import analyze_pptx


def rgb(color):
    return RGBColor.from_string(color.lstrip('#'))


def paint(shape,color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)


def label(frame,e,t):
    frame.clear()
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.word_wrap = True
    frame.auto_size = None
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    role = e.get('role')
    size = e.get('size',t['title'] if role=='title' else t['size'])
    for i,line in enumerate(e.get('text','').split('\n')):
        p = frame.add_paragraph() if i else frame.paragraphs[0]
        p.space_before = p.space_after = Pt(0)
        p.line_spacing = float(e.get('line',1.0))
        p.alignment = getattr(PP_ALIGN,e.get('align','left').upper())
        if e['type']=='formula':
            obj = etree.SubElement(p._p,'{http://schemas.microsoft.com/office/drawing/2010/main}m')
            obj.append(formula(e['omml']))
            break
        r = p.add_run()
        r.text = line
        r.font.name = e.get('font',t['latin'])
        east = OxmlElement('a:ea')
        east.set('typeface',e.get('font',t['font']))
        r._r.get_or_add_rPr().append(east)
        r.font.size = Pt(size*.75)
        r.font.bold = e.get('bold',role=='title')
        r.font.color.rgb = rgb(e.get('color',t['primary'] if role=='title' else t['text']))


def draw(slide,e,t,sx,sy):
    x,y,w,h = [round(e[k]*s) for k,s in zip('xywh',(sx,sy,sx,sy))]
    shapes = slide.shapes
    kind = e['type']
    if kind=='image':
        stream = BytesIO(base64.b64decode(e['src'].split(',')[1]))
        iw,ih = Image.open(stream).size
        if e.get('fit')=='cover':
            obj = shapes.add_picture(stream,x,y,w,h)
            obj.crop_left = obj.crop_right = max(0,(1-w*ih/(h*iw))/2)
            obj.crop_top = obj.crop_bottom = max(0,(1-h*iw/(w*ih))/2)
        else:
            scale = min(w/iw,h/ih)
            a,b = round(iw*scale),round(ih*scale)
            obj = shapes.add_picture(stream,x+(w-a)//2,y+(h-b)//2,a,b)
    elif kind=='chart':
        header,*rows = e['rows']
        data = CategoryChartData()
        data.categories = [str(r[0]) for r in rows]
        for j,key in enumerate(header[1:],1):
            data.add_series(str(key),[float(r[j]) for r in rows])
        line = e.get('kind')=='line'
        obj = shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS if line else XL_CHART_TYPE.COLUMN_CLUSTERED,x,y,w,h,data)
        chart = obj.chart
        chart.font.name = t['font']
        chart.font.size = Pt(12)
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        for i,series in enumerate(chart.series):
            color = [t['primary'],'#1684CC','#B85D14','#269446'][i%4]
            if line:
                series.format.line.color.rgb = rgb(color)
            else:
                paint(series.format,color)
    elif kind=='table':
        rows = e['rows']
        obj = shapes.add_table(len(rows),len(rows[0]),x,y,w,h)
        for i,row in enumerate(rows):
            for j,value in enumerate(row):
                cell = obj.table.cell(i,j)
                cell.margin_bottom = cell.margin_top = cell.margin_left = cell.margin_right = 0
                paint(cell,t['surface'] if i else t['primary'])
                label(cell.text_frame,dict(e,text=str(value),align='center',color=t['text'] if i else '#FFFFFF'),t)
    elif kind=='arrow':
        obj = shapes.add_connector(MSO_CONNECTOR.STRAIGHT,x,y+h//2,x+w,y+h//2)
        obj.line.color.rgb = rgb(e.get('color',t['primary']))
        obj.line.width = Pt(2)
        tip = OxmlElement('a:tailEnd')
        tip.set('type','triangle')
        obj.line._get_or_add_ln().append(tip)
    else:
        if kind in ('rect','ellipse','video'):
            shape = MSO_SHAPE.OVAL if kind=='ellipse' else MSO_SHAPE.RECTANGLE
            obj = shapes.add_shape(shape,x,y,w,h)
            paint(obj,e.get('fill',t['surface']))
            obj.line.fill.background()
        else:
            obj = shapes.add_textbox(x,y,w,h)
            if 'fill' in e:
                paint(obj,e['fill'])
        label(obj.text_frame,e,t)
    obj.name = e['id']


def export(path):
    state,deck = check(path,'approved')
    if (path.parent/'original.json').exists() or 'source' in deck:
        from rewrite import apply
        folder = path.parent/'output'
        folder.mkdir(exist_ok=True)
        out = folder/(state['version']+'.pptx')
        apply(path.parent,deck,out)
        report = analyze_pptx(Presentation(str(out)))
        save(out.with_suffix('.qa.json'),report)
        print(out)
        if report['issues']:
            raise SystemExit('旧稿存在排版警报，请对照原稿检查')
        return
    styles = themes()
    branded = any(styles[s.get('theme',deck['theme'])]['brand'] for s in deck['slides'])
    prs = Presentation(str(MASTER/'master.pptx')) if branded else Presentation()
    if branded:
        for slide in list(prs.slides._sldIdLst):
            prs.part.drop_rel(slide.rId)
            prs.slides._sldIdLst.remove(slide)
    else:
        prs.slide_width,prs.slide_height = 12192000,6858000
    allowed = set()
    for s in deck['slides']:
        t = styles[s.get('theme',deck['theme'])]
        allowed.update([t['font'],t['latin'],t['math']])
        layout = (0 if s.get('cover') else 1) if branded else 6
        slide = prs.slides.add_slide(prs.slide_layouts[layout])
        for placeholder in list(slide.placeholders):
            slide.shapes._spTree.remove(placeholder._element)
        if branded and not t['brand']:
            slide._element.set('showMasterSp','0')
            paint(slide.background,'#FFFFFF')
        if s.get('cover') and not t['brand']:
            paint(slide.background,t['primary'])
        if s.get('background'):
            paint(slide.background,s['background'])
        for e in s['elements']:
            if e.get('font'):
                allowed.add(e['font'])
            draw(slide,e,t,prs.slide_width/1280,prs.slide_height/720)
        slide.notes_slide.notes_text_frame.text = s.get('notes','')
    target = path.parent/'output'
    target.mkdir(exist_ok=True)
    file = target/(state['version']+'.pptx')
    with file.open('xb') as stream:
        prs.save(stream)
    report = analyze_pptx(Presentation(str(file)),','.join(sorted(allowed)))
    save(file.with_suffix('.qa.json'),report)
    print(file)
    if report['issues']:
        raise SystemExit('待修复，请查看 .qa.json，勿交付')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('deck',type=Path)
    export(parser.parse_args().deck)
