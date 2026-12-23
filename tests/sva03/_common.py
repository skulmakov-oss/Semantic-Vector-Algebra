"""Shared helpers for the SVA-03 suite. Sets the source path (honours SVA_SRC).

Tier: SVA03_TIER=full (default) runs the E3 exact sets of contract section 9; SVA03_TIER=fast runs
subsets (D = 4 grid, k/2 domain lattice, one seed, n <= 4, 3 families), used only by the mutation
runner. Every fast set is a subset of the matching full set.
"""
import json
import os
import random
import sys
from fractions import Fraction

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.environ.get("SVA_SRC", os.path.join(ROOT, "src", "python"))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

FULL = os.environ.get("SVA03_TIER", "full") == "full"
GRID_D = 12 if FULL else 4
DOMAIN_DEN = 6 if FULL else 2
SEEDS = (20261222, 20261223, 20261224) if FULL else (20261222,)
CHAIN_NS = (2, 4, 8, 16, 32, 64) if FULL else (2, 4)
FAMILIES = 20 if FULL else 3
OPS = ("kjoin", "kmeet", "tand", "tor")
KINDS = ("k_down", "k_up", "t_down", "t_up")
Q = "NFTS"


def golden():
    with open(os.path.join(ROOT, "fixtures", "sva03", "golden.json"), encoding="utf-8") as fh:
        return json.load(fh)


def fr(xs):
    return [Fraction(x) for x in xs]


def grid(D):
    for a in range(D + 1):
        for b in range(D + 1 - a):
            for c in range(D + 1 - a - b):
                yield (Fraction(a, D), Fraction(b, D), Fraction(c, D), Fraction(D - a - b - c, D))


def domain_vectors(den, normaliser_index):
    """All 4-vectors with entries k/den in [0, 1] and the normalising coordinate equal to 1."""
    r = range(den + 1)
    for x in r:
        for y in r:
            for z in r:
                v = [Fraction(x, den), Fraction(y, den), Fraction(z, den)]
                v.insert(normaliser_index, Fraction(1))
                yield v


def draw(rng):
    """Masses = 4 integers in [0, 1000] normalised exactly; all-zero redrawn (contract E3)."""
    while True:
        m = [rng.randint(0, 1000) for _ in range(4)]
        s = sum(m)
        if s:
            return [Fraction(x, s) for x in m]


ALL_SEEDS = (20261222, 20261223, 20261224)
ALL_NS = (2, 4, 8, 16, 32, 64)


def families():
    """Yield (seed, op, n, index, operands). The full E3 order is always drawn (per seed one Random,
    then ops, n, index), and the tier keeps a subset of it, so fast families are full families."""
    for seed in ALL_SEEDS:
        rng = random.Random(seed)
        for op in OPS:
            for n in ALL_NS:
                for f in range(20):
                    ops_ = [draw(rng) for _ in range(n)]
                    if seed in SEEDS and n in CHAIN_NS and f < FAMILIES:
                        yield seed, op, n, f, ops_
