import math, unittest
import numpy as np
from model import run, trace_period, trace_control, social_target, ban_expired

class TestResidence(unittest.TestCase):
    def test_trace_limits(self):
        self.assertEqual(trace_period(1,0,0,.2,0.,0.),(0.,0.,0.))
        self.assertEqual(trace_period(1,0,1,0.,0.,0.),(1.,1.,1.))
        a,b,c=trace_period(5,10,1.,.1,0.,0.)
        self.assertAlmostEqual(a,.9**11,places=10)
        self.assertAlmostEqual(b,(a+4*.9)/5,places=10)
        self.assertAlmostEqual(c,.9,places=10)
    def test_recurrence_monte_carlo(self):
        p=np.array(trace_period(3,5,.4,.1,.2,.8,1000))
        q=np.array(trace_control(3,5,.4,.1,.2,.8,10000,60,701))
        self.assertTrue(np.max(abs(p-q))<.025,(p,q))
    def test_reproducible_and_bounds(self):
        c=dict(seed=3,years=400,sites=12,dwell=5,away=0)
        a,b=run(c),run(c)
        self.assertEqual(a,b)
        for k in ['late_fraction','arrival','departure','occupied','mean_trace','restored_fraction']:
            self.assertTrue(-1e-12<=a[k]<=1+1e-12,(k,a[k]))
        self.assertLessEqual(a['max_top'],5)
    def test_portable_control(self):
        c=dict(seed=17,years=1200,portability=1.,away=0)
        a=run(c|dict(sites=1));b=run(c|dict(sites=12,dwell=10))
        for k in ['late_fraction','late_level','acquisitions','max_level','mean_trace','retain']:
            self.assertEqual(a[k],b[k],(k,a[k],b[k]))
    def test_no_information(self):
        c=dict(seed=21,years=800,strength=0.,away=0)
        a=run(c|dict(sites=1));b=run(c|dict(sites=8,dwell=2))
        for k in ['late_fraction','late_level','acquisitions','max_level','retain']:self.assertEqual(a[k],b[k])
    def test_schedule(self):
        c=dict(seed=10,years=600,sites=2,dwell=10,away=20)
        a=run(c,True)['diagnostic']['visits'];b=run(c|{'irregular':True},True)['diagnostic']['visits']
        self.assertEqual(sum(v[2] for v in a if v[0]==0),200)
        self.assertEqual(sum(v[2] for v in b if v[0]==0),200)
        self.assertEqual(sum(v[2] for v in a),600);self.assertEqual(sum(v[2] for v in b),600)
    def test_cap_and_no_renewal(self):
        r=run(dict(seed=1,years=200,k=1,cap=20,nested=True,initial=1,sites=1,rho=0.,away=0))
        self.assertEqual(r['mean_trace'],0.);self.assertLessEqual(r['max_top'],20)
    def test_fractional_renewal_extremes(self):
        c=dict(seed=4,years=2,sites=1,away=0,rho=1.,decay=0.,A=0.)
        full=run(c | dict(renewal_by_fraction=True))
        self.assertEqual(full['late_departure_trace'],run(c)['late_departure_trace'])
        empty=run(c | dict(initial=0,renewal_by_fraction=True))
        automatic=run(c | dict(initial=0,automatic=True,renewal_by_fraction=True))
        self.assertEqual(empty['late_departure_trace'],0.)
        self.assertEqual(automatic['late_departure_trace'],1.)
        with self.assertRaises(ValueError):
            run(c | dict(nested=True,renewal_by_fraction=True))
    def test_social_threshold_and_cooldown(self):
        counts=np.array([10,10,5,3,1,0])
        self.assertEqual(social_target(5,counts,10,.25),3)
        self.assertEqual(social_target(5,counts,10,.5),2)
        self.assertEqual(social_target(2,counts,10,.25),2)
        self.assertFalse(ban_expired(0,100))
        self.assertFalse(ban_expired(16,15))
        self.assertTrue(ban_expired(16,16))
        c=dict(seed=3,years=50,cap=20,nested=True,initial=1,k=1,sites=1,away=0)
        self.assertEqual(run(c|dict(social_threshold=.25,cooldown_years=5)),
                         run(c|dict(social_threshold=.25,cooldown_years=5)))
        with self.assertRaises(ValueError):run(c|dict(social_threshold=.25,target_rule=True))
    def test_renewal_measurement_is_observational(self):
        c=dict(seed=8,years=100,sites=12,away=0,automatic=True,rho=.3)
        observed=run(c|dict(measure_renewal=True)); baseline=run(c)
        opportunities=observed.pop('late_renewal_opportunities')
        propensity=observed.pop('late_renewal_probability_sum')
        observed.pop('late_renewals')
        self.assertGreater(opportunities,0)
        self.assertAlmostEqual(propensity/opportunities,.3)
        self.assertEqual(observed,baseline)

if __name__=='__main__':unittest.main()
