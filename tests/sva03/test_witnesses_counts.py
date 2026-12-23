"""T3 orientation and T7 dependence witnesses as tests; T9 operation counts with an instrumented number."""
import unittest
from fractions import Fraction

from _common import KINDS, OPS, Q, golden
from sva import lift as L
from sva import transform as T
from sva import weighted as W


class Witnesses(unittest.TestCase):
    def test_T3_every_wrong_kind_fails_on_some_basis_pair(self):
        for op in OPS:
            for k in KINDS:
                if k == T.kind_of(op):
                    continue
                bad = 0
                for x in Q:
                    for y in Q:
                        out = L.lift2(op, L.declare_independent(W.embed(x), W.embed(y)))
                        if T.zeta(out, k).g != T.tmul(T.zeta(W.embed(x), k), T.zeta(W.embed(y), k)).g:
                            bad += 1
                self.assertGreater(bad, 0, (op, k))

    def test_T3_right_kind_holds_on_all_basis_pairs(self):
        for op in OPS:
            k = T.kind_of(op)
            for x in Q:
                for y in Q:
                    out = L.lift2(op, L.declare_independent(W.embed(x), W.embed(y)))
                    self.assertEqual(T.zeta(out, k), T.tmul(T.zeta(W.embed(x), k), T.zeta(W.embed(y), k)))

    def test_T7_witness(self):
        d = golden()["dependence_counterexample"]
        h = Fraction(1, 2)
        J1 = L.JointQuad2([[0, h, 0, 0], [0] * 4, [0] * 4, [0, 0, h, 0]])
        a, b = L.joint_marginals(J1)
        z_out = T.zeta(L.lift2("kjoin", J1), "k_down")
        self.assertNotEqual(z_out, T.tmul(T.zeta(a, "k_down"), T.zeta(b, "k_down")))
        self.assertEqual([str(x) for x in z_out.g], d["Z_out_J1"])


class Counter:
    counts = {"mul": 0, "add": 0, "sub": 0}

    def __init__(self, v):
        self.v = Fraction(v)

    @staticmethod
    def _v(o):
        return o.v if isinstance(o, Counter) else Fraction(o)

    def __mul__(self, o):
        Counter.counts["mul"] += 1
        return Counter(self.v * self._v(o))

    __rmul__ = __mul__

    def __add__(self, o):
        Counter.counts["add"] += 1
        return Counter(self.v + self._v(o))

    def __radd__(self, o):
        Counter.counts["add"] += 1
        return Counter(self._v(o) + self.v)

    def __sub__(self, o):
        Counter.counts["sub"] += 1
        return Counter(self.v - self._v(o))


def reset():
    Counter.counts = {"mul": 0, "add": 0, "sub": 0}


class Counts(unittest.TestCase):
    a = [Counter(x) for x in (Fraction(1, 10), Fraction(1, 5), Fraction(3, 10), Fraction(2, 5))]
    b = [Counter(x) for x in (Fraction(1, 2), 0, 0, Fraction(1, 2))]

    def test_T9_binary(self):
        oc = golden()["op_counts"]
        for op in OPS:
            reset()
            direct = T._table_ind_vec(op, self.a, self.b)
            self.assertEqual(Counter.counts, {"mul": oc["table_ind_binary"]["mul"], "add": oc["table_ind_binary"]["add"], "sub": 0})
            reset()
            via = T._lift_vec(T.kind_of(op), self.a, self.b)
            self.assertEqual(Counter.counts, oc["transform_binary"])
            self.assertEqual([x.v for x in via], [x.v for x in direct])
            reset()
            T._zeta_vec(T.kind_of(op), self.a)
            self.assertEqual(Counter.counts, {"mul": 0, "add": oc["fast_zeta"]["add"], "sub": 0})

    def test_T9_chains(self):
        for n in (2, 3, 8, 17):
            vecs = [self.a if i % 2 == 0 else self.b for i in range(n)]
            for op in OPS:
                reset()
                via = T._reduce_vec(T.kind_of(op), vecs)
                self.assertEqual(Counter.counts, {"mul": 4 * (n - 1), "add": 4 * n, "sub": 4}, (op, n))
                reset()
                acc = vecs[0]
                for v in vecs[1:]:
                    acc = T._table_ind_vec(op, acc, v)
                self.assertEqual(Counter.counts, {"mul": 16 * (n - 1), "add": 16 * (n - 1), "sub": 0}, (op, n))
                self.assertEqual([x.v for x in via], [x.v for x in acc])


if __name__ == "__main__":
    unittest.main()
