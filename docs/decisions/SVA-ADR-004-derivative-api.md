# SVA-ADR-004 — API and conventions of the derivatives

Status: PROPOSED (awaiting OWNER review with the SVA-04 contract, gate G0). Stage: SVA-04.
Depends on SVA-ADR-002 and SVA-ADR-003 (ACCEPTED) and SVA-ADR-001 (PROPOSED; not accepted or frozen
by this ADR).

## Question
How should derivatives of the lifts and transforms be typed and defined so that a tangent or cotangent
is never taken for a distribution, the derivative at the simplex boundary is unambiguous, a reused
variable is never differentiated as an independent copy, and discrete execution never gets a gradient?

## Decision proposed
1. Ambient convention: the Jacobian is the derivative of the polynomial extension on ℚ⁴ (ℚ¹⁶ for a
   coupling); it exists at vertices and edges. Simplex gradients are the Euclidean projection onto
   T = {Σ u = 0}; boundary directions are one-sided along the tangent cone. No clipping.
2. Separate types: `Direction` (any-sign exact 4-vector) for tangents and cotangents, `Jacobian`
   (map, wrt, rows) built only by the API, `SqParam` for the square parameterisation. A `WeightedQuad`
   is never a `Direction` and the reverse.
3. Independence stays explicit: `jac_ind`, `jvp_ind`, `vjp_ind`, `jac_ind_transform` take only an
   `IndependentPair`; `jac_reduce`, `vjp_reduce` only an `IndependentFamily`. A `JointQuad2` is
   differentiated only by `jac_joint` (linear in J). A reused variable is differentiated by `jac_reuse`
   (diagonal coupling), never by the L-ind product rule. Marginals only: `UNDETERMINED`.
4. Transform-path derivatives use `kind_of(op)` only (D3); a wrong kind is never selectable.
5. Exact API only: softmax, log loss and float derivatives are E4 measurement, not API; the square
   parameterisation and Brier loss are the exact parameterisation and loss. Projection onto the
   simplex is a step operator and is not differentiated.
6. No reused error code changes meaning and no new code is added.

## Alternatives considered
- Intrinsic (tangent-space) Jacobians only: rejected; they hide that the maps are defined off the
  simplex and complicate vertices; the ambient form plus projection gives both.
- Softmax as the only parameterisation: rejected; it cannot reach vertices or zero masses, its Jacobian
  saturates near vertices (D8), and exp is not exact.
- Plain tuples for gradients: rejected; a gradient would pass as a distribution.
- Product-rule derivative for any repeated argument: rejected; it is the derivative of an independent
  copy, not of reuse (D7).

## Evidence
Proofs D1–D10 (`proofs/SVA-04/PROOFS.md`) and fixtures (`fixtures/sva04/golden.json`, checked by a second
method outside the repository); implementation evidence only after OWNER GO.

## Consequences
SVA-05 training code differentiates through these functions, with the chosen parameterisation and loss
stated per experiment; any gradient through a discrete state needs a separate contract.
