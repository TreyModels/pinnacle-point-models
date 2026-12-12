"""Unit tests for P17: tide scoring, story transmission, the scrambled null, and each concept test.
Run: python3 -m unittest test_p17   (from models/p17)"""
import unittest
import numpy as np
import p17
from p17 import Sim, pair, MOON, DECOY28, TIDE, NIGHT, FISH, NB, R


def moon_table():
    cal = p17.calendar()
    mb = np.minimum((cal['elong'] / 360 * NB).astype(int), NB - 1)
    return np.array([cal['good'][mb == b].mean() for b in range(NB)])


def implant(sim, i, n, sgn, table, dep=8.0, strength=1000.0, slot=0, result=TIDE):
    sim.age[i, n] = 30
    sim.ps[i, n, slot] = pair(sgn, result)
    sim.A[i, n, slot] = table * strength
    sim.B[i, n, slot] = (1 - table) * strength
    sim.pa[i, n, result] = 100
    sim.pb[i, n, result] = 200
    sim.dep[i, n] = dep


class TestTide(unittest.TestCase):
    def test_moon_drives_good_days(self):
        pg = moon_table()
        cal = p17.calendar()
        self.assertGreater(pg.max(), 0.9)
        self.assertLess(pg.min(), 0.05)
        # two spring windows a month: best bins near new (bin 0-2) and full (bin 8-10)
        top = set(np.argsort(-pg)[:4].tolist())
        self.assertTrue(any(b in top for b in (0, 1, 2)))
        self.assertTrue(any(b in top for b in (8, 9, 10)))
        self.assertTrue(0.2 < cal['good'].mean() < 0.6)

    def test_decoy28_drifts(self):
        sim = Sim(W=1, seed=3, arms=(0,))
        d = np.arange(0, 600)
        ph, _ = sim.phases_days(d)
        rel = (ph[0, :, DECOY28] - ph[0, :, MOON]) % 1.0
        # relative phase advances about 1.5/29.5 per synodic month, covering most of a cycle in 19 months
        drift = np.unwrap(rel * 2 * np.pi) / (2 * np.pi)
        self.assertAlmostEqual((drift[-1] - drift[0]) / (600 / 29.53), 1.53 / 28.0, delta=0.01)

    def test_shore_success_needs_right_hour(self):
        cal = p17.calendar()
        g = np.where(cal['good'])[0][:50]
        self.assertTrue(cal['lowok'][g, 18].mean() > 0.6)       # arrive 9:00 on a good day
        self.assertTrue(cal['lowok'][g, 30].mean() < 0.2)       # arrive 15:00

    def test_night_light_from_moon(self):
        self.assertGreater(p17.moon_light(180), 0.9)
        self.assertEqual(float(p17.moon_light(0)), 0.0)
        self.assertEqual(float(p17.moon_light(300)), 0.0)


class TestStories(unittest.TestCase):
    def setUp(self):
        self.sim = Sim(W=1, seed=5, arms=(0, 1, 2, 3), K=2)
        s = self.sim
        s.age[:] = 30
        s.ps[:] = -1
        s.mem[:] = -1

    def own(self):
        return int(np.where(self.sim.arm == 1)[0][0])

    def test_story_spreads_and_carries_only_pair(self):
        s = self.sim
        i = self.own()
        s.mem[i, 0, 0] = pair(MOON, TIDE)
        for _ in range(24):
            s._stories(np.zeros_like(s.ps, bool))
        holders = (s.mem[i] == pair(MOON, TIDE)).any(1).sum()
        self.assertGreater(holders, 1)
        # a story gives no counts: nobody's tables changed
        self.assertEqual(float(s.A.sum() + s.B.sum()), 0.0)

    def test_no_truth_advantage(self):
        """A true and a false pair, same result and same need: same spread on average."""
        res = {}
        for lab in (pair(MOON, TIDE), pair(7, TIDE)):
            tot = 0
            for seed in range(30):
                s = Sim(W=1, seed=100 + seed, arms=(1,), K=2)
                s.age[:] = 30
                s.ps[:] = -1
                s.mem[:] = -1
                s.mem[0, :3, 0] = lab
                for _ in range(12):
                    s._stories(np.zeros_like(s.ps, bool))
                tot += (s.mem[0] == lab).any(1).sum()
            res[lab] = tot / 30
        a, b = res.values()
        self.assertLess(abs(a - b) / max(a, b), 0.35)

    def test_interest_and_cult(self):
        """Unneeded result: open telling keeps few; cult youths keep all they hear."""
        out = {}
        for cult in (False, True):
            tot = 0
            for seed in range(20):
                s = Sim(W=1, seed=200 + seed, arms=(1,), K=2, cult=cult)
                s.age[:] = 30
                s.age[0, 15:] = 12
                s.ps[:] = -1
                s.mem[:] = -1
                s.need[:, TIDE] = False
                s.mem[0, :15, 0] = pair(MOON, TIDE)
                s._stories(np.zeros_like(s.ps, bool))
                tot += (s.mem[0, 15:] == pair(MOON, TIDE)).any(1).sum()
            out[cult] = tot
        self.assertGreater(out[True], 3 * max(1, out[False]))


class TestScrambledNull(unittest.TestCase):
    def test_yoked_memories_and_permutation(self):
        s = Sim(W=3, seed=9, arms=(0, 1, 2, 3), K=2)
        s.age[:] = 30
        own = np.where(s.arm == 1)[0]
        s.mem[own, :5, 0] = pair(MOON, TIDE)
        s._stories(np.zeros_like(s.ps, bool))
        for w in range(3):
            io = own[w]
            for a in (2, 3):
                ia = np.where((s.arm == a) & (s.world == w))[0][0]
                np.testing.assert_array_equal(s.mem[ia], s.mem[io])
                pm = s.perm[ia]
                self.assertNotEqual(pm[pair(MOON, TIDE)], pair(MOON, TIDE))
                self.assertEqual(sorted(pm.tolist()), list(range(p17.NP)))
                if a == 3:
                    self.assertTrue(np.all(pm % R == np.arange(p17.NP) % R))
        # nothing arm and own arm map identically
        self.assertTrue(np.all(s.perm[s.arm == 1] == np.arange(p17.NP)))

    def test_scrambled_story_points_elsewhere(self):
        s = Sim(W=1, seed=11, arms=(1, 2), K=2, q_story=1.0)
        s.age[:] = 30
        s.ps[:] = -1
        s.mem[:, :, 0] = pair(MOON, TIDE)
        s._fill(np.zeros_like(s.ps, bool))
        io, isc = 0, 1
        self.assertTrue(np.all(s.ps[io, :, 0] == pair(MOON, TIDE)))
        target = s.perm[isc][pair(MOON, TIDE)]
        if s.need[isc, target % R]:
            self.assertTrue(np.all(s.ps[isc, :, 0] == target))
        self.assertFalse(np.any(s.ps[isc, :, 0] == pair(MOON, TIDE)))


class TestConceptTests(unittest.TestCase):
    def setUp(self):
        self.sim = Sim(W=1, seed=21, arms=(0,), K=2)
        s = self.sim
        s.age[:] = 30
        s.ps[:] = -1
        s.t = 1000
        self.pg = moon_table()
        implant(s, 0, 0, MOON, self.pg, dep=8.0)            # oracle moon reader, walk 1 h
        implant(s, 0, 1, DECOY28, self.pg, dep=8.0)         # learned the same table on the close decoy
        self.cr = p17.criteria()

    def test_away(self):
        sc = p17.away_scores(self.sim, np.array([0]))[0]
        self.assertGreaterEqual(sc[0], self.cr['crit_away'])
        self.assertLess(sc[1], self.cr['crit_away'])
        self.assertLess(sc[2], self.cr['crit_away'])       # tracks nothing

    def test_moved(self):
        mv = p17.moved_scores(self.sim, np.array([0]))[0]
        self.assertGreaterEqual(mv[0], self.cr['crit_moved'])
        # with no trials to adjust, the moved camp fails
        mv0 = p17.moved_scores(self.sim, np.array([0]), trials=0)[0]
        self.assertLess(mv0[0], self.cr['crit_moved'])

    def test_swapped(self):
        om, od = p17.swapped_scores(self.sim, np.array([0]))
        self.assertLessEqual(om[0, 0], self.cr['swap_moon_max'])
        self.assertGreaterEqual(od[0, 0], self.cr['swap_decoy_min'])
        self.assertGreater(om[0, 1], self.cr['swap_moon_max'])    # decoy reader ignores the moon

    def test_storm(self):
        st = p17.storm_scores(self.sim, np.array([0]))[0]
        self.assertGreaterEqual(st[0], self.cr['storm_min'])
        s = self.sim
        implant(s, 0, 3, MOON, self.pg, strength=2.0)     # thin evidence
        st = p17.storm_scores(s, np.array([0]))[0]
        self.assertLessEqual(st[3], st[0])

    def test_first_pass_finds_oracle(self):
        fp = p17.first_pass(self.sim, np.array([0]))
        self.assertEqual(fp[0], 0)

    def test_night_away(self):
        s = Sim(W=1, seed=22, arms=(0,), K=2)
        s.age[:] = 30
        s.ps[:] = -1
        s.t = 500
        cal = p17.calendar()
        mb = np.minimum((cal['elong'] / 360 * NB).astype(int), NB - 1)
        gn = p17.moon_light(cal['elong']) >= 0.5
        tab = np.array([gn[mb == b].mean() for b in range(NB)])
        implant(s, 0, 0, MOON, tab, result=NIGHT)
        fp = p17.first_pass(s, np.array([0]), result=NIGHT)
        self.assertEqual(fp[0], 0)


if __name__ == '__main__':
    unittest.main()
