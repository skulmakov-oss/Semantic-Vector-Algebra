"""SVA-02 experiment E2 (frozen in docs/spec/SVA-02-CONTRACT.md section 9 before execution).

Usage: python3 -I -B experiments/sva02/run_e2.py OUT_DIR
Writes OUT_DIR/metrics.json, OUT_DIR/environment.json and OUT_DIR/raw/random_pairs.jsonl.gz
(gzip mtime fixed to 0 for byte-identical reruns). Exit 0 iff no exact check failed.
Float controls are measurement only (K9): no threshold, no claim.
"""
import gzip
import json
import os
import platform
import random
import struct
import sys
from fractions import Fraction
from itertools import combinations

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src", "python"))
from sva import checker_lift as K  # noqa: E402
from sva import lift as L  # noqa: E402
from sva import weighted as W  # noqa: E402

OPS = ("kjoin", "kmeet", "tand", "tor")
DUAL = {"tand": "tor", "tor": "tand", "kjoin": "kjoin", "kmeet": "kmeet"}
SEEDS = (20261218, 20261219, 20261220)
N_RANDOM = 10000
NEG_IDX = [0, 2, 1, 3]


def grid(D):
    for a in range(D + 1):
        for b in range(D + 1 - a):
            for c in range(D + 1 - a - b):
                yield (Fraction(a, D), Fraction(b, D), Fraction(c, D), Fraction(D - a - b - c, D))


def compositions(total, parts):
    for bars in combinations(range(total + parts - 1), parts - 1):
        prev, out = -1, []
        for b in bars:
            out.append(b - prev - 1)
            prev = b
        out.append(total + parts - 2 - prev)
        yield tuple(out)


def admissible(w):
    return all(x >= 0 for x in w) and sum(w) == 1


def outer(a, b):
    return [[a[i] * b[j] for j in range(4)] for i in range(4)]


def part_basis():
    tabs = K.tables()
    fails = n = 0
    Q = "NFTS"
    for i, x in enumerate(Q):
        n += 1
        fails += L.neg(W.embed(x)) != W.embed(tabs["neg"][x])
        for j, y in enumerate(Q):
            ex, ey = W.embed(x), W.embed(y)
            for op in OPS:
                want = W.embed(tabs[op][i][j])
                n += 2
                fails += L.lift2(op, L.declare_independent(ex, ey)) != want
                fails += L.lift2(op, L.JointQuad2(outer(ex.w, ey.w))) != want
    return {"checks": n, "K1_fail": fails}


def part_grid(D=12):
    pts = [W.WeightedQuad(w) for w in grid(D)]
    c = dict.fromkeys(("K2_fail", "K3_fail", "K4_checker_fail", "C1_fail", "sparse_fail", "K5_fail"), 0)
    n = 0
    for a in pts:
        na = L.neg(a)
        e, ne = W.coords(a), W.coords(na)
        c["K5_fail"] += (L.neg(na) != a) or ((ne.p, ne.n, ne.c) != (e.n, e.p, e.c)) or list(na.w) != K.neg(list(a.w))
        for b in pts:
            Jab = L.JointQuad2(outer(a.w, b.w))
            c["K3_fail"] += L.joint_marginals(Jab) != (a, b)
            pair = L.declare_independent(a, b)
            for op in OPS:
                o = L.lift2(op, pair)
                n += 1
                c["K2_fail"] += not admissible(o.w)
                c["K3_fail"] += o != L.lift2(op, Jab)
                c["K4_checker_fail"] += list(o.w) != K.independent(op, list(a.w), list(b.w))
                c["C1_fail"] += o != L.closed_form_ind(op, a, b)
                c["sparse_fail"] += o != L.lift2_sparse(op, Jab)
    return dict(D=D, points=len(pts), pairs=len(pts) ** 2, pair_op_cases=n, **c)


def part_couplings(den=6):
    c = dict.fromkeys(("K2_fail", "K5_de_morgan_fail", "K6_comm_fail", "checker_bits_fail", "sparse_fail"), 0)
    tables = n = 0
    for comp in compositions(den, 16):
        rows = [[Fraction(comp[4 * i + j], den) for j in range(4)] for i in range(4)]
        J = L.JointQuad2(rows)
        JT = L.JointQuad2([[rows[j][i] for j in range(4)] for i in range(4)])
        Jn = L.JointQuad2([[rows[NEG_IDX[i]][NEG_IDX[j]] for j in range(4)] for i in range(4)])
        tables += 1
        for op in OPS:
            o = L.lift2(op, J)
            n += 1
            c["K2_fail"] += not admissible(o.w)
            c["K6_comm_fail"] += o != L.lift2(op, JT)
            c["K5_de_morgan_fail"] += L.neg(o) != L.lift2(DUAL[op], Jn)
            c["checker_bits_fail"] += list(o.w) != K.joint(op, rows)
            c["sparse_fail"] += o != L.lift2_sparse(op, J)
    return dict(den=den, tables=tables, table_op_cases=n, **c)


def part_assoc(D=4, cube_den=2):
    pts = [W.WeightedQuad(w) for w in grid(D)]
    ind_fail = ind_n = 0
    for op in OPS:
        m = len(pts)
        ab = {(i, j): L.lift2(op, L.declare_independent(pts[i], pts[j])) for i in range(m) for j in range(m)}
        for i in range(m):
            for j in range(m):
                for k in range(m):
                    ind_n += 1
                    ind_fail += (L.lift2(op, L.declare_independent(ab[(i, j)], pts[k]))
                                 != L.lift2(op, L.declare_independent(pts[i], ab[(j, k)])))
    cube_fail = cube_n = cubes = 0
    for comp in compositions(cube_den, 64):
        T = L.JointQuad3([[[Fraction(comp[16 * i + 4 * j + k], cube_den) for k in range(4)] for j in range(4)] for i in range(4)])
        cubes += 1
        for op in OPS:
            cube_n += 1
            cube_fail += L.lift3(op, T, "left") != L.lift3(op, T, "right")
    return {"triple_D": D, "triple_points": len(pts), "triple_op_cases": ind_n, "K6_assoc_ind_fail": ind_fail,
            "cube_den": cube_den, "cubes": cubes, "cube_op_cases": cube_n, "K6_assoc_lift3_fail": cube_fail}


def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def float_lift(op, a, b, rnd):
    tab = L.TABLES[op]
    out = [0.0] * 4
    for i in range(4):
        for j in range(4):
            k = "NFTS".index(tab[i][j])
            out[k] = rnd(out[k] + rnd(a[i] * b[j]))
    return out


def part_random(raw_path):
    res = {}
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    with open(raw_path, "wb") as raw_fh:
        with gzip.GzipFile(fileobj=raw_fh, mode="wb", mtime=0) as gz:
            for seed in SEEDS:
                rng = random.Random(seed)

                def draw():
                    while True:
                        m = [rng.randint(0, 1000) for _ in range(4)]
                        if sum(m):
                            s = sum(m)
                            return W.WeightedQuad([Fraction(x, s) for x in m])

                s = dict(pairs=0, exact_fail=0, max_err_f64=0.0, max_err_f32=0.0, neg_f64=0, neg_f32=0)
                for idx in range(N_RANDOM):
                    a, b = draw(), draw()
                    s["pairs"] += 1
                    a64, b64 = [float(x) for x in a.w], [float(x) for x in b.w]
                    a32, b32 = [f32(x) for x in a64], [f32(x) for x in b64]
                    for op in OPS:
                        o = L.lift2(op, L.declare_independent(a, b))
                        s["exact_fail"] += (list(o.w) != K.independent(op, list(a.w), list(b.w))
                                            or o != L.closed_form_ind(op, a, b) or not admissible(o.w))
                        y64 = float_lift(op, a64, b64, lambda x: x)
                        y32 = float_lift(op, a32, b32, f32)
                        e64 = max(abs(Fraction(y) - x) for y, x in zip(y64, o.w))
                        e32 = max(abs(Fraction(y) - x) for y, x in zip(y32, o.w))
                        s["max_err_f64"] = max(s["max_err_f64"], float(e64))
                        s["max_err_f32"] = max(s["max_err_f32"], float(e32))
                        s["neg_f64"] += sum(1 for y in y64 if y < 0)
                        s["neg_f32"] += sum(1 for y in y32 if y < 0)
                        gz.write((json.dumps({"seed": seed, "i": idx, "op": op, "a": [str(x) for x in a.w],
                                              "b": [str(x) for x in b.w], "out": [str(x) for x in o.w],
                                              "f64": [repr(y) for y in y64], "f32": [repr(y) for y in y32]},
                                             sort_keys=True) + "\n").encode())
                res[str(seed)] = s
    return res


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    metrics = {"experiment": "SVA-02 E2", "contract": "docs/spec/SVA-02-CONTRACT.md section 9"}
    metrics["basis"] = part_basis()
    metrics["grid"] = part_grid()
    metrics["couplings"] = part_couplings()
    metrics["associativity"] = part_assoc()
    metrics["random"] = part_random(os.path.join(out_dir, "raw", "random_pairs.jsonl.gz"))
    fails = (metrics["basis"]["K1_fail"]
             + sum(v for k, v in metrics["grid"].items() if k.endswith("_fail"))
             + sum(v for k, v in metrics["couplings"].items() if k.endswith("_fail"))
             + metrics["associativity"]["K6_assoc_ind_fail"] + metrics["associativity"]["K6_assoc_lift3_fail"]
             + sum(s["exact_fail"] for s in metrics["random"].values()))
    metrics["exact_failures_total"] = fails
    metrics["float_controls_note"] = "K9: measurement only, no threshold, no claim"
    with open(os.path.join(out_dir, "metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2, sort_keys=True)
    env = {"python": sys.version, "implementation": platform.python_implementation(),
           "platform": platform.platform(), "machine": platform.machine(), "argv": sys.argv,
           "flags_isolated": bool(sys.flags.isolated)}
    with open(os.path.join(out_dir, "environment.json"), "w", encoding="utf-8") as fh:
        json.dump(env, fh, indent=2, sort_keys=True)
    print(json.dumps({"exact_failures_total": fails}))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
