import math, unittest
import numpy as np
from model import run, trace_period, trace_control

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

if __name__=='__main__':unittest.main()
