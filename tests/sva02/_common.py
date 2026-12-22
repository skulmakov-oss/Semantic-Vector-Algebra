"""Shared helpers for the SVA-02 suite. Sets the source path (honours SVA_SRC).

Tier: SVA02_TIER=full (default) runs the E2 sets of contract section 9 (G3, G4);
SVA02_TIER=fast runs subsets of them (D = 4 grid, k/2 couplings, D = 2 triples), used only by the
mutation runner. Every fast set is a subset of the matching full set.
"""
import json
import os
import sys
from fractions import Fraction
from itertools import combinations

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.environ.get("SVA_SRC", os.path.join(ROOT, "src", "python"))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

TIER = os.environ.get("SVA02_TIER", "full")
FULL = TIER == "full"
GRID_D = 12 if FULL else 4          # pairs grid (contract E2: D = 12, 455 points)
COUPLING_DEN = 6 if FULL else 2     # coupling lattice (contract E2: k/6, 54 264 tables)
TRIPLE_D = 4 if FULL else 2         # associativity triples (contract E2: D = 4, 35 points)
CUBE_DEN = 2                        # lift3 cubes (contract E2: k/2, 2 080 tables)

OPS = ("kjoin", "kmeet", "tand", "tor")
DUAL = {"tand": "tor", "tor": "tand", "kjoin": "kjoin", "kmeet": "kmeet"}
Q = "NFTS"


def _load(name):
    with open(os.path.join(ROOT, "fixtures", "sva02", name), encoding="utf-8") as fh:
        return json.load(fh)


def golden():
    return _load("golden.json")


def witness():
    return _load("dependence_witness.json")


def fr(xs):
    return [Fraction(x) for x in xs]


def coupling_rows(d):
    """{"row,col": mass} -> 4 x 4 list of Fraction."""
    J = [[Fraction(0)] * 4 for _ in range(4)]
    for k, v in d.items():
        i, j = k.split(",")
        J[Q.index(i)][Q.index(j)] = Fraction(v)
    return J


def grid(D):
    """All points of the 3-simplex with denominator D, exact."""
    for a in range(D + 1):
        for b in range(D + 1 - a):
            for c in range(D + 1 - a - b):
                yield (Fraction(a, D), Fraction(b, D), Fraction(c, D), Fraction(D - a - b - c, D))


def compositions(total, parts):
    """All tuples of `parts` nonnegative integers summing to `total` (stars and bars)."""
    for bars in combinations(range(total + parts - 1), parts - 1):
        prev, out = -1, []
        for b in bars:
            out.append(b - prev - 1)
            prev = b
        out.append(total + parts - 2 - prev)
        yield tuple(out)


def couplings(den):
    """All 4 x 4 tables with entries k/den, sum 1."""
    for c in compositions(den, 16):
        yield [[Fraction(c[4 * i + j], den) for j in range(4)] for i in range(4)]


def cubes(den):
    """All 4 x 4 x 4 tables with entries k/den, sum 1."""
    for c in compositions(den, 64):
        yield [[[Fraction(c[16 * i + 4 * j + k], den) for k in range(4)] for j in range(4)] for i in range(4)]


def outer(a, b):
    return [[a[i] * b[j] for j in range(4)] for i in range(4)]


def transpose(J):
    return [[J[j][i] for j in range(4)] for i in range(4)]


NEG_IDX = [0, 2, 1, 3]


def neg_coupling(J):
    """J_neg[i][j] = J[neg i][neg j]."""
    return [[J[NEG_IDX[i]][NEG_IDX[j]] for j in range(4)] for i in range(4)]
