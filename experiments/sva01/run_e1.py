"""SVA-01 experiment E1 (protocol frozen in docs/spec/SVA-01-CONTRACT.md section 7).

Usage: python3 -I experiments/sva01/run_e1.py OUT_DIR
Writes OUT_DIR/metrics.json and OUT_DIR/raw/*.jsonl.gz. Exit 0 iff no falsification fired.
"""
import gzip
import itertools
import json
import os
import random
import statistics
import struct
import sys
from collections import defaultdict
from fractions import Fraction

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src", "python"))
from sva import weighted as W  # noqa: E402

U64 = 2.0 ** -53
U32 = 2.0 ** -24
BOUND64 = 5 * U64 + 4 * U64 * U64
BOUND32 = 5 * U32 + 4 * U32 * U32
SEEDS = (1, 2, 3)
N_RANDOM = 100000
DS = (12, 24, 60)


def grid(D):
    for a in range(D + 1):
        for b in range(D + 1 - a):
            for c in range(D + 1 - a - b):
                yield (Fraction(a, D), Fraction(b, D), Fraction(c, D), Fraction(D - a - b - c, D))


def grid_part():
    out = {}
    for D in DS:
        n = rt_fail = interval_fail = identity_fail = 0
        delta_zero = 0
        max_abs = Fraction(0)
        maximizers = []
        tv_sum = Fraction(0)
        fibers = defaultdict(list)
        for w in grid(D):
            n += 1
            wq = W.WeightedQuad(w)
            e = W.coords(wq)
            m = W.marginals(wq)
            if W.reconstruct(e) != wq:
                rt_fail += 1
            lo, hi = W.joint_interval(m)
            if not lo <= e.c <= hi:
                interval_fail += 1
            d = W.dependence(wq)
            ind = W.independent_completion(m).w
            if tuple(a - b for a, b in zip(w, ind)) != (d, -d, -d, d):
                identity_fail += 1
            if d == 0:
                delta_zero += 1
            if abs(d) > max_abs:
                max_abs, maximizers = abs(d), [w]
            elif abs(d) == max_abs:
                maximizers.append(w)
            tv_sum += 2 * abs(d)
            fibers[(m.p, m.n)].append(e.c)
        fiber_mismatch = 0
        nondegenerate = 0
        for (p, n_), cs in fibers.items():
            lo, hi = W.joint_interval(W.Marginals([p, n_]))
            if (min(cs), max(cs)) != (lo, hi):
                fiber_mismatch += 1
            if lo < hi:
                nondegenerate += 1
        out[str(D)] = {
            "points": n,
            "round_trip_failures": rt_fail,
            "interval_violations": interval_fail,
            "h3_identity_failures": identity_fail,
            "delta_zero_points": delta_zero,
            "delta_zero_fraction": delta_zero / n,
            "two_channel_exact_fraction": delta_zero / n,
            "max_abs_delta": str(max_abs),
            "maximizers": [[str(x) for x in w] for w in maximizers],
            "mean_total_variation_two_channel": float(tv_sum / n),
            "distinct_marginal_pairs": len(fibers),
            "points_per_marginal_pair": n / len(fibers),
            "nondegenerate_fibers": nondegenerate,
            "fiber_endpoint_mismatches": fiber_mismatch,
        }
    return out


def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def pipeline(w, rnd):
    wN, wF, wT, wS = w
    p = rnd(wT + wS)
    n = rnd(wF + wS)
    c = wS
    r1 = rnd(1.0 - p)
    r2 = rnd(r1 - n)
    return (rnd(r2 + c), rnd(n - c), rnd(p - c), c)


def exact_pipeline(w):
    wN, wF, wT, wS = (Fraction(x) for x in w)
    p, n, c = wT + wS, wF + wS, wS
    return (1 - p - n + c, n - c, p - c, c), p, n


def float_check(w, rnd, bound):
    got = pipeline(w, rnd)
    ref, p, n = exact_pipeline(w)
    errs = [abs(Fraction(g) - r) for g, r in zip(got, ref)]
    pre_ok = p <= 1 and n <= 1
    return {
        "max_err": float(max(errs)),
        "bound_violation": pre_ok and max(errs) > Fraction(bound),
        "precondition_ok": pre_ok,
        "negatives": sum(1 for g in got if g < 0),
        "sum_defect": float(abs(sum(Fraction(x) for x in w) - 1)),
        "got": got,
    }


def dirichlet(rng):
    xs = [rng.expovariate(1.0) for _ in range(4)]
    s = sum(xs)
    return tuple(x / s for x in xs)


def quantiles(xs):
    xs = sorted(xs)
    k = len(xs)
    return {f"q{q}": xs[min(k - 1, int(q * k))] for q in (0.5, 0.9, 0.99)} | {"max": xs[-1]}


def random_part(raw_dir):
    out = {}
    for seed in SEEDS:
        rng = random.Random(seed)
        acc = {"f64": [], "f32": []}
        stats = {k: {"bound_violations": 0, "precondition_failures": 0, "negative_components": 0,
                     "samples_with_negative": 0} for k in acc}
        deltas, defects = [], []
        path = os.path.join(raw_dir, f"random_seed{seed}.jsonl.gz")
        with gzip.open(path, "wt", encoding="utf-8") as raw:
            for i in range(N_RANDOM):
                w = dirichlet(rng)
                w32 = tuple(f32(x) for x in w)
                r64 = float_check(w, float, BOUND64)
                r32 = float_check(w32, f32, BOUND32)
                for k, r in (("f64", r64), ("f32", r32)):
                    acc[k].append(r["max_err"])
                    s = stats[k]
                    s["bound_violations"] += r["bound_violation"]
                    s["precondition_failures"] += not r["precondition_ok"]
                    s["negative_components"] += r["negatives"]
                    s["samples_with_negative"] += r["negatives"] > 0
                d = w[3] - (w[2] + w[3]) * (w[1] + w[3])
                deltas.append(abs(d))
                defects.append(r64["sum_defect"])
                raw.write(json.dumps({"i": i, "w": [x.hex() for x in w], "err64": r64["max_err"],
                                      "err32": r32["max_err"], "neg64": r64["negatives"],
                                      "neg32": r32["negatives"], "abs_delta": abs(d)}) + "\n")
        out[str(seed)] = {
            "samples": N_RANDOM,
            "f64": stats["f64"] | {"max_err": max(acc["f64"]), "max_err_over_u": max(acc["f64"]) / U64,
                                   "bound": BOUND64},
            "f32": stats["f32"] | {"max_err": max(acc["f32"]), "max_err_over_u": max(acc["f32"]) / U32,
                                   "bound": BOUND32},
            "abs_delta_quantiles": quantiles(deltas),
            "abs_delta_mean": statistics.fmean(deltas),
            "fraction_abs_delta_below_1e-3": sum(1 for d in deltas if d < 1e-3) / N_RANDOM,
            "input_sum_defect_max": max(defects),
        }
    return out


def stress_part(raw_dir):
    masses = [Fraction(0), Fraction(1e-300), Fraction(5e-324), Fraction(1e-17), 1 - Fraction(1e-17)]
    rows = []
    viol = neg = cases = flushed = 0
    for combo in itertools.product(masses, repeat=4):
        tot = sum(combo)
        if tot == 0:
            continue
        w_exact = tuple(x / tot for x in combo)
        w = tuple(float(x) for x in w_exact)
        r = float_check(w, float, BOUND64)
        cases += 1
        viol += r["bound_violation"]
        neg += r["negatives"] > 0
        lost = sum(1 for g, x in zip(r["got"], w) if x > 0 and g == 0)
        flushed += lost > 0
        rows.append({"w_float_hex": [x.hex() for x in w], "max_err": r["max_err"],
                     "negatives": r["negatives"], "precondition_ok": r["precondition_ok"],
                     "masses_flushed_to_zero": lost, "sum_defect": r["sum_defect"]})
    with gzip.open(os.path.join(raw_dir, "stress.jsonl.gz"), "wt", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    return {"cases": cases, "bound_violations": viol, "cases_with_negative_component": neg,
            "cases_with_positive_mass_flushed_to_zero": flushed,
            "max_err": max(r["max_err"] for r in rows),
            "precondition_failures": sum(not r["precondition_ok"] for r in rows)}


def main(out_dir):
    raw_dir = os.path.join(out_dir, "raw")
    os.makedirs(raw_dir, exist_ok=True)
    metrics = {"protocol": "docs/spec/SVA-01-CONTRACT.md#7", "grid": grid_part(),
               "random": random_part(raw_dir), "stress": stress_part(raw_dir)}
    g = metrics["grid"]
    falsified = []
    for D, r in g.items():
        if r["round_trip_failures"] or r["interval_violations"] or r["h3_identity_failures"] \
                or r["fiber_endpoint_mismatches"] or Fraction(r["max_abs_delta"]) > Fraction(1, 4):
            falsified.append(f"grid D={D}")
        if sorted(r["maximizers"]) != sorted([["1/2", "0", "0", "1/2"], ["0", "1/2", "1/2", "0"]]):
            falsified.append(f"H3 maximizers D={D}")
    for s, r in metrics["random"].items():
        if r["f64"]["bound_violations"] or r["f32"]["bound_violations"]:
            falsified.append(f"H7 seed {s}")
    if metrics["stress"]["bound_violations"]:
        falsified.append("H7 stress")
    metrics["falsified"] = falsified
    with open(os.path.join(out_dir, "metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2, sort_keys=True)
    print(json.dumps({"falsified": falsified}))
    return 1 if falsified else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
