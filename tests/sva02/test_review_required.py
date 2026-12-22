"""Tests required by the OWNER review record (docs/decisions/SVA-02-PROTOCOL-REVIEW-2026-12-22.md,
decision 5) for the two highest-risk ADR-002 items."""
import unittest
from fractions import Fraction

from _common import OPS, Q
from sva import checker_lift as K
from sva import lift as L
from sva import weighted as W

h = Fraction(1, 2)
q = Fraction(1, 4)


class ImplicitIndependence(unittest.TestCase):
    """ADR-002 item 2 / K8: same marginals, three couplings, three outputs; marginals alone -> UNDETERMINED."""

    X = W.WeightedQuad([h, 0, 0, h])
    Y = W.WeightedQuad([0, h, h, 0])

    def test_three_couplings_three_outputs(self):
        J_ind = L.declare_independent(self.X, self.Y)
        J1 = L.JointQuad2([[0, h, 0, 0], [0] * 4, [0] * 4, [0, 0, h, 0]])
        J2 = L.JointQuad2([[0, 0, h, 0], [0] * 4, [0] * 4, [0, h, 0, 0]])
        self.assertEqual(L.lift2("kjoin", J_ind).w, (0, q, q, h))
        self.assertEqual(L.lift2("kjoin", J1, expect_a=self.X, expect_b=self.Y).w, (0, h, 0, h))
        self.assertEqual(L.lift2("kjoin", J2, expect_a=self.X, expect_b=self.Y).w, (0, 0, h, h))

    def test_marginals_only_never_answers(self):
        mx, my = W.marginals(self.X), W.marginals(self.Y)
        for x in ((self.X, self.Y), [self.X, self.Y], (mx, my), mx):
            with self.assertRaises(W.SVAError) as cm:
                L.lift2("kjoin", x)
            self.assertEqual(cm.exception.code, "UNDETERMINED")


class DiagonalVsRedraw(unittest.TestCase):
    """ADR-002 item 3 / K7: reuse = couple_diagonal; declare_independent(a, a) = redraw."""

    a = W.WeightedQuad([h, 0, h, 0])
    redraw = {"kjoin": (q, 0, 3 * q, 0), "tor": (q, 0, 3 * q, 0),
              "kmeet": (3 * q, 0, q, 0), "tand": (3 * q, 0, q, 0)}

    def test_mixed_a_separates_the_couplings(self):
        for op in OPS:
            self.assertEqual(L.lift2(op, L.couple_diagonal(self.a)), self.a, op)
            self.assertEqual(L.lift2(op, L.declare_independent(self.a, self.a)).w, self.redraw[op], op)
            # the independent checker agrees on both
            diag = [[self.a.w[i] if i == j else 0 for j in range(4)] for i in range(4)]
            self.assertEqual(K.joint(op, diag), list(self.a.w), op)
            self.assertEqual(K.independent(op, list(self.a.w), list(self.a.w)), list(self.redraw[op]), op)

    def test_diagonal_coupling_is_diag_a(self):
        J = L.couple_diagonal(self.a)
        self.assertEqual(J.J, tuple(tuple(self.a.w[i] if i == j else Fraction(0) for j in range(4)) for i in range(4)))
        self.assertEqual(L.joint_marginals(J), (self.a, self.a))

    def test_basis_states_cannot_separate(self):
        """Why the tests above use a mixed a: on basis states both couplings coincide (K1)."""
        for x in Q:
            e = W.embed(x)
            for op in OPS:
                self.assertEqual(L.lift2(op, L.couple_diagonal(e)), L.lift2(op, L.declare_independent(e, e)))


if __name__ == "__main__":
    unittest.main()
