import json
import os
import sys
from fractions import Fraction

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.environ.get("SVA_SRC", os.path.join(ROOT, "src", "python"))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

GOLDEN = os.path.join(ROOT, "fixtures", "sva01", "golden.json")


def golden():
    with open(GOLDEN, encoding="utf-8") as fh:
        return json.load(fh)


def fr(xs):
    return [Fraction(x) for x in xs]


def grid(D):
    """All points of Delta^3 with denominator D, exact."""
    for a in range(D + 1):
        for b in range(D + 1 - a):
            for c in range(D + 1 - a - b):
                d = D - a - b - c
                yield (Fraction(a, D), Fraction(b, D), Fraction(c, D), Fraction(d, D))
