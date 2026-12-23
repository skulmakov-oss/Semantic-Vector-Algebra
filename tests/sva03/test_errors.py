"""G2: every error code of SVA-03 contract section 5 (new KIND and reused codes) is triggered."""
import unittest
from fractions import Fraction

from sva import lift as L
from sva import transform as T
from sva import weighted as W

h = Fraction(1, 2)
A = W.WeightedQuad([h, 0, h, 0])
B = W.WeightedQuad([0, h, 0, h])


class Errors(unittest.TestCase):
    def code(self, expected, fn, *args):
        with self.assertRaises(W.SVAError) as cm:
            fn(*args)
        self.assertEqual(cm.exception.code, expected)

    def test_kind(self):
        self.code("KIND", T.zeta, A, "k_sideways")
        self.code("KIND", T.from_coordinates, [1, 0, 0, 0], "down")
        self.code("KIND", T.tmul, T.zeta(A, "k_down"), T.zeta(B, "k_up"))
        self.code("KIND", T._guard, "kjoin", "k_up")  # internal guard of lift2_transform / reduce_ind

    def test_sum_and_negative_in_image_domain(self):
        self.code("SUM", T.from_coordinates, [Fraction(1, 10), Fraction(3, 10), Fraction(2, 5), Fraction(9, 10)], "k_down")
        self.code("NEGATIVE", T.from_coordinates, [h, Fraction(1, 4), Fraction(3, 4), 1], "k_down")
        self.code("SUM", T.from_coordinates, [Fraction(1, 2), 1, 0, 0], "k_up")      # g(N) must be 1
        self.code("NEGATIVE", T.from_coordinates, [1, 1, 1, 0], "t_down")            # Mobius gives w_S = -1

    def test_arity_type(self):
        self.code("ARITY", T.from_coordinates, [1, 0, 0], "k_down")
        self.code("TYPE", T.from_coordinates, [0.0, 0, 0, 1], "k_down")
        self.code("ARITY", T.declare_independent_family, [A])
        self.code("ARITY", T.lift2_transform, "kjoin", (A, B, A))

    def test_domain(self):
        self.code("DOMAIN", T.Transformed, "k_down", [0, 0, 0, 1])
        self.code("DOMAIN", T.IndependentFamily, [A, B])
        self.code("DOMAIN", T.lift2_transform, "kjoin", L.JointQuad2([[A.w[i] * B.w[j] for j in range(4)] for i in range(4)]))
        self.code("DOMAIN", T.mobius, A)
        self.code("DOMAIN", T.tmul, A, T.zeta(B, "k_down"))
        self.code("DOMAIN", T.zeta, [h, 0, h, 0], "k_down")
        self.code("DOMAIN", T.reduce_ind, "kjoin", "AB")
        self.code("DOMAIN", T.neg_transformed, A)

    def test_op_and_undetermined(self):
        self.code("OP", T.lift2_transform, "xor", L.declare_independent(A, B))
        self.code("OP", T.reduce_ind, "xor", T.declare_independent_family([A, B]))
        self.code("OP", T.kind_of, "xor")
        self.code("UNDETERMINED", T.lift2_transform, "kjoin", (A, B))
        self.code("UNDETERMINED", T.lift2_transform, "tand", W.marginals(A))
        self.code("UNDETERMINED", T.reduce_ind, "kjoin", [A, B, A])


if __name__ == "__main__":
    unittest.main()
