"""Estimate display math bounds in ems, keeping the native OMML tree editable."""
from lxml import etree

M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'


def measure(node):
    tag = etree.QName(node).localname
    if tag == 't':
        def width(c):
            if c.isspace():
                return .25
            if c in '.,il1()[]':
                return .35
            if c in '+−-=×≤≥≈':
                return .98
            return 1 if ord(c)>0x2fff else .63
        return sum(width(c) for c in node.text or ''), 1.2
    parts = [(etree.QName(c).localname,measure(c)) for c in node
             if not etree.QName(c).localname.endswith('Pr')]
    dims = dict(parts)
    w = sum(a for _,(a,b) in parts)
    h = max((b for _,(a,b) in parts),default=1.2)
    if tag=='f':
        return max((a for _,(a,b) in parts),default=1)+.5, sum(b for _,(a,b) in parts)+.32
    if tag in ('sSub','sSup','sSubSup','nary'):
        ew,eh = dims.get('e',(0,1.2))
        sw,sh = dims.get('sub',(0,0))
        tw,th = dims.get('sup',(0,0))
        if tag=='nary':
            return ew+max(1.3,sw*.75,tw*.75)+.35,max(eh,1.5+.7*(sh+th))
        return ew+max(sw,tw)*.75,eh+.48*(sh+th)
    if tag in ('bar','acc'):
        return w,h+.35
    if tag in ('limLow','limUpp'):
        return max((a for _,(a,b) in parts),default=1),h+.75*dims.get('lim',(0,0))[1]
    if tag=='rad':
        return w+.9,h+.35
    if tag=='d':
        return w+1,h+.25
    if tag=='mr':
        return w+max(0,len(parts)-1),h
    if tag in ('m','eqArr'):
        return max((a for _,(a,b) in parts),default=1),sum(b+.25 for _,(a,b) in parts)
    return w,h


def bounds(e,root):
    width,height=measure(root)
    width,height=max(1,width+.34),max(1.35,height)
    size=min(e.get('size',36),e['w']/width,e['h']/height)
    w,h=width*size,height*size
    offset={'left':0,'center':.5,'right':1}[e.get('align','center')]
    return dict(e,x=e['x']+(e['w']-w)*offset,y=e['y']+(e['h']-h)/2,
                w=w,h=h,size=size,align='center')


def styled(root,size,font,color):
    for run in root.iter(M+'r'):
        prop=etree.Element(A+'rPr',sz=str(round(size*75)))
        etree.SubElement(etree.SubElement(prop,A+'solidFill'),A+'srgbClr',val=color.lstrip('#'))
        etree.SubElement(prop,A+'latin',typeface=font)
        run.insert(next((i for i,n in enumerate(run) if n.tag==M+'t'),len(run)),prop)
    return root
