import hashlib
import json
import math
import sys
import unittest
from pathlib import Path
import components_v3 as a
import residence_v3 as b
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three_way'))
import components_extension as legacy_a
import residence_extension as legacy_b

class TestV3(unittest.TestCase):
    def test_bottlenecks(self):
        self.assertEqual(a.old.graph_metrics(a.old.graph('disjoint'))['bottleneck'],5)
        self.assertEqual(a.old.graph_metrics(a.old.graph('shared'))['bottleneck'],3)
    def test_legacy_baselines(self):
        for graph in ('shared','disjoint'):
            n=a.old.graph(graph)
            before=a.old.simulate(n,19,years=100,pop=25)
            after=legacy_a.simulate(n,19,years=100,pop=25,tau=0)
            for k in ('late','persist','late_all','acquired','abandoned','first_target','empty_years'):
                self.assertEqual(before[k],after[k])
        # Legacy B dispatches to the original residence function itself.
        p=dict(seed=19,years=200,sites=12,away=0,dwell=1)
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'residence'))
        import importlib.util
        spec=importlib.util.spec_from_file_location('residence_legacy_check',Path(__file__).resolve().parents[1]/'residence'/'model.py')
        mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
        x=legacy_b.run(p);x.pop('extension_metrics')
        self.assertEqual(mod.run(p),x)
    def test_exact_retry_and_apprentice_rules(self):
        for mod in (a,b):
            for tau in (0,5,10,15):
                self.assertFalse(mod.eligible_retry(14,15,max(tau,15),tau))
                self.assertTrue(mod.eligible_retry(15,15,max(tau,15),tau))
                self.assertFalse(mod.eligible_retry(15,15,tau-1,tau))
            self.assertFalse(mod.apprentice_eligible(10,10,True,0,True))
            self.assertFalse(mod.apprentice_eligible(10,10,False,10,True))
            self.assertTrue(mod.apprentice_eligible(10,10,False,0,True))
        self.assertEqual(b.fresh_need(.1,100.),.11)
    def test_slots_cohorts_and_replay(self):
        for cost in (0,1,2):
            x=a.simulate(a.old.graph('disjoint'),499,years=500,pop=25,tau=10,regime=cost,arm=2)
            y=b.simulate(499,years=500,pop=25,tau=10,regime=cost,arm=2)
            for z in (x,y):
                self.assertLessEqual(z['max_provider_use'],3)
                self.assertLessEqual(z['slots_spent'],z['slots_capacity'])
                self.assertLessEqual(z['used'],z['granted'])
                self.assertGreater(z['cohort_births'],0)
                self.assertGreater(z['used'],0)
            self.assertEqual(x,a.simulate(a.old.graph('disjoint'),499,years=500,pop=25,tau=10,regime=cost,arm=2))
            self.assertEqual(y,b.simulate(499,years=500,pop=25,tau=10,regime=cost,arm=2))
            sha=lambda r:hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
            self.assertEqual(sha(y),sha(b.simulate(499,years=500,pop=25,tau=10,regime=cost,arm=2)))
    def test_skilled_adults_are_skipped(self):
        for z in (a.simulate(a.old.graph('shared'),13,years=1,pop=25,tau=10,arm=2),
                  b.simulate(13,years=1,pop=25,tau=10,arm=2)):
            self.assertEqual(z['granted'],0.)

if __name__=='__main__':unittest.main()
