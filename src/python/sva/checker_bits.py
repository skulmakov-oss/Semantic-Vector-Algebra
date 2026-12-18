"""Independent checker for SVA-01.

Written against the contract only, without importing sva.weighted. It treats a weighted quadit
as a joint distribution of two evidence bits (p_bit, n_bit) and computes everything by
enumerating that 2 x 2 table. Inputs: tuples of Fraction in N, F, T, S order.
"""
from fractions import Fraction

LABEL_OF_BITS = {(0, 0): 0, (0, 1): 1, (1, 0): 2, (1, 1): 3}  # index in N,F,T,S order


def table(w):
    return {bits: w[i] for bits, i in LABEL_OF_BITS.items()}


def admissible(w):
    return len(w) == 4 and all(x >= 0 for x in w) and sum(w, Fraction(0)) == 1


def marginal_p(w):
    return sum((m for (pb, nb), m in table(w).items() if pb == 1), Fraction(0))


def marginal_n(w):
    return sum((m for (pb, nb), m in table(w).items() if nb == 1), Fraction(0))


def joint(w):
    return table(w)[(1, 1)]


def from_marginals_and_joint(p, n, c):
    """Fill the 2x2 table from its margins and the (1,1) cell."""
    cell = {(1, 1): c, (1, 0): p - c, (0, 1): n - c}
    cell[(0, 0)] = 1 - cell[(1, 1)] - cell[(1, 0)] - cell[(0, 1)]
    out = [None] * 4
    for bits, i in LABEL_OF_BITS.items():
        out[i] = cell[bits]
    return tuple(out)


def covariance(w):
    t = table(w)
    # E[pb*nb] - E[pb]E[nb], computed from the table, not from the oracle formula
    e_pn = sum((pb * nb * m for (pb, nb), m in t.items()), Fraction(0))
    return e_pn - marginal_p(w) * marginal_n(w)


def product_table(p, n):
    out = [None] * 4
    for (pb, nb), i in LABEL_OF_BITS.items():
        out[i] = (p if pb else 1 - p) * (n if nb else 1 - n)
    return tuple(out)
