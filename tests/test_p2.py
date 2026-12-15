import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from pptx import Presentation
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from consistency import score
from export_pptx import export
from extract_template import create,extract
from motion import audit
from preferences import apply,commit,suggest,undo
from project import ROOT,MASTER,check,preview,read,save,themes,validate
from rewrite import apply as patch,import_file


class Advanced(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.path=self.root/'deck.json'
        self.deck=read(ROOT/'tests/demo.json')

    def render(self):
        save(self.path,self.deck)
        preview(self.path)
        state,_=check(self.path,'preview')
        state['stage']='approved'
        save(self.path.parent/'project.json',state)
        export(self.path)
        return self.path.parent/'output/v001.pptx'

    def test_motion_and_rewrite(self):
        page=self.deck['slides'][1]
        page.update(transitionEffect={'effect':'push','speed':'slow'},animations=[
            dict(target='heading',effect='appear'),dict(target='a',effect='fade',duration=700),
            dict(target='b',effect='wipe')])
        file=self.render()
        before=audit(file,deck=self.deck)
        self.assertFalse(before['issues'])
        self.assertEqual(len(before['pages'][1]['animations']),3)
        dest=self.root/'patch'
        import_file(file,dest,[2])
        edit=read(dest/'deck.json')
        self.assertEqual(edit['slides'][1]['originalMotion']['transitionEffect']['effect'],'push')
        edit['slides'][1]['elements'][0]['text']='调整标题'
        result=dest/'edited.pptx'
        patch(dest,edit,result)
        self.assertFalse(audit(result,original=file)['issues'])
        modified=Presentation(str(result))
        modified.slides[1]._element.find('.//{*}spTgt').set('spid','999999')
        modified.save(str(result))
        problems=audit(result,original=file)['issues']
        self.assertEqual(len(problems),2)

    def test_invalid_animation(self):
        page=self.deck['slides'][0]
        page['animations']=[{'effect':'appear','target':'none'}]
        with self.assertRaises(ValueError):
            validate(self.deck,self.root)
        page['animations']=[dict(target='heading',effect='fade')]*2
        with self.assertRaises(ValueError):
            validate(self.deck,self.root)

    def test_scores(self):
        page=self.deck['slides'][1]
        page['elements'][0].update(color='#EEEEEE',size=11,font='Other',x=92)
        self.deck['slides'].append(dict(deepcopy(self.deck['slides'][2]),id='another'))
        result=score(self.deck,themes())
        findings=result['pages'][1]['findings']
        self.assertEqual({item['rule'] for item in findings},
                         {'标题字号','标题对齐','标题色','文字对比度','字体'})
        self.assertEqual(result['pages'][1]['score'],100-sum(x['points'] for x in findings))
        self.assertTrue(all(x['element']=='heading' for x in findings))
        self.assertIsNone(score(dict(self.deck,source='old'),themes())['score'])

    def test_new_themes(self):
        for theme in ['seminar','field-review','data-brief']:
            self.deck['theme']=theme
            validate(self.deck,self.root)
            self.assertFalse(themes()[theme]['brand'])
            self.assertIn('来源',(ROOT/'assets/templates'/theme/'DESIGN.md').read_text())

    def test_preferences(self):
        store=self.root/'private.json'
        rows=[{'round':1,'feedback':'减少边框，关闭动效，显示数值'},
              {'round':2,'feedback':'减少边框，关闭动效，隐藏数值'},
              {'round':3,'feedback':'第3页放大图片'},{'round':4,'feedback':'这页放大图片'}]
        proposal=suggest(rows)
        self.assertEqual(proposal['conflicts'],['labels'])
        self.assertEqual(set(proposal['candidates']),{'motion','framing'})
        self.assertNotIn('减少边框',str(proposal))
        with self.assertRaises(ValueError):
            commit(store,proposal,'wrong',['motion'])
        self.assertFalse(store.exists())
        commit(store,proposal,proposal['id'],['motion'])
        self.assertEqual(read(store)['defaults'],{'motion':'none'})
        commit(store,proposal,proposal['id'],['framing'])
        undo(store)
        self.assertEqual(read(store)['defaults'],{'motion':'none'})
        self.deck['slides'][0]['locked']=True
        result=apply(self.deck,{'theme':'seminar','labels':False})
        self.assertNotIn('theme',result['slides'][0])
        self.assertEqual(result['slides'][1]['theme'],'seminar')
        self.assertFalse(result['slides'][2]['elements'][1]['labels'])
        self.assertFalse(suggest([rows[0],rows[0]])['candidates'])

    def test_extract_and_export(self):
        built=self.render()
        folder=self.root/'isolated'
        extract(built,folder,False)
        patterns=read(folder/'patterns.json')
        self.assertEqual(len(patterns),3)
        self.assertNotIn('技术方案评审',str(patterns))
        self.assertEqual(patterns[0]['slots'][0]['color'],'#FFFFFF')
        with ZipFile(folder/'master.pptx') as z:
            self.assertFalse(any('notesSlides' in n or 'charts/' in n or 'docProps/' in n for n in z.namelist()))
            self.assertTrue(any('slideMasters/' in n for n in z.namelist()))
        # Test fixture uses the same built-in layouts rendered in assets.
        for i in [0,1]:
            (folder/f'layout-{i}.png').write_bytes((MASTER/f'bg-{i+1}.png').read_bytes())
        out=self.root/'new'
        create(folder,out,[1,2])
        self.path=out/'deck.json'
        self.deck=read(self.path)
        self.assertEqual(self.deck['theme'],'project')
        from layouts import compose
        from narrative import review
        from planning import digest
        self.assertIn('planning',review(self.deck)['counts'])
        story=read(ROOT/'tests/planning-story.json')
        cover,body=self.deck['slides']
        self.deck['slides']=[dict(compose(s),masterLayout=(cover if i==0 else body)['masterLayout'])
                             for i,s in enumerate(story['slides'])]
        self.deck['planning']=story['planning']
        # The synthetic fixture uses the same content with the two extracted master layouts.
        self.deck['planning']['review']['digest']=digest(self.deck)
        self.assertFalse(review(self.deck)['issues'])
        new=self.render()
        self.assertEqual(len(Presentation(str(new)).slides),4)
        (out/'template/tokens.json').write_text('{}')
        with self.assertRaises(ValueError):
            check(self.path,'approved')


if __name__=='__main__':
    unittest.main()
