"""G3 (K1, K2, K3, K5, K6 on the E2 sets) and G4 (independent checker, C1 and sparse tensor agree
with the oracle on the D = 12 pair grid and the k/6 coupling lattice). Sets per _common.TIER."""
import unittest
from fractions import Fraction

from _common import (COUPLING_DEN, CUBE_DEN, DUAL, GRID_D, OPS, Q, TRIPLE_D, couplings, cubes, golden, grid,
                     neg_coupling, outer, transpose)
from sva import checker_lift as K
from sva import lift as L
from sva import weighted as W


def admissible(w):
    return all(x >= 0 for x in w) and sum(w) == 1


class K1Basis(unittest.TestCase):
    def test_basis_both_lifts_and_negation(self):
        tables = golden()["tables"]
        for i, x in enumerate(Q):
            ex = W.embed(x)
            self.assertEqual(L.neg(ex), W.embed(tables["neg"][x]))
            for j, y in enumerate(Q):
                ey = W.embed(y)
                J = L.JointQuad2(outer(ex.w, ey.w))
                for op in OPS:
                    want = W.embed(tables[op][i][j])
                    self.assertEqual(L.lift2(op, L.declare_independent(ex, ey)), want, (op, x, y))
                    self.assertEqual(L.lift2(op, J), want, (op, x, y))


class CheckerTables(unittest.TestCase):
    def test_checker_derives_the_golden_tables(self):
        self.assertEqual(K.tables(), golden()["tables"])

    def test_filters_k4_fixture(self):
        f = golden()["filters_k4"]
        c = [x for x in golden()["lift_ind"] if x["id"] == f["id"]][0]
        for key in ("a", "b", "out"):
            Gw = K.filters(c["op"], [Fraction(v) for v in c[key]])
            self.assertEqual([Gw[x] for x in f["x_order"]], [Fraction(v) for v in f[key]], key)


class GridSweep(unittest.TestCase):
    """All ordered pairs of the grid x 4 ops: K2, K3 (G3); checker K4, C1, sparse tensor (G4)."""

    def test_grid_pairs(self):
        pts = [W.WeightedQuad(w) for w in grid(GRID_D)]
        n = 0
        for a in pts:
            for b in pts:
                Jab = L.JointQuad2(outer(a.w, b.w))           # K3: a b^T is an admissible JointQuad2 ...
                self.assertEqual(L.joint_marginals(Jab), (a, b))  # ... with marginals a and b
                pair = L.declare_independent(a, b)
                for op in OPS:
                    o = L.lift2(op, pair)
                    self.assertTrue(admissible(o.w))                          # K2
                    self.assertEqual(o, L.lift2(op, Jab))                     # K3
                    self.assertEqual(list(o.w), K.independent(op, list(a.w), list(b.w)))  # G4 checker (K4)
                    self.assertEqual(o, L.closed_form_ind(op, a, b))          # G4 C1
                    self.assertEqual(o, L.lift2_sparse(op, Jab))              # G4 sparse tensor
                    n += 1
        self.assertEqual(n, len(pts) ** 2 * 4)

    def test_negation_on_grid(self):
        """K5: involution; (p, n, c) -> (n, p, c); delta preserved; checker agrees."""
        for w in grid(GRID_D):
            a = W.WeightedQuad(w)
            na = L.neg(a)
            self.assertEqual(L.neg(na), a)
            e, ne = W.coords(a), W.coords(na)
            self.assertEqual((ne.p, ne.n, ne.c), (e.n, e.p, e.c))
            self.assertEqual(W.dependence(na), W.dependence(a))
            self.assertEqual(list(na.w), K.neg(list(a.w)))


class CouplingSweep(unittest.TestCase):
    """All couplings of the lattice x 4 ops: K2, K5 De Morgan, K6 commutativity (G3);
    bit-enumeration checker and sparse tensor (G4)."""

    def test_coupling_lattice(self):
        n = 0
        for rows in couplings(COUPLING_DEN):
            J = L.JointQuad2(rows)
            JT = L.JointQuad2(transpose(rows))
            Jn = L.JointQuad2(neg_coupling(rows))
            for op in OPS:
                o = L.lift2(op, J)
                self.assertTrue(admissible(o.w))                              # K2
                self.assertEqual(o, L.lift2(op, JT))                          # K6 commutativity
                self.assertEqual(L.neg(o), L.lift2(DUAL[op], Jn))             # K5 De Morgan
                self.assertEqual(list(o.w), K.joint(op, rows))                # G4 bit-enumeration checker
                self.assertEqual(o, L.lift2_sparse(op, J))                    # G4 sparse tensor
                n += 1
        self.assertEqual(n, {6: 54264, 2: 136}[COUPLING_DEN] * 4)


class Associativity(unittest.TestCase):
    """K6: L-ind on all triples of the D grid in both bracketings; lift3 on all k/2 cubes."""

    def test_ind_triples(self):
        pts = [W.WeightedQuad(w) for w in grid(TRIPLE_D)]
        for op in OPS:
            ab = {(i, j): L.lift2(op, L.declare_independent(pts[i], pts[j])) for i in range(len(pts)) for j in range(len(pts))}
            for i, a in enumerate(pts):
                for j in range(len(pts)):
                    for k, c in enumerate(pts):
                        left = L.lift2(op, L.declare_independent(ab[(i, j)], c))
                        right = L.lift2(op, L.declare_independent(a, ab[(j, k)]))
                        self.assertEqual(left, right, (op, i, j, k))

    def test_lift3_cubes(self):
        n = 0
        for cube in cubes(CUBE_DEN):
            T = L.JointQuad3(cube)
            for op in OPS:
                self.assertEqual(L.lift3(op, T, "left"), L.lift3(op, T, "right"))
                n += 1
        self.assertEqual(n, 2080 * 4)


if __name__ == "__main__":
    unittest.main()
