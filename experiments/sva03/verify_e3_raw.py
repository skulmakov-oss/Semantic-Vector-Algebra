"""Verify the committed raw E3 float file against its recorded hashes, a strict schema and a full
recomputation (fail closed).

Usage: python3 -I -B experiments/sva03/verify_e3_raw.py [EVIDENCE_DIR]   (default evidence/SVA-03)
Checks, in order, stopping at the first failure:
 1. presence: e3_float_chains.jsonl.gz, e3_runs_sha256.txt, e3_metrics.json;
 2. hash: e3_runs_sha256.txt lists the raw file of run-a and of run-b with one identical sha256, and the
    committed file has that sha256; gzip header mtime is 0;
 3. strict schema: every line is a JSON object with exactly the keys of run_e3.part_float, typed values,
    canonical float reprs; 1 920 lines in the order of run_e3.all_families();
 4. recomputation: every float value is recomputed by the run_e3 float paths and must match byte for byte;
    the exact reference is recomputed in rationals; the aggregated statistics must equal
    e3_metrics.json["float_chains"].
Exit 0 iff all checks pass; 2 on a missing file; 1 on any other failure.
"""
import gzip
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import run_e3 as R  # noqa: E402

RAW = "e3_float_chains.jsonl.gz"
KEYS = {"seed", "op", "n", "i", "f64_transform", "f64_table", "f32_transform", "f32_table", "min_exact_mass"}
FLOAT_KEYS = ("f64_transform", "f64_table", "f32_transform", "f32_table")
EXPECTED_LINES = len(R.SEEDS) * len(R.OPS) * (len(R.EXACT_NS) + len(R.FLOAT_EXTRA_NS)) * R.FAMILIES


class Fail(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def canonical_float(s, where):
    if not isinstance(s, str):
        raise Fail(1, f"{where}: float value must be a string, got {type(s).__name__}")
    try:
        v = float(s)
    except ValueError:
        raise Fail(1, f"{where}: not a float literal: {s!r}")
    if repr(v) != s:
        raise Fail(1, f"{where}: non-canonical float repr {s!r}")
    return v


def check(ev):
    for name in (RAW, "e3_runs_sha256.txt", "e3_metrics.json"):
        if not os.path.isfile(os.path.join(ev, name)):
            raise Fail(2, f"missing {name} in {ev}")
    raw_path = os.path.join(ev, RAW)
    data = open(raw_path, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    recorded = {}
    for line in open(os.path.join(ev, "e3_runs_sha256.txt"), encoding="utf-8"):
        parts = line.split()
        if len(parts) == 2 and parts[1].endswith("/raw/float_chains.jsonl.gz"):
            recorded[parts[1]] = parts[0]
    if sorted(recorded) != ["e3_run-a/raw/float_chains.jsonl.gz", "e3_run-b/raw/float_chains.jsonl.gz"]:
        raise Fail(1, f"e3_runs_sha256.txt must list the raw file of run-a and run-b, found {sorted(recorded)}")
    if len(set(recorded.values())) != 1:
        raise Fail(1, "run-a and run-b raw hashes differ")
    if digest != next(iter(recorded.values())):
        raise Fail(1, f"committed raw sha256 {digest} != recorded {next(iter(recorded.values()))}")
    if data[:2] != b"\x1f\x8b" or int.from_bytes(data[4:8], "little") != 0:
        raise Fail(1, "not a gzip stream with mtime 0")
    try:
        text = gzip.decompress(data).decode("utf-8")
    except (OSError, EOFError, UnicodeDecodeError) as e:
        raise Fail(1, f"gzip/utf-8 decode failed: {type(e).__name__}")
    lines = text.split("\n")
    if lines[-1] != "":
        raise Fail(1, "file must end with a newline")
    lines = lines[:-1]
    if len(lines) != EXPECTED_LINES:
        raise Fail(1, f"expected {EXPECTED_LINES} lines, got {len(lines)}")
    fams = R.all_families()
    recs = []
    for k, (line, fam) in enumerate(zip(lines, fams)):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            raise Fail(1, f"line {k + 1}: not JSON")
        if not isinstance(rec, dict) or set(rec) != KEYS:
            raise Fail(1, f"line {k + 1}: keys {sorted(rec) if isinstance(rec, dict) else type(rec).__name__} != {sorted(KEYS)}")
        for key in ("seed", "n", "i"):
            if type(rec[key]) is not int:
                raise Fail(1, f"line {k + 1}: {key} must be an int")
        if rec["op"] not in R.OPS:
            raise Fail(1, f"line {k + 1}: unknown op {rec['op']!r}")
        seed, op, n, i, _ = fam
        if (rec["seed"], rec["op"], rec["n"], rec["i"]) != (seed, op, n, i):
            raise Fail(1, f"line {k + 1}: (seed, op, n, i) {(rec['seed'], rec['op'], rec['n'], rec['i'])} != expected {(seed, op, n, i)}")
        for key in FLOAT_KEYS:
            vals = rec[key]
            if not isinstance(vals, list) or len(vals) != 4:
                raise Fail(1, f"line {k + 1}: {key} must be a list of 4")
            for j, s in enumerate(vals):
                canonical_float(s, f"line {k + 1} {key}[{j}]")
        canonical_float(rec["min_exact_mass"], f"line {k + 1} min_exact_mass")
        recs.append(rec)
    # recomputation (byte for byte), then the aggregated statistics
    stats = {}
    for k, (rec, (seed, op, n, i, ops_)) in enumerate(zip(recs, fams)):
        kind = R.T.KIND_OF[op]
        exact = R.T._reduce_vec(kind, ops_)
        if repr(float(min(exact))) != rec["min_exact_mass"]:
            raise Fail(1, f"line {k + 1}: min_exact_mass differs from recomputation")
        for prec, rnd in (("f64", R.ident), ("f32", R.f32)):
            vecs = [[rnd(float(x)) for x in w] for w in ops_]
            for path, y in (("transform", R.float_reduce(kind, vecs, rnd)), ("table", R.float_fold(op, vecs, rnd))):
                if [repr(v) for v in y] != rec[f"{prec}_{path}"]:
                    raise Fail(1, f"line {k + 1}: {prec}_{path} differs from recomputation")
                a, r, d, ng = R.errs(y, exact)
                s = stats.setdefault(f"{prec}_{path}_n{n}", {"families": 0, "max_abs_err": 0.0, "max_rel_err_smallest": 0.0,
                                                           "max_mass_drift": 0.0, "negative_components": 0, "rel_undefined": 0})
                s["families"] += 1
                s["max_abs_err"] = max(s["max_abs_err"], float(a))
                if r is None:
                    s["rel_undefined"] += 1
                else:
                    s["max_rel_err_smallest"] = max(s["max_rel_err_smallest"], float(r))
                s["max_mass_drift"] = max(s["max_mass_drift"], float(d))
                s["negative_components"] += ng
    metrics = json.load(open(os.path.join(ev, "e3_metrics.json"), encoding="utf-8"))
    if json.loads(json.dumps(dict(sorted(stats.items())))) != metrics.get("float_chains"):
        raise Fail(1, "aggregated statistics differ from e3_metrics.json float_chains")
    return {"raw_sha256": digest, "lines": len(recs), "float_values_recomputed": len(recs) * 16,
            "stats_keys": len(stats)}


def main(argv):
    ev = argv[1] if len(argv) > 1 else os.path.join(ROOT, "evidence", "SVA-03")
    try:
        out = check(ev)
    except Fail as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return e.code
    print(json.dumps({"ok": True, **out}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
