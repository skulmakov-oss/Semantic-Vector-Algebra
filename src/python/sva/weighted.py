"""SVA-01 exact rational oracle for weighted quadits.

Contract: docs/spec/SVA-01-CONTRACT.md. Component order N, F, T, S.
Only int and fractions.Fraction are accepted; floats are rejected (no implicit conversion).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Optional, Tuple

ORDER = ("N", "F", "T", "S")
BITS = {"N": (0, 0), "F": (0, 1), "T": (1, 0), "S": (1, 1)}


class SVAError(ValueError):
    """Typed rejection. `code` is one of the contract section 4 codes."""

    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code


def _exact(x) -> Fraction:
    if isinstance(x, bool) or not isinstance(x, (int, Fraction)):
        raise SVAError("TYPE", f"exact int or Fraction required, got {type(x).__name__}")
    return Fraction(x)


def _vector(values: Iterable, arity: int) -> Tuple[Fraction, ...]:
    vals = tuple(values)
    if len(vals) != arity:
        raise SVAError("ARITY", f"expected {arity} components, got {len(vals)}")
    return tuple(_exact(v) for v in vals)


def parse_exact(text: str) -> Fraction:
    """Explicit conversion from a decimal or rational string."""
    if not isinstance(text, str):
        raise SVAError("TYPE", "parse_exact takes a string")
    return Fraction(text)


@dataclass(frozen=True)
class WeightedQuad:
    w: Tuple[Fraction, Fraction, Fraction, Fraction]

    def __init__(self, values):
        vals = _vector(values, 4)
        if any(v < 0 for v in vals):
            raise SVAError("NEGATIVE", "negative mass")
        if sum(vals) != 1:
            raise SVAError("SUM", f"masses sum to {sum(vals)}, not 1")
        object.__setattr__(self, "w", vals)


@dataclass(frozen=True)
class SupportScores:
    s: Tuple[Fraction, Fraction, Fraction, Fraction]

    def __init__(self, values):
        vals = _vector(values, 4)
        if any(v < 0 for v in vals):
            raise SVAError("NEGATIVE", "negative score")
        object.__setattr__(self, "s", vals)


@dataclass(frozen=True)
class EvidenceCoords:
    p: Fraction
    n: Fraction
    c: Fraction

    def __init__(self, values):
        p, n, c = _vector(values, 3)
        if not (c >= 0 and c >= p + n - 1 and c <= p and c <= n):
            raise SVAError("INFEASIBLE", f"(p, n, c) = ({p}, {n}, {c}) outside the evidence polytope")
        object.__setattr__(self, "p", p)
        object.__setattr__(self, "n", n)
        object.__setattr__(self, "c", c)


@dataclass(frozen=True)
class Marginals:
    p: Fraction
    n: Fraction

    def __init__(self, values):
        p, n = _vector(values, 2)
        if not (0 <= p <= 1 and 0 <= n <= 1):
            raise SVAError("INFEASIBLE", "marginal outside [0, 1]")
        object.__setattr__(self, "p", p)
        object.__setattr__(self, "n", n)


@dataclass(frozen=True)
class FeatureTensor:
    """4 x d feature rows. No decoder in SVA-01; never a distribution."""

    rows: Tuple[Tuple[Fraction, ...], ...]

    def __init__(self, rows):
        rs = tuple(tuple(r) for r in rows)
        if len(rs) != 4:
            raise SVAError("ARITY", "feature tensor needs 4 rows")
        d = len(rs[0])
        if d < 1 or any(len(r) != d for r in rs):
            raise SVAError("ARITY", "feature rows must share a dimension d >= 1")
        object.__setattr__(self, "rows", tuple(tuple(_exact(x) for x in r) for r in rs))


def _require(obj, cls):
    if not isinstance(obj, cls):
        raise SVAError("DOMAIN", f"{cls.__name__} required, got {type(obj).__name__}")


def embed(q: str) -> WeightedQuad:
    if q not in BITS:
        raise SVAError("DOMAIN", f"unknown quad {q!r}")
    return WeightedQuad([1 if x == q else 0 for x in ORDER])


def marginals(w: WeightedQuad) -> Marginals:
    _require(w, WeightedQuad)
    wN, wF, wT, wS = w.w
    return Marginals([wT + wS, wF + wS])


def coords(w: WeightedQuad) -> EvidenceCoords:
    _require(w, WeightedQuad)
    wN, wF, wT, wS = w.w
    return EvidenceCoords([wT + wS, wF + wS, wS])


def reconstruct(e: EvidenceCoords) -> WeightedQuad:
    _require(e, EvidenceCoords)
    return WeightedQuad([1 - e.p - e.n + e.c, e.n - e.c, e.p - e.c, e.c])


def joint_interval(m: Marginals) -> Tuple[Fraction, Fraction]:
    _require(m, Marginals)
    return (max(Fraction(0), m.p + m.n - 1), min(m.p, m.n))


def independent_completion(m: Marginals) -> WeightedQuad:
    _require(m, Marginals)
    p, n = m.p, m.n
    return WeightedQuad([(1 - p) * (1 - n), (1 - p) * n, p * (1 - n), p * n])


def dependence(w: WeightedQuad) -> Fraction:
    _require(w, WeightedQuad)
    e = coords(w)
    return e.c - e.p * e.n


def ignorance_mass(w: WeightedQuad) -> Fraction:
    _require(w, WeightedQuad)
    return w.w[0]


def conflict_mass(w: WeightedQuad) -> Fraction:
    _require(w, WeightedQuad)
    return w.w[3]


def entropy_bits(w: WeightedQuad) -> float:
    """Shannon entropy in bits, float64 (irrational in general)."""
    _require(w, WeightedQuad)
    return -sum(float(x) * math.log2(float(x)) for x in w.w if x > 0)


def normalize(s: SupportScores) -> WeightedQuad:
    _require(s, SupportScores)
    total = sum(s.s)
    if total == 0:
        raise SVAError("ZERO_MASS", "cannot normalize an all-zero score vector")
    return WeightedQuad([x / total for x in s.s])


def decode_vertex(w: WeightedQuad) -> Optional[str]:
    _require(w, WeightedQuad)
    for q, x in zip(ORDER, w.w):
        if x == 1:
            return q
    return None
