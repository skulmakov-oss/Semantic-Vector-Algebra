"""G1: fixtures/sva03/golden.json passes through the oracle and through the independent checker."""
import unittest
from fractions import Fraction

from _common import KINDS, OPS, Q, fr, golden
from sva import checker_transform as K
from sva import lift as L
from sva import transform as T
from sva import weighted as W

G = golden()


def wq(xs):
    return W.WeightedQuad(fr(xs))


def e(s):
    return W.embed(s)


class Golden(unittest.TestCase):
    def test_kind_map_and_normalisers(self):
        self.assertEqual(T.KIND_OF, G["kind_of_op"])
        for op in OPS:
            self.assertEqual(T.kind_of(op), G["kind_of_op"][op])
            self.assertEqual(K.kind_for(op), G["kind_of_op"][op])
        for k in KINDS:
            self.assertEqual(Q[T.NORMALISER[k]], G["normalising_coordinate"][k])
            self.assertEqual(K.normaliser(k), G["normalising_coordinate"][k])

    def test_matrices(self):
        for k in KINDS:
            self.assertEqual(T.matrix(k), G["matrices"][k]["Z"], k)
            self.assertEqual(T.matrix(k, inverse=True), G["matrices"][k]["M"], k)
            self.assertEqual(K.matrix(k), G["matrices"][k]["Z"], k)

    def test_zeta_example(self):
        z = G["zeta_example"]
        w = wq(z["w"])
        for k in KINDS:
            g = T.zeta(w, k)
            self.assertEqual((g.kind, list(g.g)), (k, fr(z[k])), k)
            self.assertEqual(T.mobius(g), w, k)
            self.assertEqual(K.transform(k, list(w.w)), fr(z[k]), k)
            self.assertEqual(K.inverse(k, fr(z[k])), list(w.w), k)

    def test_convolution(self):
        for c in G["convolution"]:
            a, b = wq(c["a"]), wq(c["b"])
            k = c["kind"]
            za, zb = T.zeta(a, k), T.zeta(b, k)
            self.assertEqual(list(za.g), fr(c["Za"]))
            self.assertEqual(list(zb.g), fr(c["Zb"]))
            p = T.tmul(za, zb)
            self.assertEqual(list(p.g), fr(c["product"]), c["op"])
            self.assertEqual(list(T.mobius(p).w), fr(c["out"]), c["op"])
            self.assertEqual(list(T.lift2_transform(c["op"], L.declare_independent(a, b)).w), fr(c["out"]))
            self.assertEqual(K.lift_ind(c["op"], list(a.w), list(b.w)), fr(c["out"]))

    def test_orientation_counterexamples(self):
        for c in G["orientation_counterexamples"]:
            k = c["wrong_kind"]
            out = L.lift2(c["op"], L.declare_independent(e(c["x"]), e(c["y"])))
            self.assertEqual(out, e(c["out_state"]))
            zo = T.zeta(out, k)
            prod = T.tmul(T.zeta(e(c["x"]), k), T.zeta(e(c["y"]), k))
            self.assertEqual(list(zo.g), fr(c["Z_out"]))
            self.assertEqual(list(prod.g), fr(c["product"]))
            self.assertNotEqual(zo.g, prod.g)
            self.assertEqual([s for s in Q if T.zeta(e(s), k).g == prod.g], c["product_is_Z_of"])
            self.assertNotEqual(T.kind_of(c["op"]), k)

    def test_dependence_counterexample(self):
        d = G["dependence_counterexample"]
        a, b = wq(d["a"]), wq(d["b"])
        J = [[Fraction(0)] * 4 for _ in range(4)]
        for key, m in d["J1"].items():
            i, j = key.split(",")
            J[Q.index(i)][Q.index(j)] = Fraction(m)
        J1 = L.JointQuad2(J)
        out = L.lift2("kjoin", J1, expect_a=a, expect_b=b)
        self.assertEqual(list(out.w), fr(d["out_J1"]))
        self.assertEqual(list(T.zeta(out, "k_down").g), fr(d["Z_out_J1"]))
        prod = T.tmul(T.zeta(a, "k_down"), T.zeta(b, "k_down"))
        self.assertEqual(list(prod.g), fr(d["product_ZaZb"]))
        self.assertNotEqual(list(prod.g), fr(d["Z_out_J1"]))
        self.assertEqual(list(T.lift2_transform("kjoin", L.declare_independent(a, b)).w), fr(d["out_independent"]))
        with self.assertRaises(W.SVAError) as cm:
            T.lift2_transform("kjoin", J1)
        self.assertEqual(cm.exception.code, "DOMAIN")

    def test_negation_duality(self):
        nd = G["negation_duality"]
        w = wq(nd["w"])
        nw = L.neg(w)
        self.assertEqual(list(nw.w), fr(nd["neg_w"]))
        self.assertEqual(list(T.zeta(nw, "k_down").g), fr(nd["k_down_neg_w"]))
        self.assertEqual(list(T.neg_transformed(T.zeta(w, "k_down")).g), fr(nd["k_down_w_at_neg_x"]))
        self.assertEqual(list(T.zeta(nw, "t_up").g), fr(nd["t_up_neg_w"]))
        g = T.neg_transformed(T.zeta(w, "t_down"))
        self.assertEqual((g.kind, list(g.g)), ("t_up", fr(nd["t_down_w_at_neg_x"])))

    def test_chain3(self):
        ch = G["chain3"]
        ops = [wq(o) for o in ch["operands"]]
        fam = T.declare_independent_family(ops)
        self.assertEqual(list(T.reduce_ind(ch["op"], fam).w), fr(ch["out"]))
        p = T.tmul(T.tmul(T.zeta(ops[0], "k_down"), T.zeta(ops[1], "k_down")), T.zeta(ops[2], "k_down"))
        self.assertEqual(list(p.g), fr(ch["product"]))

    def test_image_domain(self):
        for c in G["image_domain"]:
            if c["expect"] == "ok":
                g = T.from_coordinates(fr(c["g"]), c["kind"])
                self.assertEqual(list(T.mobius(g).w), fr(c["w"]), c["id"])
                self.assertTrue(K.in_image(c["kind"], fr(c["g"])))
            else:
                with self.assertRaises(W.SVAError) as cm:
                    T.from_coordinates(fr(c["g"]), c["kind"])
                self.assertEqual(cm.exception.code, c["expect"], c["id"])
                self.assertFalse(K.in_image(c["kind"], fr(c["g"])))

    def test_cancellation_corner(self):
        cc = G["cancellation_corner"]
        w = wq(cc["w"])
        g = T.zeta(w, "k_down")
        self.assertEqual(list(g.g), fr(cc["k_down"]))
        self.assertEqual(T.mobius(g).w[3], Fraction(cc["eps"]))


if __name__ == "__main__":
    unittest.main()
