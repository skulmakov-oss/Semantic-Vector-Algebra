# SVA-ADR-001 — Weighted quadit type domains

Status: PROPOSED (awaiting OWNER acceptance). Stage: SVA-01.

## Question
How should four weights over N, F, T, S be typed so that distributions, unnormalized support and
feature embeddings cannot be confused, and which coordinate system is canonical?

## Decision proposed
1. Six separate domains (`Quad`, `WeightedQuad`, `EvidenceCoords`, `Marginals`, `SupportScores`,
   `FeatureTensor`) with no implicit conversions; contract in `docs/spec/SVA-01-CONTRACT.md`.
2. Canonical storage: four masses. Canonical analysis coordinates: (p, n, c), which are an exact
   bijection (proof P1) and make the dependence coordinate explicit.
3. Two marginals alone are a lossy projection. Completing them requires an explicit named
   assumption; `independent_completion` is the only one defined in SVA-01.
4. Exact rational oracle is the reference; floats are controls with declared bounds.
5. Invalid input is rejected with typed codes; no clipping, renormalization or N fallback.

## Alternatives considered
- (p, n) as canonical: rejected, loses the joint coordinate (P2, P3).
- Categorical distribution over 4 labels as a distinct encoding: same state space (P6); kept only
  as a baseline name.
- Implicit normalization of scores: rejected (AGENTS.md, SVA-MODEL-v0 §1).

## Evidence
Proofs P1–P7, golden fixtures, independent checker, mutation run and E1 measurements
(`evidence/SVA-01/`).

## Consequences
SVA-02 lifts must take either an independent pair of `WeightedQuad` or an explicit joint table;
they cannot recover dependence from marginals.
