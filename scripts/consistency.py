"""Explainable visual checks on logical design coordinates. Scores are advisory."""
from collections import Counter


def contrast(fg,bg):
    def luminance(code):
        channels=[int(code[i:i+2],16)/255 for i in (1,3,5)]
        return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)
                   for w,v in zip([.2126,.7152,.0722],channels))
    a,b=sorted([luminance(fg),luminance(bg)])
    return (b+.05)/(a+.05)


def score(deck,styles):
    pages=[]
    if deck.get('source'):
        return dict(score=None,pages=[],reason='局改页面仅含部分对象，不参与整稿评分')
    positions={}
    for s in deck['slides']:
        if not s.get('cover'):
            key=s.get('theme',deck['theme'])
            for e in s['elements']:
                if e.get('role')=='title':
                    positions.setdefault(key,Counter())[(e['x'],e['y'])]+=1
    for s in deck['slides']:
        key=s.get('theme',deck['theme'])
        t=styles[key]
        findings=[]
        for e in s['elements']:
            def flag(rule,points,actual,expected):
                findings.append(dict(page=s['id'],element=e['id'],rule=rule,points=points,
                                     actual=actual,expected=expected))
            if e['type']=='chart':
                if not e.get('unit'):
                    flag('单位',5,'缺失','标明单位')
                continue
            if not e.get('text','').strip() or e['type'] not in ['text','rect','ellipse']:
                continue
            title=e.get('role')=='title'
            if not s.get('cover') and title:
                xy=positions[key].most_common(1)[0][0]
                if max(abs(e['x']-xy[0]),abs(e['y']-xy[1]))>6:
                    flag('标题对齐',8,[e['x'],e['y']],list(xy))
            size=e.get('size',t['title'] if title else t['size'])
            if title and not s.get('cover') and abs(size-t['title'])>4:
                flag('标题字号',5,size,t['title'])
            elif size<16:
                flag('小字',4,size,'≥16px')
            fonts=[t['font'],t['latin'],t['math']]
            if e.get('font',t['font']) not in fonts:
                flag('字体',5,e['font'],fonts)
            if s.get('cover') and t['brand'] and not e.get('fill'):
                continue
            bg=e.get('fill',t['surface'] if e['type']!='text' else
                     s.get('background',t['primary'] if s.get('cover') else '#FFFFFF'))
            fg=e.get('color',t['primary'] if title else t['text'])
            threshold=3 if size>=24 or (size>=19 and e.get('bold',title)) else 4.5
            ratio=contrast(fg,bg)
            if ratio<threshold:
                flag('文字对比度',10,round(ratio,2),threshold)
            if title and not s.get('cover') and not e.get('fill') and fg.lower()!=t['primary'].lower():
                flag('标题色',4,fg,t['primary'])
        pages.append(dict(page=s['id'],score=max(0,100-sum(a['points'] for a in findings)),findings=findings))
    return dict(score=round(sum(p['score'] for p in pages)/len(pages),1),pages=pages)
