import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from photos import download,import_photo,notes
from project import ROOT,read,save,preview,validate
from layouts import compose
from narrative import review


class Photos(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.meta=dict(title='模拟素材',author='示例作者',page='https://example.org/photo',
                       license='测试许可',licenseUrl='https://example.org/license')
        self.image=import_photo(self.root,str(ROOT/'assets/workflow.png'),self.meta)

    def test_offline(self):
        page=compose(dict(id='scene',title='场景',notes='原始备注',visual=dict(kind='image',
                     main=self.image,meaning='示意',takeaway='示例')))
        path=self.root/'deck.json'
        save(path,dict(theme='seminar',slides=[page]))
        with patch('photos.download',side_effect=AssertionError):
            preview(path)
        root=self.root/'previews/v001'
        record=read(root/'photo-sources.json')[0]
        self.assertEqual(record['element'],'main')
        self.assertIn('原始备注',notes(page))
        self.assertIn(self.meta['licenseUrl'],notes(page))
        deck=read(root/'deck.json')
        self.assertEqual(review(deck)['coverage']['external'],['scene'])
        deck['slides'][0]['elements']=[e for e in deck['slides'][0]['elements'] if e.get('role')!='credit']
        self.assertIn('photoCredit',review(deck)['counts'])
        (self.root/self.image['src']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'出处'):
            validate(read(path),self.root)

    def test_gallery(self):
        page=compose(dict(id='pair',title='演示',visual=dict(kind='gallery',
                     pictures=[dict(self.image,caption='场景'),dict(src='local.png',caption='本地')],
                     takeaway='对照')))
        self.assertEqual(notes(page).count('示例作者'),1)
        self.assertIn('外部实景',page['elements'][2]['text'])

    def test_reject(self):
        with self.assertRaises(ValueError):
            download('https://example.org/photo.jpg')
        with self.assertRaisesRegex(ValueError,'author'):
            import_photo(self.root,'unused',dict(self.meta,author=''))
