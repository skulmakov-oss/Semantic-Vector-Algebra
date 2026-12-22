"""G1: golden.json and dependence_witness.json pass through the oracle (hand-computed values)."""
import unittest
from fractions import Fraction

from _common import OPS, Q, coupling_rows, fr, golden, witness
from sva import lift as L
from sva import weighted as W

G = golden()
WIT = witness()


def wq(xs):
    return W.WeightedQuad(fr(xs))


def ind(op, a, b):
    return list(L.lift2(op, L.declare_independent(wq(a), wq(b))).w)


def joint(op, d):
    return list(L.lift2(op, L.JointQuad2(coupling_rows(d))).w)


def cube(d):
    T = [[[Fraction(0)] * 4 for _ in range(4)] for _ in range(4)]
    for k, v in d.items():
        i, j, l = k.split(",")
        T[Q.index(i)][Q.index(j)][Q.index(l)] = Fraction(v)
    return L.JointQuad3(T)


class Golden(unittest.TestCase):
    def test_tables_match_oracle(self):
        for op in OPS:
            self.assertEqual(list(L.TABLES[op]), G["tables"][op], op)
            for i, x in enumerate(Q):
                for j, y in enumerate(Q):
                    out = L.lift2(op, L.declare_independent(W.embed(x), W.embed(y)))
                    self.assertEqual(out, W.embed(G["tables"][op][i][j]), (op, x, y))
        for x in Q:
            self.assertEqual(L.neg(W.embed(x)), W.embed(G["tables"]["neg"][x]), x)

    def test_units(self):
        for op, u in G["units"].items():
            for x in Q:
                self.assertEqual(L.lift2(op, L.declare_independent(W.embed(u), W.embed(x))), W.embed(x))

    def test_lift_ind_cases(self):
        for c in G["lift_ind"]:
            out = ind(c["op"], c["a"], c["b"])
            self.assertEqual(out, fr(c["out"]), c["id"])
            if "closed_pnc" in c:
                e = W.coords(W.WeightedQuad(out))
                self.assertEqual([e.p, e.n, e.c], fr(c["closed_pnc"]), c["id"])

    def test_negation(self):
        N = G["negation"]
        w = wq(N["w"])
        nw = L.neg(w)
        self.assertEqual(list(nw.w), fr(N["neg_w"]))
        e, ne = W.coords(w), W.coords(nw)
        self.assertEqual([e.p, e.n, e.c], fr(N["pnc"]))
        self.assertEqual([ne.p, ne.n, ne.c], fr(N["neg_pnc"]))
        self.assertEqual(W.dependence(w), W.dependence(nw))
        self.assertEqual(W.dependence(w), Fraction(N["delta"]))

    def test_de_morgan(self):
        D = G["de_morgan"]
        t = L.lift2("tand", L.JointQuad2(coupling_rows(D["J"])))
        self.assertEqual(list(t.w), fr(D["tand_J"]))
        self.assertEqual(list(L.neg(t).w), fr(D["neg_tand_J"]))
        self.assertEqual(joint("tor", D["J_neg"]), fr(D["tor_J_neg"]))

    def test_commutativity(self):
        C = G["commutativity"]
        J = coupling_rows(C["J"])
        JT = [[J[j][i] for j in range(4)] for i in range(4)]
        self.assertEqual(list(L.lift2(C["op"], L.JointQuad2(J)).w), fr(C["out_J"]))
        self.assertEqual(list(L.lift2(C["op"], L.JointQuad2(JT)).w), fr(C["out_JT"]))

    def test_associativity(self):
        A = G["associativity"]["ind"]
        a, b, c = wq(A["a"]), wq(A["b"]), wq(A["c"])
        op = A["op"]
        left = L.lift2(op, L.declare_independent(L.lift2(op, L.declare_independent(a, b)), c))
        right = L.lift2(op, L.declare_independent(a, L.lift2(op, L.declare_independent(b, c))))
        self.assertEqual(list(left.w), fr(A["out"]))
        self.assertEqual(list(right.w), fr(A["out"]))
        T3 = G["associativity"]["joint3"]
        T = cube(T3["T"])
        self.assertEqual(list(L.lift3(T3["op"], T, "left").w), fr(T3["out_left"]))
        self.assertEqual(list(L.lift3(T3["op"], T, "right").w), fr(T3["out_right"]))

    def test_k7_idempotence_redraw_vs_reuse(self):
        K = G["k7_laws"]
        a = wq(K["a"])
        for op, v in K["idempotence"].items():
            self.assertEqual(list(L.lift2(op, L.declare_independent(a, a)).w), fr(v["redraw"]), op)
            self.assertEqual(list(L.lift2(op, L.couple_diagonal(a)).w), fr(v["reuse"]), op)

    def test_k7_absorption_and_distributivity(self):
        K = G["k7_laws"]
        a = wq(K["a"])
        for e in K["absorption"]:
            o1, _, o2 = e["law"].replace("(", "").replace(")", "").split()[1:4]
            u = W.embed(e["u"])
            # redraw: second occurrence of a is an independent copy
            inner = L.lift2(o2, L.declare_independent(a, u))
            self.assertEqual(list(L.lift2(o1, L.declare_independent(a, inner)).w), fr(e["redraw"]), e["law"])
            # reuse: X o1 (X o2 u) under the diagonal coupling, enumerated on the support of a
            out = [Fraction(0)] * 4
            for i, x in enumerate(Q):
                if a.w[i]:
                    inner_x = L.lift2(o2, L.declare_independent(W.embed(x), u))
                    r = L.lift2(o1, L.declare_independent(W.embed(x), inner_x))
                    out = [s + a.w[i] * t for s, t in zip(out, r.w)]
            self.assertEqual(out, fr(e["reuse"]), e["law"])
            self.assertEqual(out, list(a.w), e["law"])
        for e in K["distributivity"]:
            o1, _, o2 = e["law"].split()
            Y, Z = W.embed(e["Y"]), W.embed(e["Z"])
            left = L.lift2(o1, L.declare_independent(a, L.lift2(o2, L.declare_independent(Y, Z))))
            xy = L.lift2(o1, L.declare_independent(a, Y))
            xz = L.lift2(o1, L.declare_independent(a, Z))
            redraw = L.lift2(o2, L.declare_independent(xy, xz))
            reuse = [Fraction(0)] * 4
            for i, x in enumerate(Q):
                if a.w[i]:
                    X = W.embed(x)
                    r = L.lift2(o2, L.declare_independent(L.lift2(o1, L.declare_independent(X, Y)),
                                                          L.lift2(o1, L.declare_independent(X, Z))))
                    reuse = [s + a.w[i] * t for s, t in zip(reuse, r.w)]
            self.assertEqual(list(left.w), fr(e["left"]), e["law"])
            self.assertEqual(list(redraw.w), fr(e["redraw_right"]), e["law"])
            self.assertEqual(reuse, fr(e["reuse_right"]), e["law"])
            self.assertNotEqual(list(redraw.w), list(left.w), e["law"])

    def test_k7_discrete_failures(self):
        K = G["k7_laws"]
        N, S = W.embed("N"), W.embed("S")
        self.assertEqual(L.lift2("tor", L.declare_independent(N, L.neg(N))), W.embed(K["excluded_middle"]["tor_with_neg"]))
        self.assertEqual(L.lift2("tand", L.declare_independent(S, L.neg(S))), W.embed(K["explosion"]["tand_with_neg"]))

    def test_k7_named_lifts(self):
        named = WIT["k7_named_lifts"]
        a = wq(named["operand_a"])
        ops = {"knowledge_join": "kjoin", "knowledge_meet": "kmeet", "truth_and": "tand", "truth_or": "tor"}
        for name, outs in named["outputs"].items():
            for cname, d in named["couplings"].items():
                J = L.JointQuad2(coupling_rows(d))
                self.assertEqual(L.joint_marginals(J), (a, a), cname)
                self.assertEqual(list(L.lift2(ops[name], J).w), fr(outs[cname]), (name, cname))

    def test_k8_between_operands(self):
        B = WIT["between_operands"]
        X, Y = wq(B["operand_a"]["w"]), wq(B["operand_b"]["w"])
        outs = set()
        for t in B["tables"]:
            J = L.JointQuad2(coupling_rows(t["nonzero"]))
            ra, rb = L.joint_marginals(J)
            self.assertEqual(list(ra.w), fr(t["row_marginal"]))
            self.assertEqual(list(rb.w), fr(t["col_marginal"]))
            self.assertEqual((ra, rb), (X, Y))
            out = L.lift2("kjoin", J, expect_a=X, expect_b=Y)
            self.assertEqual(list(out.w), fr(t["output"]), t["name"])
            outs.add(out.w)
        self.assertEqual(len(outs), 3)
        self.assertEqual(list(L.lift2("kjoin", L.declare_independent(X, Y)).w), fr(B["tables"][0]["output"]))


if __name__ == "__main__":
    unittest.main()
