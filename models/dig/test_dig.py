import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import dig as D


def perfect(**kw):
    p = D.mid_params()
    p.update(n_sites=20, layers_med=400, vol_med=50.0, vol_sdlog=0.01, dens_med=50.0, dens_sdlog=0.01, k_min=1,
             date_err=1e-6, date_sys=0.0, frac_dated=1.0, pres_tau=1e9, loss_tau=1e9, occ_on=1e4, occ_off=0.1,
             low_sea_occ=1.0, wash_prob=0.0, drowned_frac=0.0)
    p.update(kw)
    return p


def hist_a(onset, S=20):
    use = np.zeros((S, D.NBIN))
    use[:, D.AGES <= onset] = 1
    return {'ages': D.AGES, 'use': use}


class TestDig(unittest.TestCase):
    def test_no_loss_continuous_no_gaps(self):
        rng = np.random.default_rng(1)
        for _ in range(20):
            onset = rng.uniform(110, 160)
            rec = D.dig(hist_a(onset), perfect(), rng)
            prim, s1, _ = D.classify_gaps(D.gaps(rec))
            self.assertEqual(len(s1), 0)
            od = D.observed_dates(rec)
            # first seen within one layer span of onset (layers time-average ~3 kyr at 40 layers/125 kyr)
            # layers time-average, so a layer straddling onset can date up to half a layer older
            self.assertLess(abs(onset - od['first_seen']), 2.0)

    def test_layers_without_use_never_positive(self):
        rng = np.random.default_rng(2)
        rec = D.dig(hist_a(100), perfect(), rng)
        self.assertTrue(np.all(rec['u'][rec['pos']] > 0))

    def test_zero_density_no_positives(self):
        rng = np.random.default_rng(3)
        rec = D.dig(hist_a(150), perfect(dens_med=1e-12), rng)
        self.assertEqual(rec['pos'].sum(), 0)
        self.assertTrue(np.isnan(D.observed_dates(rec)['first_seen']))

    def test_huge_density_detects_all_used_layers(self):
        rng = np.random.default_rng(4)
        rec = D.dig(hist_a(150), perfect(dens_med=1e6), rng)
        used = rec['u'] > 0.05
        self.assertTrue(np.all(rec['pos'][used]))

    def test_detection_rises_with_volume(self):
        rng = np.random.default_rng(5)
        rates = []
        for v in (0.01, 0.1, 1.0):
            r = [D.dig(hist_a(160), perfect(vol_med=v, dens_med=5, dens_sdlog=0.5, vol_sdlog=0.5), rng)
                 for _ in range(10)]
            rates.append(np.mean(np.concatenate([x['pos'][x['u'] == 1] for x in r])))
        self.assertLess(rates[0], rates[1]); self.assertLess(rates[1], rates[2])
        # Poisson check at 1 m3 * 5/m3 with k_min=1: about 1 - exp(-5) after lognormal spread
        self.assertGreater(rates[2], 0.9)

    def test_k_min_threshold(self):
        rng = np.random.default_rng(6)
        rec = D.dig(hist_a(150), perfect(dens_med=2, vol_med=0.5, k_min=3), rng)
        self.assertTrue(np.all(rec['count'][rec['pos']] >= 3))
        self.assertTrue(np.all(rec['count'][~rec['pos']] < 3))

    def test_dating_error_scale(self):
        rng = np.random.default_rng(7)
        for err in (0.05, 0.2):
            rel = []
            for _ in range(10):
                rec = D.dig(hist_a(160), perfect(date_err=err, layers_med=5), rng)
                rel.append((rec['obs_age'] - rec['true_age']) / rec['true_age'])
            sd = np.std(np.concatenate(rel))
            # sorting within site and the window cut shrink spread a little
            self.assertGreater(sd, 0.5 * err); self.assertLess(sd, 1.3 * err)

    def test_stratigraphic_order(self):
        rng = np.random.default_rng(8)
        rec = D.dig(hist_a(150), perfect(date_err=0.2, frac_dated=0.3), rng)
        for s in np.unique(rec['site']):
            o = rec['obs_age'][rec['site'] == s]
            self.assertTrue(np.all(np.diff(o) <= 0))

    def test_seed_determinism(self):
        p = D.draw_params(np.random.default_rng(0))
        a = D.run_one('b', p, np.random.default_rng(42))
        b = D.run_one('b', p, np.random.default_rng(42))
        self.assertEqual(a, b) if not any(isinstance(v, float) and np.isnan(v) for v in a.values()) else \
            self.assertEqual(str(a), str(b))

    def test_true_flicker_truth(self):
        rng = np.random.default_rng(9)
        for _ in range(20):
            h = D.make_history('c', 20, rng)
            t = D.truth(h)
            if any(abs(g[0] - g[1] - 5) < 0.15 for g in h['gaps']):
                continue                      # bin-edge case
            n5 = sum(1 for g in h['gaps'] if g[0] - g[1] >= 5)
            self.assertEqual(t['n_gaps'], n5)
            self.assertTrue(len(h['gaps']) >= 1)

    def test_patchy_never_lost(self):
        rng = np.random.default_rng(10)
        h = D.make_history('b', 20, rng)
        oi = np.argmax(h['use'].max(0) > 0)
        self.assertTrue(np.all(h['use'][:, oi:].max(0) > 0))
        self.assertEqual(D.truth(h)['n_gaps'], 0)

    def test_perfect_dig_sees_true_flicker(self):
        rng = np.random.default_rng(11)
        n_ok = 0
        for _ in range(10):
            h = D.make_history('c', 20, rng)
            if h['base'] != 'a':
                continue
            rec = D.dig(h, perfect(layers_med=400), rng)
            prim = D.classify_gaps(D.gaps(rec))[0]
            n5 = sum(1 for g in h['gaps'] if g[0] - g[1] >= 7)
            self.assertGreaterEqual(len(prim), n5)
            n_ok += 1
        self.assertGreater(n_ok, 0)


if __name__ == '__main__':
    unittest.main()
