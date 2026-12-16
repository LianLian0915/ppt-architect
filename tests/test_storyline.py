import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from consistency import score
from layouts import prepare
from narrative import review
from project import ROOT,read,themes
from preferences import draft_defaults


class Storyline(unittest.TestCase):
    def setUp(self):
        self.deck=prepare(read(ROOT/'tests/planning-story.json'))
        self.plan=self.deck['planning']
        self.arc=self.plan['arc']

    def issues(self):
        return review(self.deck)['counts'].keys()-{'pending'}

    def test_narrative_patterns(self):
        self.assertFalse(review(self.deck)['issues'])
        self.arc['pattern']='总分总'
        for b,stage in zip(self.arc['beats'],['总起','分述','分述','总结']):
            b['stage']=stage
        self.assertFalse(self.issues())
        self.arc['beats'][2]['stage']='转'
        self.assertIn('arcOrder',self.issues())
        del self.plan['arc']
        self.assertIn('arcMissing',self.issues())
        self.plan['mode']='faithful'
        self.assertNotIn('arcMissing',self.issues())

    def test_shared_source_is_not_support(self):
        self.plan['nodes'].append(dict(id='X',page='timing',text='另一个独立判断',
                                       type='claim',needs=['E']))
        self.arc['beats'][2]['node']='X'
        self.assertEqual(self.issues(),{'arcDetour'})

    def test_order_and_transitions(self):
        beats=self.arc['beats']
        beats[-1]['bridge']=beats[1]['bridge']
        self.deck['slides'][1:3]=self.deck['slides'][1:3][::-1]
        beats[0]['anchor']='不在标题里的内容'
        self.assertTrue({'arcTitle','arcBridge','arcPages'}<=self.issues())

    def test_copy(self):
        page=self.deck['slides'][1]
        page['notes']='上一版 待核实'
        page['elements'][1]['text']='2026年12月16日现场试验，样本不足，无法推断线上分布。'
        self.assertFalse(self.issues())
        page['elements'][1]['text']='本页主要展示上一版方案，提供有力支撑【待核实】_20261216'
        self.deck['slides'][2]['elements'][2]['rows'][0][0]='deck.json'
        self.assertTrue({'auditTag','metaCopy','draftCopy','rawTag','filler'}<=self.issues())

    def test_concise_close_and_space(self):
        end=self.deck['slides'][-1]
        end['elements']=end['elements'][:2]
        end['elements'][1].update(text='三例均以排队为主，先分层复测。',h=100)
        self.assertNotIn('thin',self.issues())
        self.assertIn('正文纵向留白',str(score(self.deck,themes())))

    def test_draft_preferences(self):
        deck=dict(slides=[dict(elements=[dict(type='image'),dict(type='chart')]),
                          dict(locked=True,elements=[dict(type='image')])])
        draft_defaults(deck)
        self.assertEqual(deck['theme'],'huayan-classic')
        self.assertEqual(deck['designHints']['motion'],'none')
        self.assertNotIn('fit',deck['slides'][1]['elements'][0])
        img,chart=deck['slides'][0]['elements']
        self.assertEqual(img['fit'],'contain')
        self.assertTrue(chart['labels'])
        img['fit']='cover'
        chart['labels']=False
        deck['theme']='seminar'
        draft_defaults(deck)
        self.assertEqual((img['fit'],chart['labels'],deck['theme']),('cover',False,'seminar'))
        self.deck['slides'][1]['elements'][1]['text']='一\n二\n三'
        self.assertIn('说明文字估算行数',str(score(self.deck,themes())))
