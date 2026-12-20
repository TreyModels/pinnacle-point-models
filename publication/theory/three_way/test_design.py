import math
import unittest
from design import lifetime_mean, calibrated_adult_survival, provision, matched_adult_grant


class TestDesignPrimitives(unittest.TestCase):
    def test_lifetimes(self):
        baseline=math.exp(-1/45)
        juvenile=math.exp(-1/90)
        target=lifetime_mean(0,juvenile,baseline)
        for tau in (0,5,10,15):
            adult=calibrated_adult_survival(tau,juvenile,target)
            self.assertAlmostEqual(lifetime_mean(tau,juvenile,adult),target,places=10)
            self.assertLessEqual(adult,juvenile)
        self.assertAlmostEqual(calibrated_adult_survival(0,juvenile,target),baseline)
        self.assertGreater(lifetime_mean(10,juvenile,baseline),target)

    def test_provisioning_conservation_and_cap(self):
        for adults in range(20):
            for skilled in range(adults+1):
                for juvenile in range(20):
                    for regime in ('free','moderate','capped'):
                        supported,spent,remaining=provision(juvenile,adults,skilled,regime)
                        self.assertEqual(spent+remaining,3*skilled)
                        self.assertLessEqual(supported,juvenile)
                        self.assertGreaterEqual(remaining,0)
                        if regime=='capped':self.assertLessEqual(supported,adults//2)

    def test_expected_lifetime_grant_including_early_deaths(self):
        qj=math.exp(-1/90)
        target=lifetime_mean(0,qj,math.exp(-1/45))
        for tau in (0,5,10,15):
            qa=calibrated_adult_survival(tau,qj,target)
            expected_youth=12*sum(qj**a for a in range(tau))
            expected_adult_periods=qj**tau/(1-qa)
            self.assertAlmostEqual(matched_adult_grant(tau,qj,qa,12)*expected_adult_periods,expected_youth)

if __name__=='__main__':unittest.main()
