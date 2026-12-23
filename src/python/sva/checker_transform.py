"""SVA-03 independent checker (contract section 8).

Written against the order predicates only. Imports nothing from the oracle (sva.transform), from
SVA-02 code (sva.lift, sva.checker_lift) or from sva.weighted, and reads no fixture. Plain lists of
Fraction in N, F, T, S order.

- transform: coordinate x is the sum of the masses of the states y related to x by the order
  predicate of the kind (`down`: y <= x, `up`: y >= x);
- inverse: explicit inclusion-exclusion with bottom, two atoms and top of the order;
- binary lift under independence: inverse of the pointwise product of the two transforms of the
  kind whose order the op is the join (`down`) or meet (`up`) of.
"""
from fractions import Fraction

NAMES = ["N", "F", "T", "S"]
BITS = {"N": (0, 0), "F": (0, 1), "T": (1, 0), "S": (1, 1)}
KINDS = ["k_down", "k_up", "t_down", "t_up"]


def _leq(order, y, x):
    (ty, fy), (tx, fx) = BITS[y], BITS[x]
    if order == "k":
        return ty <= tx and fy <= fx
    return ty <= tx and (1 - fy) <= (1 - fx)


def related(kind, y, x):
    order, direction = kind.split("_")
    if direction == "down":
        return _leq(order, y, x)
    return _leq(order, x, y)


def matrix(kind):
    return [[1 if related(kind, y, x) else 0 for y in NAMES] for x in NAMES]


def transform(kind, w):
    out = []
    for x in NAMES:
        s = Fraction(0)
        for j, y in enumerate(NAMES):
            if related(kind, y, x):
                s += w[j]
        out.append(s)
    return out


def _lattice(order):
    # bottom, two atoms, top
    if order == "k":
        return "N", ("F", "T"), "S"
    return "F", ("N", "S"), "T"


def inverse(kind, g):
    order, direction = kind.split("_")
    G = dict(zip(NAMES, g))
    b, (a1, a2), u = _lattice(order)
    if direction == "up":
        b, u = u, b
    w = {b: G[b], a1: G[a1] - G[b], a2: G[a2] - G[b], u: G[u] - G[a1] - G[a2] + G[b]}
    return [w[x] for x in NAMES]


def normaliser(kind):
    order, direction = kind.split("_")
    b, _, u = _lattice(order)
    return u if direction == "down" else b


def kind_for(op):
    """Join of an order -> `down`, meet -> `up` (knowledge: kjoin/kmeet; truth: tor/tand)."""
    table = {"kjoin": "k_down", "kmeet": "k_up", "tor": "t_down", "tand": "t_up"}
    return table[op]


def lift_ind(op, a, b):
    k = kind_for(op)
    ga, gb = transform(k, a), transform(k, b)
    return inverse(k, [x * y for x, y in zip(ga, gb)])


def in_image(kind, g):
    """True iff g is the transform of an admissible distribution."""
    if g[NAMES.index(normaliser(kind))] != 1:
        return False
    return all(x >= 0 for x in inverse(kind, g))
