import unittest,numpy as np
from cues import *

class TestCues(unittest.TestCase):
    def test_no_info(self):
        r=infer(4,5,[],1);self.assertAlmostEqual(r['entropy'],np.log2(625));self.assertAlmostEqual(r['expected_rank'],313.)
        self.assertEqual(r['ranks']['bayes'],r['ranks']['uniform'])
    def test_perfect(self):
        r=infer(4,5,[(0,1,1.),(1,1,1.)],1);self.assertEqual(r['support'],25);self.assertAlmostEqual(r['expected_rank'],13.)
        self.assertLessEqual(r['ranks']['bayes'],25);self.assertAlmostEqual(r['entropy'],np.log2(25))
    def test_wrong(self):
        r=infer(4,5,[(0,1,0.)],1);self.assertIsNone(r['ranks']['hard']);self.assertLessEqual(r['ranks']['bayes'],500)
    def test_channel(self):
        for x in range(4):
            self.assertAlmostEqual(sum(likelihood(4,2,.7,np.array(s))[x] for s in itertools.combinations(range(4),2)),1.)
    def test_equal_nominal(self):
        a=infer(4,4,[(0,1,1.),(1,1,1.)],1);b=infer(4,4,[(i,2,1.) for i in range(4)],1)
        self.assertEqual(a['support'],b['support']);self.assertEqual(a['expected_rank'],b['expected_rank'])
    def test_place(self):
        self.assertEqual(infer(4,5,[],1)['ranks'],infer(4,5,[(i,5,1.) for i in range(4)],1)['ranks'])

if __name__=='__main__':unittest.main()
