"""SVA-03 experiment E3 (frozen in docs/spec/SVA-03-CONTRACT.md section 9 before execution).

Usage: python3 -I -B experiments/sva03/run_e3.py OUT_DIR
Writes OUT_DIR/metrics.json (exact checks and float measurements, compared byte for byte between
runs), OUT_DIR/timing.json (not compared), OUT_DIR/environment.json and
OUT_DIR/raw/float_chains.jsonl.gz (gzip mtime 0). Exit 0 iff no exact check failed.
Float results and timings are measurement only: no threshold, no claim.
"""
import gzip
import json
import os
import platform
import random
import statistics
import struct
import sys
import time
from fractions import Fraction

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src", "python"))
from sva import checker_lift as K2  # noqa: E402
from sva import checker_transform as K  # noqa: E402
from sva import lift as L  # noqa: E402
from sva import transform as T  # noqa: E402
from sva import weighted as W  # noqa: E402

OPS = ("kjoin", "kmeet", "tand", "tor")
KINDS = ("k_down", "k_up", "t_down", "t_up")
SEEDS = (20261222, 20261223, 20261224)
EXACT_NS = (2, 4, 8, 16, 32, 64)
FLOAT_EXTRA_NS = (128, 256)
FAMILIES = 20
Q = "NFTS"


def grid(D):
    for a in range(D + 1):
        for b in range(D + 1 - a):
            for c in range(D + 1 - a - b):
                yield (Fraction(a, D), Fraction(b, D), Fraction(c, D), Fraction(D - a - b - c, D))


def draw(rng):
    while True:
        m = [rng.randint(0, 1000) for _ in range(4)]
        s = sum(m)
        if s:
            return [Fraction(x, s) for x in m]


def all_families():
    """Exact families (n <= 64, same order as tests/sva03/_common.py), then, from the same per-seed
    stream, the extra float families n = 128, 256."""
    fams = []
    for seed in SEEDS:
        rng = random.Random(seed)
        for op in OPS:
            for n in EXACT_NS:
                for f in range(FAMILIES):
                    fams.append((seed, op, n, f, [draw(rng) for _ in range(n)]))
        for op in OPS:
            for n in FLOAT_EXTRA_NS:
                for f in range(FAMILIES):
                    fams.append((seed, op, n, f, [draw(rng) for _ in range(n)]))
    return fams


def part_basis():
    fails = n = 0
    for x in Q:
        for y in Q:
            pair = L.declare_independent(W.embed(x), W.embed(y))
            for op in OPS:
                n += 1
                fails += T.lift2_transform(op, pair) != L.lift2(op, pair)
    return {"cases": n, "T2_basis_fail": fails}


def part_grid(D=12):
    pts = [W.WeightedQuad(w) for w in grid(D)]
    c = dict.fromkeys(("T1_roundtrip_fail", "T1_checker_fail", "T6_duality_fail", "T2_oracle_fail",
                       "T2_sva02_checker_fail", "T2_C1_fail", "T2_transform_checker_fail"), 0)
    for a in pts:
        na = L.neg(a)
        for k in KINDS:
            g = T.zeta(a, k)
            c["T1_roundtrip_fail"] += T.mobius(g) != a or T.from_coordinates(list(g.g), k) != g
            c["T1_checker_fail"] += list(g.g) != K.transform(k, list(a.w)) or K.inverse(k, list(g.g)) != list(a.w)
            c["T6_duality_fail"] += T.neg_transformed(g) != T.zeta(na, T.DUAL_KIND[k])
    n = 0
    for a in pts:
        for b in pts:
            pair = L.declare_independent(a, b)
            for op in OPS:
                o = T.lift2_transform(op, pair)
                n += 1
                c["T2_oracle_fail"] += o != L.lift2(op, pair)
                c["T2_sva02_checker_fail"] += list(o.w) != K2.independent(op, list(a.w), list(b.w))
                c["T2_C1_fail"] += o != L.closed_form_ind(op, a, b)
                c["T2_transform_checker_fail"] += list(o.w) != K.lift_ind(op, list(a.w), list(b.w))
    return dict(D=D, points=len(pts), roundtrip_cases=len(pts) * 4, pair_op_cases=n, **c)


def part_domain(den=6):
    res = {}
    fails = 0
    for k in KINDS:
        inside = outside = 0
        r = range(den + 1)
        for x in r:
            for y in r:
                for z in r:
                    v = [Fraction(x, den), Fraction(y, den), Fraction(z, den)]
                    v.insert(T.NORMALISER[k], Fraction(1))
                    try:
                        T.from_coordinates(v, k)
                        ok = True
                    except W.SVAError:
                        ok = False
                    fails += ok != K.in_image(k, v)
                    inside += ok
                    outside += not ok
        res[k] = {"vectors": (den + 1) ** 3, "in_image": inside, "outside": outside}
    return {"den": den, "per_kind": res, "T4_classification_fail": fails}


def part_chains_exact(fams):
    fails = perm_fails = n = 0
    for seed, op, nn, f, ops_ in fams:
        if nn not in EXACT_NS:
            continue
        ws = [W.WeightedQuad(w) for w in ops_]
        r = T.reduce_ind(op, T.declare_independent_family(ws))
        acc = ws[0]
        for w in ws[1:]:
            acc = L.lift2(op, L.declare_independent(acc, w))
        fails += r != acc
        perm_fails += T.reduce_ind(op, T.declare_independent_family(list(reversed(ws)))) != r
        n += 1
    return {"families": n, "T5_fold_fail": fails, "T5_permutation_fail": perm_fails}


def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def ident(x):
    return x


def float_reduce(kind, vecs, rnd):
    passes = T.PASSES[kind]

    def z(v):
        v = list(v)
        for pairs in passes:
            for d, s in pairs:
                v[d] = rnd(v[d] + v[s])
        return v
    prod = z(vecs[0])
    for v in vecs[1:]:
        zz = z(v)
        prod = [rnd(x * y) for x, y in zip(prod, zz)]
    v = list(prod)
    for pairs in reversed(passes):
        for d, s in pairs:
            v[d] = rnd(v[d] - v[s])
    return v


IDX = {q: i for i, q in enumerate(Q)}


def float_table(op, a, b, rnd):
    tab = L.TABLES[op]
    acc = [0.0] * 4
    for i in range(4):
        for j in range(4):
            k = IDX[tab[i][j]]
            acc[k] = rnd(acc[k] + rnd(a[i] * b[j]))
    return acc


def float_fold(op, vecs, rnd):
    acc = vecs[0]
    for v in vecs[1:]:
        acc = float_table(op, acc, v, rnd)
    return acc


def errs(y, exact):
    abs_err = max(abs(Fraction(a) - e) for a, e in zip(y, exact))
    j = min(range(4), key=lambda i: exact[i])
    rel_small = (abs(Fraction(y[j]) - exact[j]) / exact[j]) if exact[j] > 0 else None
    drift = abs(sum(Fraction(a) for a in y) - 1)
    neg = sum(1 for a in y if a < 0)
    return abs_err, rel_small, drift, neg


def part_float(fams, raw_path):
    stats = {}
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    with open(raw_path, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0) as gz:
        for seed, op, n, f, ops_ in fams:
            kind = T.KIND_OF[op]
            exact = T._reduce_vec(kind, ops_)
            rec = {"seed": seed, "op": op, "n": n, "i": f}
            for prec, rnd in (("f64", ident), ("f32", f32)):
                vecs = [[rnd(float(x)) for x in w] for w in ops_]
                for path, y in (("transform", float_reduce(kind, vecs, rnd)), ("table", float_fold(op, vecs, rnd))):
                    a, r, d, ng = errs(y, exact)
                    key = f"{prec}_{path}_n{n}"
                    s = stats.setdefault(key, {"families": 0, "max_abs_err": 0.0, "max_rel_err_smallest": 0.0,
                                               "max_mass_drift": 0.0, "negative_components": 0, "rel_undefined": 0})
                    s["families"] += 1
                    s["max_abs_err"] = max(s["max_abs_err"], float(a))
                    if r is None:
                        s["rel_undefined"] += 1
                    else:
                        s["max_rel_err_smallest"] = max(s["max_rel_err_smallest"], float(r))
                    s["max_mass_drift"] = max(s["max_mass_drift"], float(d))
                    s["negative_components"] += ng
                    rec[f"{prec}_{path}"] = [repr(v) for v in y]
            rec["min_exact_mass"] = repr(float(min(exact)))
            gz.write((json.dumps(rec, sort_keys=True) + "\n").encode())
    return dict(sorted(stats.items()))


def part_corners():
    out = {}
    for j in range(1, 16):
        eps = Fraction(1, 10 ** j)
        w = [1 - 3 * eps, eps, eps, eps]
        row = {}
        for prec, rnd in (("f64", ident), ("f32", f32)):
            wf = [rnd(float(x)) for x in w]
            for k in KINDS:
                p = T.PASSES[k]
                v = list(wf)
                for pairs in p:
                    for d, s in pairs:
                        v[d] = rnd(v[d] + v[s])
                for pairs in reversed(p):
                    for d, s in pairs:
                        v[d] = rnd(v[d] - v[s])
                a, r, dr, ng = errs(v, w)
                row[f"{prec}_roundtrip_{k}"] = {"abs": float(a), "rel_smallest": float(r), "negative": ng}
            for op in OPS:
                exact = T._reduce_vec(T.KIND_OF[op], [w, w])
                for path, y in (("transform", float_reduce(T.KIND_OF[op], [wf, wf], rnd)),
                                ("table", float_table(op, wf, wf, rnd))):
                    a, r, dr, ng = errs(y, exact)
                    row[f"{prec}_{op}_{path}"] = {"abs": float(a), "rel_smallest": None if r is None else float(r),
                                                  "negative": ng}
        out[f"eps_1e-{j}"] = row
    return out


def timing(fams):
    rng = random.Random(7)
    batch = [[float(x) for x in draw(rng)] for _ in range(2001)]
    res = {}

    def med(fn):
        ts = []
        for _ in range(7):
            t0 = time.perf_counter()
            fn()
            ts.append(time.perf_counter() - t0)
        return {"median_s": statistics.median(ts), "min_s": min(ts), "max_s": max(ts), "reps": 7}
    for op in OPS:
        kind = T.KIND_OF[op]
        pairs = list(zip(batch[:-1], batch[1:]))
        res[f"binary_{op}_table_2000"] = med(lambda: [float_table(op, a, b, ident) for a, b in pairs])
        res[f"binary_{op}_transform_total_2000"] = med(lambda: [float_reduce(kind, [a, b], ident) for a, b in pairs])
        passes = T.PASSES[kind]

        def zeta_only():
            for a in batch[:2000]:
                v = list(a)
                for p in passes:
                    for d, s in p:
                        v[d] = v[d] + v[s]
        res[f"conversion_{op}_zeta_2000"] = med(zeta_only)
        for n in (2, 16, 256):
            chains = [batch[i:i + n] for i in range(0, 2000 - n, max(n, 50))][:20]
            res[f"chain_{op}_n{n}_table_x{len(chains)}"] = med(lambda: [float_fold(op, c, ident) for c in chains])
            res[f"chain_{op}_n{n}_transform_x{len(chains)}"] = med(lambda: [float_reduce(kind, c, ident) for c in chains])
    return res


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    fams = all_families()
    m = {"experiment": "SVA-03 E3", "contract": "docs/spec/SVA-03-CONTRACT.md section 9"}
    m["basis"] = part_basis()
    m["grid"] = part_grid()
    m["domain"] = part_domain()
    m["chains_exact"] = part_chains_exact(fams)
    m["float_chains"] = part_float(fams, os.path.join(out_dir, "raw", "float_chains.jsonl.gz"))
    m["float_corners"] = part_corners()
    fails = (m["basis"]["T2_basis_fail"] + sum(v for k, v in m["grid"].items() if k.endswith("_fail"))
             + m["domain"]["T4_classification_fail"] + m["chains_exact"]["T5_fold_fail"]
             + m["chains_exact"]["T5_permutation_fail"])
    m["exact_failures_total"] = fails
    m["float_note"] = "measurement only, no threshold, no claim (contract T8, section 9)"
    with open(os.path.join(out_dir, "metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(m, fh, indent=2, sort_keys=True)
    with open(os.path.join(out_dir, "timing.json"), "w", encoding="utf-8") as fh:
        json.dump({"note": "float64 pure Python, measurement only, not compared between runs, no speed claim",
                   "results": timing(fams)}, fh, indent=2, sort_keys=True)
    env = {"python": sys.version, "implementation": platform.python_implementation(),
           "platform": platform.platform(), "machine": platform.machine(), "flags_isolated": bool(sys.flags.isolated)}
    with open(os.path.join(out_dir, "environment.json"), "w", encoding="utf-8") as fh:
        json.dump(env, fh, indent=2, sort_keys=True)
    print(json.dumps({"exact_failures_total": fails}))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
