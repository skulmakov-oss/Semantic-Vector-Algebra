"""G5: predeclared mutants (protocol section 6, contract G5) plus extra controls.

Each mutant is an exact text replacement in one source file (it must occur exactly once). The runner
copies the source package to a fresh temporary directory, applies one mutant, runs the suite with
SVA_SRC pointing there and SVA02_TIER=fast (every fast set is a subset of the full E2 set, so a mutant
killed in the fast tier is killed in the full tier), and records whether the suite failed.
Usage: python3 -I tests/sva02/mutants.py OUT.json
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC_PKG = os.path.join(ROOT, "src", "python", "sva")

PROTOCOL = [
    ("M01_neg_no_tf_swap", "lift.py", "_IDX[NEG[ORDER[i]]] == k", "i == k"),
    ("M02_exchange_tand_tor", "lift.py",
     '    "tand": ("NFNF", "FFFF", "NFTS", "FFSS"),\n    "tor": ("NNTT", "NFTS", "TTTT", "TSTS"),',
     '    "tor": ("NFNF", "FFFF", "NFTS", "FFSS"),\n    "tand": ("NNTT", "NFTS", "TTTT", "TSTS"),'),
    ("M03_exchange_kjoin_kmeet", "lift.py",
     '    "kjoin": ("NFTS", "FFSS", "TSTS", "SSSS"),\n    "kmeet": ("NNNN", "NFNF", "NNTT", "NFTS"),',
     '    "kmeet": ("NFTS", "FFSS", "TSTS", "SSSS"),\n    "kjoin": ("NNNN", "NFNF", "NNTT", "NFTS"),'),
    ("M04_transpose_J_in_marginals", "lift.py",
     "return WeightedQuad(rows), WeightedQuad(cols)", "return WeightedQuad(cols), WeightedQuad(rows)"),
    ("M05_implicit_independence", "lift.py",
     "    if _undetermined(x):\n",
     "    if isinstance(x, (list, tuple)) and len(x) == 2 and all(isinstance(e, WeightedQuad) for e in x):\n"
     "        return _joint(op, _outer(x[0], x[1]))\n    if _undetermined(x):\n"),
    ("M06_drop_marginal_mismatch", "lift.py", "if exp.w != got.w:", "if False:"),
    ("M07_tensor_index_off_by_one", "lift.py", "out[k] += J.J[i][j]", "out[(k + 1) % 4] += J.J[i][j]"),
    ("M08_checker_mobius_sign", "checker_lift.py",
     'wN = G["N"] - G["F"] - G["T"] + G["S"]', 'wN = G["N"] - G["F"] - G["T"] - G["S"]'),
    ("M09_outer_for_diagonal_reuse", "lift.py",
     "return JointQuad2([[a[i] if i == j else 0 for j in range(4)] for i in range(4)])",
     "return JointQuad2([[a[i] * a[j] for j in range(4)] for i in range(4)])"),
]
EXTRA = [
    ("X10_checker_imports_oracle", "checker_lift.py",
     "from fractions import Fraction\n", "from fractions import Fraction\nfrom sva.lift import TABLES as _T\n"),
    ("X11_closed_form_kjoin_wN", "lift.py", "wN = wa[0] * wb[0]", "wN = wa[0] * wb[3]"),
    ("X12_independent_pair_direct", "lift.py", "if _token is not _TOKEN:", "if False:"),
    ("X13_checker_tand_rule", "checker_lift.py",
     'if op == "tand":\n        return (t1 & t2, f1 | f2)', 'if op == "tand":\n        return (t1 | t2, f1 & f2)'),
    ("X14_undetermined_marginals_dropped", "lift.py",
     "    if isinstance(x, Marginals):\n        return True\n", ""),
]
MUTANTS = PROTOCOL + EXTRA


def run_one(m):
    mid, fname, old, new = m
    with open(os.path.join(SRC_PKG, fname), encoding="utf-8") as fh:
        original = fh.read()
    count = original.count(old)
    if count != 1:
        return {"id": mid, "file": fname, "applied": False, "occurrences": count, "killed": None}
    with tempfile.TemporaryDirectory(prefix="sva02_mut_") as tmp:
        pkg = os.path.join(tmp, "sva")
        shutil.copytree(SRC_PKG, pkg, ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(pkg, fname), "w", encoding="utf-8") as fh:
            fh.write(original.replace(old, new))
        env = dict(os.environ, SVA_SRC=tmp, SVA02_TIER="fast", PYTHONDONTWRITEBYTECODE="1")
        proc = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "run_tests.py")],
                              env=env, capture_output=True, text=True, timeout=1200)
        lines = proc.stderr.strip().splitlines()
        failed = sorted({l.split("(")[1].split(")")[0] for l in lines if l.startswith(("FAIL:", "ERROR:")) and "(" in l})
        return {"id": mid, "file": fname, "applied": True, "exit": proc.returncode,
                "killed": proc.returncode != 0, "summary": lines[-1] if lines else "", "failing_tests": failed}


def run(out_path):
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run_one, MUTANTS))
    report = {"tier": "fast", "mutants": len(MUTANTS), "protocol_mutants": len(PROTOCOL),
              "applied": sum(r["applied"] for r in results),
              "killed": sum(1 for r in results if r["killed"]),
              "protocol_killed": sum(1 for r in results[:len(PROTOCOL)] if r["killed"]),
              "results": results}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps({k: report[k] for k in ("mutants", "applied", "killed", "protocol_mutants", "protocol_killed")}))
    return 0 if report["killed"] == report["applied"] == report["mutants"] else 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "mutants.json"))
