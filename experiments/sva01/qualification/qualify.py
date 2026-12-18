"""SVA-01 independent qualification of PR #2 at 4480ff9 (OWNER dispatch 2026-12-18).

Independent of src/python/sva: this file re-derives every quantity from the contract text with
its own code (Fraction, numpy float32 for native binary32). It never imports the oracle.
Usage: python3 -I qualify.py REPO_AT_4480ff9 OUT_DIR
Exit 0 iff every qualification check passes.
"""
import gzip
import hashlib
import io
import itertools
import json
import os
import random
import struct
import sys
from collections import defaultdict
from fractions import Fraction as Fr

import numpy as np

U64, U32 = Fr(1, 2 ** 53), Fr(1, 2 ** 24)
BOUND64, BOUND32 = 5 * U64 + 4 * U64 ** 2, 5 * U32 + 4 * U32 ** 2
SEEDS = (2026121801, 2026121802, 2026121803)  # disjoint from E1 seeds 1, 2, 3
CHECKS = []


def check(name, ok, detail=None):
    CHECKS.append({"check": name, "pass": bool(ok), "detail": detail})
    return ok


# ---------- independent formulas (from contract text) ----------
def pnc(w):
    wN, wF, wT, wS = w
    return wT + wS, wF + wS, wS


def recon(p, n, c):
    return (1 - p - n + c, n - c, p - c, c)


def delta(w):
    p, n, c = pnc(w)
    return c - p * n


def indep(p, n):
    return ((1 - p) * (1 - n), (1 - p) * n, p * (1 - n), p * n)


def simplex(D):
    for a in range(D + 1):
        for b in range(D + 1 - a):
            for c in range(D + 1 - a - b):
                yield (Fr(a, D), Fr(b, D), Fr(c, D), Fr(D - a - b - c, D))


# ---------- Q1: proofs P1-P7 ----------
def q1_proofs():
    pts = [Fr(k) for k in (0, 1, 2)]
    # P1 / P3 identities are polynomials of degree <= 2 in each free variable once w_N = 1 - wF - wT - wS.
    # A polynomial of degree <= 2 per variable that vanishes on a 3x3x3 grid is identically zero,
    # so these finite checks prove the identities over all reals (not only on the simplex).
    ok1 = ok1b = ok3 = ok3b = True
    for wF, wT, wS in itertools.product(pts, repeat=3):
        w = (1 - wF - wT - wS, wF, wT, wS)
        p, n, c = pnc(w)
        ok1 &= recon(p, n, c) == w
        d = delta(w)
        ok3 &= tuple(a - b for a, b in zip(w, indep(p, n))) == (d, -d, -d, d)
        ok3b &= d == w[0] * w[3] - w[1] * w[2]
    for p, n, c in itertools.product(pts, repeat=3):
        ok1b &= pnc(recon(p, n, c)) == (p, n, c)
    check("P1 coords->reconstruct identity (polynomial, exact)", ok1)
    check("P1 reconstruct->coords identity (polynomial, exact)", ok1b)
    check("P3 w - indep = delta(1,-1,-1,1) (polynomial, exact)", ok3)
    check("P3 delta = wN*wS - wF*wT (polynomial, exact)", ok3b)

    # P1 polytope: vertices of {c>=0, c>=p+n-1, c<=p, c<=n} are exactly coords of the 4 quad vertices
    planes = [((0, 0, 1), 0), ((-1, -1, 1), -1), ((1, 0, -1), 0), ((0, 1, -1), 0)]  # a.x >= b

    def feasible(x):
        return all(sum(Fr(ai) * xi for ai, xi in zip(a, x)) >= b for a, b in planes)

    def solve3(rows):
        m = [[Fr(v) for v in a] + [Fr(b)] for a, b in rows]
        for col in range(3):
            piv = next((r for r in range(col, 3) if m[r][col] != 0), None)
            if piv is None:
                return None
            m[col], m[piv] = m[piv], m[col]
            for r in range(3):
                if r != col and m[r][col] != 0:
                    f = m[r][col] / m[col][col]
                    m[r] = [x - f * y for x, y in zip(m[r], m[col])]
        return tuple(m[i][3] / m[i][i] for i in range(3))

    verts = set()
    for tri in itertools.combinations(planes, 3):
        x = solve3(tri)
        if x is not None and feasible(x):
            verts.add(x)
    expected = {pnc(tuple(Fr(int(i == j)) for i in range(4))) for j in range(4)}
    check("P1 polytope vertices == images of N,F,T,S", verts == expected, sorted(map(lambda v: list(map(str, v)), verts)))
    # implied box
    check("P1 polytope implies p,n in [0,1] (vertex hull)", all(0 <= v[0] <= 1 and 0 <= v[1] <= 1 for v in verts))

    # P2 fiber: endpoints feasible, epsilon outside infeasible when the fiber is a segment
    D, eps = 60, Fr(1, 3600 * 7)
    ok_end = ok_out = ok_deg = True
    for i in range(D + 1):
        for j in range(D + 1):
            p, n = Fr(i, D), Fr(j, D)
            lo, hi = max(Fr(0), p + n - 1), min(p, n)
            ok_end &= lo <= hi and all(x >= 0 for x in recon(p, n, lo)) and all(x >= 0 for x in recon(p, n, hi))
            ok_out &= any(x < 0 for x in recon(p, n, lo - eps)) and any(x < 0 for x in recon(p, n, hi + eps))
            ok_deg &= (lo == hi) == (p in (0, 1) or n in (0, 1))
    check("P2 both fiber endpoints admissible on 61x61 marginal lattice", ok_end)
    check("P2 epsilon beyond either endpoint inadmissible", ok_out)
    check("P2 fiber degenerate iff p or n in {0,1}", ok_deg)

    # P3 bound: AM-GM steps checked on D=120 grid; maximizers exactly A, B
    best, arg, ok_am = Fr(0), [], True
    for w in simplex(120):
        d = delta(w)
        ok_am &= w[0] * w[3] <= ((w[0] + w[3]) / 2) ** 2 <= Fr(1, 4) and w[1] * w[2] <= Fr(1, 4)
        if abs(d) > best:
            best, arg = abs(d), [w]
        elif abs(d) == best:
            arg.append(w)
    A, B = (Fr(1, 2), Fr(0), Fr(0), Fr(1, 2)), (Fr(0), Fr(1, 2), Fr(1, 2), Fr(0))
    check("P3 AM-GM chain holds on D=120 grid", ok_am)
    check("P3 max |delta| = 1/4 attained only at A and B (D=120)", best == Fr(1, 4) and sorted(arg) == sorted([A, B]))
    check("P3 delta(A)=+1/4, delta(B)=-1/4", delta(A) == Fr(1, 4) and delta(B) == -Fr(1, 4))

    # P4, P5 direct
    import math
    def H(w):
        return -sum(float(x) * math.log2(float(x)) for x in w if x)
    S, N, Uf = (0, 0, 0, Fr(1)), (Fr(1), 0, 0, 0), (Fr(1, 4),) * 4
    check("P4 readouts distinct", H(S) == 0 and S[3] == 1 and H(N) == 0 and N[0] == 1 and abs(H(Uf) - 2) < 1e-12)
    bits = {"N": (0, 0), "F": (0, 1), "T": (1, 0), "S": (1, 1)}
    ok5 = all(pnc(tuple(Fr(int(i == k)) for i in range(4)))[:2] == bits[q] for k, q in enumerate("NFTS"))
    check("P5 vertex marginals equal discrete evidence bits", ok5)
    check("P6 categorical over 4 labels is the same simplex (definitional, no test)", True, "not machine-checkable; recorded")


# ---------- Q2: regenerate grids ----------
def q2_grids(recorded):
    out = {}
    for D in (12, 24, 60):
        n = dz = rt = iv = idf = 0
        mx, arg, tv = Fr(0), [], Fr(0)
        fib = defaultdict(list)
        for w in simplex(D):
            n += 1
            p, q, c = pnc(w)
            rt += recon(p, q, c) != w
            lo, hi = max(Fr(0), p + q - 1), min(p, q)
            iv += not lo <= c <= hi
            d = delta(w)
            idf += tuple(a - b for a, b in zip(w, indep(p, q))) != (d, -d, -d, d)
            dz += d == 0
            if abs(d) > mx:
                mx, arg = abs(d), [w]
            elif abs(d) == mx:
                arg.append(w)
            tv += 2 * abs(d)
            fib[(p, q)].append(c)
        mism = sum((min(cs), max(cs)) != (max(Fr(0), p + q - 1), min(p, q)) for (p, q), cs in fib.items())
        nondeg = sum(max(Fr(0), p + q - 1) < min(p, q) for (p, q) in fib)
        mine = {"points": n, "round_trip_failures": rt, "interval_violations": iv, "h3_identity_failures": idf,
                "delta_zero_points": dz, "max_abs_delta": str(mx),
                "maximizers": sorted([[str(x) for x in w] for w in arg]),
                "mean_total_variation_two_channel": float(tv / n), "distinct_marginal_pairs": len(fib),
                "nondegenerate_fibers": nondeg, "fiber_endpoint_mismatches": mism}
        rec = recorded["grid"][str(D)]
        diffs = {k: (v, rec.get(k)) for k, v in mine.items()
                 if (sorted(rec[k]) if k == "maximizers" else rec.get(k)) != v}
        out[str(D)] = {"regenerated": mine, "differences_vs_recorded": diffs}
        check(f"Q2 grid D={D} regenerated equals recorded E1 metrics", not diffs, diffs or None)
    return out


# ---------- Q3: hashes ----------
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def q3_hashes(repo, runs_root):
    res = {}
    ev = os.path.join(repo, "evidence", "SVA-01")
    bad = []
    for line in open(os.path.join(ev, "SHA256SUMS")):
        digest, name = line.split(maxsplit=1)
        name = name.strip()
        if sha(os.path.join(ev, name)) != digest:
            bad.append(name)
    check("Q3 evidence/SVA-01/SHA256SUMS verifies at 4480ff9", not bad, bad or None)
    bad = []
    for line in open(os.path.join(ev, "e1_raw_sha256.txt")):
        digest, name = line.split(maxsplit=1)
        p = os.path.join(runs_root, name.strip())
        if not os.path.exists(p) or sha(p) != digest:
            bad.append(name.strip())
    check("Q3 E1 raw outputs (run-a, run-b) match recorded SHA256", not bad, bad or None)
    gold = os.path.join(repo, "fixtures", "sva01", "golden.json")
    res["golden_sha256"] = sha(gold)
    res["contract_sha256"] = sha(os.path.join(repo, "docs", "spec", "SVA-01-CONTRACT.md"))
    # golden values recomputed independently
    G = json.load(open(gold))
    okv = True
    for c in G["valid"]:
        w = tuple(Fr(x) for x in c["w"])
        p, n, cc = pnc(w)
        lo, hi = max(Fr(0), p + n - 1), min(p, n)
        vert = next((q for q, x in zip("NFTS", w) if x == 1), None)
        okv &= sum(w) == 1 and (str(p), str(n), str(cc), str(lo), str(hi), str(delta(w))) == \
            tuple(str(Fr(c[k])) for k in ("p", "n", "c", "lo", "hi", "delta")) and vert == c["vertex"]
    for c in G["invalid_coords"]:
        okv &= any(x < 0 for x in recon(*(Fr(x) for x in c["e"])))
    for c in G["invalid_weighted"]:
        w = [Fr(x) for x in c["w"]]
        code = "ARITY" if len(w) != 4 else "NEGATIVE" if any(x < 0 for x in w) else "SUM" if sum(w) != 1 else None
        okv &= code == c["code"]
    check("Q3 golden fixture values recomputed independently", okv)
    return res


# ---------- Q5: boundary float sweep ----------
def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def pipe(w, rnd, one):
    wN, wF, wT, wS = w
    p, n, c = rnd(wT + wS), rnd(wF + wS), wS
    return (rnd(rnd(rnd(one - p) - n) + c), rnd(n - c), rnd(p - c), c)


def pipe_np32(w):
    a = np.array(w, dtype=np.float32)
    wN, wF, wT, wS = a
    p, n, c = np.float32(wT + wS), np.float32(wF + wS), wS
    return tuple(float(x) for x in (np.float32(np.float32(np.float32(np.float32(1) - p) - n) + c),
                                    np.float32(n - c), np.float32(p - c), c))


def exact_err(w, got):
    ref = recon(*pnc(tuple(Fr(x) for x in w)))
    return max(abs(Fr(g) - r) for g, r in zip(got, ref)), ref


def families(rng):
    one = 1.0
    # vertices and their neighbourhoods
    for k in range(1, 1075):
        e = 2.0 ** -k
        for v in range(4):
            for o in range(4):
                if o != v:
                    w = [0.0] * 4
                    w[v], w[o] = one - e, e
                    yield "vertex_neighbourhood", tuple(w)
    # edges, faces, interior with seeded random
    for _ in range(20000):
        for k in (2, 3, 4):
            idx = rng.sample(range(4), k)
            xs = [rng.random() ** rng.choice((1, 4, 16)) for _ in idx]
            s = sum(xs) or 1.0
            w = [0.0] * 4
            for i, x in zip(idx, xs):
                w[i] = x / s
            yield {2: "edge", 3: "face", 4: "interior"}[k], tuple(w)
    # identical marginals at opposite feasible joint bounds (exact construction, then float)
    for _ in range(20000):
        p, n = Fr(rng.randrange(0, 10 ** 6), 10 ** 6), Fr(rng.randrange(0, 10 ** 6), 10 ** 6)
        lo, hi = max(Fr(0), p + n - 1), min(p, n)
        for tag, c in (("joint_lower_bound", lo), ("joint_upper_bound", hi)):
            yield tag, tuple(float(x) for x in recon(p, n, c))
    # both |delta| = 1/4 cases and perturbations
    for base, tag in (((0.5, 0.0, 0.0, 0.5), "delta_plus_quarter"), ((0.0, 0.5, 0.5, 0.0), "delta_minus_quarter")):
        yield tag, base
        for k in range(1, 1075):
            e = 2.0 ** -k
            for i, j in itertools.permutations(range(4), 2):
                w = list(base)
                if w[i] >= e:
                    w[i] -= e
                    w[j] += e
                    yield tag + "_perturbed", tuple(w)
    # tiny / subnormal masses beside large ones
    tiny = [0.0, 5e-324, 1e-310, 1e-300, 2.0 ** -1022, 1e-17, 2.0 ** -53, 2.0 ** -24]
    for a, b in itertools.product(tiny, repeat=2):
        for big in range(4):
            w = [a, b, a, b]
            w[big] = 1.0 - (sum(w) - w[big])
            yield "tiny_masses", tuple(w)


def q5_sweep(out_dir):
    summary = {}
    raw_path = os.path.join(out_dir, "boundary_sweep_raw.jsonl.gz")
    with io.TextIOWrapper(gzip.GzipFile(raw_path, "wb", mtime=0), encoding="utf-8") as raw:
        for seed in SEEDS:
            rng = random.Random(seed)
            for fam, w in families(rng):
                w32 = tuple(f32(x) for x in w)
                rows = []
                for prec, wi, got in (("f64", w, pipe(w, float, 1.0)),
                                      ("f32_emulated", w32, pipe(w32, f32, 1.0)),
                                      ("f32_numpy", w32, pipe_np32(w32))):
                    err, _ = exact_err(wi, got)
                    p, n, _c = pnc(tuple(Fr(x) for x in wi))
                    pre = p <= 1 and n <= 1
                    bound = BOUND64 if prec == "f64" else BOUND32
                    u = U64 if prec == "f64" else U32
                    key = (seed, fam, prec)
                    s = summary.setdefault(key, {"cases": 0, "max_err_over_u": 0.0, "argmax": None,
                                                 "bound_violations": 0, "precondition_failures": 0,
                                                 "negative_outputs": 0, "positive_mass_lost": 0,
                                                 "negative_outputs_precondition_ok": 0,
                                                 "negative_outputs_exact_sum_one": 0,
                                                 "most_negative_over_u": 0.0, "most_negative_input_hex": None})
                    s["cases"] += 1
                    s["precondition_failures"] += not pre
                    s["bound_violations"] += pre and err > bound
                    neg = any(g < 0 for g in got)
                    s["negative_outputs"] += neg
                    s["negative_outputs_precondition_ok"] += neg and pre
                    s["negative_outputs_exact_sum_one"] += neg and sum(Fr(x) for x in wi) == 1
                    mn = float(min(Fr(g) for g in got) / u)
                    if mn < s["most_negative_over_u"]:
                        s["most_negative_over_u"] = mn
                        s["most_negative_input_hex"] = [float(x).hex() for x in wi]
                    s["positive_mass_lost"] += any(x > 0 and g == 0 for x, g in zip(wi, got))
                    r = float(err / u)
                    if r > s["max_err_over_u"] or s["argmax"] is None:
                        s["max_err_over_u"] = r
                        s["argmax"] = {"input_hex": [float(x).hex() for x in wi], "output_hex": [float(g).hex() for g in got],
                                       "abs_err": float(err), "precondition_ok": pre}
                    rows.append((prec, r, any(g < 0 for g in got)))
                    if prec == "f32_numpy":
                        em = pipe(w32, f32, 1.0)
                        if tuple(em) != tuple(got):
                            s.setdefault("numpy_vs_emulated_mismatch", 0)
                            s["numpy_vs_emulated_mismatch"] += 1
                if rng.random() < 0.02 or any(neg for _, _, neg in rows):
                    raw.write(json.dumps({"seed": seed, "family": fam, "w_hex": [x.hex() for x in w],
                                          "err_over_u": {p: r for p, r, _ in rows}}) + "\n")
    table = []
    for (seed, fam, prec), s in sorted(summary.items()):
        table.append({"seed": seed, "family": fam, "precision": prec, **s})
    viol = sum(t["bound_violations"] for t in table)
    mism = sum(t.get("numpy_vs_emulated_mismatch", 0) for t in table)
    check("Q5 boundary sweep: no P7 bound violation (precondition cases)", viol == 0, viol)
    check("Q5 float32 emulation equals native numpy float32 on every case", mism == 0, mism)
    worst = {}
    for prec in ("f64", "f32_emulated", "f32_numpy"):
        rows = [t for t in table if t["precision"] == prec]
        best = max(rows, key=lambda t: t["max_err_over_u"])
        worst[prec] = {"max_err_over_u": best["max_err_over_u"], "seed": best["seed"], "family": best["family"],
                       "reproducer": best["argmax"]}
    return table, worst


def main(repo, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    recorded = json.load(open(os.path.join(repo, "evidence", "SVA-01", "e1_metrics.json")))
    q1_proofs()
    grids = q2_grids(recorded)
    hashes = q3_hashes(repo, os.environ.get("SVA_E1_RUNS", "/mnt/project-files/research/Semantic-Vector-Algebra"))
    table, worst = q5_sweep(out_dir)
    result = {"target_commit": "4480ff9710f38569f145c8dac3c7c5a5a88cf638", "seeds": SEEDS,
              "bounds": {"f64": float(BOUND64), "f32": float(BOUND32)},
              "checks": CHECKS, "grids": grids, "hashes": hashes, "boundary_sweep": table,
              "worst_case": worst, "all_pass": all(c["pass"] for c in CHECKS)}
    with open(os.path.join(out_dir, "qualification.json"), "w") as fh:
        json.dump(result, fh, indent=2, sort_keys=True, default=str)
    for c in CHECKS:
        print(("PASS " if c["pass"] else "FAIL ") + c["check"])
    print(json.dumps(worst, indent=1))
    return 0 if result["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
