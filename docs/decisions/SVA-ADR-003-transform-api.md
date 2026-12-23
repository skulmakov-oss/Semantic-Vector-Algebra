# SVA-ADR-003 — API of the coordinate transforms

Status: ACCEPTED by OWNER 2026-12-23 (`SVA-03-CONTRACT-ACCEPTANCE-2026-12-23.md`), items 1–6 as
proposed. Stage: SVA-03.
Depends on SVA-ADR-002 (ACCEPTED) and SVA-ADR-001 (PROPOSED; not accepted or frozen by this ADR).

## Question
How should transformed coordinates be typed so that a transform is used only with the op it
diagonalises, only under declared independence, and never confused with a distribution?

## Decision proposed
1. A separate type `Transformed(kind, g)`, built only by `zeta`, `tmul` or `from_coordinates`; never a
   `WeightedQuad`, never accepted by SVA-02 functions.
2. Four named kinds `k_down`, `k_up`, `t_down`, `t_up`; `kind_of(op)` is the only mapping from an op
   to a kind; `tmul` of two kinds is `KIND`.
3. `from_coordinates` checks the image domain (normalising coordinate 1 → else `SUM`; M g ≥ 0 → else
   `NEGATIVE`). No clipping.
4. `lift2_transform` takes only an `IndependentPair`; a `JointQuad2` is `DOMAIN` even when it equals
   a bᵀ (values do not declare independence). Marginals-only input stays `UNDETERMINED`.
5. Chains use `IndependentFamily`, built only by `declare_independent_family(ws)` with n ≥ 2.
6. Float transforms are not part of the API in SVA-03; they exist only in E3 as measurement.

## Alternatives considered
- Plain 4-tuples for coordinates: rejected; a coordinate vector would pass as a distribution and the
  kind would be lost (T3 orientation errors become silent).
- Accept any `JointQuad2` that factorises: rejected; it infers independence from values (AGENTS.md).
- One kind with a flag: rejected; four names make the orientation explicit in logs and fixtures.

## Evidence
Proofs T1–T9 (`proofs/SVA-03/PROOFS.md`) and fixtures (`fixtures/sva03/golden.json`); implementation
evidence only after OWNER GO.

## Consequences
Every transform result carries its kind; results computed through transforms are labelled L-ind.
A future float or packed kernel (SVA-08) must keep the kind and the independence declaration.
