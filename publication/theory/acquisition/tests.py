import unittest, math
import numpy as np
from model import learner_cdf, lifetime_probability, age_budget, meanfield, simulate, _rank

class Test(unittest.TestCase):
    def test_budget_exact(self):
        self.assertEqual(age_budget(1,10,0,1),21) # 1 day/year; equality does not quit
        self.assertEqual(age_budget(1,60,0,1),4)
    def test_rank(self):
        self.assertEqual(_rank(0,10.,0),1)
        self.assertEqual(_rank(.9999999,10.,0),10)
        self.assertEqual(_rank(.9999999,10.,5),8)
        self.assertEqual(_rank(.2,1.,1),1)
    def test_cdf(self):
        np.testing.assert_allclose(learner_cdf([0,1,2,3],6,3),[0,.5,1,1])
        np.testing.assert_allclose(learner_cdf([0,1,2],2,1,policy='replacement'),[0,.5,.75])
        self.assertAlmostEqual(learner_cdf(1,6,2,policy='multiple'),.8)
    def test_lifetime(self):
        p,t=lifetime_probability(4,2,1,1,10)
        q=math.exp(-.1)
        self.assertAlmostEqual(p,(1+q)/4);self.assertAlmostEqual(t,(1+2*q)/(1+q))
        self.assertEqual(lifetime_probability(1,5,1,1,10)[0],1)
    def test_meanfield(self):
        r=meanfield(20,5,2,1,10,1)
        p=lifetime_probability(20,5,2,1,10)[0]
        self.assertAlmostEqual(r[0],p);self.assertAlmostEqual(r[3],p)
    def test_seed_and_capacity(self):
        c=dict(k=3,V=5,A=12,m=2,f=1,W=5,N=25,L=45,cap=3,years=100,policy='speed')
        self.assertEqual(simulate(c,33),simulate(c,33))
        r=simulate(c|{'cap':0},33)
        self.assertEqual(r['unmet_demand'],r['teaching_demand'])
        self.assertEqual(r,simulate(c|{'cap':0,'m':20},33))
        self.assertLessEqual(r['acquired'],r['births'])
    def test_staged_limit(self):
        c=dict(k=1,V=1,A=1,m=1,f=0,W=5,N=10,L=10,cap=3,years=100,policy='stages',empty=True)
        r=simulate(c,33);self.assertEqual(r['late'],1);self.assertEqual(r['zero_years'],0)
    def test_large_space(self):
        p,t=lifetime_probability(10**12,1000,48,1000,15,'replacement')
        self.assertGreater(p,0);self.assertLess(p,1)
        self.assertTrue(np.isfinite(t))

if __name__=='__main__':unittest.main()
