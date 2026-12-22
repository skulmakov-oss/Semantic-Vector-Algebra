"""SVA-02 exact rational oracle: negation and the four binary lifts of weighted quadits.

Contract: docs/spec/SVA-02-CONTRACT.md (frozen at b1dfae6, reviewed 2026-12-22).
Decision: docs/decisions/SVA-ADR-002-binary-lift-api.md (ACCEPTED).
Component order N, F, T, S. Only int and fractions.Fraction are accepted.
A binary lift needs an explicit coupling (JointQuad2) or an explicit independence statement
(IndependentPair from declare_independent). Operand distributions alone are UNDETERMINED.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional, Tuple

from sva.weighted import (ORDER, Marginals, SVAError, WeightedQuad, coords, reconstruct,
                          EvidenceCoords, _exact)

OPS = ("kjoin", "kmeet", "tand", "tor")

# Frozen tables of contract section 2 (rows = first operand, columns = second, order N, F, T, S).
TABLES = {
    "kjoin": ("NFTS", "FFSS", "TSTS", "SSSS"),
    "kmeet": ("NNNN", "NFNF", "NNTT", "NFTS"),
    "tand": ("NFNF", "FFFF", "NFTS", "FFSS"),
    "tor": ("NNTT", "NFTS", "TTTT", "TSTS"),
}
NEG = {"N": "N", "F": "T", "T": "F", "S": "S"}
_IDX = {q: i for i, q in enumerate(ORDER)}

# C_op[k][i][j] = 1 iff i op j = k (contract section 2, tensor form).
C = {op: [[[1 if _IDX[TABLES[op][i][j]] == k else 0 for j in range(4)] for i in range(4)]
          for k in range(4)] for op in OPS}
# P[k][i] = 1 iff k = neg(i).
P = [[1 if _IDX[NEG[ORDER[i]]] == k else 0 for i in range(4)] for k in range(4)]
# Sparse tensor: the nonzero (k, i, j) of C_op.
SPARSE = {op: tuple((k, i, j) for k in range(4) for i in range(4) for j in range(4) if C[op][k][i][j])
          for op in OPS}


def _matrix(rows, shape) -> Tuple:
    if not isinstance(rows, (list, tuple)) or len(rows) != shape[0]:
        raise SVAError("SHAPE", f"expected {shape[0]} rows")
    if len(shape) == 1:
        return tuple(_exact(x) for x in rows)
    return tuple(_matrix(r, shape[1:]) for r in rows)


def _flat(t):
    if isinstance(t, tuple):
        for x in t:
            yield from _flat(x)
    else:
        yield t


def _admissible(t):
    vals = list(_flat(t))
    if any(v < 0 for v in vals):
        raise SVAError("NEGATIVE", "negative mass in coupling")
    if sum(vals) != 1:
        raise SVAError("SUM", f"coupling masses sum to {sum(vals)}, not 1")


@dataclass(frozen=True)
class JointQuad2:
    """Explicit coupling J of two quadit-valued operands; rows = first operand."""

    J: Tuple[Tuple[Fraction, ...], ...]

    def __init__(self, rows):
        J = _matrix(rows, (4, 4))
        _admissible(J)
        object.__setattr__(self, "J", J)


@dataclass(frozen=True)
class JointQuad3:
    """Coupling T of three operands; used for K6 associativity only."""

    T: Tuple

    def __init__(self, cube):
        T = _matrix(cube, (4, 4, 4))
        _admissible(T)
        object.__setattr__(self, "T", T)


_TOKEN = object()


@dataclass(frozen=True)
class IndependentPair:
    """The caller's explicit statement that two operands are independent."""

    a: WeightedQuad
    b: WeightedQuad

    def __init__(self, a, b, _token=None):
        if _token is not _TOKEN:
            raise SVAError("DOMAIN", "IndependentPair is built only by declare_independent(a, b)")
        object.__setattr__(self, "a", a)
        object.__setattr__(self, "b", b)


def _require_wq(w, what):
    if isinstance(w, (list, tuple)):
        if len(w) != 4:
            raise SVAError("ARITY", f"{what}: expected 4 components, got {len(w)}")
        raise SVAError("DOMAIN", f"{what}: WeightedQuad required, got a plain sequence")
    if not isinstance(w, WeightedQuad):
        raise SVAError("DOMAIN", f"{what}: WeightedQuad required, got {type(w).__name__}")
    return w


def _check_op(op):
    if op not in OPS:
        raise SVAError("OP", f"unknown operation {op!r}")


def declare_independent(a, b) -> IndependentPair:
    return IndependentPair(_require_wq(a, "a"), _require_wq(b, "b"), _token=_TOKEN)


def couple_diagonal(a) -> JointQuad2:
    """Reuse of one variable: J = diag(a)."""
    a = _require_wq(a, "a").w
    return JointQuad2([[a[i] if i == j else 0 for j in range(4)] for i in range(4)])


def _outer(a: WeightedQuad, b: WeightedQuad) -> JointQuad2:
    return JointQuad2([[a.w[i] * b.w[j] for j in range(4)] for i in range(4)])


def joint_marginals(J) -> Tuple[WeightedQuad, WeightedQuad]:
    if not isinstance(J, JointQuad2):
        raise SVAError("DOMAIN", f"JointQuad2 required, got {type(J).__name__}")
    rows = [sum(J.J[i]) for i in range(4)]
    cols = [sum(J.J[i][j] for i in range(4)) for j in range(4)]
    return WeightedQuad(rows), WeightedQuad(cols)


def neg(w) -> WeightedQuad:
    w = _require_wq(w, "w").w
    return WeightedQuad([sum(P[k][i] * w[i] for i in range(4)) for k in range(4)])


def _joint(op, J: JointQuad2) -> WeightedQuad:
    """Table enumeration: (op J)_k = sum_{i,j} C_op[k, i, j] J[i, j]."""
    Cop = C[op]
    return WeightedQuad([sum(Cop[k][i][j] * J.J[i][j] for i in range(4) for j in range(4))
                         for k in range(4)])


def _undetermined(x):
    if isinstance(x, Marginals):
        return True
    if isinstance(x, (list, tuple)) and len(x) == 2 and all(isinstance(e, (WeightedQuad, Marginals)) for e in x):
        return True
    return False


def lift2(op, x, expect_a: Optional[WeightedQuad] = None, expect_b: Optional[WeightedQuad] = None) -> WeightedQuad:
    """Binary lift. x: JointQuad2 (L-joint) or IndependentPair (L-ind). Nothing else."""
    _check_op(op)
    if isinstance(x, IndependentPair):
        if expect_a is not None or expect_b is not None:
            raise SVAError("DOMAIN", "expect_a/expect_b apply to a JointQuad2 only")
        return _joint(op, _outer(x.a, x.b))
    if isinstance(x, JointQuad2):
        if expect_a is not None or expect_b is not None:
            ma, mb = joint_marginals(x)
            for name, exp, got in (("a", expect_a, ma), ("b", expect_b, mb)):
                if exp is None:
                    continue
                _require_wq(exp, "expect_" + name)
                if exp.w != got.w:
                    raise SVAError("MARGINAL_MISMATCH", f"expect_{name} {exp.w} differs from marginal {got.w}")
        return _joint(op, x)
    if _undetermined(x):
        raise SVAError("UNDETERMINED", "operand distributions or marginals alone do not determine a binary "
                       "lift; give a JointQuad2 or declare_independent(a, b)")
    if isinstance(x, (list, tuple)):
        raise SVAError("ARITY", f"a binary lift takes one coupling, got a sequence of {len(x)}")
    raise SVAError("DOMAIN", f"JointQuad2 or IndependentPair required, got {type(x).__name__}")


def lift3(op, T, assoc) -> WeightedQuad:
    """Distribution of (X op Y) op Z (assoc='left') or X op (Y op Z) (assoc='right') under T."""
    _check_op(op)
    if not isinstance(T, JointQuad3):
        raise SVAError("DOMAIN", f"JointQuad3 required, got {type(T).__name__}")
    if assoc not in ("left", "right"):
        raise SVAError("DOMAIN", f"assoc must be 'left' or 'right', got {assoc!r}")
    tab = TABLES[op]
    out = [Fraction(0)] * 4
    for i in range(4):
        for j in range(4):
            for k in range(4):
                m = T.T[i][j][k]
                if not m:
                    continue
                if assoc == "left":
                    r = tab[_IDX[tab[i][j]]][k]
                else:
                    r = tab[i][_IDX[tab[j][k]]]
                out[_IDX[r]] += m
    return WeightedQuad(out)


# ---- parity paths of contract section 7 (same oracle module; not the independent checker) ----

def lift2_sparse(op, J: JointQuad2) -> WeightedQuad:
    """Sparse tensor path: apply the nonzero (k, i, j) of C_op to J."""
    _check_op(op)
    if not isinstance(J, JointQuad2):
        raise SVAError("DOMAIN", f"JointQuad2 required, got {type(J).__name__}")
    out = [Fraction(0)] * 4
    for k, i, j in SPARSE[op]:
        out[k] += J.J[i][j]
    return WeightedQuad(out)


def closed_form_ind(op, a, b) -> WeightedQuad:
    """Contract C1: closed forms under L-ind in coordinates (p, n, c), then reconstruct."""
    _check_op(op)
    a, b = _require_wq(a, "a"), _require_wq(b, "b")
    ea, eb = coords(a), coords(b)
    wa, wb = a.w, b.w
    if op == "kmeet":
        p, n, c = ea.p * eb.p, ea.n * eb.n, ea.c * eb.c
    elif op == "kjoin":
        p = 1 - (1 - ea.p) * (1 - eb.p)
        n = 1 - (1 - ea.n) * (1 - eb.n)
        wN = wa[0] * wb[0]
        c = wN - 1 + p + n
    elif op == "tand":
        p = ea.p * eb.p
        n = 1 - (1 - ea.n) * (1 - eb.n)
        wT = wa[2] * wb[2]
        c = p - wT
    else:  # tor
        p = 1 - (1 - ea.p) * (1 - eb.p)
        n = ea.n * eb.n
        wF = wa[1] * wb[1]
        c = n - wF
    return reconstruct(EvidenceCoords([p, n, c]))
