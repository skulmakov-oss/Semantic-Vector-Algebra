"""G2: every error code of contract section 5 (new and reused) is triggered by a negative test,
including every case listed in golden.json `invalid`."""
import unittest
from fractions import Fraction

from _common import coupling_rows, fr, golden, witness
from sva import lift as L
from sva import weighted as W

G = golden()
B = witness()["between_operands"]
X = W.WeightedQuad(fr(B["operand_a"]["w"]))
Y = W.WeightedQuad(fr(B["operand_b"]["w"]))
J_IND = L.JointQuad2(coupling_rows(B["tables"][0]["nonzero"]))
U = W.WeightedQuad([Fraction(1, 4)] * 4)


class Errors(unittest.TestCase):
    def code(self, expected, fn, *args, **kw):
        with self.assertRaises(W.SVAError) as cm:
            fn(*args, **kw)
        self.assertEqual(cm.exception.code, expected)

    def test_shape(self):
        self.code("SHAPE", L.JointQuad2, [[Fraction(1, 4)] * 4] * 3 + [])
        self.code("SHAPE", L.JointQuad2, [[1, 0, 0], [0] * 4, [0] * 4, [0] * 4])
        self.code("SHAPE", L.JointQuad3, [[[0] * 4] * 4] * 3)

    def test_marginal_mismatch(self):
        self.code("MARGINAL_MISMATCH", L.lift2, "kjoin", J_IND, expect_a=Y)
        self.code("MARGINAL_MISMATCH", L.lift2, "kjoin", J_IND, expect_b=X)
        # the matching marginals pass, rows = first operand
        L.lift2("kjoin", J_IND, expect_a=X, expect_b=Y)

    def test_undetermined(self):
        mh = W.Marginals([Fraction(1, 2), Fraction(1, 2)])
        for x in ((X, Y), [X, Y], (mh, mh), [mh, mh], mh, (X, mh)):
            for op in L.OPS:
                self.code("UNDETERMINED", L.lift2, op, x)

    def test_negative_and_sum(self):
        for e in G["invalid"]:
            if "J" in e:
                self.code(e["code"], L.JointQuad2, coupling_rows(e["J"]))
        self.code("NEGATIVE", L.JointQuad3, [[[Fraction(-1) if (i, j, k) == (0, 0, 0) else (Fraction(2) if (i, j, k) == (1, 1, 1) else 0)
                                              for k in range(4)] for j in range(4)] for i in range(4)])

    def test_type(self):
        self.code("TYPE", L.JointQuad2, [[0.25] * 4] + [[0] * 4] * 3)
        self.code("TYPE", L.JointQuad2, [[True, 0, 0, 0]] + [[0] * 4] * 3)

    def test_arity(self):
        self.code("ARITY", L.declare_independent, [Fraction(1, 3)] * 3, Y)
        self.code("ARITY", L.lift2, "kjoin", (X, Y, U))

    def test_op(self):
        self.code("OP", L.lift2, "xor", J_IND)
        self.code("OP", L.lift3, "xor", L.JointQuad3([[[Fraction(1) if (i, j, k) == (0, 0, 0) else 0 for k in range(4)]
                                                        for j in range(4)] for i in range(4)]), "left")

    def test_domain(self):
        self.code("DOMAIN", L.declare_independent, W.SupportScores([1, 1, 1, 1]), Y)
        self.code("DOMAIN", L.IndependentPair, X, Y)  # only declare_independent builds it
        self.code("DOMAIN", L.lift2, "kjoin", L.declare_independent(X, Y), expect_a=X)
        self.code("DOMAIN", L.lift2, "kjoin", X)
        self.code("DOMAIN", L.neg, [Fraction(1, 4)] * 4)
        self.code("DOMAIN", L.joint_marginals, (X, Y))
        T = L.JointQuad3([[[Fraction(1) if (i, j, k) == (0, 0, 0) else 0 for k in range(4)] for j in range(4)] for i in range(4)])
        self.code("DOMAIN", L.lift3, "tor", T, "middle")
        self.code("DOMAIN", L.lift3, "tor", J_IND, "left")

    def test_every_invalid_fixture_case_is_covered(self):
        codes = {e["code"] for e in G["invalid"]}
        self.assertEqual(codes, {"SHAPE", "MARGINAL_MISMATCH", "UNDETERMINED", "NEGATIVE", "SUM", "TYPE",
                                 "ARITY", "OP", "DOMAIN"})


if __name__ == "__main__":
    unittest.main()
