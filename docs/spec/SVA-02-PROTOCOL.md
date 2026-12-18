# SVA-02 protocol: negation and the four binary tensor lifts

Status: PROTOCOL DRAFT for OWNER review. Submitted with the SVA-01 qualification evidence
(`experiments/sva01/qualification/QUALIFICATION.md`). No SVA-02 code, oracle, fixtures or tests
exist yet. Implementation starts only after an explicit OWNER GO, and only after this protocol is
turned into a frozen `SVA-02-CONTRACT.md` with proofs and golden fixtures committed first.

Depends on: SVA-01 contract (domains `Quad`, `WeightedQuad`, coordinates p, n, c, δ).

Prior art (to be cited in every SVA-02 artifact): Klein, Majer, Rafiee Rad, "Probabilities with
Gaps and Gluts", arXiv:2003.07408 (2020). They show that a truth-functional probabilistic
conjunction in the sense of Dunn (2010) forces independence. The independent-product lift below is
that construction; SVA-02 claims no novelty for it. Belnap (1977) and Dunn (1976) for the discrete
four-valued logic.

## 1. Basis

- Order of the basis is fixed as in SVA-01: index 0..3 = N, F, T, S.
- Evidence bits (t, f): N = (0, 0), F = (0, 1), T = (1, 0), S = (1, 1).
- A weighted quadit w is a vector of 4 exact rationals, w_x ≥ 0, Σ w = 1 (SVA-01 `WeightedQuad`).
- Two orders on Q:
  - knowledge order ≤_k: bitwise on (t, f); bottom N, top S;
  - truth order ≤_t: bitwise on (t, 1 − f); bottom F, top T.

## 2. Discrete operations (frozen truth tables)

Defined on bits, then tabulated. Row = first argument, column = second, both in N, F, T, S order.

| op | bit rule | table (rows N, F, T, S) |
|---|---|---|
| negation ¬ | (t, f) ↦ (f, t) | N→N, F→T, T→F, S→S |
| knowledge join ⊕ | (t₁∨t₂, f₁∨f₂) | N F T S / F F S S / T S T S / S S S S |
| knowledge meet ⊗ | (t₁∧t₂, f₁∧f₂) | N N N N / N F N F / N N T T / N F T S |
| truth AND ∧ | (t₁∧t₂, f₁∨f₂) | N F N F / F F F F / N F T S / F F S S |
| truth OR ∨ | (t₁∨t₂, f₁∧f₂) | N N T T / N F T S / T T T T / T S T S |

⊕, ⊗ are join and meet of ≤_k; ∧, ∨ are meet and join of ≤_t. The checker must derive these
tables from the bit rules independently of the stored fixture table, and both must agree.

## 3. Tensor form

- Negation: permutation matrix P (4×4), P[k, i] = 1 iff k = ¬i. Lift: (¬w)_k = Σ_i P[k, i] w_i.
- Each binary op ∘ is a 0/1 tensor C_∘ of shape 4×4×4 with C_∘[k, i, j] = 1 iff i ∘ j = k.
  Structural invariant: for every (i, j) exactly one k has C_∘[k, i, j] = 1.

## 4. Two lifts that must stay separate

A binary op on weighted quadits is not determined by the two marginals. SVA-02 therefore defines
two different operations with different input types, and no implicit default.

- L-joint (primary). Input: an explicit joint table J, a 4×4 matrix of exact rationals, J ≥ 0,
  Σ J = 1 (new domain `JointQuad2`). Output: (∘J)_k = Σ_{i,j} C_∘[k, i, j] J[i, j].
  Marginals of J are a = row sums, b = column sums. If the caller also passes a and b, they must
  equal the marginals of J exactly, otherwise error `MARGINAL_MISMATCH`.
- L-ind (independence stated by the caller). Input: two weighted quadits a, b and an explicit
  independence declaration in the call (a separate function or an `IndependentPair` type, chosen in
  the contract). Output: L-joint applied to J = a bᵀ.
- Marginals only, without J and without the declaration: error `UNDETERMINED`. The implementation
  must never fall back to independence silently.
- Reuse of one variable (a ∘ a) is L-joint with the diagonal coupling J = diag(a), not L-ind.
- Out of scope for SVA-02: the range of outputs over all couplings with given marginals
  (a linear program, Fréchet-type bounds). Recorded as a possible SVA-03 item.

Note on two different dependences. SVA-01 δ is the dependence between the truth bit and the
falsity bit inside one quadit. The coupling J is dependence between two quadits. SVA-02 tests must
not confuse them: L-ind assumes independence across quadits only and keeps each quadit's own δ.

## 5. Hypotheses and failure criteria (to be frozen in the contract)

- K1 Basis agreement. For all q₁, q₂ ∈ Q: lift(embed q₁, embed q₂) = embed(q₁ ∘ q₂) for both
  lifts, and ¬embed(q) = embed(¬q). Fail: any mismatch on the 16 + 4 cases.
- K2 Mass and nonnegativity. For every admissible J (and a, b): output ≥ 0 componentwise and sums
  to 1, in exact arithmetic. Fail: any negative component or sum ≠ 1.
- K3 Consistency of the two lifts. L-ind(a, b) = L-joint(a bᵀ). Fail: any mismatch.
- K4 Independent checker by order filters (zeta transform). Under L-ind, for every x ∈ Q:
  - ⊗: Pr_out[≥_k x] = Pr_a[≥_k x] · Pr_b[≥_k x];
  - ⊕: Pr_out[≤_k x] = Pr_a[≤_k x] · Pr_b[≤_k x];
  - ∧: Pr_out[≥_t x] = Pr_a[≥_t x] · Pr_b[≥_t x];
  - ∨: Pr_out[≤_t x] = Pr_a[≤_t x] · Pr_b[≤_t x].
  The output is recovered from these four numbers by Möbius inversion on the 2×2 lattice. This is
  the independent oracle for L-ind (no use of C_∘). Fail: any mismatch.
- K5 Negation. ¬ is an involution; it maps (p, n, c) to (n, p, c), so δ is preserved; De Morgan
  ¬(J under ∧) = (J' under ∨) with J' = J relabelled by ¬ on both axes, and ⊕, ⊗ are self-dual
  under ¬. Holds for every J, not only for products. Fail: any mismatch.
- K6 Supported algebra. Commutativity: ∘(J) = ∘(Jᵀ). Associativity for L-ind on three
  independent quadits, and for L-joint on an explicit 4×4×4 joint table. Fail: any mismatch.
- K7 Unsupported laws are not claimed. With reuse modelled as an independent redraw (L-ind of a
  with a copy of itself), idempotence, absorption and distributivity fail. With reuse modelled as
  the diagonal coupling (L-joint), they hold, because they hold pointwise on Q.
  Frozen witness, a = (½, 0, ½, 0):
  - ⊕ and ∨: L-ind gives (¼, 0, ¾, 0); diagonal gives a; antidiagonal coupling
    J[N, T] = J[T, N] = ½ gives (0, 0, 1, 0).
  - ⊗ and ∧: L-ind gives (¾, 0, ¼, 0); diagonal gives a; antidiagonal gives (1, 0, 0, 0).
  Excluded middle and explosion fail already on Q (embed N ∨ ¬embed N = embed N) and must keep
  failing after the lift. Fail: the implementation, its docs or its tests assert any of these laws
  for L-ind, or a witness value differs.
- K8 Dependence matters. Same marginals, different J, different output (the witness above).
  Fail: an API path that returns one answer from marginals alone.
- K9 Float measurement (deferred). No float claim is made for the lifts until a bound is proved
  (proof obligation P8 in the contract). SVA-01 QUAL-01 showed that the float round trip can
  produce negative components of size up to 2.5u on valid inputs, so a float lift must report
  negatives and the bound, never clamp silently.

## 5a. Dependence witness (frozen fixture `fixtures/sva02/dependence_witness.json`)

Added on OWNER review of PR #2 (2026-12-18). Exact rationals, computed by hand; the fixture holds
the same numbers. Two kinds of dependence are kept apart.

Within one quadit (truth bit against falsity bit, SVA-01 δ):

| quadit | w (N, F, T, S) | p | n | c | δ | independent reconstruction |
|---|---|---|---|---|---|---|
| X = ½N + ½S | (½, 0, 0, ½) | ½ | ½ | ½ | +¼ | (¼, ¼, ¼, ¼) |
| Y = ½F + ½T | (0, ½, ½, 0) | ½ | ½ | 0 | −¼ | (¼, ¼, ¼, ¼) |

X and Y have equal marginals and joint masses at the two ends of the feasible interval [0, ½].
Both reconstruct under independence to the uniform quadit, which is neither of them:
w − ind = ±¼ (1, −1, −1, 1), L1 distance 1, total variation ½ each. These are the two |δ| = ¼
maximizers of SVA-01 P3. Negative control: the uniform quadit itself has δ = 0 and equals its
independent reconstruction exactly.

Between the two operands of a binary lift (joint table J), lift = knowledge join ⊕, operands
a = X and b = Y. Every table below has row marginal X and column marginal Y.

| table | nonzero entries | output (N, F, T, S) |
|---|---|---|
| J_ind = a bᵀ | (N,F) ¼, (N,T) ¼, (S,F) ¼, (S,T) ¼ | (0, ¼, ¼, ½) |
| J₁ | (N,F) ½, (S,T) ½ | (0, ½, 0, ½) |
| J₂ | (N,T) ½, (S,F) ½ | (0, 0, ½, ½) |

Hand computation: N⊕F = F, N⊕T = T, S⊕F = S, S⊕T = S. J₁ and J₂ have the same operand
distributions and give different outputs, and both differ from the independent product. The
operands' own δ (+¼ and −¼) is the same in all three rows, so the difference comes only from the
coupling between operands. Negative control: with a vertex operand a = T and b = Y, the only
coupling is (T,F) ½, (T,T) ½ = a bᵀ, so the output (0, 0, ½, ½) does not depend on any
dependence assumption.

These values become golden fixtures for K3, K7 and K8 at the contract freeze.

## 6. Test plan (to be written only after the contract freeze)

- Basis: all 16 pairs per op and 4 negation cases, exact equality, both lifts.
- Mass and nonnegativity: all pairs on the D = 12 simplex grid (455² products), plus couplings
  enumerated on a lattice of 4×4 tables with denominator 6 (all J ≥ 0, Σ J = 1).
- L-ind vs checker: K4 on the same grid; K3 on the same grid.
- Negation and De Morgan: every J of the coupling lattice.
- Unsupported-law tests: the frozen witness values of K7 for all four ops, as positive tests
  (the failure must be observed) and as negative tests (the diagonal coupling must restore the law).
- Typed errors: `ARITY`, `TYPE`, `NEGATIVE`, `SUM` reused from SVA-01; new `MARGINAL_MISMATCH`,
  `UNDETERMINED`, `SHAPE` (J not 4×4). Each triggered by at least one negative test.
- Mutation controls, planned: swap t and f in negation; exchange ∧ and ∨; exchange ⊕ and ⊗;
  transpose J in the asymmetric path; accept marginals-only input with implicit independence;
  drop the MARGINAL_MISMATCH check; off-by-one in the tensor index; Möbius sign error in the
  checker; use a bᵀ for the diagonal reuse case. Each must be killed.

## 7. Gates before SVA-02 implementation

1. OWNER review of this protocol.
2. `SVA-02-CONTRACT.md`, proofs of K1–K7, golden fixtures (tables of §2 and K7 witness values)
   and an ADR for the two-lift API, committed before any code.
3. Independent checker defined (K4 filter products and bit enumeration), separate from the
   tensor oracle.
4. Explicit OWNER GO for the implementation stage. CPU only, standard library, no installs.

## 8. Limitations of this draft

- The witness values of §5 K7 and the K4/K5 identities were checked once with a throwaway script
  outside the repository (exact rationals, all pairs of the D = 6 grid for K4). That script is not
  SVA-02 code and is not part of the evidence; the contract proofs must establish them.
- Choice between a separate function and an `IndependentPair` type for L-ind is left to the ADR.
