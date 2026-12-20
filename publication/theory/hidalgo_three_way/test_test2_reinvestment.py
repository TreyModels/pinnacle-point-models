"""Unit tests for Test 2: Endogenous Surplus Reinvestment."""
from __future__ import annotations

import hashlib
import heapq
import json
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test2_reinvestment as t2  # noqa: E402


def exhaustive_minimax_bottleneck(net):
    """Independent exhaustive Dijkstra solver for minimum bottleneck b*."""
    base = net['base']
    reqs = net['reqs']
    elig = net['eligible']
    target = net['target']
    n = len(base)
    gives = []
    for j in range(n):
        g = 1 << j
        for c in reqs[j]:
            g |= 1 << c
        gives.append(g)

    best = {0: 0}
    pq = [(0, 0)]
    while pq:
        bn, state = heapq.heappop(pq)
        if best[state] != bn:
            continue
        if state & (1 << target):
            return bn
        for j in range(n):
            if not elig[j] or (state & (1 << j)):
                continue
            h = base[j] + sum(base[c] for c in reqs[j] if not (state & (1 << c)))
            ns = state | gives[j]
            nb = max(bn, h)
            if ns not in best or nb < best[ns]:
                best[ns] = nb
                heapq.heappush(pq, (nb, ns))
    raise AssertionError('target unreachable')


class TestTest2Reinvestment(unittest.TestCase):
    def test_exact_bottlenecks(self):
        expected = {'shared': 3, 'mid': 4, 'disjoint': 5}
        for name, b_exp in expected.items():
            net = t2.build_graph(name)
            self.assertEqual(t2.exact_bottleneck(net), b_exp)
            self.assertEqual(exhaustive_minimax_bottleneck(net), b_exp)
            # Every graph has 4 products (1 target + 3 aux), pay=20, budget=100, target=5 steps.
            prods = [j for j, p in enumerate(net['prod']) if p]
            self.assertEqual(len(prods), 4)
            self.assertEqual(sum(net['base'][j] for j in [net['target']] + net['reqs'][net['target']]), 5)
            for j in prods:
                self.assertEqual(net['pay'][j], 20.0)
                self.assertEqual(net['budgets'][j], 100.0)

    def test_mid_step_multiset_matches(self):
        multisets = {}
        for name in ('disjoint', 'mid', 'shared'):
            net = t2.build_graph(name)
            aux_steps = sorted(
                net['base'][j] + sum(net['base'][c] for c in net['reqs'][j])
                for j, p in enumerate(net['prod']) if p and j != net['target']
            )
            multisets[name] = aux_steps
        self.assertEqual(multisets['shared'], [3, 4, 5])
        self.assertEqual(multisets['disjoint'], [3, 4, 5])
        self.assertEqual(multisets['mid'], [3, 4, 5])

    def test_zero_surplus_implies_zero_support_and_cap_enforced(self):
        # Empty world with prohibitive c_youth (cannot fund a youth until massive surplus exists):
        # Run 10 years starting empty with c_youth=10000 -> band_surplus <= 4*20*25=2000 < 10000 always.
        r = t2.simulate('disjoint', 77, years=30, pop=25, tau=10, c_youth=10000.0,
                        bonus=1, init_state='empty')
        self.assertGreater(r['juvenile_years'], 0)
        self.assertEqual(r['supported_total'], 0.0)
        self.assertEqual(r['support_rate'], 0.0)
        self.assertEqual(r['max_support_excess'], 0.0)

        # Also directly test zero-surplus year-by-year via core with tiny pop and huge c_youth.
        net = t2.build_graph('shared')
        u = np.random.default_rng([123, 935]).random((10, 20))
        # Use c_youth=10000.0, empty start -> zero surplus at start of year 0..9 unless someone acquires solo.
        out = t2.core(
            *t2.old.arrays(net), u, 123, 10, math.exp(-1.0 / 90.0), 0.97,
            10000.0, 1.0, False,
        )
        # out[11] = supported_total, out[13] = juvenile_years, out[25] = max_support_excess
        self.assertEqual(out[11], 0.0)
        self.assertEqual(out[25], 0.0)

        # Test tight c_youth where cap binds: check core's internal assertions pass and support < 1.
        for scaffold in ('disjoint', 'mid', 'shared'):
            for cy in (10.0, 30.0, 60.0):
                res = t2.simulate(scaffold, 42, years=200, pop=25, tau=10, c_youth=cy,
                                  bonus=1, init_state='empty')
                self.assertEqual(res['max_support_excess'], 0.0)
                self.assertLessEqual(res['max_provider_use'], 3.0)
                self.assertGreaterEqual(res['support_rate'], 0.0)
                self.assertLessEqual(res['support_rate'], 1.0)

    def test_exact_single_year_support_bound(self):
        # Endowed N=10, bonus=1: each adult holds 4 products * 20 = 80 surplus.
        # Total initial surplus = 800. With c_youth=300, year 0 max supported = floor(800/300) = 2.
        # Year 0 has all adults (age=tau=10), so 0 youths; test year-by-year bound using
        # empty start + 0 adults able to acquire before death? Check core assertions on real run
        # with c_youth=300 and endowed start.
        r = t2.simulate('shared', 55, years=100, pop=10, tau=10, c_youth=300.0,
                        bonus=1, init_state='endowed')
        self.assertEqual(r['max_support_excess'], 0.0)
        # Verify average support rate is strictly between 0 and 1 (cap binds meaningfully).
        self.assertGreater(r['juvenile_years'], 0.0)
        self.assertLess(r['support_rate'], 1.0)

        # Also test that core asserts ns <= floor(band_surplus / c_youth) directly on a
        # synthetic 2-year trajectory where all 5 agents die at y=0 (zero surplus at y=1).
        net = t2.build_graph('shared')
        # u[0, :] = 0.0 kills every agent at end of y=0 so at y=1 all are age 0 (0 adults, 0 surplus).
        u = np.zeros((2, 5))
        out = t2.core(
            *t2.old.arrays(net), u, 99, 10, 1.0, 0.0,
            1.0, 1.0, True,  # c_youth=1.0 > 0, endowed at y=0
        )
        # At y=1: 5 juveniles, 0 adults, band_surplus=0 -> 0 supported, 5 denied!
        self.assertEqual(out[11], 0.0)   # supported_total == 0
        self.assertEqual(out[12], 5.0)   # denied_total == 5
        self.assertEqual(out[13], 5.0)   # juvenile_years == 5
        self.assertEqual(out[5], 0.0)    # support_rate == 0.0

        # Same synthetic 2-year trajectory with c_youth=0.0 (free regime) -> ALL 5 juveniles funded!
        out_free = t2.core(
            *t2.old.arrays(net), u, 99, 10, 1.0, 0.0,
            0.0, 1.0, True,  # c_youth=0.0, endowed at y=0
        )
        self.assertEqual(out_free[11], 5.0)  # supported_total == 5
        self.assertEqual(out_free[12], 0.0)  # denied_total == 0
        self.assertEqual(out_free[5], 1.0)   # support_rate == 1.0

    def test_free_regime_funds_all_youths_even_when_empty(self):
        r = t2.simulate('disjoint', 101, years=100, pop=25, tau=10, c_youth=0.0,
                        bonus=1, init_state='empty')
        self.assertGreater(r['juvenile_years'], 0.0)
        self.assertEqual(r['denied_total'], 0.0)
        self.assertEqual(r['support_rate'], 1.0)

    def test_tau_zero_has_no_juveniles(self):
        r = t2.simulate('shared', 101, years=50, pop=25, tau=0, c_youth=0.0,
                        bonus=1, init_state='endowed')
        self.assertEqual(r['juvenile_years'], 0.0)
        self.assertTrue(math.isnan(r['support_rate']))

    def test_bonus_multiplies_surplus_without_changing_zero_target_surplus(self):
        # Endowed at y=0, kill nobody at y=0 (u=1.0), 1 year:
        # Each adult holds 3 aux (60) + 1 target (20*bonus).
        net = t2.build_graph('shared')
        u = np.ones((1, 10))
        out1 = t2.core(*t2.old.arrays(net), u, 7, 10, 1.0, 1.0, 30.0, 1.0, True)
        out3 = t2.core(*t2.old.arrays(net), u, 7, 10, 1.0, 1.0, 30.0, 3.0, True)
        self.assertAlmostEqual(out1[7], 80.0)   # mean_surplus_per_adult = 60 + 20*1
        self.assertAlmostEqual(out3[7], 120.0)  # mean_surplus_per_adult = 60 + 20*3

        # Empty at y=0, 1 year: surplus is 0 for both bonus=1 and bonus=3.
        e1 = t2.core(*t2.old.arrays(net), u, 7, 10, 1.0, 1.0, 30.0, 1.0, False)
        e3 = t2.core(*t2.old.arrays(net), u, 7, 10, 1.0, 1.0, 30.0, 3.0, False)
        self.assertEqual(e1[7], 0.0)
        self.assertEqual(e3[7], 0.0)

    def test_deterministic_replay(self):
        for scaffold, init_state, bonus, cy in (
            ('disjoint', 'empty', 1, 30.0),
            ('mid', 'endowed', 3, 60.0),
            ('shared', 'endowed', 1, 10.0),
            ('shared', 'empty', 3, 0.0),
        ):
            r1 = t2.simulate(scaffold, 202007, years=300, pop=25, tau=10,
                             c_youth=cy, bonus=bonus, init_state=init_state)
            r2 = t2.simulate(scaffold, 202007, years=300, pop=25, tau=10,
                             c_youth=cy, bonus=bonus, init_state=init_state)
            h1 = hashlib.sha256(json.dumps(r1, sort_keys=True).encode()).hexdigest()
            h2 = hashlib.sha256(json.dumps(r2, sort_keys=True).encode()).hexdigest()
            self.assertEqual(h1, h2)
            self.assertEqual(r1, r2)

    def test_grid_size(self):
        grid = list(t2.make_grid())
        self.assertEqual(len(grid), 120)
        self.assertEqual(len(t2.SEEDS), 50)
        self.assertEqual(len(grid) * len(t2.SEEDS), 6000)


if __name__ == '__main__':
    unittest.main()
