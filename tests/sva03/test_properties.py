"""G3 (T1, T2, T4, T5, T6 on the E3 exact sets) and G4 (transform checker agrees with the oracle;
transform path agrees with the SVA-02 oracle, the SVA-02 checker and C1). Sets per _common tier."""
import unittest
from fractions import Fraction

from _common import DOMAIN_DEN, GRID_D, KINDS, OPS, families, grid, domain_vectors
from sva import checker_lift as K2
from sva import checker_transform as K
from sva import lift as L
from sva import transform as T
from sva import weighted as W


class RoundTrips(unittest.TestCase):
    def test_T1_round_trip_on_grid(self):
        for w in grid(GRID_D):
            a = W.WeightedQuad(w)
            for k in KINDS:
                g = T.zeta(a, k)
                self.assertEqual(T.mobius(g), a)
                self.assertEqual(list(g.g), K.transform(k, list(w)))            # G4 checker
                self.assertEqual(K.inverse(k, list(g.g)), list(w))
                self.assertEqual(g.g[T.NORMALISER[k]], 1)                      # normalising coordinate
                self.assertEqual(T.from_coordinates(list(g.g), k), g)          # T4: image of the simplex

    def test_T1_inverse_on_all_of_Q4(self):
        """zeta and mobius are mutually inverse on arbitrary rational vectors (not only the simplex)."""
        vals = [Fraction(-3, 2), Fraction(0), Fraction(1, 3), Fraction(5)]
        for a in vals:
            for b in vals:
                for c in vals:
                    for d in vals:
                        v = [a, b, c, d]
                        for k in KINDS:
                            self.assertEqual(T._mobius_vec(k, T._zeta_vec(k, v)), v)
                            self.assertEqual(T._zeta_vec(k, T._mobius_vec(k, v)), v)


class Convolution(unittest.TestCase):
    def test_T2_grid_pairs(self):
        pts = [W.WeightedQuad(w) for w in grid(GRID_D)]
        n = 0
        for a in pts:
            for b in pts:
                pair = L.declare_independent(a, b)
                for op in OPS:
                    o = T.lift2_transform(op, pair)
                    self.assertEqual(o, L.lift2(op, pair))                                   # SVA-02 oracle
                    self.assertEqual(list(o.w), K2.independent(op, list(a.w), list(b.w)))   # SVA-02 checker
                    self.assertEqual(o, L.closed_form_ind(op, a, b))                         # C1
                    self.assertEqual(list(o.w), K.lift_ind(op, list(a.w), list(b.w)))       # transform checker
                    n += 1
        self.assertEqual(n, len(pts) ** 2 * 4)


class ImageDomain(unittest.TestCase):
    def test_T4_classification(self):
        n_in = n_out = 0
        for k in KINDS:
            for v in domain_vectors(DOMAIN_DEN, T.NORMALISER[k]):
                inside = K.in_image(k, v)
                try:
                    g = T.from_coordinates(v, k)
                    ok = True
                except W.SVAError as e:
                    ok = False
                    self.assertEqual(e.code, "NEGATIVE")
                self.assertEqual(ok, inside, (k, v))
                if ok:
                    self.assertTrue(all(x >= 0 for x in T.mobius(g).w))
                n_in += ok
                n_out += not ok
        self.assertGreater(n_in, 0)
        self.assertGreater(n_out, 0)

    def test_T4_closed_under_product(self):
        pts = [W.WeightedQuad(w) for w in grid(min(GRID_D, 4))]
        for k in KINDS:
            for a in pts:
                for b in pts:
                    p = T.tmul(T.zeta(a, k), T.zeta(b, k))
                    self.assertTrue(K.in_image(k, list(p.g)))
                    self.assertEqual(T.from_coordinates(list(p.g), k), p)


class Chains(unittest.TestCase):
    def test_T5_reduce_equals_fold_and_is_permutation_invariant(self):
        count = 0
        for seed, op, n, f, ops_ in families():
            ws = [W.WeightedQuad(w) for w in ops_]
            r = T.reduce_ind(op, T.declare_independent_family(ws))
            acc = ws[0]
            for w in ws[1:]:
                acc = L.lift2(op, L.declare_independent(acc, w))
            self.assertEqual(r, acc, (seed, op, n, f))
            self.assertEqual(T.reduce_ind(op, T.declare_independent_family(list(reversed(ws)))), r)
            count += 1
        self.assertGreater(count, 0)


class NegationDuality(unittest.TestCase):
    def test_T6_on_grid(self):
        for w in grid(GRID_D):
            a = W.WeightedQuad(w)
            na = L.neg(a)
            for k in KINDS:
                d = T.neg_transformed(T.zeta(a, k))
                self.assertEqual(d, T.zeta(na, T.DUAL_KIND[k]), k)
                # checker view of the same identity
                self.assertEqual(K.transform(T.DUAL_KIND[k], list(na.w)),
                                 [K.transform(k, list(w))[i] for i in (0, 2, 1, 3)])


if __name__ == "__main__":
    unittest.main()
