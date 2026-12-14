"""Revision details and non-destructive rollback for a v0.15+ project."""
import argparse
import re
from pathlib import Path
from project import read,save,preview


def diff(old,new):
    a={s['id']:s for s in old['slides']}
    b={s['id']:s for s in new['slides']}
    changes=[]
    for pid in dict.fromkeys([*a,*b]):
        if pid not in a or pid not in b:
            changes.append(dict(page=pid,action='add' if pid not in a else 'delete',locked=a.get(pid,{}).get('locked',False)))
            continue
        x,y=a[pid],b[pid]
        left,right=[{e['id']:e for e in s['elements']} for s in (x,y)]
        fields=[k for k in sorted(x.keys()|y.keys()) if k!='elements' and x.get(k)!=y.get(k)]
        if x.get('theme',old['theme'])!=y.get('theme',new['theme']) and 'theme' not in fields:
            fields.append('theme')
        if list(a).index(pid)!=list(b).index(pid):
            fields.append('pageOrder')
        if list(left)!=list(right):
            fields.append('elementOrder')
        elements={}
        for key in left.keys()|right.keys():
            l,r=left.get(key,{}),right.get(key,{})
            if l!=r:
                elements[key]=[k for k in sorted(l.keys()|r.keys()) if l.get(k)!=r.get(k)]
        if fields or elements:
            changes.append(dict(page=pid,action='change',fields=fields,elements=elements,locked=x.get('locked',False)))
    return changes


def restore(root,version):
    if not re.fullmatch(r'v[0-9]{3,}',version):
        raise ValueError('非法版本')
    old=read(root/'previews'/version/'deck.json')
    latest=read(root/'previews'/read(root/'project.json')['version']/'deck.json')
    protected={s['id']:s for s in latest['slides'] if s.get('locked')}
    if protected and old['theme']!=latest['theme']:
        raise ValueError('锁定页主题冲突，先单独解锁')
    old['slides']=[protected.pop(s['id'],s) for s in old['slides']]
    old['slides'].extend(protected.values())
    path=root/f'restored-{version}.json'
    if path.exists():
        raise FileExistsError(path)
    save(path,old)
    preview(path)
    return path


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--restore')
    args=parser.parse_args()
    if args.restore:
        print(restore(args.folder,args.restore))
    else:
        for folder in sorted((args.folder/'previews').glob('v*')):
            print(folder.name,'已确认' if (folder/'confirmation.json').exists() else '预览',
                  read(folder/'changes.json') if (folder/'changes.json').exists() else '无差异记录')
