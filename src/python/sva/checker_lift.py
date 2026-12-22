"""SVA-02 independent checker (contract section 8, gate 3).

Written against the bit rules of the contract only. It imports nothing from the oracle
(sva.lift), from sva.weighted or from the SVA-01 checker, uses no C_op tensor and reads no
fixture. Inputs and outputs are plain lists of Fraction in N, F, T, S order; a coupling is a
4 x 4 list of lists, rows = first operand.

- L-joint: bit enumeration. For each nonzero J[i][j] decode the (t, f) bits of i and j, apply the
  bit rule, encode the result, accumulate.
- L-ind: filter products. Sum the masses of the states in each filter of a and of b (bit
  predicates), multiply, and recover the output by Mobius inversion on the 2 x 2 lattice of the
  relevant order (proofs/SVA-02/PROOFS.md K4).
"""
from fractions import Fraction

NAMES = ["N", "F", "T", "S"]
BITS = [(0, 0), (0, 1), (1, 0), (1, 1)]  # (t, f) of N, F, T, S


def _index(t, f):
    return 2 * t + f  # N=0, F=1, T=2, S=3 for (t, f) = (0,0), (0,1), (1,0), (1,1)


def bit_rule(op, x, y):
    (t1, f1), (t2, f2) = x, y
    if op == "kjoin":
        return (t1 | t2, f1 | f2)
    if op == "kmeet":
        return (t1 & t2, f1 & f2)
    if op == "tand":
        return (t1 & t2, f1 | f2)
    if op == "tor":
        return (t1 | t2, f1 & f2)
    raise ValueError("unknown op " + str(op))


def tables():
    """The five tables derived from the bit rules (same layout as golden.json `tables`)."""
    out = {"neg": {}}
    for i in range(4):
        t, f = BITS[i]
        out["neg"][NAMES[i]] = NAMES[_index(f, t)]
    for op in ("kjoin", "kmeet", "tand", "tor"):
        rows = []
        for i in range(4):
            row = ""
            for j in range(4):
                row += NAMES[_index(*bit_rule(op, BITS[i], BITS[j]))]
            rows.append(row)
        out[op] = rows
    return out


def neg(w):
    out = [Fraction(0)] * 4
    for i in range(4):
        t, f = BITS[i]
        out[_index(f, t)] += w[i]
    return out


def joint(op, J):
    """L-joint by bit enumeration."""
    out = [Fraction(0)] * 4
    for i in range(4):
        for j in range(4):
            m = J[i][j]
            if m != 0:
                out[_index(*bit_rule(op, BITS[i], BITS[j]))] += m
    return out


def _mass(w, pred):
    s = Fraction(0)
    for i in range(4):
        if pred(BITS[i][0], BITS[i][1]):
            s += w[i]
    return s


def _filters(op, w):
    """Filter probabilities of w, keyed by the lattice element x, for the order the op needs.

    kmeet: up-sets of <=_k; kjoin: down-sets of <=_k; tand: up-sets of <=_t; tor: down-sets of <=_t.
    <=_k is bitwise on (t, f); <=_t is bitwise on (t, 1 - f).
    """
    out = {}
    for x in range(4):
        tx, fx = BITS[x]
        if op == "kmeet":
            pred = lambda t, f: t >= tx and f >= fx
        elif op == "kjoin":
            pred = lambda t, f: t <= tx and f <= fx
        elif op == "tand":
            pred = lambda t, f: t >= tx and (1 - f) >= (1 - fx)
        elif op == "tor":
            pred = lambda t, f: t <= tx and (1 - f) <= (1 - fx)
        else:
            raise ValueError("unknown op " + str(op))
        out[NAMES[x]] = _mass(w, pred)
    return out


def _mobius(op, G):
    """Invert the filter map on the 2 x 2 lattice (PROOFS.md K4). Returns w in N, F, T, S order."""
    if op == "kmeet":  # up-sets of <=_k: bottom N, atoms F, T, top S
        wS = G["S"]; wT = G["T"] - G["S"]; wF = G["F"] - G["S"]; wN = G["N"] - G["F"] - G["T"] + G["S"]
    elif op == "kjoin":  # down-sets of <=_k
        wN = G["N"]; wF = G["F"] - G["N"]; wT = G["T"] - G["N"]; wS = G["S"] - G["F"] - G["T"] + G["N"]
    elif op == "tand":  # up-sets of <=_t: bottom F, atoms N, S, top T
        wT = G["T"]; wN = G["N"] - G["T"]; wS = G["S"] - G["T"]; wF = G["F"] - G["N"] - G["S"] + G["T"]
    elif op == "tor":  # down-sets of <=_t
        wF = G["F"]; wN = G["N"] - G["F"]; wS = G["S"] - G["F"]; wT = G["T"] - G["N"] - G["S"] + G["F"]
    else:
        raise ValueError("unknown op " + str(op))
    return [wN, wF, wT, wS]


def independent(op, a, b):
    """L-ind by filter products and Mobius inversion. No tensor, no call to a lift."""
    Ga, Gb = _filters(op, a), _filters(op, b)
    return _mobius(op, {x: Ga[x] * Gb[x] for x in NAMES})


def filters(op, w):
    """Exposed for the fixture check of golden.json `filters_k4`."""
    return _filters(op, w)
