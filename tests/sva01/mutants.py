"""G5: predeclared mutants of src/python/sva/weighted.py.

Each mutant is an exact text replacement. The runner copies the source package to a fresh
temporary directory, applies one mutant, runs the suite with SVA_SRC pointing there and records
whether the suite failed (mutant killed). Usage: python3 tests/sva01/mutants.py OUT.json
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC_PKG = os.path.join(ROOT, "src", "python", "sva")

MUTANTS = [
    ("M01_p_from_T_only", "return Marginals([wT + wS, wF + wS])", "return Marginals([wT, wF + wS])"),
    ("M02_c_is_wN", "return EvidenceCoords([wT + wS, wF + wS, wS])", "return EvidenceCoords([wT + wS, wF + wS, wN])"),
    ("M03_reconstruct_swaps_F_T", "[1 - e.p - e.n + e.c, e.n - e.c, e.p - e.c, e.c]", "[1 - e.p - e.n + e.c, e.p - e.c, e.n - e.c, e.c]"),
    ("M04_interval_hi_max", "min(m.p, m.n))", "max(m.p, m.n))"),
    ("M05_interval_lo_unclamped", "max(Fraction(0), m.p + m.n - 1)", "m.p + m.n - 1"),
    ("M06_sum_not_checked", "if sum(vals) != 1:", "if sum(vals) > 2:"),
    ("M07_zero_scores_to_uniform", "if total == 0:\n", "if total == 0:\n        return WeightedQuad([Fraction(1, 4)] * 4)\n"),
    ("M08_floats_accepted", "not isinstance(x, (int, Fraction))", "not isinstance(x, (int, Fraction, float))"),
    ("M09_polytope_missing_lower", "c >= 0 and c >= p + n - 1 and", "c >= 0 and"),
    ("M10_dependence_sign", "return e.c - e.p * e.n", "return e.p * e.n - e.c"),
    ("M11_decode_argmax", "if x == 1:", "if x >= Fraction(1, 2):"),
    ("M12_completion_swaps_F_T", "(1 - p) * n, p * (1 - n)", "p * (1 - n), (1 - p) * n"),
    ("M13_negative_mass_accepted", 'raise SVAError("NEGATIVE", "negative mass")', "pass"),
    ("M14_marginals_no_domain_check", "def marginals(w: WeightedQuad) -> Marginals:\n    _require(w, WeightedQuad)\n", "def marginals(w: WeightedQuad) -> Marginals:\n"),
]


def run(out_path):
    original = open(os.path.join(SRC_PKG, "weighted.py"), encoding="utf-8").read()
    results = []
    for mid, old, new in MUTANTS:
        count = original.count(old)
        if count != 1:
            results.append({"id": mid, "applied": False, "occurrences": count, "killed": None})
            continue
        with tempfile.TemporaryDirectory(prefix="sva_mut_") as tmp:
            pkg = os.path.join(tmp, "sva")
            shutil.copytree(SRC_PKG, pkg, ignore=shutil.ignore_patterns("__pycache__"))
            with open(os.path.join(pkg, "weighted.py"), "w", encoding="utf-8") as fh:
                fh.write(original.replace(old, new))
            env = dict(os.environ, SVA_SRC=tmp, PYTHONDONTWRITEBYTECODE="1")
            proc = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run_tests.py")],
                                  env=env, capture_output=True, text=True, timeout=600)
            tail = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else ""
            results.append({"id": mid, "applied": True, "exit": proc.returncode,
                            "killed": proc.returncode != 0, "summary": tail})
    report = {"mutants": len(MUTANTS),
              "applied": sum(r["applied"] for r in results),
              "killed": sum(1 for r in results if r["killed"]),
              "results": results}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps({k: report[k] for k in ("mutants", "applied", "killed")}))
    return 0 if report["killed"] == report["applied"] == report["mutants"] else 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "mutants.json"))
