import unittest,numpy as np
from model import graph,graph_metrics,simulate,arrays,missing_steps

class TestComponents(unittest.TestCase):
    def test_paths(self):
        self.assertEqual(graph_metrics(graph('none'))['bottleneck'],5)
        self.assertEqual(graph_metrics(graph('shared'))['bottleneck'],3)
        self.assertEqual(graph_metrics(graph('disjoint'))['bottleneck'],5)
        self.assertEqual(graph_metrics(graph('inaccessible'))['bottleneck'],5)
        self.assertEqual(graph_metrics(graph('none',0.,'all',True))['bottleneck'],2)
    def test_missing(self):
        net=graph('shared');base,req,_,*_=arrays(net);target=net['target']
        self.assertEqual(missing_steps(0,target,base,req),5)
        self.assertEqual(missing_steps(1,target,base,req),3)
    def test_reproduce(self):
        n=graph('shared');a=simulate(n,22,years=100);b=simulate(n,22,years=100)
        self.assertEqual(a,b)
        self.assertTrue(0<=a['late']<=1)
        self.assertTrue(all(x>=0 for x in a['abandoned']))
    def test_eligibility_budget(self):
        n=graph('none',0.,'all',True)
        self.assertEqual(n['pay'][0],0);self.assertEqual(n['budgets'][0],100);self.assertTrue(n['eligible'][0])
        a=graph('none',0.,'positive');self.assertFalse(a['eligible'][0])
    def test_orthogonal_reward(self):
        # No direct eligibility and one product means standalone pay cannot affect decisions.
        self.assertEqual(simulate(graph('none',0.,'none'),7),simulate(graph('none',10.,'none'),7))
    def test_pay_matched(self):
        a,b=graph('shared'),graph('disjoint')
        self.assertEqual(sum(a['pay']),sum(b['pay']))
        self.assertEqual(graph_metrics(a)['nominal'],graph_metrics(b)['nominal'])

if __name__=='__main__': unittest.main()
