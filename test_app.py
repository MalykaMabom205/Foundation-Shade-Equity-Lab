import unittest, math, json
import numpy as np
import pandas as pd
from pathlib import Path
import app_logic as L
import shade_matcher as E

class MatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        L.verify_data();cls.d=L.load_catalog();cls.audit=L.load_audit()
    def test_catalog(self):
        self.assertEqual(len(self.d),5832);self.assertEqual(self.d.brand_key.nunique(),99)
        self.assertEqual(self.d.line_id.nunique(),250)
        self.assertTrue(self.d.research_shade_id.is_unique)
        self.assertEqual(self.d.lower_lightness.sum(),475)
    def test_default_example(self):
        q=E.query_from_id(self.d,L.DEMO_ID);m,diag=L.search(self.d,q)
        exp=pd.read_csv(L.DATA/'fixed_example_candidates.csv')
        exp=exp[exp.search_variant=='distance_only']
        self.assertEqual(m.research_shade_id.tolist(),exp.research_shade_id.tolist())
        self.assertTrue(np.allclose(m.delta_e00,exp.delta_e00,atol=1e-9))
        self.assertTrue((m.brand_key!=q['brand_key']).all())
        self.assertEqual(m.brand_key.nunique(),len(m));self.assertEqual(diag['rows_after_distance_gate'],15)
        self.assertEqual(diag['candidate_brands_after_gate'],10)
    def test_metric_rank(self):
        q=E.query_from_id(self.d,L.DEMO_ID)
        for metric in L.METRIC_NAMES:
            m,_=L.search(self.d,q,metric=metric)
            self.assertTrue(m[E.METRICS[metric]].is_monotonic_increasing)
            self.assertTrue(m.delta_e00.le(5).all())
    def test_filters(self):
        q=E.query_from_id(self.d,L.DEMO_ID)
        for p,n in [('shared_explicit',3),('strict_single',2)]:
            m,_=L.search(self.d,q,policy=p)
            self.assertEqual(len(m),n)
            self.assertTrue(m.undertone_labels.str.contains('cool').all())
            if p=='strict_single':self.assertTrue(m.undertone_status.eq('single_explicit').all())
        m,_=L.search(self.d,q,max_delta_e00=0.)
        self.assertTrue(m.empty)
        m,_=L.search(self.d,q,target_brand=q['brand_key'])
        self.assertTrue(m.empty)
        m,_=L.search(self.d,q,target_brand='milani')
        self.assertTrue(m.brand_key.eq('milani').all())
    def test_custom(self):
        with self.assertRaises(ValueError):E.query_from_hex('bad')
        q=E.query_from_hex('#382725');m,_=L.search(self.d,q)
        self.assertFalse(m.empty)
        with self.assertRaises(ValueError):L.search(self.d,q,policy='shared_explicit')
        with self.assertRaises(ValueError):L.search(self.d,q,policy='strict_single')
        q=E.query_from_hex('#382725',explicit_undertone='cool')
        m,_=L.search(self.d,q,policy='strict_single')
        self.assertTrue(m.undertone_status.eq('single_explicit').all())
        self.assertTrue(m.undertone_labels.eq('cool').all())
    def test_audit_fixtures(self):
        f=pd.read_csv(L.DATA/'audit_regression_fixtures.csv')
        for r in f.itertuples():
            q=E.query_from_id(self.d,r.query_id)
            p='distance' if r.policy=='unfiltered' else r.policy
            kw=dict(policy=p,max_delta_e00=float(r.cutoff),max_lightness_delta=None if r.policy=='unfiltered' else 10.)
            if not r.applicable:
                with self.assertRaises(ValueError):L.search(self.d,q,**kw)
                continue
            _,dg=L.search(self.d,q,**kw)
            self.assertEqual(dg['rows_after_distance_gate'],r.candidate_rows,(r.query_id,r.policy,r.cutoff))
            self.assertEqual(dg['candidate_brands_after_gate'],r.candidate_brands,(r.query_id,r.policy,r.cutoff))
    def test_group_summaries(self):
        g=L.audit_slice(self.audit['group_policy_summary'],'depth','distance',5).set_index('group')
        self.assertEqual(g.loc['Lower L* (<40)','median_candidate_brands'],41)
        self.assertEqual(g.loc['Other L* (≥40)','median_candidate_brands'],76)
        self.assertEqual(g.n_total.sum(),5832)
        self.assertEqual(L.brand_summary(self.d).shade_rows.sum(),5832)

if __name__=='__main__':unittest.main(verbosity=2)
