import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from pptx import Presentation
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from project import ROOT,MASTER,read,save,preview,check,snapshot
from narrative import review,links_for
from history import restore
from templates import inspect,migrate
from layouts import compose
from export_pptx import export


class Quality(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.file=self.root/'deck.json'
        self.deck=read(ROOT/'tests/demo.json')

    def test_quality_gate(self):
        self.deck['editorialReview']='strict'
        s=self.deck['slides'][1]
        s['intent']='architecture'
        s['elements'][1]['text']='待提供'
        save(self.file,self.deck)
        preview(self.file)
        problems=read(self.root/'previews/v001/review.json')['counts']
        self.assertTrue({'flow','placeholder','evidence'}<=problems.keys())
        state=read(self.root/'project.json')
        state['stage']='approved'
        save(self.root/'project.json',state)
        with self.assertRaises(ValueError):
            check(self.file,'approved')

    def test_geometry(self):
        page=compose(dict(id='process',title='流程',layout='T08',
                          blocks=[dict(text=str(i),output='交接') for i in range(6)]))
        self.assertEqual(len(page['links']),5)
        self.assertFalse(any(i['code']=='crossing' for i in review(dict(slides=[page]))['issues']))
        page['links']=[{'from':'block3','to':'block1','viaY':159}]
        self.assertEqual(list(links_for(page))[0][0][1][1],159)
        page['links'][0]['from']='missing'
        with self.assertRaises(ValueError):
            list(links_for(page))

    def test_rollback(self):
        save(self.file,self.deck)
        preview(self.file)
        self.deck['slides'][0]['notes']='updated'
        save(self.file,self.deck)
        preview(self.file)
        changes=read(self.root/'previews/v002/changes.json')
        self.assertEqual(changes[0]['fields'],['notes'])
        restored=restore(self.root,'v001')
        self.assertEqual(read(restored),read(ROOT/'tests/demo.json'))
        self.assertEqual(check(restored,'preview')[0]['version'],'v003')
        self.assertEqual(read(self.file),self.deck)

    def test_merge_and_identification(self):
        save(self.file,self.deck)
        dest=self.root/'migrated.json'
        with self.assertRaises(ValueError):
            migrate([self.file,self.file],'huayan-modern',dest)
        migrate([self.file],'huayan-modern',dest)
        self.assertEqual(read(dest)['theme'],'huayan-modern')
        self.assertEqual(inspect(MASTER/'master.pptx')['master'],'huayan-classic')
        self.deck['slides'][0]['locked']=True
        save(self.file,self.deck)
        with self.assertRaises(ValueError):
            migrate([self.file],'research-engineering',self.root/'bad.json')

    def test_native(self):
        s=self.deck['slides'][1]
        s['elements'].pop(2)
        s['links']=[{'from':'a','to':'b','label':'交接'}]
        self.deck['slides'][2]['elements'][1].update(unit='次数',focus=1,highlights=[0])
        save(self.file,self.deck)
        preview(self.file)
        state=read(self.root/'project.json')
        state['stage']='approved'
        save(self.root/'project.json',state)
        export(self.file)
        file=self.root/'output/v001.pptx'
        prs=Presentation(str(file))
        self.assertIn('交接',prs.slides[1]._element.xml)
        self.assertIn('tailEnd',prs.slides[1]._element.xml)
        with ZipFile(file) as z:
            xml=z.read('ppt/charts/chart1.xml').decode()
            for item in ['次数','D34F23','showVal','dPt']:
                self.assertIn(item,xml)


if __name__=='__main__':
    unittest.main()
