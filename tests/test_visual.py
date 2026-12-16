import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from lxml import etree
from pptx import Presentation
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from project import ROOT,read,save,validate,preview,formula
from layouts import prepare,compose
from narrative import review
from equations import bounds,M,A
from export_pptx import export


class VisualTest(unittest.TestCase):
    def setUp(self):
        self.story=read(ROOT/'tests/visual-story.json')
        self.deck=validate(prepare(self.story),ROOT)
        self.eq=self.deck['slides'][0]['elements'][3]

    def test_native_export(self):
        self.assertFalse(review(self.deck)['issues'])
        with TemporaryDirectory() as folder:
            path=Path(folder)/'deck.json'
            save(path,self.deck)
            preview(path)
            state=read(path.parent/'project.json')
            save(path.parent/'project.json',dict(state,stage='approved'))
            export(path)
            file=path.parent/'output/v001.pptx'
            prs=Presentation(str(file))
            self.assertTrue(prs.slides[0].shapes[2].has_chart)
            self.assertEqual(len([s for s in prs.slides[1].shapes if s.name.startswith('connector_')]),2)
            with ZipFile(file) as z:
                slide=etree.fromstring(z.read('ppt/slides/slide1.xml'))
                self.assertIsNotNone(slide.find('.//'+M+'f'))
                prop=slide.find('.//'+M+'r/'+A+'rPr')
                self.assertEqual(prop.get('sz'),'3150')
                self.assertEqual(prop.find(A+'latin').get('typeface'),'Cambria Math')

    def test_math_fit_and_warnings(self):
        root=formula(self.eq['omml'])
        small=bounds(dict(self.eq,size=30),root)
        big=bounds(self.eq,root)
        self.assertLess(small['w'],big['w'])
        self.assertLess(big['w'],self.eq['w'])
        self.assertAlmostEqual(big['x']+big['w']/2,self.eq['x']+self.eq['w']/2)
        self.eq['w']=80
        self.deck['slides'][0]['elements'][2]['w']=90
        self.assertTrue({'mathSize','mainVisual'}<=review(self.deck)['counts'].keys())

    def test_dense_and_raw(self):
        page=self.deck['slides'][1]
        page['elements']=[page['elements'][0],dict(page['elements'][1],text=r'\frac{x}{y}'+'长表达'*40)]
        page.pop('links')
        self.assertTrue({'mainVisual','mathMarkup','denseCopy'}<=review(self.deck)['counts'].keys())

    def test_visual_options(self):
        for count in (2,3,4):
            steps=[dict(name='节点',detail='解释',output='条件') for _ in range(count)]
            page=compose(dict(id='flow',title='流程',visual=dict(kind='process',steps=steps,takeaway='结果')))
            self.assertEqual(len(page['links']),count-1)
            self.assertFalse({'label','crossing'}&review(dict(slides=[page]))['counts'].keys())
        with self.assertRaises(ValueError):
            compose(dict(id='i',title='示意图',visual=dict(kind='image',main={})))
        page=compose(dict(id='i',title='示意图',visual=dict(kind='image',main=dict(src='assets/workflow.png'),
                                                        meaning='先确认内容',takeaway='确认预览后才导出')))
        validate(dict(slides=[page],theme='huayan-classic'),ROOT)
        self.assertTrue(page['elements'][1]['src'].startswith('data:image/'))
