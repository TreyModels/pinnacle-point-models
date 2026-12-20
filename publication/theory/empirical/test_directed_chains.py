"""Unit tests for directed Paleolithic operational-chain b* solver."""
import unittest
from directed_chains import (
    PHASES, TARGETS, STEPPING_STONES, to_mask, get_pool,
    missing_weight, bottleneck_monotone, bottleneck_dijkstra
)


class TestDirectedChains(unittest.TestCase):
    def test_exact_solver_agreement_across_all_regimes_and_random_weights(self):
        import random
        rng = random.Random(42)
        for _ in range(10):
            weights = [rng.randint(1, 3) for _ in PHASES]
            for tid, _, _, _, req, _ in TARGETS:
                tmask = to_mask(req)
                for regime in ("disjoint", "lithic_fire_only", "full_hidalgo"):
                    pool = get_pool(regime)
                    b1 = bottleneck_monotone(tmask, pool, weights)
                    b2 = bottleneck_dijkstra(tmask, pool, weights)
                    self.assertEqual(b1, b2, f"Mismatch for {tid} {regime}")

    def test_disjoint_equals_nominal(self):
        w = [1] * len(PHASES)
        for tid, _, _, _, req, _ in TARGETS:
            tmask = to_mask(req)
            self.assertEqual(bottleneck_monotone(tmask, [], w), len(req))

    def test_monotonicity_across_scaffolding_regimes(self):
        w = [1] * len(PHASES)
        for tid, _, _, _, req, _ in TARGETS:
            tmask = to_mask(req)
            b_dis = bottleneck_monotone(tmask, get_pool("disjoint"), w)
            b_lit = bottleneck_monotone(tmask, get_pool("lithic_fire_only"), w)
            b_ful = bottleneck_monotone(tmask, get_pool("full_hidalgo"), w)
            self.assertGreaterEqual(b_dis, b_lit)
            self.assertGreaterEqual(b_lit, b_ful)


if __name__ == "__main__":
    unittest.main()
