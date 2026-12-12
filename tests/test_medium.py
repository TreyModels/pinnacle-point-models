import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'models', 'prophet'))
import medium_tide as mt

T = mt.build(0.5, 3.0)

class TideRule(unittest.TestCase):
    def test_target_beats_wrong_moon(self):
        bad = T.qstar.copy(); bad[0] += 7
        g = [mt.score(T, np.array([T.qstar, bad]), y, np.zeros((2, 365))) for y in range(9)]
        g = np.mean(g, 0); self.assertGreater(g[0], 0.0); self.assertGreater(g[0], g[1])
    def test_nothing_beats_perfect(self):
        rng = np.random.default_rng(0)
        Q = np.column_stack([rng.uniform(0, 14.7, 200), rng.uniform(0, 7, 200), rng.uniform(4, 16, 200), rng.uniform(0, 2, 200), rng.uniform(-2, 2, 200)])
        for y in range(9):
            self.assertLessEqual(mt.score(T, Q, y, np.zeros((200, 365))).max(), T.perfect[y].mean() + 1e-9)
    def test_noise_hurts(self):
        rng = np.random.default_rng(1); Q = np.repeat(T.qstar[None], 200, 0)
        clean = np.mean([mt.score(T, Q[:1], y, np.zeros((1, 365)))[0] for y in range(9)])
        noisy = np.mean([mt.score(T, Q, y, rng.normal(0, 3, (200, 365))).mean() for y in range(9)])
        self.assertLess(noisy, clean)
    def test_matches_plain_loop(self):
        rng = np.random.default_rng(2)
        for _ in range(3):
            q = np.array([rng.uniform(0, 5), rng.uniform(2, 6), rng.uniform(6, 11), rng.uniform(0, 1.2), rng.uniform(-1, 1)]); tot = 0
            for i in range(365):
                x = (T.phase[4, i] - q[0] + 7.3826) % 14.7653 - 7.3826
                if abs(x) <= q[1] + q[4] * np.cos(4 * np.pi * (T.doy[4, i] - 80) / 365.25):
                    j = int(np.clip(round((q[2] + q[3] * x - mt.LT[0]) / 0.5), 0, len(mt.LT) - 1)); tot += T.V[4, i, j]
            self.assertAlmostEqual(mt.score(T, q[None], 4, np.zeros((1, 365)))[0], tot / 365, places=6)
    def test_no_paying_calendar_is_finite(self):
        t = mt.build(1.0, 1.5); self.assertTrue(np.isfinite(t.best).all()); self.assertTrue(np.isfinite(t.qstar).all())

import medium as md

class Media(unittest.TestCase):
    V = np.array([1.2, 2.9, 8.3, 0.55, 1.1])
    def test_ceiling_exact(self):
        np.testing.assert_array_equal(md.transmit(self.V, 4, md.GRAINS['4'], 0.05, np.random.default_rng(0)), self.V)
    def test_talk_is_rounded(self):
        r = md.transmit(self.V, 1, md.GRAINS['1'], 0.0, np.random.default_rng(0)) / md.GRAINS['1']
        np.testing.assert_allclose(r, np.rint(r))
    def test_counting_within_half_grain(self):
        e = np.abs(md.transmit(self.V, 2, md.GRAINS['2'], 0.0, np.random.default_rng(0)) - self.V)
        self.assertTrue((e <= md.GRAINS['2'] / 2 + 1e-9).all())
    def test_bits_rise(self):
        b = [md.bits(r, 0.05) for r in ('0', '1', '2', '3', '4')]
        self.assertEqual(b[0], 0.0); self.assertTrue(all(x < y for x, y in zip(b, b[1:])))
    def test_use_sd(self):
        self.assertEqual(md.use_sd('1', 1.0, 0.05), 1.0); self.assertLess(md.use_sd('2', 1.0, 0.05), 1.0)

class Society(unittest.TestCase):
    def test_same_seed_same_result(self):
        self.assertEqual(md.run('3', 1.0, 3.0, seed=4, Y=150), md.run('3', 1.0, 3.0, seed=4, Y=150))
    def test_no_paying_calendar(self):
        o = md.run('4', 1.0, 1.5, seed=1, Y=150); self.assertFalse(o['needed']); self.assertEqual(o['forecaster'], 0.0)
    def test_floor_passes_no_numbers(self):
        o = md.run('0', 1.0, 4.5, seed=1, Y=200); self.assertEqual(o['lessons'], 0); self.assertEqual(o['reads'], 0)
    def test_small_bands_refound_without_marks(self):
        o = md.run('3', 1.0, 3.0, seed=2, Y=300, K0=6, B=6); self.assertGreater(o['refounds'], 0); self.assertTrue(o['refound_marks_blank'])
    def test_unreadable_when_no_reader(self):
        o = md.run('3', 1.0, 4.5, seed=2, Y=200, nobody_reads=True); self.assertEqual(o['reads'], 0)
    def test_ceiling_not_below_floor(self):
        m = lambda r: np.mean([md.run(r, 1.0, 4.5, seed=s, Y=600)['share'] for s in range(3)])
        self.assertGreaterEqual(m('4'), m('0'))
    def test_herd_runs(self):
        o = md.run('2', 1.0, 4.5, skill='herd', tol=0.3, seed=1, Y=200); self.assertTrue(0 <= o['share'] <= 1)

if __name__ == '__main__': unittest.main()
