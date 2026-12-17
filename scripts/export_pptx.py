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

from photos import notes as slide_notes
from equations import bounds,styled
from narrative import links_for,review
from project import digest, MASTER, check, formula, project_themes, save, read
from consistency import score
from motion import apply_motion, audit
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
            frame.word_wrap=False
            p.font.name=t['math']
            p.font.size=Pt(size*.75)
            p.font.color.rgb=rgb(e.get('color',t['text']))
            obj.append(styled(formula(e['omml']),size,t['math'],e.get('color',t['text'])))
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


GEOMETRIES = {
    'square':MSO_SHAPE.RECTANGLE, 'round':MSO_SHAPE.ROUNDED_RECTANGLE,
    'pill':MSO_SHAPE.ROUNDED_RECTANGLE, 'diagonal':MSO_SHAPE.ROUND_2_DIAG_RECTANGLE,
    'snip':MSO_SHAPE.SNIP_1_RECTANGLE,
}


def table_fill(style,row,t):
    if not row:
        return t['surface'] if style=='minimal' else t['primary']
    if style=='classic':
        return t['surface']
    return '#FFFFFF' if style=='minimal' or row%2 else t['surface']


def draw(slide,e,t,sx,sy):
    if e['type']=='formula':
        e=bounds(e,formula(e['omml']))
    x,y,w,h = [round(e[k]*s) for k,s in zip('xywh',(sx,sy,sx,sy))]
    shapes = slide.shapes
    kind = e['type']
    if kind=='image':
        stream = BytesIO(base64.b64decode(e['src'].split(',')[1]))
        iw,ih = Image.open(stream).size
        crop=e.get('crop',{})
        l,r,u,d=[crop.get(k,0) for k in ('left','right','top','bottom')]
        cw,ch=iw*(1-l-r),ih*(1-u-d)
        if e.get('fit')=='cover':
            scale=max(w/cw,h/ch)
            dx,dy=(cw-w/scale)/(2*iw),(ch-h/scale)/(2*ih)
            l,r,u,d=l+dx,r+dx,u+dy,d+dy
            a,b=w,h
        else:
            scale=min(w/cw,h/ch)
            a,b=round(cw*scale),round(ch*scale)
        obj=shapes.add_picture(stream,x+(w-a)//2,y+(h-b)//2,a,b)
        obj.crop_left,obj.crop_right,obj.crop_top,obj.crop_bottom=l,r,u,d
    elif kind=='video' and e.get('src'):
        movie=BytesIO(base64.b64decode(e['src'].split(',')[1]))
        poster=BytesIO(base64.b64decode(e['poster'].split(',')[1])) if e.get('poster') else None
        ratio=e.get('ratio',w/h)
        a,b=min(w,round(h*ratio)),min(h,round(w/ratio))
        obj=shapes.add_movie(movie,x+(w-a)//2,y+(h-b)//2,a,b,poster_frame_image=poster,mime_type='video/mp4')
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
        plot = chart.plots[0]
        if not line:
            plot.gap_width = 60
        plot.has_data_labels = e.get('labels',len(rows)<=10)
        if plot.has_data_labels:
            plot.data_labels.show_value = True
            plot.data_labels.font.bold = True
            plot.data_labels.font.size = Pt(13)
            plot.data_labels.font.color.rgb = rgb(t['text'])
        if e.get('unit'):
            chart.value_axis.has_title = True
            chart.value_axis.axis_title.text_frame.text = e['unit']
        if not line and min(float(v) for row in rows for v in row[1:])>=0:
            chart.value_axis.minimum_scale = 0
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        for i,series in enumerate(chart.series):
            color = [t['primary'],'#1684CC','#B85D14','#269446'][i%4]
            if 'focus' in e:
                color = e.get('highlight','#D34F23') if i==e['focus'] else ['#47658A','#92ABC3','#688378','#966F45'][i%4]
            if line:
                series.format.line.width=Pt(3 if e.get('focus',i)==i else 2)
                series.format.line.color.rgb = rgb(color)
            else:
                paint(series.format,color)
                for k in e.get('highlights',[]):
                    paint(series.points[k].format,e.get('highlight','#D34F23'))
    elif kind=='table':
        rows = e['rows']
        style=e.get('tableStyle','classic')
        if style=='soft':
            pad=round(min(w,h)*.035)
            back=shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,x,y,w,h)
            back.name='bg_'+e['id']
            back.adjustments[0]=.07
            back.line.fill.background()
            paint(back,t['surface'])
            x,y,w,h=x+pad,y+pad,w-2*pad,h-2*pad
        obj = shapes.add_table(len(rows),len(rows[0]),x,y,w,h)
        for i,row in enumerate(rows):
            for j,value in enumerate(row):
                cell = obj.table.cell(i,j)
                cell.vertical_anchor=MSO_ANCHOR.MIDDLE
                cell.margin_bottom = cell.margin_top = cell.margin_left = cell.margin_right = 0
                paint(cell,table_fill(style,i,t))
                if style!='classic':
                    props=cell._tc.get_or_add_tcPr()
                    for side in ('B','T','R','L'):
                        border=OxmlElement('a:ln'+side)
                        if side=='B' and style=='minimal':
                            border.set('w','10000')
                            border.append(OxmlElement('a:solidFill'))
                            color=OxmlElement('a:srgbClr')
                            color.set('val','CED9EB')
                            border[0].append(color)
                        else:
                            border.append(OxmlElement('a:noFill'))
                        props.insert(0,border)
                ink=t['text'] if i else (t['primary'] if style=='minimal' else '#FFFFFF')
                label(cell.text_frame,dict(e,text=str(value),align='center',color=ink,bold=not i),t)
    elif kind=='arrow':
        obj = shapes.add_connector(MSO_CONNECTOR.STRAIGHT,x,y+h//2,x+w,y+h//2)
        obj.line.color.rgb = rgb(e.get('color',t['primary']))
        obj.line.width = Pt(2)
        tip = OxmlElement('a:tailEnd')
        tip.set('type','triangle')
        obj.line._get_or_add_ln().append(tip)
    else:
        if kind in ('rect','ellipse','video'):
            geometry=e.get('geometry','square')
            shape = MSO_SHAPE.OVAL if kind=='ellipse' else GEOMETRIES[geometry]
            obj = shapes.add_shape(shape,x,y,w,h)
            if kind=='rect' and geometry in ('round','pill'):
                obj.adjustments[0]=.5 if geometry=='pill' else min(.18,16/min(e['w'],e['h']))
            paint(obj,e.get('fill',t['surface']))
            obj.line.fill.background()
        else:
            obj = shapes.add_textbox(x,y,w,h)
            if 'fill' in e:
                paint(obj,e['fill'])
        label(obj.text_frame,e,t)
    obj.name = e['id']
    return obj.shape_id


def export(path):
    state,deck = check(path,'approved')
    if (path.parent/'original.json').exists() or 'source' in deck:
        from rewrite import apply
        folder = path.parent/'output'
        folder.mkdir(exist_ok=True)
        out = folder/(state['version']+'.pptx')
        apply(path.parent,deck,out)
        report = analyze_pptx(Presentation(str(out)))
        report['motion']=audit(out,original=path.parent/'source.pptx')
        report['issues'].extend({'page':None,'message':m} for m in report['motion']['issues'])
        report['sha256']=digest(out.read_bytes())
        save(out.with_suffix('.qa.json'),report)
        print(out)
        if report['issues']:
            raise SystemExit('旧稿存在排版警报，请对照原稿检查')
        return
    styles = project_themes(deck,path.parent)
    custom = deck['theme']=='project'
    folder=path.parent/'template' if custom else MASTER
    if custom:
        layouts=read(folder/'layouts.json')
    branded = any(styles[s.get('theme',deck['theme'])]['brand'] for s in deck['slides'])
    prs = Presentation(str(folder/'master.pptx')) if branded else Presentation()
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
        if custom:
            info=layouts[s.get('masterLayout',0)]
            native_layout=prs.slide_masters[info['master']].slide_layouts[info['layout']]
        else:
            native_layout=prs.slide_layouts[layout]
        slide = prs.slides.add_slide(native_layout)
        for placeholder in list(slide.placeholders):
            slide.shapes._spTree.remove(placeholder._element)
        if branded and not t['brand']:
            slide._element.set('showMasterSp','0')
            paint(slide.background,'#FFFFFF')
        if s.get('cover') and not t['brand']:
            paint(slide.background,t['primary'])
        if s.get('background'):
            paint(slide.background,s['background'])
        shape_ids={}
        for e in s['elements']:
            if e.get('font'):
                allowed.add(e['font'])
            shape_ids[e['id']]=draw(slide,e,t,prs.slide_width/1280,prs.slide_height/720)
        native={obj.shape_id:obj for obj in slide.shapes}
        types={e['id']:e['type'] for e in s['elements']}
        for i,(points,link,box) in enumerate(links_for(s)):
            for j,(a,b) in enumerate(zip(points,points[1:])):
                edge=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                    *[round(v*dim/size) for v,dim,size in zip((*a,*b),[prs.slide_width,prs.slide_height]*2,[1280,720]*2)])
                edge.name=f'connector_{i}_{j}'
                if len(points)==2 and all(types[link[k]]=='rect' for k in ('from','to')):
                    start,end=((3,1) if b[0]>a[0] else (1,3)) if a[1]==b[1] else (
                        (2,0) if b[1]>a[1] else (0,2))
                    edge.begin_connect(native[shape_ids[link['from']]],start)
                    edge.end_connect(native[shape_ids[link['to']]],end)
                edge.line.color.rgb=rgb(link.get('color',t['primary']))
                edge.line.width=Pt(2.4)
                if j==len(points)-2:
                    tip=OxmlElement('a:tailEnd')
                    tip.set('type','triangle')
                    edge.line._get_or_add_ln().append(tip)
            if box:
                draw(slide,box,t,prs.slide_width/1280,prs.slide_height/720)
        apply_motion(slide,s,shape_ids)
        slide.notes_slide.notes_text_frame.text = slide_notes(s)
    target = path.parent/'output'
    target.mkdir(exist_ok=True)
    file = target/(state['version']+'.pptx')
    with file.open('xb') as stream:
        prs.save(stream)
    report = analyze_pptx(Presentation(str(file)),','.join(sorted(allowed)))
    report['content']=review(deck)
    report['design']=score(deck,styles)
    report['motion']=audit(file,deck=deck)
    report['issues'].extend({'page':None,'message':m} for m in report['motion']['issues'])
    report['sha256']=digest(file.read_bytes())
    save(file.with_suffix('.qa.json'),report)
    print(file)
    if report['issues']:
        raise SystemExit('待修复，请查看 .qa.json，勿交付')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('deck',type=Path)
    export(parser.parse_args().deck)
