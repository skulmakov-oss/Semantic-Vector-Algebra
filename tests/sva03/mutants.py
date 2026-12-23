"""G5: predeclared mutants of SVA-03 contract section 10 plus extra controls.

Each mutant is an exact text replacement in one source file (it must occur exactly once). The runner
copies the source package to a fresh temporary directory, applies one mutant, runs the suite with
SVA_SRC pointing there and SVA03_TIER=fast (every fast set is a subset of the full E2 set, so a mutant
killed in the fast tier is killed in the full tier), and records whether the suite failed.
Usage: python3 -I tests/sva03/mutants.py OUT.json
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
    ("M01_wrong_kind_kjoin", "transform.py", '"kjoin": "k_down", "kmeet"', '"kjoin": "k_up", "kmeet"'),
    ("M02_wrong_kind_kmeet", "transform.py", '"kmeet": "k_up", "tor"', '"kmeet": "k_down", "tor"'),
    ("M03_wrong_kind_tor", "transform.py", '"tor": "t_down", "tand": "t_up"}', '"tor": "t_up", "tand": "t_up"}'),
    ("M04_wrong_kind_tand", "transform.py", '"tor": "t_down", "tand": "t_up"}', '"tor": "t_down", "tand": "t_down"}'),
    ("M05_mobius_sign", "transform.py", "v[dst] = v[dst] - v[src]", "v[dst] = v[dst] + v[src]"),
    ("M06_zeta_one_bit_only", "transform.py",
     "    for pairs in PASSES[kind]:\n        for dst, src in pairs:\n            v[dst] = v[dst] + v[src]",
     "    for pairs in PASSES[kind][:1]:\n        for dst, src in pairs:\n            v[dst] = v[dst] + v[src]"),
    ("M07_no_normaliser_check", "transform.py", "    if g[NORMALISER[kind]] != 1:\n", "    if False:\n"),
    ("M08_no_nonnegative_check", "transform.py", "    if any(x < 0 for x in w):\n", "    if False:\n"),
    ("M09_tmul_no_kind_check", "transform.py", "    if g.kind != h.kind:\n", "    if False:\n"),
    ("M10_accepts_jointquad2", "transform.py",
     "    if isinstance(x, JointQuad2):\n        raise SVAError(\"DOMAIN\"",
     "    if isinstance(x, JointQuad2):\n        return __import__('sva.lift', fromlist=['lift2']).lift2(op, x)\n        raise SVAError(\"DOMAIN\""),
    ("M11_duality_identity_permutation", "transform.py", "NEG_IDX = (0, 2, 1, 3)", "NEG_IDX = (0, 1, 2, 3)"),
    ("M12_product_of_masses", "transform.py",
     "    return _mobius_vec(kind, [x * y for x, y in zip(za, zb)])",
     "    return _mobius_vec(kind, [x * y for x, y in zip(a, b)])"),
]
EXTRA = [
    ("X13_checker_inverse_sign", "checker_transform.py",
     "u: G[u] - G[a1] - G[a2] + G[b]}", "u: G[u] - G[a1] - G[a2] - G[b]}"),
    ("X14_checker_imports_oracle", "checker_transform.py",
     "from fractions import Fraction\n", "from fractions import Fraction\nfrom sva.transform import KIND_OF as _K\n"),
    ("X15_family_of_one_accepted", "transform.py", "    if len(ws) < 2:\n", "    if len(ws) < 1:\n"),
    ("X16_dual_kind_identity", "transform.py",
     'DUAL_KIND = {"k_down": "k_down", "k_up": "k_up", "t_down": "t_up", "t_up": "t_down"}',
     'DUAL_KIND = {"k_down": "k_down", "k_up": "k_up", "t_down": "t_down", "t_up": "t_up"}'),
    ("X17_reduce_drops_last_operand", "transform.py", "    for v in vecs[1:]:\n        z = _zeta_vec(kind, v)",
     "    for v in vecs[1:-1]:\n        z = _zeta_vec(kind, v)"),
]
MUTANTS = PROTOCOL + EXTRA


def run_one(m):
    mid, fname, old, new = m
    with open(os.path.join(SRC_PKG, fname), encoding="utf-8") as fh:
        original = fh.read()
    count = original.count(old)
    if count != 1:
        return {"id": mid, "file": fname, "applied": False, "occurrences": count, "killed": None}
    with tempfile.TemporaryDirectory(prefix="sva03_mut_") as tmp:
        pkg = os.path.join(tmp, "sva")
        shutil.copytree(SRC_PKG, pkg, ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(pkg, fname), "w", encoding="utf-8") as fh:
            fh.write(original.replace(old, new))
        env = dict(os.environ, SVA_SRC=tmp, SVA03_TIER="fast", PYTHONDONTWRITEBYTECODE="1")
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
