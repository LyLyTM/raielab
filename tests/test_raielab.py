import sys
import unittest
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from raielab import (
    boundary_escape,
    capability_census,
    common_mode_failure,
    covered_scenarios,
    defense_census,
    defense_removal_cost,
    delimiter_guess,
    ipc_exposure,
    min_covers,
    objective_census,
    pareto_cost_coverage,
    raie_enabling,
    shadow_log_hit,
    tenant_collision,
    toctou_success,
    unique_blockers,
)


class TestDefenseCensus(unittest.TestCase):
    def test_full_covers(self):
        _, full_by_size = defense_census()
        self.assertEqual(sum(full_by_size.values()), 14)
        self.assertEqual(full_by_size[4], 3)
        self.assertNotIn(3, full_by_size)

    def test_min_covers(self):
        mins = min_covers()
        self.assertEqual(len(mins), 3)
        self.assertTrue(all(len(m) == 4 for m in mins))
        # Ba defense hep la bat buoc trong moi min cover.
        for d in (3, 5, 6):
            self.assertTrue(all(d in m for m in mins))
        # Delimiters khong nam trong min cover nao.
        self.assertTrue(all(1 not in m for m in mins))

    def test_unique_blockers(self):
        ub = unique_blockers()
        self.assertEqual(ub[4], (5,))
        self.assertEqual(ub[5], (6,))
        self.assertEqual(ub[6], (3,))

    def test_single_defense_best(self):
        best = max(len(covered_scenarios([d])) for d in range(7))
        self.assertEqual(best, 3)

    def test_pareto(self):
        frontier = pareto_cost_coverage()
        pairs = [(c, b) for c, b, _ in frontier]
        self.assertEqual(
            pairs,
            [(0, 0), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (7, 7)],
        )
        full = [s for c, b, s in frontier if b == 7]
        self.assertEqual(full, [(3, 4, 5, 6)])

    def test_removal_cost(self):
        cost = defense_removal_cost()
        self.assertEqual(cost[3], 1)
        self.assertEqual(cost[5], 1)
        self.assertEqual(cost[6], 1)
        self.assertEqual(cost[0], 0)


class TestCapabilities(unittest.TestCase):
    def test_raie_census(self):
        total, by_budget, minimal = capability_census()
        self.assertEqual(total, 168)
        self.assertEqual(Fraction(total, 256), Fraction(21, 32))
        self.assertEqual(len(minimal), 6)
        self.assertTrue(all(len(m) == 2 for m in minimal))

    def test_budget(self):
        _, by_budget, _ = capability_census()
        self.assertEqual(by_budget[2], 6)
        self.assertEqual(by_budget[2], comb(5, 1) + 1)
        self.assertEqual(by_budget[7], 8)
        self.assertEqual(by_budget[8], 1)

    def test_enabling(self):
        self.assertTrue(raie_enabling([0, 3]))
        self.assertFalse(raie_enabling([0, 1, 2]))
        self.assertFalse(raie_enabling([3, 4]))


class TestProbabilities(unittest.TestCase):
    def test_boundary_escape(self):
        ps = [Fraction(1, 2), Fraction(1, 3), Fraction(1, 4), Fraction(1, 5)]
        self.assertEqual(boundary_escape(ps), Fraction(1, 5))
        self.assertEqual(boundary_escape(ps[1:]), Fraction(2, 5))

    def test_common_mode_dominates(self):
        layers = [Fraction(1, 10)] * 7
        self.assertEqual(
            common_mode_failure(layers, Fraction(0)), Fraction(1, 10**7)
        )
        q = Fraction(1, 100)
        got = common_mode_failure(layers, q)
        self.assertGreater(got, q)
        self.assertLess(got, q + Fraction(1, 10**7))

    def test_delimiter(self):
        self.assertGreater(delimiter_guess(36, 2, 1000), Fraction(1, 2))
        self.assertLess(delimiter_guess(36, 4, 1000), Fraction(1, 1000))
        self.assertEqual(delimiter_guess(36, 8, 1), Fraction(1, 36**8))

    def test_toctou(self):
        self.assertEqual(toctou_success(10, 3), Fraction(3, 10))
        self.assertEqual(toctou_success(10, 10), Fraction(1))
        self.assertEqual(toctou_success(10, 25), Fraction(1))

    def test_tenant_collision(self):
        self.assertEqual(tenant_collision(100, 1), Fraction(0))
        p12 = tenant_collision(100, 12)
        self.assertGreater(p12, Fraction(49, 100))
        self.assertLess(p12, Fraction(1, 2))

    def test_shadow_log(self):
        p = shadow_log_hit(1000, 10, 100)
        self.assertGreater(p, Fraction(65, 100))
        self.assertLess(p, Fraction(66, 100))
        self.assertEqual(shadow_log_hit(100, 10, 95), Fraction(1))

    def test_ipc_exposure(self):
        self.assertEqual(ipc_exposure(1, Fraction(1, 10)), Fraction(1, 10))
        self.assertGreater(ipc_exposure(20, Fraction(1, 20)), Fraction(3, 5))


class TestObjectives(unittest.TestCase):
    def test_objective_census(self):
        per, hitting_all, min_size = objective_census()
        self.assertEqual(per[4], (6,))
        self.assertEqual(min_size, 3)
        self.assertEqual(hitting_all, 48)
        self.assertGreater(hitting_all, 0)


if __name__ == "__main__":
    unittest.main()
