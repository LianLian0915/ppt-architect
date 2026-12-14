"""Portable project snapshots. Only explicit confirmation of a complete preview allows export."""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path

from narrative import review,links_for
import jsonschema
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
MASTER = ASSETS / 'templates/huayan-classic'
EDITOR = ASSETS / 'editor'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def save(path, value):
    path.write_text(dump(value), encoding='utf-8')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def image_uri(data):
    if data.startswith(b'\x89PNG'):
        mime = 'png'
    elif data.startswith(b'\xff\xd8'):
        mime = 'jpeg'
    else:
        raise ValueError('仅支持 PNG、JPEG')
    return 'data:image/' + mime + ';base64,' + base64.b64encode(data).decode()


def themes():
    return {f.parent.name: read(f) for f in sorted((ASSETS/'templates').glob('*/tokens.json'))}


def formula(xml):
    node = etree.fromstring(xml.encode(), parser=etree.XMLParser(resolve_entities=False, no_network=True))
    ns = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
    if node.tag != '{%s}oMath' % ns or any(etree.QName(n).namespace != ns for n in node.iter()):
        raise ValueError('需要纯数学命名空间的 m:oMath')
    return node


def validate(deck, base):
    jsonschema.Draft7Validator(read(ROOT/'schemas/deck.schema.json')).validate(deck)
    if len({s['id'] for s in deck['slides']}) != len(deck['slides']):
        raise ValueError('重复页面 ID')
    for s in deck['slides']:
        if len({e['id'] for e in s['elements']}) != len(s['elements']):
            raise ValueError('重复元素 ID')
        list(links_for(s))
        for e in s['elements']:
            t = e['type']
            if e['x']+e['w'] > 1280.01 or e['y']+e['h'] > 720.01:
                raise ValueError('越界 '+e['id'])
            crop=e.get('crop',{})
            if any(not 0<=crop.get(k,0)<1 for k in ('left','right','top','bottom')) or any(
                    crop.get(a,0)+crop.get(b,0)>=1 for a,b in [('left','right'),('top','bottom')]):
                raise ValueError('裁剪范围无效')
            if t == 'image' or (t=='video' and e.get('src')):
                src = e['src']
                if src.startswith('data:'):
                    data = base64.b64decode(src.split(',',1)[1], validate=True)
                else:
                    path = (base/src).resolve()
                    if not path.is_relative_to(base.resolve()):
                        raise ValueError('素材必须位于项目目录')
                    data = path.read_bytes()
                if t=='video':
                    if data[4:8]!=b'ftyp' or len(data)<16:
                        raise ValueError('需要 MP4 文件')
                    e['src']='data:video/mp4;base64,'+base64.b64encode(data).decode()
                    if e.get('poster'):
                        e['poster']=image_uri(base64.b64decode(e['poster'].split(',',1)[1],validate=True))
                else:
                    e['src'] = image_uri(data)
            if t == 'formula':
                formula(e['omml'])
                if not e.get('text'):
                    raise ValueError('公式需要可读预览')
            if t in ['table','chart']:
                rows = e['rows']
                if not rows or not rows[0] or any(len(r) != len(rows[0]) for r in rows):
                    raise ValueError('表格列数不一致')
                if t=='chart' and ('focus' in e and not 0<=e['focus']<len(rows[0])-1 or
                        any(i<0 or i>=len(rows)-1 for i in e.get('highlights',[]))):
                    raise ValueError('重点系列或类别索引超出数据范围')
                if t == 'chart' and (min(len(rows),len(rows[0])) < 2 or
                        any(not math.isfinite(float(x)) for r in rows[1:] for x in r[1:])):
                    raise ValueError('图表需要表头、类别和数字')
    return deck


def snapshot(path):
    return validate(read(path),path.parent)


def fingerprint(deck):
    h = hashlib.sha256(dump([deck,themes()]).encode())
    for f in [MASTER/'master.pptx', MASTER/'bg-1.png', MASTER/'bg-2.png',
              EDITOR/'index.html', EDITOR/'editor.js', EDITOR/'features.js', Path(__file__).with_name('narrative.py'), Path(__file__).with_name('export_pptx.py'), Path(__file__).with_name('rewrite.py')]:
        h.update(f.read_bytes())
    return h.hexdigest()


def preview(path, samples=False, compare=None):
    deck = snapshot(path)
    if (path.parent/'original.json').exists():
        from rewrite import changes
        changes(path.parent,deck)
        compare = path.parent/'original.json'
    if samples:
        deck['slides'] = deck['slides'][:3]
    from history import diff
    previous=None
    state_path = path.parent/'project.json'
    if not samples and state_path.exists():
        previous = read(path.parent/'previews'/read(state_path)['version']/'deck.json')
        if not compare:
            compare=path.parent/'previews'/read(state_path)['version']/'deck.json'
        updated = {s['id']:s for s in deck['slides']}
        for old in previous['slides']:
            new = updated.get(old['id'])
            if old.get('locked') and (new not in [old,dict(old,locked=False)] or
                    old.get('theme',previous['theme'])!=new.get('theme',deck['theme'])):
                raise ValueError('锁定页必须先单独解锁 '+old['id']+' '+dump([c for c in diff(previous,deck) if c['page']==old['id']]))
    critique = review(deck)
    payload = dict(deck=deck, critique=critique, themes=themes(), samples=samples,
                   before=snapshot(compare) if compare else None,
                   backgrounds=[image_uri((MASTER/f'bg-{i}.png').read_bytes()) for i in [1,2]])
    html = (EDITOR/'index.html').read_text(encoding='utf-8').replace('/*EDITOR*/',(EDITOR/'features.js').read_text(encoding='utf-8')+'\n'+(EDITOR/'editor.js').read_text(encoding='utf-8'))
    html = html.replace('/*DATA*/',dump(payload).replace('<','\\u003c'))
    folder = path.parent/('samples' if samples else 'previews')
    folder.mkdir(exist_ok=True)
    version = folder/f'v{1+max([int(x.name[1:]) for x in folder.glob("v*") if x.name[1:].isdigit()] or [0]):03}'
    version.mkdir()
    out = version/'index.html'
    out.write_text(html.replace('<title>PPT Architect', '<title>'+version.name+' · PPT Architect').replace('设计工作台</strong>', '设计工作台 · '+version.name+'</strong>'),encoding='utf-8')
    save(version/'deck.json',deck)
    save(version/'changes.json',diff(previous or payload['before'] or {'slides':[]},deck))
    save(version/'review.json',critique)
    for issue in critique['issues']:
        print(issue['page'],issue['code'],issue['message'])
    if not samples:
        save(path.parent/'project.json',dict(stage='preview',version=version.name,
             hash=fingerprint(deck),html=digest(out.read_bytes())))
    print(out)


def check(path,stage):
    state = read(path.parent/'project.json')
    deck = snapshot(path)
    folder = path.parent/'previews'/state['version']
    if stage=='approved' and deck.get('editorialReview')=='strict' and review(deck)['issues']:
        raise ValueError('内容审阅尚未通过')
    if (state['stage'] != stage or state['hash'] != fingerprint(deck)
            or state['html'] != digest((folder/'index.html').read_bytes())
            or deck != read(folder/'deck.json')):
        raise ValueError('未确认当前完整预览或内容已变化，请重新预览并确认')
    return state,deck


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['samples','preview','approve'])
    parser.add_argument('deck',type=Path)
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--confirmed-version')
    args = parser.parse_args()
    if args.action == 'approve':
        state,current = check(args.deck,'preview')
        if args.confirmed_version != state['version']:
            parser.error('仅在用户确认后指定 --confirmed-version vNNN')
        deck_issues=review(current)['issues']
        if deck_issues and current.get('editorialReview')=='strict':
            parser.error(f'尚有 {len(deck_issues)} 项内容问题，先修订并预览')
        state['stage']='approved'
        save(args.deck.parent/'project.json',state)
        save(args.deck.parent/'previews'/state['version']/'confirmation.json',state)
    else:
        preview(args.deck,args.action=='samples',args.compare)
