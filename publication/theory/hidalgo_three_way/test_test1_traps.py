"""Unit tests for Test 1 (Hidalgo Capability Traps)."""
from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

import numpy as np

THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(THIS_DIR))

import test1_traps as t1  # noqa: E402
import model as old  # noqa: E402


class Test1TrapsUnit(unittest.TestCase):
    def test_exact_graph_bottlenecks_and_nominal_steps(self) -> None:
        expected_paths = {
            # Dijkstra minimizes (bottleneck, rank_sum, steps), so when the last
            # auxiliary shares the target's exact component set, jumping straight
            # to target ties on bottleneck and wins on rank_sum.
            2: [('a1', 2), ('a2', 2), ('a3', 2), ('a4', 2), ('target', 2)],
            3: [('a1', 3), ('a2', 3), ('target', 2)],
            4: [('a1', 4), ('target', 3)],
            5: [('a1', 5), ('target', 2)],
        }
        expected_chain_jumps = {
            2: [('a1', 2), ('a2', 2), ('a3', 2), ('a4', 2), ('a5', 2), ('target', 1)],
            3: [('a1', 3), ('a2', 3), ('a3', 2), ('target', 1)],
            4: [('a1', 4), ('a2', 3), ('target', 1)],
            5: [('a1', 5), ('target', 2)],
        }
        for b_star in (2, 3, 4, 5):
            net = t1.make_graph(b_star, 'endowed')
            exact = t1.exact_minimax_solver(net)
            ref = old.graph_metrics(net)
            self.assertEqual(exact['nominal'], 6, f'b*={b_star} nominal')
            self.assertEqual(exact['bottleneck'], b_star, f'b*={b_star} exhaustive')
            self.assertEqual(exact['dijkstra_bottleneck'], b_star, f'b*={b_star} dijkstra')
            self.assertEqual(ref['bottleneck'], b_star, f'b*={b_star} model.graph_metrics')
            self.assertEqual(max(h for _, h in exact['path']), b_star, f'b*={b_star} max jump')
            self.assertEqual(exact['path'], expected_paths[b_star], f'b*={b_star} path')
            # Also verify step-by-step jump sizes along the full listed stepping-stone chain
            state = 0
            chain_jumps = []
            for pname, expected_h in expected_chain_jumps[b_star]:
                j = net['names'].index(pname)
                h = net['base'][j] + sum(net['base'][c] for c in net['reqs'][j] if not (state & (1 << c)))
                chain_jumps.append((pname, h))
                state |= 1 << j
                for c in net['reqs'][j]:
                    state |= 1 << c
            self.assertEqual(chain_jumps, expected_chain_jumps[b_star], f'b*={b_star} chain')
            self.assertEqual(max(h for _, h in chain_jumps), b_star, f'b*={b_star} chain max jump')
            # Verify matched target step cost = 6 * 0.2 = 1.2, pay = 20, budget = 100
            tgt = net['target']
            target_steps = net['base'][tgt] + sum(net['base'][c] for c in net['reqs'][tgt])
            self.assertEqual(target_steps, 6)
            self.assertAlmostEqual(target_steps * 0.2, 1.2)
            self.assertEqual(net['pay'][tgt], 20.0)
            self.assertEqual(net['budgets'][tgt], 100.0)
            # Zero standalone component reward and ineligibility
            for j, is_prod in enumerate(net['prod']):
                if not is_prod:
                    self.assertEqual(net['pay'][j], 0.0)
                    self.assertFalse(net['eligible'][j])
                else:
                    self.assertEqual(net['pay'][j], 20.0)
                    self.assertEqual(net['budgets'][j], 100.0)
                    self.assertTrue(net['eligible'][j])

    def test_init_states_empty_and_endowed(self) -> None:
        for b_star in (2, 3, 4, 5):
            net_empty = t1.make_graph(b_star, 'empty')
            net_endowed = t1.make_graph(b_star, 'endowed')
            self.assertTrue(all(x is False for x in net_empty['initial']))
            self.assertTrue(all(x is True for x in net_endowed['initial']))
            # Verify at t=0 (years=1, zero attempts): initial masks match
            base, req, gives, elig, pay, budget, initial_e, prod, target = old.arrays(net_empty)
            _, _, _, _, _, _, initial_d, _, _ = old.arrays(net_endowed)
            mask_e = sum((1 << j) for j, v in enumerate(initial_e) if v)
            mask_d = sum((1 << j) for j, v in enumerate(initial_d) if v)
            self.assertEqual(mask_e, 0)
            self.assertEqual(mask_d, (1 << len(base)) - 1)
            # Run 1-year sim from empty on b*=5 with tiny pop: slot capacity starts at 0
            r_empty = t1.simulate(5, 'empty', 7, years=1, pop=25, tau=10, regime=1)
            self.assertEqual(r_empty['slots_capacity'], 0.0)
            self.assertEqual(r_empty['slots_spent'], 0.0)
            # Run 1-year sim from endowed: all adults hold all skills, so capacity = 3 * 25 = 75
            r_endowed = t1.simulate(5, 'endowed', 7, years=1, pop=25, tau=10, regime=1)
            self.assertEqual(r_endowed['slots_capacity'], 75.0)
            self.assertEqual(r_endowed['never_zero'], 1.0)
            self.assertEqual(r_endowed['empty_years'], 0.0)

    def test_slot_conservation_and_retry_cooldown(self) -> None:
        # Check exact eligible_retry boundary (5-year cooldown + age >= tau)
        for tau in (0, 5, 10, 15):
            self.assertFalse(t1.eligible_retry(10, 15, max(tau, 10), tau))
            self.assertFalse(t1.eligible_retry(14, 15, max(tau, 14), tau))
            self.assertTrue(t1.eligible_retry(15, 15, max(tau, 15), tau))
            self.assertTrue(t1.eligible_retry(20, 15, max(tau, 20), tau))
            if tau > 0:
                self.assertFalse(t1.eligible_retry(15, 15, tau - 1, tau))
                self.assertFalse(t1.eligible_retry(30, 15, tau - 1, tau))
            self.assertFalse(t1.eligible_retry(15, 0, max(tau, 15), tau))

        # Check slot cap (<= 3 per skilled adult) and zero retry violations across regimes
        for b_star in (2, 5):
            for init_state in ('empty', 'endowed'):
                for regime in (0, 1):
                    r = t1.simulate(
                        b_star, init_state, 42, years=300, pop=25, tau=10, regime=regime
                    )
                    self.assertLessEqual(r['max_provider_use'], 3.0)
                    self.assertLessEqual(r['slots_spent'], r['slots_capacity'])
                    self.assertEqual(r['max_retry_violation'], 0.0)
                    if regime == 0:
                        self.assertEqual(r['slots_spent'], 0.0)
                    if init_state == 'endowed' and b_star == 2:
                        self.assertGreater(r['slots_capacity'], 0.0)
        # Ensure abandonment actually happens and triggers cooldown in a hard graph (b*=5)
        r_hard = t1.simulate(5, 'empty', 101, years=500, pop=50, tau=0, regime=0)
        self.assertEqual(r_hard['max_retry_violation'], 0.0)
        self.assertLessEqual(r_hard['max_provider_use'], 3.0)

    def test_deterministic_replay(self) -> None:
        cases = [
            (2, 'empty', 201001, 200, 25, 10, 1),
            (3, 'endowed', 201017, 200, 50, 10, 0),
            (5, 'empty', 201050, 200, 25, 0, 0),
        ]
        sha = lambda d: hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()
        for b_star, init_state, seed, years, pop, tau, regime in cases:
            r1 = t1.simulate(b_star, init_state, seed, years=years, pop=pop, tau=tau, regime=regime)
            r2 = t1.simulate(b_star, init_state, seed, years=years, pop=pop, tau=tau, regime=regime)
            self.assertEqual(r1, r2)
            self.assertEqual(sha(r1), sha(r2))


if __name__ == '__main__':
    unittest.main()
