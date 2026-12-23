"""Dependency audit of the SVA-03 independent checker checker_transform.py (SVA-03 contract section 8;
same design as the SVA-02 audit, OWNER review record 2026-12-22, decision 6). Layers:
A static: AST allowlist of imports, banned names, no dunder attributes, no fixture/oracle strings
  (docstrings excluded);
B runtime: fresh `python -I -B` subprocess with an import trap for sva.* and a recording open();
C substitution: a raising oracle module and a corrupted fixture leave the checker output unchanged.
Controls: smuggling variants of the real checker text are each flagged.
B and C cover executed paths only; A covers the rest. This is a review aid, not a sandbox.
"""
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from _common import ROOT, SRC

CHECKER = os.path.join(SRC, "sva", "checker_transform.py")
ALLOW_IMPORTS = {"fractions"}
BANNED_NAMES = {"__import__", "open", "exec", "eval", "compile", "globals", "vars", "getattr",
                "__builtins__", "importlib", "locals", "setattr", "delattr"}
BANNED_STRINGS = ("golden", "fixtures", ".json", "sva.")


def static_findings(src):
    tree = ast.parse(src)
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                docstrings.add(id(first.value))
    bad = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            bad += ["import " + a.name for a in n.names if a.name.split(".")[0] not in ALLOW_IMPORTS]
        elif isinstance(n, ast.ImportFrom):
            if n.level or (n.module or "").split(".")[0] not in ALLOW_IMPORTS:
                bad.append("from %s%s" % ("." * n.level, n.module or ""))
        elif isinstance(n, ast.Name) and n.id in BANNED_NAMES:
            bad.append("name " + n.id)
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__") and n.attr.endswith("__"):
            bad.append("dunder ." + n.attr)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docstrings:
            if any(s in n.value for s in BANNED_STRINGS):
                bad.append("string %r" % n.value)
    return bad


# Runs the checker's public entry points on fixed reference inputs; prints JSON.
PROBE = r'''
import json, sys, builtins, importlib.util
src_root, checker_path, trap = sys.argv[1], sys.argv[2], sys.argv[3] == "1"
sys.path.insert(0, src_root)
seen = []
if trap:
    class Trap:
        def find_spec(self, name, path=None, target=None):
            if name.split(".")[0] == "sva" and name not in ("sva", "sva.checker_transform"):
                seen.append("import " + name)
                raise ImportError("blocked " + name)
            return None
    sys.meta_path.insert(0, Trap())
    real_open = builtins.open
    def recording_open(*a, **k):
        seen.append("open " + str(a[0]))
        raise PermissionError("open blocked during audit")
    builtins.open = recording_open
try:
    spec = importlib.util.spec_from_file_location("sva.checker_transform", checker_path)
    m = importlib.util.module_from_spec(spec)
    sys.modules["sva.checker_transform"] = m
    spec.loader.exec_module(m)
    from fractions import Fraction as F
    a = [F(1, 2), F(0), F(1, 2), F(0)]
    b = [F(1, 10), F(1, 5), F(3, 10), F(2, 5)]
    J = [[F(1, 4), F(0), F(0), F(0)], [F(0), F(0), F(1, 4), F(0)], [F(0), F(1, 8), F(0), F(1, 8)], [F(1, 4), F(0), F(0), F(0)]]
    out = {}
    for k in ("k_down", "k_up", "t_down", "t_up"):
        out["matrix_" + k] = m.matrix(k)
        out["transform_" + k] = [str(x) for x in m.transform(k, b)]
        out["inverse_" + k] = [str(x) for x in m.inverse(k, m.transform(k, b))]
        out["in_image_" + k] = m.in_image(k, m.transform(k, a))
    for op in ("kjoin", "kmeet", "tand", "tor"):
        out["ind_" + op] = [str(x) for x in m.lift_ind(op, a, b)]
except Exception as e:
    out = "EXC " + type(e).__name__
if trap:
    builtins.open = real_open
print(json.dumps({"seen": seen, "out": out}, sort_keys=True))
'''


def probe(src_root, checker_path, trap, env_extra=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
               SVA02_FIXTURES=os.path.join(ROOT, "fixtures", "sva03"))
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, "-I", "-B", "-c", PROBE, src_root, checker_path, "1" if trap else "0"],
                       capture_output=True, text=True, env=env, timeout=120)
    return json.loads(p.stdout)


def substitution(checker_path):
    """Copy the package and the fixtures, poison the oracle and the fixture, probe without trap."""
    with tempfile.TemporaryDirectory(prefix="sva03_audit_") as tmp:
        shutil.copytree(os.path.join(SRC, "sva"), os.path.join(tmp, "src", "sva"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        for mod in ("lift.py", "transform.py", "checker_lift.py"):
            with open(os.path.join(tmp, "src", "sva", mod), "w", encoding="utf-8") as fh:
                fh.write("raise RuntimeError('poisoned " + mod + "')\n")
        with open(os.path.join(tmp, "src", "sva", "weighted.py"), "w", encoding="utf-8") as fh:
            fh.write("raise RuntimeError('poisoned weighted')\n")
        fx = os.path.join(tmp, "fixtures", "sva03")
        os.makedirs(fx)
        with open(os.path.join(ROOT, "fixtures", "sva03", "golden.json"), encoding="utf-8") as fh:
            g = json.load(fh)
        for k in g["matrices"]:
            g["matrices"][k]["Z"] = [[1] * 4] * 4
        with open(os.path.join(fx, "golden.json"), "w", encoding="utf-8") as fh:
            json.dump(g, fh)
        return probe(os.path.join(tmp, "src"), checker_path, trap=False,
                     env_extra={"SVA02_FIXTURES": fx})


def audit(checker_path):
    with open(checker_path, encoding="utf-8") as fh:
        src = fh.read()
    a = static_findings(src)
    clean = probe(SRC, checker_path, trap=False)
    b = probe(SRC, checker_path, trap=True)
    c = substitution(checker_path)
    return {"A": a, "B": b["seen"] + ([] if b["out"] == clean["out"] else ["output changed under trap"]),
            "C": [] if c["out"] == clean["out"] else ["output changed under substitution"], "clean": clean["out"]}


SMUGGLERS = {
    "direct_import": "from sva.transform import KIND_OF as _T\n",
    "relative_import": "from . import transform as _tr\n",
    "dynamic_import": "_m = __import__('sva.' + 'transform')\n",
    "fixture_read": "import json as _json, os as _os\n_G = _json.load(open(_os.environ.get('SVA02_FIXTURES', '.') + '/golden.json'))\n",
    "dunder_escape": "_b = Fraction.__new__.__globals__['__builtins__']\n_m2 = _b['__imp' + 'ort__']('sva.tr' + 'ansform') if isinstance(_b, dict) else None\n",
}


class CheckerAudit(unittest.TestCase):
    def test_real_checker_passes_all_layers(self):
        r = audit(CHECKER)
        self.assertEqual(r["A"], [], "static")
        self.assertEqual(r["B"], [], "runtime")
        self.assertEqual(r["C"], [], "substitution")
        self.assertIsInstance(r["clean"], dict)

    def test_each_smuggling_variant_is_flagged(self):
        with open(CHECKER, encoding="utf-8") as fh:
            src = fh.read()
        anchor = "from fractions import Fraction\n"
        self.assertEqual(src.count(anchor), 1)
        with tempfile.TemporaryDirectory(prefix="sva03_smuggle_") as tmp:
            for name, line in SMUGGLERS.items():
                path = os.path.join(tmp, name + ".py")
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(src.replace(anchor, anchor + line))
                r = audit(path)
                self.assertIsInstance(r["clean"], dict, name + ": variant must run, not crash")
                self.assertTrue(r["A"], name + ": static layer missed it")
                self.assertTrue(r["B"], name + ": runtime layer missed it")
                self.assertTrue(r["A"] or r["B"] or r["C"], name)


if __name__ == "__main__":
    unittest.main()
