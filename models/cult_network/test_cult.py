import unittest, numpy as np
import cult

ND = 100
WORK = None

def world(arm='tide', **kw):
    kw.setdefault('n_d', ND); kw.setdefault('Y', 50)
    return cult.World(arm=arm, seed=kw.pop('seed', 3), **kw)

def working_pairs():
    p, f = cult.pair_table(ND)
    return np.where(p - 0.25 >= 0.10)[0]


class TestEnvironment(unittest.TestCase):
    def test_pairs_measured(self):
        p, f = cult.pair_table(ND)
        wp = working_pairs()
        # only new-moon and full-moon pairs with the 8-10 h slot should work (measured from tide.py)
        self.assertEqual(sorted(wp.tolist()), [0 * 6 + 1, 2 * 6 + 1])
        # distractors carry no information: identical to the all-days base rate
        self.assertTrue(np.allclose(p[10 * 6:11 * 6], p[11 * 6:12 * 6]))

    def test_nobody_starts_knowing(self):
        for arm in ('none', 'contact', 'empty', 'tide'):
            w = world(arm)
            self.assertTrue((w.R < 0).all())

    def test_no_search_no_knowledge(self):
        for arm in ('none', 'empty', 'tide'):
            w = world(arm, c_test=0.0, Y=200); w.run()
            self.assertTrue((w.R < 0).all(), arm)
            self.assertFalse(any(w.log['net']))

    def test_food_only_from_rules(self):
        w = world('tide', c_test=0.0, Y=5); w.run()
        exp = 1 - w.p['c_rite'] * w.Rb_band
        self.assertTrue(np.allclose(w.food, exp))


class TestDiscovery(unittest.TestCase):
    def _accept_rate(self, pair, reps=400):
        w = world('none', B=1, N=reps + 10, coast_share=1.0, md=0.0, c_test=0.0, mig=0, visit=0)
        idx = np.where(w.age >= 15)[0][:reps]
        w.age[idx] = 30
        w.Tc[idx] = pair; w.Ty[idx] = 0
        for _ in range(w.p['T_test']):
            w.step()
        return np.mean((w.R[idx] == pair).any(1))

    def test_working_pair_usually_accepted(self):
        self.assertGreater(self._accept_rate(working_pairs()[0]), 0.5)

    def test_distractor_rarely_accepted(self):
        d = 50 * 6 + 1    # distractor sign, best slot (p about 0.23)
        r = self._accept_rate(d)
        self.assertLess(r, 0.25)
        self.assertLess(self._accept_rate(50 * 6 + 4), 0.02)   # dead slot

    def test_story_directs_search(self):
        """Carriers of a story naming a working pair test it; others sample the pool at random."""
        wp = working_pairs()[0]
        res = {}
        for withstory in (False, True):
            w = world('tide', B=1, N=300, coast_share=1.0, md=0.0, mig=0, visit=0, c_test=0.5, n_seed=0)
            w.Rb_band[:] = False
            if withstory: w.S[:, 0] = wp
            w.age[:] = 30
            w.step()
            res[withstory] = np.mean(w.Tc[w.Tc >= 0] == wp)
        self.assertLess(res[False], 0.05); self.assertGreater(res[True], 0.6)


class TestTransmission(unittest.TestCase):
    def _rate(self, story, secret=False, t_init=False, l_init=False, trust=1.0, arm='tide'):
        w = world(arm, B=1, N=2000, coast_share=1.0, secret=secret, n_seed=0)
        wp = working_pairs()[0]
        T = np.arange(0, 1000); L = np.arange(1000, 2000)
        w.R[:] = -1; w.S[:] = -1
        w.R[T, 0] = wp
        if story: w.S[L, 0] = wp
        w.init[T] = t_init; w.init[L] = l_init
        w.transfer(L, T, np.ones(1000), np.full(1000, trust))
        return np.mean(w.R[L, 0] == wp)

    def test_plain_vs_story_unlock(self):
        self.assertAlmostEqual(self._rate(False), cult.DEFAULTS['f_plain'], delta=0.03)
        self.assertAlmostEqual(self._rate(True), cult.DEFAULTS['u_story'], delta=0.05)

    def test_trust_scales(self):
        self.assertAlmostEqual(self._rate(True, trust=0.4), 0.4 * cult.DEFAULTS['u_story'], delta=0.05)

    def test_secret_gate(self):
        self.assertEqual(self._rate(True, secret=True, t_init=True, l_init=False), 0.0)
        self.assertGreater(self._rate(True, secret=True, t_init=False, l_init=False), 0.3)

    def test_story_copies_without_rules(self):
        w = world('tide', B=1, N=200, n_seed=0)
        w.S[:] = -1; T = np.arange(100); L = np.arange(100, 200); w.S[T] = 7
        w.transfer(L, T, np.ones(100), np.full(100, 0.01))
        self.assertGreater(np.mean((w.S[L] != -1).any(1)), 0.3)


class TestHollowAndNull(unittest.TestCase):
    def test_hollow_cult_path(self):
        """Kill every rule holder's knowledge: rite and story remain, the band is logged hollow, and story-
        carriers can rediscover from the story's question."""
        w = world('tide', B=1, N=40, coast_share=1.0, n_seed=1, mig=0, visit=0, c_test=0.0, story_loss=0.0, md=0.0)
        wp = working_pairs()[0]
        w.S[:] = -1; w.S[w.age >= 15, 0] = wp; w.R[:] = -1
        w.step()
        self.assertTrue(w.Rb_band[0]); self.assertTrue(w.log['hollow'][-1][0])
        w.p['c_test'] = 0.5
        for _ in range(12): w.step()
        self.assertTrue(w.log['net'][-1])            # refilled from the story's question
        self.assertFalse(w.log['hollow'][-1][0])

    def test_empty_cult_content_meaningless(self):
        w = world('empty', Y=300); w.run()
        self.assertTrue(((w.S == -1) | (w.S == -2)).all())   # never a pool pair, never composed
        # empty story never unlocks teaching
        wp = working_pairs()[0]
        w2 = world('empty', B=1, N=2000, coast_share=1.0, n_seed=0)
        T = np.arange(1000); L = np.arange(1000, 2000); w2.R[:] = -1; w2.R[T, 0] = wp; w2.S[L] = -2
        w2.transfer(L, T, np.ones(1000), np.ones(1000))
        self.assertAlmostEqual(np.mean(w2.R[L, 0] == wp), cult.DEFAULTS['f_plain'], delta=0.03)

    def test_contact_only_has_no_cult_parts(self):
        sched = dict(R=np.ones((60, 40), bool), M=np.ones((60, 40), bool))
        w = world('contact', replay=sched, Y=60); w.run()
        self.assertTrue((w.S == -1).all())
        self.assertTrue(w.food.max() <= 1 + w.p['sigma'] - w.p['c_rite'] + 1e-9)

    def test_replay_matches_schedule(self):
        w0 = world('tide', Y=80); w0.run(); sch = w0.schedule()
        w1 = world('empty', replay=sch, Y=80); w1.run()
        self.assertTrue((np.array(w1.log['R']) == sch['R']).all())


if __name__ == '__main__':
    unittest.main()
