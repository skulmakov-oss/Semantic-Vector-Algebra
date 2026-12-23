"""Committed raw E3 float file: hash, strict schema and recomputation (review R2).
Fails, never skips, when the raw file or its receipts are missing.

The verifier runs in a separate interpreter, so that importing the E3 runner (which puts the repository
sources on sys.path) cannot replace the modules under test; the raw file is checked against the
committed sources, whatever SVA_SRC points to."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VERIFY = os.path.join(ROOT, "experiments", "sva03", "verify_e3_raw.py")
EV = os.path.join(ROOT, "evidence", "SVA-03")


def run(ev):
    p = subprocess.run([sys.executable, "-I", "-B", VERIFY, ev], capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout.strip()


class TestE3Raw(unittest.TestCase):
    def test_committed_raw_verifies(self):
        rc, out = run(EV)
        self.assertEqual(rc, 0, out)
        res = json.loads(out)
        self.assertEqual(res["raw_sha256"], "d2e63032c37e597ca49a3a7265e81f46593037e2f280766f1b3237ba1aa67902")
        self.assertEqual(res["lines"], 1920)

    def test_missing_directory_refused(self):
        rc, out = run(os.path.join(EV, "does-not-exist"))
        self.assertEqual(rc, 2, out)
        self.assertFalse(json.loads(out)["ok"])


if __name__ == "__main__":
    unittest.main()
