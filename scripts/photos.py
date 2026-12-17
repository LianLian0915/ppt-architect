"""Import a reviewed public photo. Only the explicit CLI download step uses the network."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from PIL import Image

LIMIT = 16 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(url):
    parsed=urlsplit(url)
    if (parsed.scheme!='https' or parsed.netloc!='upload.wikimedia.org' or
            not parsed.path.startswith('/wikipedia/commons/') or parsed.query or parsed.fragment):
        raise ValueError('仅自动下载 Wikimedia Commons 原图。其他已授权素材请传入本地文件。')
    req=Request(url,headers={'User-Agent':'PPT-Architect/1 (https://github.com/LianLian0915/ppt-architect)'})
    with build_opener(NoRedirect()).open(req,timeout=30) as response:
        return response.read(LIMIT+1)


def check_source(meta):
    for key in ('title','author','page','license','licenseUrl'):
        if not isinstance(meta.get(key),str) or not meta[key].strip():
            raise ValueError('外部实景缺少来源字段 '+key)
    for key in ('page','licenseUrl'):
        u=urlsplit(meta[key])
        if u.scheme!='https' or not u.hostname or u.username or u.password:
            raise ValueError('来源和许可须填写公开 HTTPS 页面')


def import_photo(base,source,meta):
    check_source(meta)
    if source.startswith('https://'):
        data=download(source)
    else:
        with Path(source).open('rb') as f:
            data=f.read(LIMIT+1)
    if len(data)>LIMIT:
        raise ValueError('单图超过 16 MiB')
    with Image.open(io.BytesIO(data),formats=['JPEG','PNG']) as im:
        if im.width*im.height>40000000 or im.width<480 or im.height<320:
            raise ValueError('请选取清晰的原图，至少 480×320，最多 4000 万像素')
        ext='jpg' if im.format=='JPEG' else 'png'
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
    sha=hashlib.sha256(data).hexdigest()
    dest=base/'photos'/(sha+'.'+ext)
    if not dest.resolve().is_relative_to(base.resolve()):
        raise ValueError('素材必须位于项目目录')
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        with dest.open('xb') as f:
            f.write(data)
    elif dest.read_bytes()!=data:
        raise ValueError('同名素材与内容不符')
    return dict(src=dest.relative_to(base).as_posix(),webPhoto=dict(meta,sha256=sha))


def check_photo(meta,data):
    check_source(meta)
    if meta.get('sha256')!=hashlib.sha256(data).hexdigest():
        raise ValueError('图片与原始出处不匹配，请重新核实素材并更新署名')


def credits(page):
    return [dict(e['webPhoto'],slide=page['id'],element=e['id'],cropped=bool(e.get('crop') or e.get('fit')=='cover'))
            for e in page['elements'] if e['type']=='image' and 'webPhoto' in e]


def notes(page):
    entries=[page.get('notes','')]
    for item in credits(page):
        line='外部实景 · {title} · {author}\n{page}\n{license} · {licenseUrl}'.format(**item)
        if item['cropped']:
            line+='\n展示时裁切'
        entries.append(line)
    return '\n\n'.join(filter(None,entries))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    parser.add_argument('source',help='Wikimedia Commons 原图 HTTPS 地址，或已核验的本地 PNG/JPEG')
    for key in ('title','author','page','license','license-url'):
        parser.add_argument('--'+key,required=True)
    args=vars(parser.parse_args())
    args['licenseUrl']=args.pop('license_url')
    print(json.dumps(import_photo(args.pop('project'),args.pop('source'),args),ensure_ascii=False))
