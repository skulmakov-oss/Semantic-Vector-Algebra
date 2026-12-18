"""G3: H1, H2, H3, H5, H6 as exact property tests on the D = 24 grid and witnesses."""
import unittest
from fractions import Fraction

from _common import grid
from sva import weighted as W

D = 24
POINTS = list(grid(D))


class H1Bijection(unittest.TestCase):
    def test_round_trip_all_grid(self):
        for w in POINTS:
            wq = W.WeightedQuad(w)
            self.assertEqual(W.reconstruct(W.coords(wq)), wq)

    def test_polytope_equals_nonnegativity(self):
        # every (p, n, c) on a 1/12 lattice in [-1/6, 7/6]^3: feasible iff reconstruction admissible
        vals = [Fraction(k, 12) for k in range(-2, 15)]
        checked = 0
        for p in vals:
            for n in vals:
                for c in vals:
                    recon = (1 - p - n + c, n - c, p - c, c)
                    nonneg = all(x >= 0 for x in recon)
                    try:
                        W.EvidenceCoords([p, n, c])
                        feasible = True
                    except W.SVAError:
                        feasible = False
                    self.assertEqual(feasible, nonneg, (p, n, c))
                    if feasible:
                        self.assertTrue(0 <= p <= 1 and 0 <= n <= 1)
                    checked += 1
        self.assertEqual(checked, 17 ** 3)


class H2Fiber(unittest.TestCase):
    def test_witness_A_B(self):
        A = W.WeightedQuad([Fraction(1, 2), 0, 0, Fraction(1, 2)])
        B = W.WeightedQuad([0, Fraction(1, 2), Fraction(1, 2), 0])
        self.assertEqual(W.marginals(A), W.marginals(B))
        self.assertNotEqual(A, B)
        self.assertEqual(W.coords(A).c, Fraction(1, 2))
        self.assertEqual(W.coords(B).c, 0)

    def test_fiber_inside_interval_and_endpoints_attained(self):
        for w in POINTS:
            wq = W.WeightedQuad(w)
            m = W.marginals(wq)
            lo, hi = W.joint_interval(m)
            c = W.coords(wq).c
            self.assertTrue(lo <= c <= hi)
            for end in (lo, hi):
                W.reconstruct(W.EvidenceCoords([m.p, m.n, end]))  # admissible endpoints

    def test_degenerate_iff_boundary(self):
        vals = [Fraction(k, 12) for k in range(13)]
        for p in vals:
            for n in vals:
                lo, hi = W.joint_interval(W.Marginals([p, n]))
                self.assertEqual(lo == hi, p in (0, 1) or n in (0, 1), (p, n))


class H3IndependentLoss(unittest.TestCase):
    def test_identity_and_bound(self):
        maximizers = []
        for w in POINTS:
            wq = W.WeightedQuad(w)
            d = W.dependence(wq)
            ind = W.independent_completion(W.marginals(wq))
            diff = tuple(a - b for a, b in zip(wq.w, ind.w))
            self.assertEqual(diff, (d, -d, -d, d))
            self.assertEqual(d, w[0] * w[3] - w[1] * w[2])
            self.assertLessEqual(abs(d), Fraction(1, 4))
            if abs(d) == Fraction(1, 4):
                maximizers.append(w)
        self.assertEqual(sorted(maximizers), sorted([
            (Fraction(1, 2), 0, 0, Fraction(1, 2)), (0, Fraction(1, 2), Fraction(1, 2), 0)]))

    def test_independence_is_exact_when_delta_zero(self):
        for w in POINTS:
            wq = W.WeightedQuad(w)
            exact = W.independent_completion(W.marginals(wq)) == wq
            self.assertEqual(exact, W.dependence(wq) == 0)


class H5Readouts(unittest.TestCase):
    def test_distinct(self):
        S, N = W.embed("S"), W.embed("N")
        U = W.WeightedQuad([Fraction(1, 4)] * 4)
        self.assertEqual((W.entropy_bits(S), W.conflict_mass(S)), (0.0, 1))
        self.assertEqual((W.entropy_bits(N), W.ignorance_mass(N)), (0.0, 1))
        self.assertAlmostEqual(W.entropy_bits(U), 2.0, delta=1e-12)
        self.assertEqual((W.ignorance_mass(U), W.conflict_mass(U)), (Fraction(1, 4), Fraction(1, 4)))


class H6Embedding(unittest.TestCase):
    def test_vertices(self):
        for q, (pb, nb) in W.BITS.items():
            m = W.marginals(W.embed(q))
            self.assertEqual((m.p, m.n), (pb, nb))
            self.assertEqual(W.decode_vertex(W.embed(q)), q)

    def test_non_vertices_decode_none(self):
        verts = {W.embed(q).w for q in W.ORDER}
        for w in POINTS:
            if w not in verts:
                self.assertIsNone(W.decode_vertex(W.WeightedQuad(w)))


if __name__ == "__main__":
    unittest.main()
