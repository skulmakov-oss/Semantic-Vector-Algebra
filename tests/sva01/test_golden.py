"""G1/G2: golden fixtures and typed rejections."""
import unittest
from fractions import Fraction

from _common import fr, golden
from sva import weighted as W

G = golden()


class Golden(unittest.TestCase):
    def test_valid_cases(self):
        for c in G["valid"]:
            with self.subTest(c["id"]):
                w = W.WeightedQuad(fr(c["w"]))
                m = W.marginals(w)
                e = W.coords(w)
                self.assertEqual((m.p, m.n), (Fraction(c["p"]), Fraction(c["n"])))
                self.assertEqual((e.p, e.n, e.c), (Fraction(c["p"]), Fraction(c["n"]), Fraction(c["c"])))
                self.assertEqual(W.joint_interval(m), (Fraction(c["lo"]), Fraction(c["hi"])))
                self.assertEqual(W.dependence(w), Fraction(c["delta"]))
                self.assertEqual(W.reconstruct(e), w)
                self.assertEqual(W.decode_vertex(w), c["vertex"])
                if c["entropy_bits"] is not None:
                    self.assertAlmostEqual(W.entropy_bits(w), float(Fraction(c["entropy_bits"])), delta=1e-12)

    def test_invalid_weighted(self):
        for c in G["invalid_weighted"]:
            with self.subTest(c["id"]):
                with self.assertRaises(W.SVAError) as cm:
                    W.WeightedQuad(fr(c["w"]))
                self.assertEqual(cm.exception.code, c["code"])

    def test_invalid_coords(self):
        for c in G["invalid_coords"]:
            with self.subTest(c["id"]):
                with self.assertRaises(W.SVAError) as cm:
                    W.EvidenceCoords(fr(c["e"]))
                self.assertEqual(cm.exception.code, c["code"])

    def test_scores(self):
        for c in G["scores"]:
            with self.subTest(c["id"]):
                if "normalized" in c:
                    s = W.SupportScores(fr(c["s"]))
                    self.assertEqual(W.normalize(s).w, tuple(fr(c["normalized"])))
                else:
                    with self.assertRaises(W.SVAError) as cm:
                        W.normalize(W.SupportScores(fr(c["s"])))
                    self.assertEqual(cm.exception.code, c["code"])


class TypedErrors(unittest.TestCase):
    def code(self, fn, *a):
        with self.assertRaises(W.SVAError) as cm:
            fn(*a)
        return cm.exception.code

    def test_float_rejected(self):
        self.assertEqual(self.code(W.WeightedQuad, [0.25, 0.25, 0.25, 0.25]), "TYPE")

    def test_bool_str_none_rejected(self):
        self.assertEqual(self.code(W.WeightedQuad, [True, 0, 0, 0]), "TYPE")
        self.assertEqual(self.code(W.WeightedQuad, ["1", 0, 0, 0]), "TYPE")
        self.assertEqual(self.code(W.EvidenceCoords, [None, 0, 0]), "TYPE")

    def test_scores_not_a_distribution(self):
        s = W.SupportScores([1, 0, 0, 0])
        for fn in (W.marginals, W.coords, W.dependence, W.decode_vertex, W.entropy_bits,
                   W.ignorance_mass, W.conflict_mass):
            self.assertEqual(self.code(fn, s), "DOMAIN")

    def test_distribution_not_scores(self):
        self.assertEqual(self.code(W.normalize, W.embed("T")), "DOMAIN")

    def test_feature_tensor_not_a_distribution(self):
        h = W.FeatureTensor([[1], [0], [0], [0]])
        self.assertEqual(self.code(W.marginals, h), "DOMAIN")
        self.assertEqual(self.code(W.FeatureTensor, [[1], [0], [0]]), "ARITY")
        self.assertEqual(self.code(W.FeatureTensor, [[1, 2], [0], [0], [0]]), "ARITY")

    def test_tuple_or_list_is_not_a_distribution(self):
        self.assertEqual(self.code(W.marginals, (Fraction(1), 0, 0, 0)), "DOMAIN")

    def test_marginals_box(self):
        self.assertEqual(self.code(W.Marginals, [Fraction(3, 2), 0]), "INFEASIBLE")
        self.assertEqual(self.code(W.Marginals, [0, -1]), "INFEASIBLE")

    def test_unknown_quad(self):
        self.assertEqual(self.code(W.embed, "X"), "DOMAIN")

    def test_parse_exact_explicit(self):
        self.assertEqual(W.parse_exact("0.1"), Fraction(1, 10))
        self.assertEqual(self.code(W.parse_exact, 0.1), "TYPE")

    def test_no_silent_normalization(self):
        # unnormalized input to the distribution type is rejected, never rescaled
        self.assertEqual(self.code(W.WeightedQuad, [2, 0, 1, 1]), "SUM")


if __name__ == "__main__":
    unittest.main()
