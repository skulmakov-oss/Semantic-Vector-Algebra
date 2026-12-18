# SVA-01 independent qualification (QUAL-01)

Dispatch: OWNER comment on issue #1, 2026-12-18 ("GO for independent qualification and tensor
contract design"). Target: PR #2 at `4480ff9710f38569f145c8dac3c7c5a5a88cf638`.
Evidence: `evidence/SVA-01-QUAL/`. Prior evidence in `evidence/SVA-01/` is unchanged.
The copy `evidence/SVA-01-QUAL/QUALIFICATION.md` is the receipt as committed in `92cfe76`; the scope
note under Limitations was added later (`fc2fb73`) and is deliberately not copied into the receipt.
Prior art: the H1 bijection is Theorem 2 of Klein, Majer, Rafiee Rad, arXiv:2003.07408 (2020);
see `docs/RELATED_WORK.md`. Attribution unchanged.

## Verdict

PASS for H1–H7 at 4480ff9, with one correction to REPORT.md (below). 23 of 23 qualification
checks pass, the two qualification runs are byte-identical, 25 of 25 tests pass and 14 of 14
mutants are killed with results equal to the recorded ones. No blocker.

## Independence

`experiments/sva01/qualification/qualify.py` does not import `src/python/sva`. It re-derives every
quantity from the contract text with its own code (exact `Fraction`), and uses numpy only for a
native binary32 control. It was run from a fresh clone at the target commit, twice.

## Results

| Item | Method | Result |
|---|---|---|
| P1 coords ↔ reconstruct | identities are polynomials of degree ≤ 2 per variable; exact check on a 3×3×3 grid proves them identically | pass |
| P1 polytope | vertices of {c ≥ 0, c ≥ p+n−1, c ≤ p, c ≤ n} computed by exact plane intersection | exactly the images of N, F, T, S |
| P2 fiber | 61×61 marginal lattice: both endpoints admissible, ε beyond either end inadmissible, degenerate iff p or n ∈ {0, 1} | pass |
| P3 δ identity, bound | polynomial identities exact; AM-GM chain and maximizers on the D = 120 grid | max \|δ\| = 1/4 only at A, B |
| P4, P5 | direct | pass |
| P6 | definitional, recorded, not machine-checkable | n/a |
| P7 | proof reread line by line; bound tested on 378 102 inputs × 3 precisions (below) | pass |
| Grids D = 12/24/60 | regenerated independently, compared field by field with `evidence/SVA-01/e1_metrics.json` | identical |
| Hashes | `evidence/SVA-01/SHA256SUMS`, E1 raw outputs run-a and run-b | all match |
| Golden fixtures | values recomputed independently, sha256 80ca6f3c…8c95 | match |
| Mutation controls | `tests/sva01/mutants.py` at 4480ff9 | 14/14 killed, equal to recorded |

## Boundary sweep (new seeds 2026121801/02/03, disjoint from E1 seeds 1/2/3)

Families: neighbourhoods of the four vertices (perturbations 2^-1 … 2^-1074), random edges, faces
and interior points with skewed masses, identical marginals at the lower and at the upper feasible
joint-mass bound (exact construction, then rounded), both |δ| = 1/4 cases A and B with their
perturbations, and tiny or subnormal masses beside large ones. Error is measured exactly against
the same formulas on the same float inputs, as in P7. float32 is checked twice: binary64 then
rounded to binary32 (the method of E1), and native numpy float32.

| precision | cases | P7 bound violations | max error | float32 methods agree |
|---|---|---|---|---|
| float64 | 378 102 | 0 | 1.625 u | n/a |
| float32 (emulated) | 378 102 | 0 | 1.625 u | yes, on every case |
| float32 (numpy) | 378 102 | 0 | 1.625 u | yes, on every case |

Bound 5u + 4u². E1 had recorded 1.75 u (float64) and 1.72 u (float32), so the sweep found no larger
error. Max error by family (float64): interior 1.625 u, face 1.44 u, upper joint bound 1.375 u,
lower joint bound 1.22 u, edge and vertex neighbourhood 1.0 u, perturbed A and B 0.5 u, exact A and
B 0, tiny masses 0.27 u.

Reproducer of the maximum (float64, seed 2026121801, family interior), w in N, F, T, S order:
input `0x1.6b9a7b5367a66p-1 0x1.1b7bb3d210260p-3 0x1.044813bd3db20p-3 0x1.8e9259189c754p-6`,
output `0x1.6b9a7b5367a67p-1 …` (w_N off by 1.625 u).
Reproducer for float32 (seed 2026121801, interior):
input `0x1.360c2a0000000p-1 0x1.cd68c00000000p-4 0x1.85fcb00000000p-3 0x1.763c960000000p-4`,
output w_N `0x1.360c260000000p-1` (1.625 u).

## Correction to REPORT.md (finding of this qualification)

REPORT.md §4 says that the float pipeline created no negative component on inputs whose float
values sum exactly to 1. That was true for the 624 E1 stress inputs, but it is false in general.
The new sweep found 1 860 float64 cases and 2 004 float32 cases with an exactly unit float sum and
a negative reconstructed component, all within the P7 bound; the most negative is −2.5 u.
Smallest reproducer (float64, at the lower joint-mass bound, exact sum 1):
input `0x0.0p+0 0x1.eafab53d640eap-2 0x1.256d19dece571p-2 0x1.df3061c79b34ap-3`
gives w_N' = `-0x1.0000000000000p-54` (−0.5 u) where the exact value is 0.
H7 is not affected: its claim is the error bound, and the contract already says that negatives
are counted, not hidden. The original sentence is kept, with an erratum note, in REPORT.md.
Consequence carried into SVA-02: a float lift must report negatives and its bound and must not
clamp silently (SVA-02 protocol K9).

Other counts (float64): 22 628 inputs violate the P7 precondition (w_T + w_S ≤ 1 or w_F + w_S ≤ 1
fails after rounding to float); 40 686 inputs lose a positive mass entirely (mostly the 2^-k
perturbations below half an ulp of the mass beside them), as E1 had already reported.

## Limitations

- The polynomial-identity argument covers P1 and P3; P2's fiber claim and P3's bound are checked
  on finite lattices plus the written proofs, not by a symbolic prover (no sympy available, no
  installs).
- P6 is a definitional statement and is not machine-checked.
- The boundary sweep is randomized within families; it shows the bound is not exceeded on these
  inputs and that the observed maximum is 1.625 u, not that 1.625 u is the true supremum.
- Scope of the grid results (noted on OWNER review, 2026-12-18): the D = 12/24/60 metrics measure
  exact reconstruction and the gap to the independent completion. They say nothing about
  downstream decision error; no decision or task metric exists at this head.
- Raw sweep output (1.5 MB) is kept outside the repository; its SHA256 for both runs is in
  `evidence/SVA-01-QUAL/raw_sha256.txt`.

## Next

`docs/spec/SVA-02-PROTOCOL.md` is submitted with this evidence for OWNER review. No SVA-02 code.
