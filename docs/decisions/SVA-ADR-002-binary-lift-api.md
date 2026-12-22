# SVA-ADR-002 — API of the two binary lifts

Status: ACCEPTED by OWNER 2026-12-22 (`SVA-02-PROTOCOL-REVIEW-2026-12-22.md`), items 1–7 as
proposed. Stage: SVA-02.
Depends on SVA-ADR-001 (PROPOSED). Accepting this ADR does not accept or freeze ADR-001; if ADR-001
changes, this ADR is revisited.

## Question
A binary operation on weighted quadits is not determined by the two operand distributions
(contract K8). How should the API make the caller state the dependence between operands, and how
is reuse of one variable expressed?

## Decision proposed
1. Two operand types for one entry point `lift2(op, x)`: `JointQuad2` (explicit 4×4 coupling,
   L-joint) and `IndependentPair` (explicit independence statement, L-ind = L-joint at a bᵀ).
2. Independence is a value, built only by `declare_independent(a, b)`, not a property of the call
   site. It is visible in logs, fixtures and evidence, and a single dispatcher rejects every other
   operand shape in one place.
3. Operand distributions or marginals without a coupling or declaration are rejected with
   `UNDETERMINED`. No default, no silent independence.
4. Reuse of one variable is `couple_diagonal(a)`; `declare_independent(a, a)` is a redraw and is
   documented as such (K7 witnesses).
5. Optional `expect_a`, `expect_b` let a caller pin the marginals of J; any difference is
   `MARGINAL_MISMATCH`.
6. `JointQuad3` and `lift3` exist only to state and test associativity of L-joint.

## Alternatives considered
- Separate function `lift_independent(op, a, b)`: rejected; the assumption would live only in the
  function name, and the dispatcher could not reject the marginals-only call uniformly.
- Independence as the default when only a and b are given: rejected (K8; Klein et al. 2020 show
  truth-functionality forces independence, so it must be stated, not assumed).
- Output range over all couplings (Fréchet bounds, LP): deferred, possible SVA-03 item.

## Evidence
Proofs K1–K8 and C1 (`proofs/SVA-02/PROOFS.md`), golden fixtures (`fixtures/sva02/`).
Implementation evidence (oracle, independent checker, mutation run, E2) only after OWNER GO.

## Consequences
Every SVA-02 test and experiment names its coupling. Results computed under independence are
labelled L-ind. A future float lift must carry the same operand types.
