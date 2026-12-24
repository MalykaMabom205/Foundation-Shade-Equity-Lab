"""Streamlit's actual widget execution, no external browser or network required."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
BASE=Path(__file__).resolve().parent

class AppTests(unittest.TestCase):
    def start(self):
        return AppTest.from_file(str(BASE/'app.py'),default_timeout=30).run()
    def clean(self,at):
        self.assertEqual(len(at.exception),0,[x.value for x in at.exception])
    def test_matcher_widgets(self):
        at=self.start();self.clean(at)
        self.assertEqual(at.metric[0].value,'15')
        self.assertEqual(at.metric[1].value,'10')
        at.selectbox(key='policy').set_value('shared_explicit').run();self.clean(at)
        self.assertEqual(at.metric[1].value,'3')
        at.selectbox(key='policy').set_value('strict_single').run();self.clean(at)
        self.assertEqual(at.metric[1].value,'2')
        at.selectbox(key='policy').set_value('distance').run()
        at.slider(key='max_de').set_value(0.).run();self.clean(at)
        self.assertEqual(at.metric[0].value,'0')
        self.assertTrue(any('No candidate' in w.value for w in at.warning))
    def test_hex_widget(self):
        at=self.start();at.radio(key='mode').set_value('Custom HEX').run();self.clean(at)
        at.text_input(key='hex_text').set_value('xyz').run();self.clean(at);self.assertGreater(len(at.error),0)
        at.text_input(key='hex_text').set_value('#382725').run();self.clean(at)
        at.selectbox(key='policy').set_value('shared_explicit').run();self.clean(at)
        self.assertTrue(any('no explicit undertone' in w.value for w in at.warning))
        at.selectbox(key='hex_undertone').set_value('cool').run();self.clean(at)
        self.assertGreater(len(at.metric),0)
    def test_pages(self):
        at=self.start()
        for p in ['Brand Coverage','Recommendation Equity','Methods & Data']:
            at.sidebar.radio(key='page').set_value(p).run();self.clean(at)
        at.sidebar.radio(key='page').set_value('Recommendation Equity').run();self.clean(at)
        at.selectbox(key='audit_policy').set_value('strict_single').run();self.clean(at)
        self.assertEqual(at.metric[0].value,'2,300 / 5,832')
        at.selectbox(key='audit_group').set_value('intersection').run();self.clean(at)
        at.selectbox(key='audit_cut').set_value(2).run();self.clean(at)
        at.sidebar.radio(key='page').set_value('Brand Coverage').run();self.clean(at)
        at.multiselect(key='coverage_brands').set_value([]).run();self.clean(at)
        self.assertTrue(any('Select at least one' in i.value for i in at.info))
if __name__=='__main__':unittest.main(verbosity=2)
