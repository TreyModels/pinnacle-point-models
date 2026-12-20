import importlib.util
from pathlib import Path
import sys
import unittest
import residence_extension as ext
from design import lifetime_mean, calibrated_adult_survival
import math

spec=importlib.util.spec_from_file_location('residence_original',Path(__file__).resolve().parents[1]/'residence'/'model.py')
original=importlib.util.module_from_spec(spec);sys.modules[spec.name]=original;spec.loader.exec_module(original)

class TestResidenceExtension(unittest.TestCase):
    def test_original_baseline(self):
        for seed in (19,20):
            for dwell in (1,10):
                p=dict(seed=seed,years=200,sites=12,away=0,dwell=dwell)
                a=original.run(p);b=ext.run(p);b.pop('extension_metrics')
                self.assertEqual(a,b)
    def test_replay_and_costs(self):
        qj=math.exp(-1/90);q0=math.exp(-1/45)
        qa=calibrated_adult_survival(10,qj,lifetime_mean(0,qj,q0))
        for regime in (0,1,2):
            c=dict(seed=6,years=300,sites=12,away=0,dwell=10,youth_duration=10,
                   youth_survival=qj,adult_survival=qa,provisioning_regime=regime)
            a=ext.run(c);self.assertEqual(a,ext.run(c));m=a['extension_metrics']
            self.assertLessEqual(m['slots_spent'],m['slots_capacity'])
            self.assertLessEqual(m['extra_used'],m['granted'])
            self.assertEqual(m['slots_spent'],0 if regime==0 else m['support_years'])
            self.assertEqual(m['potential_youth_grants'],12*m['support_years'])
    def test_lifelong_adult_control_uses_some_grant(self):
        qj=math.exp(-1/90);q0=math.exp(-1/45)
        qa=calibrated_adult_survival(10,qj,lifetime_mean(0,qj,q0))
        c=dict(seed=6,years=300,sites=12,away=0,dwell=1,strength=0.,youth_duration=10,
               youth_survival=qj,adult_survival=qa,grant_arm=1,adult_grant=3.,lifelong_retry=True)
        self.assertGreater(ext.run(c)['extension_metrics']['extra_used'],0.)

if __name__=='__main__':unittest.main()
