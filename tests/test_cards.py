import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE,MSO_SHAPE_TYPE

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from project import ROOT,read,save,validate,preview
from preferences import draft_defaults
from layouts import compose
from export_pptx import export
from narrative import review
from visual import coverage


class Cards(unittest.TestCase):
    def framework(self):
        return compose(dict(id='arch',title='订单框架图',claim='交期决定批量',evidence='示例',
                            visual=dict(kind='framework',groups=[
                                dict(name='订单',items=['件数','交期'],output='输入'),
                                dict(name='排产',items=['计算','校验'],itemShape='pill')],
                                takeaway='超时单独放行')))

    def test_native(self):
        page=self.framework()
        self.assertFalse(review(dict(slides=[page]))['issues'])
        tables=[compose(dict(id='table'+str(i),layout='T10',title='表格',blocks=[
            dict(type='table',rows=[['组别','结果'],['示例','数值']])])) for i in range(3)]
        deck=draft_defaults(dict(slides=[page]+tables))
        self.assertEqual([p['elements'][1]['tableStyle'] for p in tables],['soft','striped','minimal'])
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'deck.json'
            save(path,deck)
            preview(path)
            state=read(path.parent/'project.json')
            save(path.parent/'project.json',dict(state,stage='approved'))
            export(path)
            ppt=Presentation(str(path.parent/'output/v001.pptx'))
            objects={s.name:s for s in ppt.slides[0].shapes}
            self.assertFalse(any(s.shape_type==MSO_SHAPE_TYPE.PICTURE for s in objects.values()))
            self.assertEqual(objects['module1'].auto_shape_type,MSO_SHAPE.ROUNDED_RECTANGLE)
            self.assertEqual(objects['module2-item1'].adjustments[0],.5)
            conn=objects['connector_0_0']._element
            for key,tag in [('module1','stCxn'),('module2','endCxn')]:
                self.assertEqual(conn.find('.//{*}'+tag).get('id'),str(objects[key].shape_id))
            objects['module1-item1'].text='新件数'
            self.assertTrue(ppt.slides[1].shapes[-1].has_table)
            ppt.slides[1].shapes[-1].table.cell(1,1).text='已修改'
            updated=path.parent/'changed.pptx'
            ppt.save(updated)
            reopened=Presentation(str(updated))
            text={s.name:s.text for s in reopened.slides[0].shapes if s.has_text_frame}
            self.assertEqual(text['module1-item1'],'新件数')
            self.assertEqual(text['module1-item2'],'交期')
            self.assertEqual(reopened.slides[1].shapes[-1].table.cell(1,1).text,'已修改')

    def test_compact(self):
        page=dict(id='p',title='条件',layout='T03',blocks=[dict(text='订单\n• 件数\n• 交期')])
        parts=compose(page)['elements'][1:]
        self.assertEqual([e['text'] for e in parts],['订单','件数','交期'])
        self.assertTrue(all(e['h']<=70 for e in parts))
        self.assertEqual(len(compose(dict(page,locked=True))['elements']),2)
        with self.assertRaises(ValueError):
            compose(dict(page,blocks=[dict(text='标题',items=['子项']*15)]))

    def test_coverage(self):
        pics=[dict(src='assets/workflow.png',caption='图示')]*3
        gallery=compose(dict(id='g',title='三图对照',visual=dict(kind='gallery',pictures=pics,takeaway='示意')))
        deck=dict(theme='huayan-classic',slides=[self.framework(),gallery]+[
            dict(id=str(i),elements=[]) for i in range(8)])
        cov=coverage(validate(deck,ROOT))
        self.assertEqual((cov['imageGoal'],cov['visualGoal']),(3,7))
        self.assertEqual(cov['images'],['g'])
        self.assertEqual(cov['visuals'],['arch','g'])
        self.assertNotIn('mainVisual',review(dict(slides=[gallery]))['counts'])
        self.assertIsNone(coverage(dict(deck,source='original.pptx')))

    def test_flat_framework(self):
        page=self.framework()
        page['elements']=[page['elements'][0],dict(type='image',id='flat',w=1000,h=450)]
        page['links']=[]
        self.assertIn('flow',review(dict(slides=[page]))['counts'])
