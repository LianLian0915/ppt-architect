import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from layouts import compose
from narrative import review
from planning import visible
from project import ROOT,check,inspect_content,preview,read,save,validate
from templates import migrate


class Planning(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'deck.json'
        self.deck = read(ROOT/'tests/planning-story.json')
        self.plan = self.deck['planning']
        self.nodes = {n['id']:n for n in self.plan['nodes']}
        self.deck['slides'] = [compose(s) for s in self.deck['slides']]
        validate(self.deck,self.path.parent)

    def test_story_and_reader(self):
        save(self.path,read(ROOT/'tests/planning-story.json'))
        result = inspect_content(self.path)
        self.assertFalse(result['issues'])
        self.assertEqual(result['planning']['scores'],dict(logic=85,insight=79.8))
        self.assertEqual(read(self.path.with_name('reader.json')),visible(self.deck))
        self.assertNotIn(self.deck['slides'][1]['notes'], str(visible(self.deck)))
        self.assertNotIn('roles', str(visible(self.deck)))
        self.assertFalse(self.path.with_name('project.json').exists())

    def test_scope_jump_without_plan(self):
        del self.deck['planning']
        page = self.deck['slides'][2]
        page.update(claim='所有客户产线均可部署',evidence='训练完成，尚无独立验证')
        self.assertIn('scopeJump',review(self.deck)['counts'])
        page.update(claim='训练完成不足以说明所有客户产线均可部署')
        self.assertNotIn('scopeJump',review(self.deck)['counts'])
        page.update(claim='TCP 精度达到 0.1 mm',evidence='特征重复性 0.02 px')
        self.assertIn('scopeJump',review(self.deck)['counts'])

    def test_structure(self):
        self.nodes['E'].update(unit='秒',needs=['C','missing'])
        self.nodes['D']['needs']=['C','A']
        self.nodes['M']['needs']=[]
        self.plan['nodes'].append(dict(id='X',type='counter',text='其他样本不同',page='unknown'))
        self.plan['routes'][0]['path']=self.plan['routes'][1]['path']
        del self.nodes['T']['criterion']
        result = review(self.deck)
        self.assertTrue({'cycle','dangling','mismatch','unanswered','risk','test','orphan',
                         'page','counter','source','routes','pending'} <= result['counts'].keys())
        self.assertIsNone(result['planning']['scores'])

    def test_open_challenge_and_stale_review(self):
        self.plan['review']['findings'][0]['status']='open'
        self.assertIn('challenge',review(self.deck)['counts'])
        self.deck['slides'][2]['elements'][2]['rows'][1][1]=100
        self.assertIsNone(review(self.deck)['planning']['scores'])
        save(self.path,self.deck)
        preview(self.path)
        state=read(self.path.with_name('project.json'))
        state['stage']='approved'
        save(self.path.with_name('project.json'),state)
        with self.assertRaisesRegex(ValueError,'内容审阅'):
            check(self.path,'approved')

    def test_migration(self):
        save(self.path,self.deck)
        target=self.path.with_name('converted.json')
        migrate([self.path],'seminar',target)
        self.assertEqual(read(target)['planning'],self.plan)
        other=self.path.with_name('extra.json')
        save(other,read(ROOT/'tests/demo.json'))
        merged=self.path.with_name('merged.json')
        extra=read(other)
        for s in extra['slides']:
            s['id']='extra-'+s['id']
        save(other,extra)
        migrate([self.path,other],'seminar',merged)
        self.assertIn('planning',review(read(merged))['counts'])

    def test_missing_and_stale(self):
        self.plan.pop('review')
        self.assertIn('pending',review(self.deck)['counts'])
        self.deck.pop('planning')
        self.deck['planningRequired']=True
        self.assertIn('planning',review(self.deck)['counts'])
