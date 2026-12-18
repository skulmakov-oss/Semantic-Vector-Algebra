"""G4: oracle versus the independent bit-table checker on the D = 24 grid."""
import unittest

from _common import grid
from sva import checker_bits as C
from sva import weighted as W


class Differential(unittest.TestCase):
    def test_agree_on_grid(self):
        n = 0
        for w in grid(24):
            self.assertTrue(C.admissible(w))
            wq = W.WeightedQuad(w)
            e = W.coords(wq)
            self.assertEqual((e.p, e.n, e.c), (C.marginal_p(w), C.marginal_n(w), C.joint(w)))
            self.assertEqual(W.reconstruct(e).w, C.from_marginals_and_joint(e.p, e.n, e.c))
            self.assertEqual(W.dependence(wq), C.covariance(w))
            self.assertEqual(W.independent_completion(W.marginals(wq)).w, C.product_table(e.p, e.n))
            n += 1
        self.assertEqual(n, 2925)


if __name__ == "__main__":
    unittest.main()
