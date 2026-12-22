# SVA-02 — Negation and binary tensor lifts: frozen contract

Status: FROZEN before implementation (commit 1 of branch `research/sva-02-contract`).
Base: `main` @ `4bfed09` (SVA-01 merged, accepted by OWNER at `0cbd678`).
Turns `docs/spec/SVA-02-PROTOCOL.md` into a contract; does not change the protocol or SVA-01.
Implementation (oracle, checker, tests, E2) starts only after an explicit OWNER GO
(protocol §7 gate 4). Any later change to this file is a dated amendment in §12, never a silent edit.

Depends on: `docs/spec/SVA-01-CONTRACT.md` domains and `SVA-ADR-001`, whose status is PROPOSED.
This contract does not freeze or accept ADR-001. If ADR-001 changes, this contract and
`SVA-ADR-002` are revisited by amendment.

Prior art, cited in every SVA-02 artifact: Klein, Majer, Rafiee Rad, "Probabilities with Gaps and
Gluts", arXiv:2003.07408 (2020): a truth-functional probabilistic conjunction in the sense of Dunn
(2010) forces independence. L-ind below is that construction; the closed forms of §6 C1 follow
from it. SVA-02 claims no novelty for them. Belnap (1977) and Dunn (1976) for the discrete logic.

## 1. Question

How do negation and the four binary operations of the four-valued logic act on weighted quadits,
what must the caller state about dependence between operands, and which algebraic laws survive
the lift?

## 2. Basis, bits and frozen tables

Index 0..3 = N, F, T, S. Evidence bits (t, f): N = (0, 0), F = (0, 1), T = (1, 0), S = (1, 1).
Knowledge order ≤_k is bitwise on (t, f); truth order ≤_t is bitwise on (t, 1 − f).

| op | name in API | bit rule | table, rows N, F, T, S | unit |
|---|---|---|---|---|
| ¬ | `neg` | (t, f) ↦ (f, t) | N→N, F→T, T→F, S→S | n/a |
| ⊕ knowledge join | `kjoin` | (t₁∨t₂, f₁∨f₂) | NFTS FFSS TSTS SSSS | N |
| ⊗ knowledge meet | `kmeet` | (t₁∧t₂, f₁∧f₂) | NNNN NFNF NNTT NFTS | S |
| ∧ truth AND | `tand` | (t₁∧t₂, f₁∨f₂) | NFNF FFFF NFTS FFSS | T |
| ∨ truth OR | `tor` | (t₁∨t₂, f₁∧f₂) | NNTT NFTS TTTT TSTS | F |

The tables are the frozen fixture `fixtures/sva02/golden.json` `tables`. Tensor form:
P[k, i] = 1 iff k = ¬i; C_∘[k, i, j] = 1 iff i ∘ j = k. Structural invariant: for every (i, j)
exactly one k has C_∘[k, i, j] = 1.

## 3. Type domains

SVA-01 domains are reused unchanged (`Quad`, `WeightedQuad`, `EvidenceCoords`, `Marginals`,
`SupportScores`). New domains, all separate types with no implicit conversions:

| Domain | Carrier | Admissible iff | Meaning |
|---|---|---|---|
| `JointQuad2` | J, 4×4, rows = first operand, columns = second | exact rationals, J ≥ 0, Σ J = 1 | explicit coupling of two quadit-valued operands |
| `IndependentPair` | (a, b), two `WeightedQuad` | both admissible | the caller's explicit statement that the operands are independent |
| `JointQuad3` | T, 4×4×4 | exact rationals, T ≥ 0, Σ T = 1 | coupling of three operands; used for K6 only |

A plain tuple, list or pair of `WeightedQuad`, and any `Marginals`, are not operands of a binary
lift. `IndependentPair` is built only by `declare_independent(a, b)`.

## 4. Operations

1. `neg(w: WeightedQuad) -> WeightedQuad`: (¬w)_k = Σ_i P[k, i] w_i, that is (w_N, w_T, w_F, w_S).
2. `lift2(op, x) -> WeightedQuad`, op ∈ {`kjoin`, `kmeet`, `tand`, `tor`}:
   - x: `JointQuad2` (L-joint): (∘J)_k = Σ_{i,j} C_∘[k, i, j] J[i, j];
   - x: `IndependentPair` (L-ind): L-joint applied to J = a bᵀ.
   Optional keyword arguments `expect_a`, `expect_b` (each a `WeightedQuad`) with x a
   `JointQuad2`: each given one must equal the corresponding marginal of J exactly
   (rows: a_i = Σ_j J[i, j]; columns: b_j = Σ_i J[i, j]).
3. `declare_independent(a, b) -> IndependentPair`.
4. `couple_diagonal(a) -> JointQuad2`: J = diag(a). Reuse of one variable a ∘ a is
   `lift2(op, couple_diagonal(a))`, never `lift2(op, declare_independent(a, a))`.
5. `joint_marginals(J) -> (WeightedQuad, WeightedQuad)`.
6. `lift3(op, T: JointQuad3, assoc)` with assoc ∈ {`left`, `right`}: distribution of
   (X ∘ Y) ∘ Z or X ∘ (Y ∘ Z) under T. Exists only for K6.

Out of scope: the range of outputs over all couplings with given marginals (Fréchet-type bounds,
linear programming); recorded as a possible SVA-03 item. Float lifts: no claim (§6 K9).

## 5. Invalid input policy

Exact oracle: `int` and `fractions.Fraction` only, as in SVA-01 §4. Typed error codes reused from
SVA-01: `ARITY`, `TYPE`, `NEGATIVE`, `SUM`, `DOMAIN`. New codes:

- `SHAPE`: J not 4×4 (or T not 4×4×4);
- `MARGINAL_MISMATCH`: `expect_a` or `expect_b` differs from the marginal of J;
- `UNDETERMINED`: a binary lift called with anything that carries only operand distributions or
  marginals (a tuple or list of two `WeightedQuad`, a pair of `Marginals`, `Marginals`) and no
  coupling and no independence declaration. Never a silent fallback to independence;
- `OP`: unknown operation name.

No clipping, rounding or renormalization repairs invalid input.

## 6. Hypotheses (K) and falsification criteria

Evidence class in brackets (METHODOLOGY.md). Proofs in `proofs/SVA-02/PROOFS.md`.

- K1 [theorem + exhaustive test] Basis agreement: `lift2(op, ·)` of embed(q₁), embed(q₂) equals
  embed(q₁ ∘ q₂) for both lifts on all 16 pairs and 4 ops; neg(embed q) = embed(¬q). F: any mismatch.
- K2 [theorem + test] Output ≥ 0 componentwise and Σ = 1 exactly, for every admissible input of
  either lift. F: any negative component or sum ≠ 1.
- K3 [theorem + test] `lift2(op, declare_independent(a, b))` = `lift2(op, J)` with J = a bᵀ, and
  a bᵀ is an admissible `JointQuad2` with marginals a and b. F: any mismatch.
- K4 [theorem + independent checker] Filter products under L-ind (§8 checker): for every x ∈ Q,
  kmeet: Pr_out[≥_k x] = Pr_a[≥_k x]·Pr_b[≥_k x]; kjoin: Pr_out[≤_k x] = Pr_a[≤_k x]·Pr_b[≤_k x];
  tand: Pr_out[≥_t x] = Pr_a[≥_t x]·Pr_b[≥_t x]; tor: Pr_out[≤_t x] = Pr_a[≤_t x]·Pr_b[≤_t x];
  output recovered by Möbius inversion. F: any mismatch with the oracle.
- C1 [corollary of K4, third evaluation path] Closed forms under L-ind in coordinates
  (p = w_T + w_S, n = w_F + w_S, c = w_S, reconstruct of SVA-01 §3.4):
  - kmeet: p = p_a p_b, n = n_a n_b, c = c_a c_b;
  - kjoin: 1 − p = (1 − p_a)(1 − p_b), 1 − n = (1 − n_a)(1 − n_b), w_N = w_N,a w_N,b;
  - tand: p = p_a p_b, 1 − n = (1 − n_a)(1 − n_b), w_T = w_T,a w_T,b;
  - tor: 1 − p = (1 − p_a)(1 − p_b), n = n_a n_b, w_F = w_F,a w_F,b.
  F: any mismatch with the oracle.
- K5 [theorem + test] neg is an involution; it maps (p, n, c) to (n, p, c), so δ is preserved.
  For every J: neg(lift2(tand, J)) = lift2(tor, J¬) and neg(lift2(tor, J)) = lift2(tand, J¬);
  neg(lift2(kjoin, J)) = lift2(kjoin, J¬) and the same for kmeet; J¬[i, j] = J[¬i, ¬j].
  F: any mismatch.
- K6 [theorem + test] Commutativity: lift2(op, J) = lift2(op, Jᵀ) for every J.
  Associativity: L-ind on three independent quadits in both bracketings; `lift3(op, T, left)` =
  `lift3(op, T, right)` for every T. F: any mismatch.
- K7 [counterexample test] Unsupported laws. With reuse modelled as an independent redraw,
  idempotence, absorption and distributivity fail; with the diagonal coupling (reuse of one
  variable) they hold. Frozen witnesses with a = (½, 0, ½, 0): §7 of `PROOFS.md` and
  `golden.json` `k7_laws`; the named lifts of `fixtures/sva02/dependence_witness.json`
  `k7_named_lifts` remain frozen as they are. Excluded middle and explosion fail already on Q
  (N ∨ ¬N = N, S ∧ ¬S = S) and keep failing after the lift. F: any of these laws asserted for
  L-ind in code, docs or tests, or a witness value differs.
- K8 [counterexample test] Dependence matters: the output of a binary lift is not a function of
  the two operand distributions. Witness: `dependence_witness.json` `between_operands`
  (J_ind, J₁, J₂: same marginals, three outputs). F: an API path that returns an answer from
  operand distributions alone, or the witness differs.
- K9 [deferred] No float claim for the lifts until a bound is proved (proof obligation P8, not in
  SVA-02 scope). E2 float controls report raw errors and negative components; never clamp.

## 7. Encodings and evaluation paths compared (issue #1, SVA-02 exit)

| path | input | used for | uses C_∘ |
|---|---|---|---|
| table enumeration | J (or a, b) | oracle | yes |
| sparse tensor | list of nonzero (k, i, j) of C_∘ applied to J | parity control | yes |
| closed form C1 | (p, n, c) of a and b | L-ind parity control | no |
| filter products K4 | bit predicates on a and b | independent checker | no |
| bit enumeration | bit rule per (i, j) | independent checker for L-joint | no |

Parity is exact equality of rationals.

## 8. Independent checker (gate 3)

Module separate from the oracle, sharing no helper, table or fixture with it.

- L-joint: for each (i, j) with J[i, j] ≠ 0 decode (t, f) of i and j from its own bit list,
  apply the bit rule of §2 written in the checker, encode the result, accumulate. No C_∘, no
  table from the fixture.
- L-ind: compute the four filter probabilities of a and b by summing masses over states that
  satisfy the bit predicate (≥_k x, ≤_k x, ≥_t x, ≤_t x), multiply, invert by Möbius on the 2×2
  lattice of the relevant order (formulas in `PROOFS.md` K4). No C_∘ and no call to the lift.
- The checker derives the five tables from the bit rules and must agree with `golden.json`
  `tables`; the oracle must agree with the same fixture. Disagreement is HOLD.

## 9. Experiment E2 (frozen before execution)

- Basis: 16 pairs × 4 ops + 4 negation cases, both lifts.
- Grid: all w with entries k/12 (455 points); all ordered pairs (207 025) × 4 ops: K2, K3, K4,
  C1 and sparse-tensor parity.
- Couplings: all 4×4 J with entries k/6, J ≥ 0, Σ J = 1 (54 264 tables): K2, K5, K6
  commutativity, bit-enumeration checker parity.
- Associativity: L-ind on all triples from the D = 4 grid (35 points, 42 875 triples) × 4 ops;
  `lift3` on all 4×4×4 T with entries k/2 (2 080 tables) × 4 ops.
- Random mixtures: 10 000 pairs per seed, seeds 20261218, 20261219, 20261220, `random.Random`,
  masses = 4 integers in [0, 1000] normalized exactly (all-zero redrawn).
- Float controls (measurement only, K9): float64 and float32 (binary32 via `struct` 'f') of the
  same random pairs, table enumeration in float; report max absolute error against exact and the
  count of negative components. No threshold, no claim.
- Outputs: metrics JSON, raw JSONL, environment, commands, exit codes, SHA256SUMS.

## 10. Gates

- G1: `golden.json` and `dependence_witness.json` pass (values computed by hand).
- G2: every error code of §5 (and each reused code) is triggered by at least one negative test.
- G3: K1, K2, K3, K5, K6 hold on the E2 sets in unit tests.
- G4: the independent checker of §8 agrees with the oracle on the D = 12 pair grid and the k/6
  coupling lattice; C1 and sparse tensor agree as well.
- G5: mutation run: each mutant listed in protocol §6 is killed (swap t and f in negation;
  exchange ∧ and ∨; exchange ⊕ and ⊗; transpose J in an asymmetric path; accept marginals-only
  input with implicit independence; drop the MARGINAL_MISMATCH check; off-by-one in the tensor
  index; Möbius sign error in the checker; a bᵀ used for diagonal reuse).
- G6: E2 recorded with SHA256SUMS. Missing evidence for any gate means HOLD.

## 11. Toolchain and non-claims

Python 3.13 standard library only. No installs, no Rust, no Semantic compiler, CPU only.
No claim of novelty (§ preamble), of calibration, of learning or of speed. No float claim (K9).
No change to the Semantic quad, to SVA-01 or to the protocol.

## 12. Amendments

- A1, 2026-12-18 (OWNER review of `44c1e8c`): §4 cross-reference corrected from "§5 K9" to
  "§6 K9"; K9 is defined in §6. Editorial only; no hypothesis, domain, operation, error code,
  experiment or gate changed.
