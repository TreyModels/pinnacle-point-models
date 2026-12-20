import unittest
import components_extension as ext


class TestComponentExtension(unittest.TestCase):
    def test_graph_bottlenecks(self):
        self.assertEqual(ext.components.graph_metrics(ext.components.graph('disjoint'))['bottleneck'],5)
        self.assertEqual(ext.components.graph_metrics(ext.components.graph('shared'))['bottleneck'],3)
    def test_original_baseline(self):
        for variant in ('shared','disjoint'):
            net=ext.components.graph(variant)
            for seed in (19,20):
                orig=ext.components.simulate(net,seed,years=100,pop=25)
                new=ext.simulate(net,seed,years=100,pop=25,tau=0)
                for key in ('late','persist','late_all','acquired','abandoned','first_target','empty_years'):
                    self.assertEqual(orig[key],new[key],(variant,seed,key))
    def test_replay_and_provisioning(self):
        net=ext.components.graph('shared')
        for regime in (0,1,2):
            a=ext.simulate(net,91,years=250,pop=25,tau=10,regime=regime)
            self.assertEqual(a,ext.simulate(net,91,years=250,pop=25,tau=10,regime=regime))
            self.assertLessEqual(a['slots_spent'],a['slots_capacity'])
            self.assertLessEqual(a['extra_used'],a['granted'])
            self.assertAlmostEqual(a['potential_youth_grants'],12*a['support_years'])
            self.assertEqual(a['slots_spent'],0 if regime==0 else a['support_years'])
    def test_lifelong_adult_control_uses_some_grant(self):
        net=ext.components.graph('disjoint')
        a=ext.simulate(net,91,years=300,pop=25,tau=10,arm='adult',adult_grant=3.,lifelong_retry=True)
        self.assertGreater(a['extra_used'],0.)

if __name__=='__main__':unittest.main()
