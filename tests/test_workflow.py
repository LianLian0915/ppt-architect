import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from pptx import Presentation
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from project import ROOT, MASTER, check, preview, save, read, validate
from layouts import SLOTS,compose
from export_pptx import export
from rewrite import import_file,apply,changes


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        self.path=self.folder/'deck.json'
        self.deck=read(ROOT/'tests/demo.json')
        save(self.path,self.deck)

    def approve(self):
        state,_=check(self.path,'preview')
        state['stage']='approved'
        save(self.folder/'project.json',state)

    def test_gate(self):
        preview(self.path,True)
        self.assertFalse((self.folder/'project.json').exists())
        preview(self.path)
        with self.assertRaises(ValueError):export(self.path)
        self.approve()
        self.deck['slides'][1]['notes']='updated'
        save(self.path,self.deck)
        with self.assertRaises(ValueError):export(self.path)
        self.assertFalse((self.folder/'output').exists())

    def test_lock(self):
        self.deck['slides'][0]['locked']=True
        save(self.path,self.deck)
        preview(self.path)
        self.deck['slides'][0]['notes']='updated'
        save(self.path,self.deck)
        with self.assertRaises(ValueError):preview(self.path)

    def test_templates(self):
        for key,slots in SLOTS.items():
            page=compose(dict(id='p',title='Test',layout=key,blocks=[{'text':'example'}]*len(slots)))
            validate(dict(slides=[page],theme='huayan-modern'),self.folder)
            for i,(l,t,w,h) in enumerate(slots):
                for x,y,a,b in slots[:i]:
                    self.assertTrue(x+a<=l or y+b<=t or l+w<=x or t+h<=y,key)

    def test_objects_and_patch(self):
        self.deck['slides'].append(dict(id='math',elements=[
            dict(id='eq',type='formula',text='x',omml='<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:r><m:t>x</m:t></m:r></m:oMath>',x=100,y=150,w=200,h=120),
            dict(id='image',type='image',src='example.png',x=400,y=150,w=720,h=410)]))
        (self.folder/'example.png').write_bytes((MASTER/'video-case.png').read_bytes())
        save(self.path,self.deck)
        preview(self.path)
        self.approve()
        export(self.path)
        out=self.folder/'output/v001.pptx'
        prs=Presentation(str(out))
        self.assertEqual(len(prs.slides),4)
        self.assertTrue(prs.slides[2].shapes[1].has_chart)
        self.assertTrue(prs.slides[2].shapes[2].has_table)
        self.assertIn('说明',prs.slides[0].notes_slide.notes_text_frame.text)
        self.assertIn('oMath',prs.slides[3]._element.xml)
        self.assertTrue(prs.slides[3].shapes[1].image.blob)
        folder=self.folder/'old'
        import_file(out,folder,[2])
        deck=read(folder/'deck.json')
        self.assertEqual(deck['theme'],'huayan-classic')
        deck['slides'][1]['elements'][0]['text']='调整后的标题'
        result=folder/'new.pptx'
        apply(folder,deck,result)
        with ZipFile(out) as a,ZipFile(result) as b:
            self.assertEqual([n for n in a.namelist() if a.read(n)!=b.read(n)],['ppt/slides/slide2.xml'])
        deck['slides'][0]['elements'][0]['text']='越权修改'
        with self.assertRaises(ValueError):changes(folder,deck)


if __name__=='__main__':
    unittest.main()
