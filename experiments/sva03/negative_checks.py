"""SVA-03 negative checks of missing and corrupted inputs (review R2; first run outside the repository
on b074b51 and 0cc41e5 with 61/61 cases failing closed, kept here unchanged in sections A-E and extended
by section F for the committed raw E3 float file).
Each case runs on a fresh temporary copy of the tree; the tree itself is never modified.
Usage: python3 -I -B experiments/sva03/negative_checks.py [TREE]   (default: this repository; .git is skipped)
Writes the case list as JSON to $NEG_OUT (default negative_checks.json). Exit 0 iff every case failed closed."""
import gzip, hashlib, json, os, shutil, subprocess, sys, tempfile, math
TREE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
results = []


def copy():
    d = tempfile.mkdtemp(prefix="sva03_neg_")
    shutil.copytree(TREE, d + "/t", ignore=shutil.ignore_patterns("__pycache__", ".git"))
    return d + "/t"


def suite(t, extra_env=None):
    env = dict(os.environ, SVA03_TIER="fast", PYTHONDONTWRITEBYTECODE="1")
    env.update(extra_env or {})
    p = subprocess.run([sys.executable, "-I", "-B", "tests/sva03/run_tests.py"], cwd=t, capture_output=True, text=True, env=env, timeout=600)
    last = [l for l in p.stderr.strip().splitlines() if l.startswith(("OK", "FAILED"))]
    skipped = "skipped" in p.stderr
    return p.returncode, (last[-1] if last else p.stderr.strip().splitlines()[-1][:120]), skipped


def record(case, expect, got, ok, detail=""):
    results.append({"case": case, "expected": expect, "got": got, "pass": bool(ok), "detail": detail})


# A. missing inputs: the suite must fail (not skip, not pass)
for case, rel in (("A1 missing fixtures/sva03/golden.json", "fixtures/sva03/golden.json"),
                  ("A2 missing src checker_transform.py", "src/python/sva/checker_transform.py"),
                  ("A3 missing src transform.py", "src/python/sva/transform.py"),
                  ("A4 missing src lift.py (SVA-02 dependency)", "src/python/sva/lift.py")):
    t = copy(); os.remove(os.path.join(t, rel))
    rc, last, sk = suite(t)
    record(case, "suite exit != 0, no skip", f"exit {rc}: {last}", rc != 0 and not sk)
    shutil.rmtree(os.path.dirname(t))

# B. corrupted fixtures: invalid JSON, removed key, single-value corruptions
t = copy(); f = os.path.join(t, "fixtures/sva03/golden.json")
s = open(f).read(); open(f, "w").write(s[: len(s) // 2])
rc, last, sk = suite(t); record("B1 truncated golden.json (invalid JSON)", "suite exit != 0", f"exit {rc}: {last}", rc != 0 and not sk)
shutil.rmtree(os.path.dirname(t))
t = copy(); f = os.path.join(t, "fixtures/sva03/golden.json")
g = json.load(open(f)); del g["convolution"]; json.dump(g, open(f, "w"))
rc, last, sk = suite(t); record("B2 golden.json without key 'convolution'", "suite exit != 0", f"exit {rc}: {last}", rc != 0 and not sk)
shutil.rmtree(os.path.dirname(t))
CORR = [(["matrices", "k_down", "M", 3, 0], -1), (["convolution", 2, "product", 1], "1/2"),
        (["orientation_counterexamples", 3, "product", 1], "0"), (["dependence_counterexample", "Z_out_J1", 2], "1/4"),
        (["image_domain", 2, "expect"], "ok"), (["kind_of_op", "tand"], "t_down"),
        (["negation_duality", "t_up_neg_w", 0], "1"), (["chain3", "out", 3], "1/2")]
for path, val in CORR:
    t = copy(); f = os.path.join(t, "fixtures/sva03/golden.json")
    g = json.load(open(f)); x = g
    for k in path[:-1]: x = x[k]
    old = x[path[-1]]; x[path[-1]] = val; json.dump(g, open(f, "w"))
    rc, last, sk = suite(t)
    record("B3 corrupt " + ".".join(map(str, path)) + f" {old} -> {val}", "suite exit != 0", f"exit {rc}: {last}", rc != 0 and not sk)
    shutil.rmtree(os.path.dirname(t))

# C. API inputs: every invalid input raises SVAError with the expected code; nothing returns a value
sys.path.insert(0, os.path.join(TREE, "src", "python"))
from fractions import Fraction as F  # noqa: E402
from sva import lift as L, transform as T, weighted as W  # noqa: E402
h = F(1, 2); A = W.WeightedQuad([h, 0, h, 0]); B = W.WeightedQuad([0, h, 0, h])
cases = [
    ("C01 from_coordinates float", "TYPE", lambda: T.from_coordinates([0.0, 0, 0, 1], "k_down")),
    ("C02 from_coordinates NaN", "TYPE", lambda: T.from_coordinates([math.nan, 0, 0, 1], "k_down")),
    ("C03 from_coordinates inf", "TYPE", lambda: T.from_coordinates([math.inf, 0, 0, 1], "k_down")),
    ("C04 from_coordinates None entry", "TYPE", lambda: T.from_coordinates([None, 0, 0, 1], "k_down")),
    ("C05 from_coordinates string entry", "TYPE", lambda: T.from_coordinates(["1/2", 0, 0, 1], "k_down")),
    ("C06 from_coordinates bool entry", "TYPE", lambda: T.from_coordinates([True, 0, 0, 1], "k_down")),
    ("C07 from_coordinates 3 entries", "ARITY", lambda: T.from_coordinates([0, 0, 1], "k_down")),
    ("C08 from_coordinates 5 entries", "ARITY", lambda: T.from_coordinates([0, 0, 0, 1, 0], "k_down")),
    ("C09 from_coordinates None", "DOMAIN", lambda: T.from_coordinates(None, "k_down")),
    ("C10 from_coordinates normaliser 9/10", "SUM", lambda: T.from_coordinates([F(1, 10), F(3, 10), F(2, 5), F(9, 10)], "k_down")),
    ("C11 from_coordinates Mobius negative", "NEGATIVE", lambda: T.from_coordinates([h, F(1, 4), F(3, 4), 1], "k_down")),
    ("C12 from_coordinates negative coordinate", "NEGATIVE", lambda: T.from_coordinates([F(-1, 4), 0, 0, 1], "k_down")),
    ("C13 unknown kind", "KIND", lambda: T.zeta(A, "k_left")),
    ("C14 kind None", "KIND", lambda: T.zeta(A, None)),
    ("C15 zeta of plain list", "DOMAIN", lambda: T.zeta([h, 0, h, 0], "k_down")),
    ("C16 zeta of 3-list", "ARITY", lambda: T.zeta([h, 0, h], "k_down")),
    ("C17 zeta of None", "DOMAIN", lambda: T.zeta(None, "k_down")),
    ("C18 forged Transformed()", "DOMAIN", lambda: T.Transformed("k_down", [0, 0, 0, 1])),
    ("C19 tmul of two kinds", "KIND", lambda: T.tmul(T.zeta(A, "k_down"), T.zeta(B, "t_up"))),
    ("C20 tmul with a WeightedQuad", "DOMAIN", lambda: T.tmul(T.zeta(A, "k_down"), B)),
    ("C21 mobius of a WeightedQuad", "DOMAIN", lambda: T.mobius(A)),
    ("C22 mobius of None", "DOMAIN", lambda: T.mobius(None)),
    ("C23 lift2_transform JointQuad2 (= a b^T)", "DOMAIN", lambda: T.lift2_transform("kjoin", L.JointQuad2([[A.w[i] * B.w[j] for j in range(4)] for i in range(4)]))),
    ("C24 lift2_transform (a, b) tuple", "UNDETERMINED", lambda: T.lift2_transform("kjoin", (A, B))),
    ("C25 lift2_transform Marginals", "UNDETERMINED", lambda: T.lift2_transform("kjoin", W.marginals(A))),
    ("C26 lift2_transform None", "DOMAIN", lambda: T.lift2_transform("kjoin", None)),
    ("C27 lift2_transform unknown op", "OP", lambda: T.lift2_transform("xor", L.declare_independent(A, B))),
    ("C28 lift2_transform op None", "OP", lambda: T.lift2_transform(None, L.declare_independent(A, B))),
    ("C29 family of one", "ARITY", lambda: T.declare_independent_family([A])),
    ("C30 empty family", "ARITY", lambda: T.declare_independent_family([])),
    ("C31 family not a sequence", "DOMAIN", lambda: T.declare_independent_family(A)),
    ("C32 family with a plain list", "DOMAIN", lambda: T.declare_independent_family([A, [h, 0, h, 0]])),
    ("C33 reduce_ind on a bare list", "UNDETERMINED", lambda: T.reduce_ind("kjoin", [A, B])),
    ("C34 reduce_ind on None", "DOMAIN", lambda: T.reduce_ind("kjoin", None)),
    ("C35 forged IndependentFamily()", "DOMAIN", lambda: T.IndependentFamily([A, B])),
    ("C36 forged IndependentPair()", "DOMAIN", lambda: L.IndependentPair(A, B)),
    ("C37 WeightedQuad negative mass", "NEGATIVE", lambda: W.WeightedQuad([F(-1, 4), F(1, 4), F(1, 2), F(1, 2)])),
    ("C38 WeightedQuad sum 3/4", "SUM", lambda: W.WeightedQuad([F(1, 4), F(1, 4), F(1, 4), 0])),
    ("C39 WeightedQuad float", "TYPE", lambda: W.WeightedQuad([0.25, 0.25, 0.25, 0.25])),
    ("C40 neg_transformed of WeightedQuad", "DOMAIN", lambda: T.neg_transformed(A)),
    ("C41 kind_of unknown op", "OP", lambda: T.kind_of("implies")),
    ("C42 matrix unknown kind", "KIND", lambda: T.matrix("z")),
]
for name, code, fn in cases:
    try:
        v = fn(); record(name, code, "returned " + repr(v)[:60], False)
    except W.SVAError as e:
        record(name, code, e.code, e.code == code)
    except Exception as e:  # any other exception is closed but untyped
        record(name, code, "untyped " + type(e).__name__, False)

# C-limit: Python cannot stop object.__new__ forgery; check that a forged object does not yield a value
forged = object.__new__(T.Transformed)
try:
    v = T.mobius(forged); record("C43 object.__new__ forged Transformed into mobius", "exception (no value)", "returned " + repr(v)[:40], False)
except Exception as e:
    record("C43 object.__new__ forged Transformed into mobius", "exception (no value)", type(e).__name__, True,
           "Python limitation: forging is possible, but the forged object carries no coordinates and fails")

# D. fail-closed aggregation of E3: a broken oracle must make run_e3.main exit 1
t = copy(); f = os.path.join(t, "src/python/sva/transform.py")
s = open(f).read(); old = "    for v in vecs[1:]:\n        z = _zeta_vec(kind, v)"; assert s.count(old) == 1
open(f, "w").write(s.replace(old, "    for v in vecs[1:-1]:\n        z = _zeta_vec(kind, v)"))
code = ("import sys; sys.path.insert(0, 'experiments/sva03'); import run_e3 as R\n"
        "R.part_grid = lambda D=12: {'D': 0}\nR.part_domain = lambda den=6: {'T4_classification_fail': 0}\n"
        "full = R.all_families\nR.all_families = lambda: [x for x in full() if x[2] <= 4 and x[3] < 2]\n"
        "R.part_float = lambda fams, p: {}\nR.part_corners = lambda: {}\nR.timing = lambda fams: {}\n"
        "sys.exit(R.main(sys.argv[1]))")
od = tempfile.mkdtemp(prefix="sva03_neg_e3_")
p = subprocess.run([sys.executable, "-I", "-B", "-c", code, od], cwd=t, capture_output=True, text=True, timeout=600)
record("D1 E3 with a broken reduce_ind (drops last operand)", "run_e3 exit 1, exact_failures_total > 0",
       f"exit {p.returncode}: {p.stdout.strip()}", p.returncode == 1 and '"exact_failures_total": 0' not in p.stdout)
shutil.rmtree(os.path.dirname(t)); shutil.rmtree(od)
t = copy()
p = subprocess.run([sys.executable, "-I", "-B", "experiments/sva03/run_e3.py", os.path.join(t, "README.md")], cwd=t, capture_output=True, text=True, timeout=600)
record("D2 E3 OUT_DIR is an existing file", "exit != 0 before any result is written", f"exit {p.returncode}: {(p.stderr.strip().splitlines() or [''])[-1][:80]}", p.returncode != 0)
shutil.rmtree(os.path.dirname(t))

# E. no silent fallback in the oracle or checker source: no try/except, no bare default returns on error
for rel in ("src/python/sva/transform.py", "src/python/sva/checker_transform.py"):
    src = open(os.path.join(TREE, rel)).read()
    n_try = src.count("try:"); n_exc = src.count("except")
    record("E1 no try/except in " + rel, "0 try, 0 except", f"{n_try} try, {n_exc} except", n_try == 0 and n_exc == 0)


# F. committed raw E3 float file: experiments/sva03/verify_e3_raw.py must refuse every missing or altered input
VERIFY = [sys.executable, "-I", "-B", "experiments/sva03/verify_e3_raw.py"]
EV = "evidence/SVA-03"


def verify(t):
    p = subprocess.run(VERIFY + [os.path.join(t, EV)], cwd=t, capture_output=True, text=True, timeout=600)
    return p.returncode, (p.stdout.strip().splitlines() or [p.stderr.strip()[-120:]])[-1][:140]


def rewrite_raw(t, edit_text=None, edit_bytes=None, mtime=0):
    """Replace the raw file and record its new sha256 for run-a and run-b, so that only the schema and
    recomputation checks can refuse it."""
    f = os.path.join(t, EV, "e3_float_chains.jsonl.gz")
    data = open(f, "rb").read()
    if edit_text is not None:
        data = gzip.compress(edit_text(gzip.decompress(data).decode("utf-8")).encode("utf-8"), mtime=mtime)
    if edit_bytes is not None:
        data = edit_bytes(data)
    open(f, "wb").write(data)
    d = hashlib.sha256(data).hexdigest()
    rs = os.path.join(t, EV, "e3_runs_sha256.txt")
    lines = [(d + "  " + l.split()[1]) if l.split()[1].endswith("/raw/float_chains.jsonl.gz") else l
             for l in open(rs).read().splitlines()]
    open(rs, "w").write("\n".join(lines) + "\n")


t = copy(); rc, last = verify(t)
record("F00 committed raw file verifies (control)", "exit 0", f"exit {rc}: {last}", rc == 0)
shutil.rmtree(os.path.dirname(t))
for case, rel in (("F01 missing raw e3_float_chains.jsonl.gz", "e3_float_chains.jsonl.gz"),
                  ("F02 missing e3_runs_sha256.txt", "e3_runs_sha256.txt"),
                  ("F03 missing e3_metrics.json", "e3_metrics.json")):
    t = copy(); os.remove(os.path.join(t, EV, rel)); rc, last = verify(t)
    record(case, "verifier exit 2", f"exit {rc}: {last}", rc == 2)
    shutil.rmtree(os.path.dirname(t))


def flip(data):
    b = bytearray(data); b[len(b) // 2] ^= 1; return bytes(b)


def flip_raw(t):
    f = os.path.join(t, EV, "e3_float_chains.jsonl.gz")
    data = open(f, "rb").read()
    open(f, "wb").write(flip(data))


def drop_run_b(t):
    rs = os.path.join(t, EV, "e3_runs_sha256.txt")
    lines = open(rs).readlines()
    open(rs, "w").write("".join(l for l in lines if "e3_run-b/raw" not in l))


def alter_run_b(t):
    rs = os.path.join(t, EV, "e3_runs_sha256.txt")
    lines = open(rs).readlines()
    open(rs, "w").write("".join(("0" * 64 + l[64:]) if "e3_run-b/raw" in l else l for l in lines))


def swap_first(s):
    ls = s.split("\n"); ls[0], ls[1] = ls[1], ls[0]; return "\n".join(ls)


def map_first(fn):
    def ed(s):
        ls = s.split("\n"); r = json.loads(ls[0]); fn(r); ls[0] = json.dumps(r, sort_keys=True); return "\n".join(ls)
    return ed


def ulp(r):
    v = float(r["f64_transform"][2]); r["f64_transform"][2] = repr(math.nextafter(v, 1.0))


def metrics_edit(t):
    f = os.path.join(t, EV, "e3_metrics.json"); m = json.load(open(f))
    k = sorted(m["float_chains"])[0]; m["float_chains"][k]["negative_components"] += 1
    json.dump(m, open(f, "w"), indent=1, sort_keys=True)


ALTER = [
    ("F04 one bit flipped in the raw file (hashes kept)", "exit 1, hash", flip_raw),
    ("F05 run-b raw hash line removed", "exit 1, both runs required", drop_run_b),
    ("F06 run-b raw hash differs from run-a", "exit 1, runs differ", alter_run_b),
    ("F07 truncated gzip, hashes re-recorded", "exit 1, decode", lambda t: rewrite_raw(t, edit_bytes=lambda d: d[: len(d) // 2])),
    ("F08 gzip mtime not 0, hashes re-recorded", "exit 1, gzip header", lambda t: rewrite_raw(t, edit_text=lambda s: s, mtime=1)),
    ("F09 last line dropped, hashes re-recorded", "exit 1, line count", lambda t: rewrite_raw(t, edit_text=lambda s: "\n".join(s.split("\n")[:-2]) + "\n")),
    ("F10 first two lines swapped, hashes re-recorded", "exit 1, order", lambda t: rewrite_raw(t, edit_text=swap_first)),
    ("F11 extra key in line 1, hashes re-recorded", "exit 1, strict keys", lambda t: rewrite_raw(t, edit_text=map_first(lambda r: r.update(extra=1)))),
    ("F12 missing key in line 1, hashes re-recorded", "exit 1, strict keys", lambda t: rewrite_raw(t, edit_text=map_first(lambda r: r.pop("min_exact_mass")))),
    ("F13 float as JSON number, hashes re-recorded", "exit 1, type", lambda t: rewrite_raw(t, edit_text=map_first(lambda r: r["f64_table"].__setitem__(0, 0.5)))),
    ("F14 non-canonical float literal, hashes re-recorded", "exit 1, canonical repr", lambda t: rewrite_raw(t, edit_text=map_first(lambda r: r["f64_table"].__setitem__(0, r["f64_table"][0] + "0")))),
    ("F15 three values in a vector, hashes re-recorded", "exit 1, arity", lambda t: rewrite_raw(t, edit_text=map_first(lambda r: r["f32_table"].pop()))),
    ("F16 seed as a string, hashes re-recorded", "exit 1, type", lambda t: rewrite_raw(t, edit_text=map_first(lambda r: r.update(seed=str(r["seed"]))))),
    ("F17 one value moved by 1 ulp, hashes re-recorded", "exit 1, recomputation", lambda t: rewrite_raw(t, edit_text=map_first(ulp))),
    ("F18 aggregated float statistic altered in e3_metrics.json", "exit 1, aggregation", metrics_edit),
]
REASON = {"F04": "committed raw sha256", "F05": "must list the raw file of run-a and run-b, found ['e3_run-a",
          "F06": "run-a and run-b raw hashes differ", "F07": "decode failed", "F08": "mtime 0", "F09": "expected 1920 lines",
          "F10": "(seed, op, n, i)", "F11": "keys", "F12": "keys", "F13": "must be a string", "F14": "non-canonical",
          "F15": "must be a list of 4", "F16": "seed must be an int", "F17": "differs from recomputation",
          "F18": "aggregated statistics differ"}
for case, expect, edit in ALTER:
    t = copy(); edit(t); rc, last = verify(t)
    record(case, expect + " (reason: " + REASON[case[:3]] + ")", f"exit {rc}: {last}", rc == 1 and REASON[case[:3]] in last)
    shutil.rmtree(os.path.dirname(t))
t = copy(); os.remove(os.path.join(t, EV, "e3_float_chains.jsonl.gz"))
rc, last, sk = suite(t)
record("F19 suite with the raw file missing", "suite exit != 0, no skip", f"exit {rc}: {last}", rc != 0 and not sk)
shutil.rmtree(os.path.dirname(t))

for r in results:
    print(("PASS" if r["pass"] else "FAIL"), r["case"], "| expected:", r["expected"], "| got:", r["got"])
print("cases", len(results), "failed", sum(not r["pass"] for r in results))
json.dump(results, open(os.environ.get("NEG_OUT", "negative_checks.json"), "w"), indent=1)
sys.exit(0 if all(r["pass"] for r in results) else 1)
