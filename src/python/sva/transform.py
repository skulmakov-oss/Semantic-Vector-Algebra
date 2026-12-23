"""SVA-03 exact oracle: zeta and Möbius coordinate transforms for the knowledge and truth lattices.

Contract: docs/spec/SVA-03-CONTRACT.md (accepted 2026-12-23). Decision: SVA-ADR-003 (ACCEPTED).
Component order N, F, T, S; index = 2 t + f. Each kind is a linear map; fast transforms run one
pass per bit (Yates). A transform is used only with the op it diagonalises (kind_of), only under
declared independence (IndependentPair / IndependentFamily), and never as a distribution.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Tuple

from sva.lift import OPS, TABLES, IndependentPair, JointQuad2, _require_wq, _undetermined
from sva.weighted import SVAError, WeightedQuad, _exact

KINDS = ("k_down", "k_up", "t_down", "t_up")
KIND_OF = {"kjoin": "k_down", "kmeet": "k_up", "tor": "t_down", "tand": "t_up"}
# index of the coordinate that equals sum(w) (top for `down`, bottom for `up`)
NORMALISER = {"k_down": 3, "k_up": 0, "t_down": 2, "t_up": 1}
# Under negation (t, f) -> (f, t): Z_k(neg w)(x) = Z_k(w)(neg x); Z_t_up(neg w)(x) = Z_t_down(w)(neg x).
DUAL_KIND = {"k_down": "k_down", "k_up": "k_up", "t_down": "t_up", "t_up": "t_down"}
NEG_IDX = (0, 2, 1, 3)


def _passes(kind):
    """The two fast passes of a kind as lists of (dst, src) index pairs: v[dst] += v[src].

    Bit t has step 2, bit f step 1. A `down` pass updates coordinates at the upper value of the bit
    from the lower value; an `up` pass the reverse. In the truth order the f bit is reversed."""
    order, direction = kind.split("_")
    out = []
    for step, reversed_bit in ((2, False), (1, order == "t")):
        lower_set = [i for i in range(4) if (i & step) == 0]          # bit value 0
        pairs = [(i + step, i) for i in lower_set]                     # dst at 1, src at 0
        upper_is_one = not reversed_bit
        if (direction == "down") != upper_is_one:
            pairs = [(s, d) for d, s in pairs]
        out.append(pairs)
    return out


PASSES = {k: _passes(k) for k in KINDS}


def _zeta_vec(kind, w):
    v = list(w)
    for pairs in PASSES[kind]:
        for dst, src in pairs:
            v[dst] = v[dst] + v[src]
    return v


def _mobius_vec(kind, g):
    v = list(g)
    for pairs in reversed(PASSES[kind]):
        for dst, src in pairs:
            v[dst] = v[dst] - v[src]
    return v


def _check_kind(kind):
    if kind not in KINDS:
        raise SVAError("KIND", f"unknown transform kind {kind!r}")


def _check_op(op):
    if op not in OPS:
        raise SVAError("OP", f"unknown operation {op!r}")


_TOKEN = object()


@dataclass(frozen=True)
class Transformed:
    """Coordinates g of one quadit in one transform kind. Not a distribution."""

    kind: str
    g: Tuple[Fraction, Fraction, Fraction, Fraction]

    def __init__(self, kind, g, _token=None):
        if _token is not _TOKEN:
            raise SVAError("DOMAIN", "Transformed is built only by zeta, tmul or from_coordinates")
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "g", tuple(g))


@dataclass(frozen=True)
class IndependentFamily:
    """The caller's explicit statement that n >= 2 operands are mutually independent."""

    ws: Tuple[WeightedQuad, ...]

    def __init__(self, ws, _token=None):
        if _token is not _TOKEN:
            raise SVAError("DOMAIN", "IndependentFamily is built only by declare_independent_family")
        object.__setattr__(self, "ws", tuple(ws))


def kind_of(op) -> str:
    _check_op(op)
    return KIND_OF[op]


def zeta(w, kind) -> Transformed:
    _check_kind(kind)
    w = _require_wq(w, "w")
    return Transformed(kind, _zeta_vec(kind, w.w), _token=_TOKEN)


def mobius(g) -> WeightedQuad:
    if not isinstance(g, Transformed):
        raise SVAError("DOMAIN", f"Transformed required, got {type(g).__name__}")
    return WeightedQuad(_mobius_vec(g.kind, g.g))


def tmul(g, h) -> Transformed:
    for x in (g, h):
        if not isinstance(x, Transformed):
            raise SVAError("DOMAIN", f"Transformed required, got {type(x).__name__}")
    if g.kind != h.kind:
        raise SVAError("KIND", f"pointwise product of different kinds {g.kind} and {h.kind}")
    return Transformed(g.kind, [x * y for x, y in zip(g.g, h.g)], _token=_TOKEN)


def from_coordinates(values, kind) -> Transformed:
    """Coordinates given directly; checked against the image domain (contract T4)."""
    _check_kind(kind)
    if not isinstance(values, (list, tuple)):
        raise SVAError("DOMAIN", "a sequence of 4 exact numbers is required")
    if len(values) != 4:
        raise SVAError("ARITY", f"expected 4 coordinates, got {len(values)}")
    g = [_exact(v) for v in values]
    if g[NORMALISER[kind]] != 1:
        raise SVAError("SUM", f"normalising coordinate is {g[NORMALISER[kind]]}, not 1")
    w = _mobius_vec(kind, g)
    if any(x < 0 for x in w):
        raise SVAError("NEGATIVE", f"Mobius inverse {tuple(w)} has a negative mass")
    return Transformed(kind, g, _token=_TOKEN)


def neg_transformed(g) -> Transformed:
    """Transform of neg(w) from the transform of w (contract T6): kind -> dual kind, coordinates
    permuted by negation of the coordinate index."""
    if not isinstance(g, Transformed):
        raise SVAError("DOMAIN", f"Transformed required, got {type(g).__name__}")
    return Transformed(DUAL_KIND[g.kind], [g.g[NEG_IDX[x]] for x in range(4)], _token=_TOKEN)


def _lift_vec(kind, a, b):
    za, zb = _zeta_vec(kind, a), _zeta_vec(kind, b)
    return _mobius_vec(kind, [x * y for x, y in zip(za, zb)])


def _guard(op, kind):
    if KIND_OF[op] != kind:
        raise SVAError("KIND", f"{kind} does not diagonalise {op}")


def lift2_transform(op, x) -> WeightedQuad:
    """SVA-02 L-ind through the transform of kind_of(op). Only an IndependentPair is accepted."""
    _check_op(op)
    if isinstance(x, IndependentPair):
        kind = KIND_OF[op]
        _guard(op, kind)
        return WeightedQuad(_lift_vec(kind, x.a.w, x.b.w))
    if isinstance(x, JointQuad2):
        raise SVAError("DOMAIN", "transforms apply only under declared independence; a JointQuad2 is not "
                       "accepted even when it equals a b^T")
    if _undetermined(x):
        raise SVAError("UNDETERMINED", "operand distributions or marginals alone do not determine a binary lift")
    if isinstance(x, (list, tuple)):
        raise SVAError("ARITY", f"one IndependentPair required, got a sequence of {len(x)}")
    raise SVAError("DOMAIN", f"IndependentPair required, got {type(x).__name__}")


def declare_independent_family(ws) -> IndependentFamily:
    if not isinstance(ws, (list, tuple)):
        raise SVAError("DOMAIN", "a sequence of WeightedQuad is required")
    if len(ws) < 2:
        raise SVAError("ARITY", f"a family needs at least 2 operands, got {len(ws)}")
    return IndependentFamily([_require_wq(w, "operand") for w in ws], _token=_TOKEN)


def reduce_ind(op, fam) -> WeightedQuad:
    """n-fold L-ind reduction: Mobius of the pointwise product of the n transforms (contract T5)."""
    _check_op(op)
    if not isinstance(fam, IndependentFamily):
        if isinstance(fam, (list, tuple)) and all(isinstance(e, WeightedQuad) for e in fam):
            raise SVAError("UNDETERMINED", "operands alone do not declare independence; use "
                           "declare_independent_family")
        raise SVAError("DOMAIN", f"IndependentFamily required, got {type(fam).__name__}")
    kind = KIND_OF[op]
    _guard(op, kind)
    return WeightedQuad(_reduce_vec(kind, [w.w for w in fam.ws]))


def _reduce_vec(kind, vecs):
    prod = _zeta_vec(kind, vecs[0])
    for v in vecs[1:]:
        z = _zeta_vec(kind, v)
        prod = [x * y for x, y in zip(prod, z)]
    return _mobius_vec(kind, prod)


_STATE = {q: i for i, q in enumerate("NFTS")}


def _table_ind_vec(op, a, b):
    """Declared reference table enumeration (contract T9): accumulate a_i b_j into the accumulator of
    the state i op j; accumulators start at 0. Used for operation counts and E3 baselines."""
    tab = TABLES[op]
    acc = [0, 0, 0, 0]
    for i in range(4):
        for j in range(4):
            k = _STATE[tab[i][j]]
            acc[k] = acc[k] + a[i] * b[j]
    return acc


def matrix(kind, inverse=False):
    """Z (or M) as a 4 x 4 int matrix, rows = coordinate x, columns = state y, from the fast passes."""
    _check_kind(kind)
    cols = [(_mobius_vec if inverse else _zeta_vec)(kind, [1 if i == j else 0 for i in range(4)]) for j in range(4)]
    return [[cols[j][i] for j in range(4)] for i in range(4)]
