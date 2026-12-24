# SVA-04 — Differentiable logical operations: frozen contract

Status: FROZEN before implementation (branch `research/sva-04-differentiable`).
Base: `main` @ `91b25b5` (SVA-03 transforms merged on OWNER word, 2026-12-23).
Roadmap item SVA-04 of issue #1. Implementation (oracle, checker, tests, E4) starts only after OWNER
review of this contract and an explicit OWNER GO (§10 gate 0). Any later change to this file is a
dated amendment in §12, never a silent edit.

Depends on: SVA-01 domains (`WeightedQuad`; ADR-001 PROPOSED, not frozen here), SVA-02 lifts
(ADR-002 ACCEPTED) and SVA-03 transforms (ADR-003 ACCEPTED). No change to SVA-01, SVA-02, SVA-03, their
evidence or the Semantic quad.

Prior art, cited in every SVA-04 artifact. Nothing below is claimed as new: derivatives of multilinear
maps and the chain rule; the softmax Jacobian diag(p) − p pᵀ; the square ("Hadamard") parameterisation
p = θ ⊙ θ / |θ|²; Euclidean projection onto the simplex (Held, Wolfe, Crowder 1974; Michelot 1986;
Duchi, Shalev-Shwartz, Singer, Chandra, ICML 2008); rounding-error analysis with γ_m = m u / (1 − m u)
(Higham, "Accuracy and Stability of Numerical Algorithms", 2nd ed., 2002, ch. 3); the lifts and
transforms of SVA-02/SVA-03 with their own prior art (Klein, Majer, Rafiee Rad, arXiv:2003.07408;
Rota 1964; Yates 1937; Björklund et al. 2007). SVA-MODEL-v0 §5 already states the derivative of a lift
with respect to one operand; SVA-04 fixes conventions, domains, limits and error bounds for it.

## 1. Question

What are the exact Jacobians and vector-Jacobian products of the SVA-02 lifts and SVA-03 transforms,
under which convention do they hold on the simplex and at its boundary, how do they behave under
parameterisation, repeated join/meet, dependent inputs and floating point, and where do they fail?

## 2. Derivative convention

1. Every map here is the restriction to admissible inputs of a polynomial map on ℚ⁴ (or ℚ¹⁶ for a
   coupling): `neg`, L-joint, `zeta`, `mobius` are linear; L-ind and `tmul` bilinear; `reduce_ind` of
   n operands multilinear. "The Jacobian" is the derivative of that polynomial extension (the ambient
   derivative). It exists at every point, including vertices and edges of the simplex.
2. Tangent space of the simplex: T = {u ∈ ℚ⁴ : Σ u = 0}. Directional derivatives along the simplex are
   the ambient Jacobian applied to u ∈ T; at a boundary point only directions in the tangent cone
   (u_i ≥ 0 where w_i = 0) stay admissible, and the derivative along them is one-sided. The ambient
   Jacobian is reported unchanged; no clipping.
3. Gradients: for a scalar loss L of an output, the ambient gradient with respect to an operand is
   the VJP Jᵀ ∇L. The simplex gradient is its Euclidean projection onto T, Π_T(g) = g − (Σ g / 4) 1.
   A constrained step is a separate operator (Euclidean projection onto the simplex, §4.12); it is
   not differentiated.
4. Smooth expected operations only. Derivatives are of the distribution-level maps on `WeightedQuad`
   and couplings. Discrete execution (a `Quad` state, a sampled outcome, an argmax) has no derivative
   in this contract; the API refuses it (`DOMAIN`). No straight-through or surrogate gradient.
5. Exactness: the oracle computes in `int` / `Fraction` only. Float derivatives exist only inside E4
   (§9), with the a-priori bound D10 for the frozen float algorithm and measurement otherwise.

## 3. Type domains

SVA-01/02/03 domains reused unchanged. New domains, separate types, no implicit conversion:

| Domain | Carrier | Admissible iff | Meaning |
|---|---|---|---|
| `Direction` | v ∈ ℚ⁴ | exact entries, any sign, no sum constraint | a tangent or cotangent vector; never a distribution |
| `Jacobian` | (map, wrt, rows), rows ∈ ℚ^{4×m} | built only by this API | derivative of one named map with respect to one named input |
| `SqParam` | θ ∈ ℚ⁴ | exact entries, θ ≠ 0 | parameter of the square parameterisation |

`Direction` is built only by `direction(values)`; `Jacobian` only by the functions of §4 (direct
construction is `DOMAIN`). A `WeightedQuad` is not accepted where a `Direction` is required, nor the
reverse. Floats are not accepted (SVA-01 §4).

## 4. Operations (exact oracle, module `diff.py`)

1. `jac_neg() -> Jacobian`: the permutation matrix P.
2. `jac_joint(op) -> Jacobian`: 4 × 16 matrix, entry [k, 4 i + j] = C_op[k, i, j], derivative of
   L-joint with respect to the coupling J.
3. `jac_ind(op, x: IndependentPair) -> (Jacobian, Jacobian)`: A_b[k, i] = Σ_j C_op[k, i, j] b_j
   (with respect to a) and B_a[k, j] = Σ_i C_op[k, i, j] a_i (with respect to b).
4. `jvp_ind(op, x, u: Direction, v: Direction) -> Direction` = A_b u + B_a v.
5. `vjp_ind(op, x, ubar: Direction) -> (Direction, Direction)` = (A_bᵀ ū, B_aᵀ ū), i.e.
   ā_i = Σ_j b_j ū_{i∘j}, b̄_j = Σ_i a_i ū_{i∘j}.
6. `jac_zeta(kind) -> Jacobian` = Z_kind; `jac_mobius(kind) -> Jacobian` = M_kind.
7. `jac_tmul(g, h: Transformed) -> (Jacobian, Jacobian)` = (diag h, diag g); same kind (`KIND`).
8. `jac_ind_transform(op, x: IndependentPair) -> (Jacobian, Jacobian)` = (M diag(Z b) Z, M diag(Z a) Z)
   with Z, M of `kind_of(op)`: the transform-path derivative.
9. `jac_reduce(op, fam: IndependentFamily, k) -> Jacobian` = M diag(⊙_{j≠k} Z a_j) Z, 0 ≤ k < n.
10. `vjp_reduce(op, fam, ubar) -> tuple of n Direction`, entry k = Zᵀ diag(⊙_{j≠k} Z a_j) Mᵀ ū.
11. `jac_reuse(op, a: WeightedQuad) -> Jacobian`: derivative of a ↦ `lift2(op, couple_diagonal(a))`,
    the constant matrix D_op[k, i] = C_op[k, i, i].
12. `project_simplex(v: Direction) -> WeightedQuad`: Euclidean projection (exact, sort and threshold).
13. `tangent_project(g: Direction) -> Direction` = g − (Σ g / 4) 1.
14. `sq_param(theta) -> SqParam`; `sq_weights(t: SqParam) -> WeightedQuad`, p_i = θ_i² / S, S = Σ θ_j²;
    `jac_sq(t) -> Jacobian`, entry [i, j] = (2 θ_j / S)(δ_ij − p_i); `vjp_sq(t, pbar) -> Direction`.
15. `brier(w, target: WeightedQuad) -> Fraction` = ½ Σ (w_i − t_i)²; `grad_brier(w, target) -> Direction`
    = w − t.

Softmax and the log loss are not part of the exact API (exp and log are not rational); they appear
in E4 only, as float measurement, and in D8/D9 as exact statements about their Jacobians as functions
of p.

## 5. Invalid input policy

Reused codes only (`ARITY`, `TYPE`, `NEGATIVE`, `SUM`, `DOMAIN`, `OP`, `KIND`, `UNDETERMINED`); no new
code. `direction`: wrong length → `ARITY`; float, bool, None, string → `TYPE`. `sq_param`: θ = 0 →
`DOMAIN`. `jac_reduce`: k outside 0..n−1 or not an int → `DOMAIN`. `jac_ind`, `jvp_ind`, `vjp_ind`,
`jac_ind_transform`: a `JointQuad2` → `DOMAIN` (use `jac_joint`; values do not declare independence),
a pair of `WeightedQuad` or any `Marginals` → `UNDETERMINED` (a derivative with respect to marginals
needs a coupling model), a discrete `Quad` / str → `DOMAIN`. A `WeightedQuad` where a `Direction` is
required, or the reverse → `DOMAIN`. Direct construction of `Jacobian` or `SqParam` → `DOMAIN`.
`brier` with a target that is not a `WeightedQuad` → `DOMAIN`. No clipping, rounding or renormalisation.

## 6. Hypotheses (D) and falsification criteria

Evidence class in brackets (METHODOLOGY.md). Proofs in `proofs/SVA-04/PROOFS.md`. C_op, P, Z, M are
the frozen SVA-02/SVA-03 tables and matrices.

- D1 [theorem + exact test] Linear maps: J(neg) = P, J(L-joint) = C_op as 4 × 16, J(zeta) = Z,
  J(mobius) = M, all constant; each VJP is the transpose. F: any mismatch with the checker.
- D2 [theorem + exact test] L-ind: the Jacobians are A_b and B_a (§4.3) and, for all a, b, u, v ∈ ℚ⁴
  and h ∈ ℚ, f(a + h u, b + h v) = f(a, b) + h (A_b u + B_a v) + h² f(u, v), where f is the bilinear
  extension. Hence the central difference (f(+h) − f(−h)) / 2h equals the JVP exactly for every h ≠ 0,
  and the forward difference errs by exactly h f(u, v), |f(u, v)|_∞ ≤ |u|₁ |v|₁. VJP adjointness
  ⟨ū, J u⟩ = ⟨Jᵀ ū, u⟩ holds exactly. F: any mismatch with the checker or with exact differences.
- D3 [theorem + exact test] Transform-path derivative: M diag(Z b) Z = A_b and M diag(Z a) Z = B_a for
  every a, b ∈ ℚ⁴ when Z, M are of `kind_of(op)`. With the wrong kind the identity fails (frozen
  witnesses, golden `transform_wrong_kind`). F: any mismatch, or a witness that holds.
- D4 [theorem + exact test] Chain rule for reductions: for a declared independent family,
  `jac_reduce(op, fam, k)` equals the chain-rule product of SVA-02 L-ind Jacobians along the left fold
  Y_1 = a_1, Y_m = Y_{m−1} ∘ a_m (operands numbered from 1 here, from 0 in the API):
  ∂Y_n/∂a_m = A_{a_n} ⋯ A_{a_{m+1}} B_{Y_{m−1}} for m ≥ 2 and ∂Y_n/∂a_1 = A_{a_n} ⋯ A_{a_2}; it is
  invariant under permuting the other operands; `vjp_reduce` is its transpose. F: any mismatch with
  the fold, the checker, or under permutation.
- D5 [theorem + exact test] Tangent closure: Σ_k f(a, b)_k = (Σ a)(Σ b) for L-ind, so at admissible
  a, b: 1ᵀ A_b = 1ᵀ, 1ᵀ B_a = 1ᵀ, J maps T to T, and a cotangent c 1 pulls back to c 1 (no tangent
  component). The same holds for `jac_reduce` and `jac_neg`; for `jac_sq`: Σ_i ∂p_i/∂θ_j = 0. F: any
  mismatch.
- D6 [theorem + exact test] (necessity claim withdrawn and exact condition added by amendment A1, §12)
  Vanishing and saturation under repeated ops. Let τ be the normalising
  coordinate of κ = kind_of(op) and e_τ the absorbing state of op (S for kjoin, N for kmeet, T for tor,
  F for tand); ρ_j = max_{x ≠ τ} (Z_κ a_j)(x) (for kjoin ρ_j = 1 − w_S − min(w_F, w_T)). For a declared
  independent family: |reduce_ind − e_τ|_∞ ≤ 4 Π_j ρ_j, and for every tangent u,
  |jac_reduce(k) u|_∞ ≤ 4 (Π_{j≠k} ρ_j) max_{x≠τ} |(Z_κ u)(x)| ≤ 4 (Π_{j≠k} ρ_j) |u|₁. Rate witness
  (golden `vanishing.decay`): kjoin, every a_j = (1 − s) e_N + s e_S, u = e_N − e_S: jac_reduce(k) u =
  (1 − s)^{n−1} u exactly. Non-vanishing witness (golden `vanishing.no_decay`): kjoin, every
  a_j = (1 − p) e_N + p e_F, u = e_F − e_T: |jac_reduce(k) u|_∞ = 1 for every n. So gradients vanish
  geometrically, and the value saturates at the absorbing state, exactly when the ρ_j are bounded
  below 1; they do not when an operand family keeps some ρ_j = 1. F: a measured value exceeds the
  bound, or a witness differs.
- D7 [theorem + counterexample test] Dependent inputs: reuse a ∘ a is `lift2(op, couple_diagonal(a))`,
  linear in a with Jacobian D_op[k, i] = C_op[k, i, i], which is I for all four ops (each op is
  idempotent on the discrete quad); the L-ind product rule at (a, a), A_a + B_a, is a different matrix
  (golden `dependence_witness`, a = (¼, ¼, ¼, ¼), every op).
  A derivative with respect to marginals alone is `UNDETERMINED`. F: an API path returns A_a + B_a for
  a reused variable, or any derivative for marginals only.
- D8 [theorem + exact test] Parameterisations. Square: p = θ ⊙ θ / S maps ℝ⁴ \ {0} onto the whole
  simplex and rational θ onto a dense set of rational points that contains every vertex and every
  edge midpoint; its Jacobian is (2 θ_j / S)(δ_ij − p_i), θ is always a null direction,
  and θ_i = 0 makes column i zero: a mass that is exactly zero receives zero gradient for every loss.
  Softmax (float only): J = diag(p) − p pᵀ, ‖J‖_∞ = max_i 2 p_i (1 − p_i) ≤ ½, and ≤ 2ε whenever
  max_i p_i ≥ 1 − ε (saturation at vertices); vertices are unreachable (p > 0). The softmax statements
  are exact identities in p and are tested on rational p; the float softmax is measured in E4.
  F: any mismatch; a gradient step moves a zero square-parameterised mass.
- D9 [theorem + exact test] Losses and projection. Brier loss ½|w − t|² has gradient w − t, bounded by
  1 on the simplex; the log loss −log w_t has gradient −e_t / w_t, unbounded as w_t → 0 and undefined
  at w_t = 0 (failure case, not part of the exact API). `project_simplex` returns an admissible point,
  is idempotent on the simplex and satisfies the KKT conditions exactly; a projected step
  project_simplex(w − η g) is admissible for every rational η ≥ 0. F: any violation.
- D10 [theorem, float bound + test] (domain restricted by amendment A1, §12) For the frozen float algorithm of E4 (§9: float zeta by the fast
  passes, coordinatewise product over j ≠ k in increasing j, column c = fast Möbius of d ⊙ Z e_c, every
  operation rounded to nearest in float64, or in float32 via `struct` 'f', which is correctly rounded
  for +, −, × of float32 values), n ≤ 256, and float operands a_j with nonnegative entries and exact
  sums s_j = Σ a_j: max_{r,c} |fl(J_k)[r, c] − J_k[r, c]| ≤ 4 Q (γ_{3n} + 3 N_min), with J_k the exact
  Jacobian at the same float inputs, Q = Π_{j≠k} max(1, s_j), γ_m = m u / (1 − m u), u = 2⁻⁵³ and
  N_min = 2⁻¹⁰²² (float64) or u = 2⁻²⁴ and N_min = 2⁻¹²⁶ (float32). The N_min term covers underflow of
  long products. F: any measured entry exceeds the bound.

## 7. Evaluation paths compared

| path | used for | shares code with the oracle |
|---|---|---|
| analytic Jacobians and VJPs (oracle `diff.py`) | all D | — |
| transform-path Jacobian (oracle, §4.8–4.10) | D3, D4 | SVA-03 passes |
| chain-rule product of L-ind Jacobians along the fold (oracle test helper) | D4 | SVA-02 tables |
| exact finite differences on SVA-02 `lift2` / SVA-03 `reduce_ind` (replaced by A2, §12: test-only polynomial evaluator) | D2, D4, D7 | evaluation only |
| independent checker: forward-mode dual numbers over `Fraction` (§8) | all D | none |
| float paths (E4) | D10 bound, measurements | none of the exact code |

No existing automatic differentiation package is installed (checked 2026-12-23: no torch, jax,
autograd); installing one needs OWNER approval and is not part of this contract. The dual-number
checker is the independent automatic differentiation path.

## 8. Independent checker (gate 3)

New module `checker_diff.py`, separate from the oracle, sharing no helper, table or fixture with it or
with SVA-02/03 code. It implements dual numbers (value, tangent) over `Fraction`, evaluates each map
from its own bit rules (for lifts) or order predicates (for transforms), seeds one input coordinate at
a time to obtain each Jacobian column, and obtains VJPs by adjointness from those columns. Square
parameterisation and Brier loss are evaluated in dual numbers from their definitions. It must reproduce
golden `jacobians` and every witness. Separation audited as in SVA-03 (static allowlist {fractions},
runtime import/open trap, substitution with a poisoned oracle and fixture, smuggling controls).
Disagreement is HOLD.

## 9. Experiment E4 (frozen before execution)

- Basis and vertices: 16 vertex pairs × 4 ops: `jac_ind`, `jac_ind_transform`, `vjp_ind` against the
  checker and exact central differences (h = 1).
- Grid: all w with entries k/6 (84 points); all ordered pairs × 4 ops (28 224 cases): D2 and D3 against
  the checker and exact central differences; forward-difference error equal to h f(u, v) for h = 1/7 and
  seeded u, v ∈ T; adjointness with seeded ū; D5 sums.
- Near-zero masses: w_ε = (1 − 3ε, ε, ε, ε) and its images under the 4 permutations that put the large
  mass on each state, ε = 10^−j, j = 1..12, paired with every grid point, 4 ops: D2, D3 exact.
- Chains (exact): seeds 20261222, 20261223, 20261224; per seed, op and n ∈ {2, 4, 8, 16, 32}: 10
  families (masses = 4 integers in [0, 1000] normalised exactly, all-zero redrawn); every k: D4 against
  the fold chain rule, the checker (n ≤ 8) and one permuted order; D5; D6 bound for 3 seeded tangents.
- Vanishing witnesses (exact): decay and no-decay families of D6 for s, p ∈ {1/2, 1/10} and every op
  by order duality, n ∈ {2, 4, …, 256}.
- Dependence and parameterisation (exact): D7 witness and grid; D8 square parameterisation on all θ with
  entries in {−2, …, 2}, θ ≠ 0, against the checker; softmax identities on the grid p; D9 projection on
  all v with entries in {−1, −1/2, 0, 1/2, 1, 3/2}, KKT and idempotence, projected steps η ∈ {0, 1/4, 1, 4}.
- Float (D10 test): float64 and float32 Jacobians of chains n ∈ {2, 4, …, 256}, 10 families per seed and
  op, from float operands (float32 operands for float32), every k; bound checked per entry with exact
  s_j. Measurement only, no threshold: forward and central float differences of chain outputs for
  h = 10^−j, j = 1..12, max absolute error against the exact Jacobian; float softmax Jacobian against
  central differences on the same h; gradient norms of jac_reduce over n.
- Outputs: metrics JSON (compared byte for byte between two runs), raw JSONL (gzip mtime 0, committed
  with a scoped exception and a fail-closed verifier as in SVA-03 review R2), environment, commands,
  exit codes, SHA256SUMS.

## 10. Gates

- G0: OWNER review of this contract, `PROOFS.md`, `golden.json` and ADR-004, then explicit OWNER GO for
  implementation. CPU only, standard library, no installs.
- G1: `golden.json` passes through the oracle and through the checker.
- G2: every error case of §5 is triggered by at least one negative test.
- G3: D1–D5, D7–D9 hold on the E4 exact sets in unit tests; D6 bound and both witnesses as tests.
- G4: the dual-number checker agrees with the oracle on the grid, near-zero and parameterisation sets.
- G5 (first mutant replaced by A2, §12): mutation run, each killed: A_b built from C_op[k, j, i] (transposed operands); J_a and J_b swapped;
  VJP with J instead of Jᵀ; transform-path derivative with the wrong kind (one per op); `jac_reduce`
  including the factor j = k; `jac_reduce` omitting one other factor; `jac_reuse` returning A_a + B_a;
  `jac_sq` without the −p_i term; `tangent_project` subtracting Σ g instead of Σ g / 4;
  `project_simplex` without the threshold step; `grad_brier` with the wrong sign.
- G6: E4 recorded with SHA256SUMS; metrics identical across two runs; D10 bound holds on every float
  entry. Missing evidence means HOLD.

## 11. Toolchain and non-claims

Python 3.13 standard library only. No installs, no Rust, no Semantic compiler, CPU only.
No claim of novelty (prior art in the preamble), of a gradient through discrete execution, of a float
bound beyond D10 for its frozen algorithm, of training success, calibration or learned meaning (SVA-05).
Float differences, softmax and log loss are measured, not bounded. No change to the Semantic quad,
SVA-01, SVA-02, SVA-03 or their evidence.

## 12. Amendments

- A1, 2026-12-24 (OWNER review "Nemo" of PR #6 at `24fed5045f3be6fb28b5f9ba50b97fc2feed514b`; G0 stays
  HOLD). Two statements of §6 were wrong or unbounded; they are corrected here and the proofs are in
  `proofs/SVA-04/PROOFS.md` §A1. No operation, type, error code or other hypothesis changes.

  D6, corrected. The upper bounds of D6 in terms of ρ_j stay valid, but they are only sufficient. The
  sentence "gradients vanish geometrically, and the value saturates at the absorbing state, exactly when
  the ρ_j are bounded below 1; they do not when an operand family keeps some ρ_j = 1" is withdrawn: it is
  false. Counterexample (golden `vanishing.mixed`, case `alternating_F_T`): kjoin, operands alternating
  e_F, e_T with at least two of each, n ≥ 4. Every ρ_j = 1, yet every non-normalising coordinate of
  ⊙_j Z a_j and of ⊙_{j≠k} Z a_j is 0, so reduce_ind = e_S and jac_reduce(k) u = 0 for every u ∈ T and
  every k. Exact replacement (coordinatewise, two-sided):
  - D6a. With d^{(k)} = ⊙_{j≠k} Z_κ a_j and D_k = max_{x≠τ} d^{(k)}_x, the gain
    N_k = max{|jac_reduce(k) u|_∞ : u ∈ T, |Z_κ u|_∞ ≤ 1} satisfies D_k ≤ N_k ≤ 4 D_k. Hence
    jac_reduce(k) vanishes on T iff d^{(k)}_x = 0 for every x ≠ τ (every non-normalising coordinate has a
    zero factor among the j ≠ k), and along a sequence of families the tangent gradient tends to 0 iff
    D_k → 0.
  - D6b. With p = ⊙_j Z_κ a_j and P = max_{x≠τ} p_x: P/4 ≤ |reduce_ind − e_τ|_∞ ≤ 4 P; the value saturates
    at e_τ iff P → 0, and equals e_τ iff p_x = 0 for every x ≠ τ.
  - D6c. Π_{j≠k} ρ_j ≥ D_k and Π_j ρ_j ≥ P, so ρ_j ≤ ρ < 1 is sufficient for geometric vanishing and
    saturation (the D6 bounds), and not necessary. ρ_j = 1 for some or all j does not prevent vanishing.
  - Witnesses (golden `vanishing.mixed`, every op by order duality): `alternating_F_T` (all ρ_j = 1,
    D_k = 0, N_k = 0); `alternating_NF_NT` (operands ½e_N + ½e_F and ½e_N + ½e_T alternating: all ρ_j = 1 at
    different coordinates, D_k = 2^{−m} decays); `one_rho1_rest_below` (one operand ½e_N + ½e_F, the others
    ½e_N + ½e_S: decays); `all_rho1_same_coordinate` (all ½e_N + ½e_F: D_k = 1, no decay). Each records d,
    D_k, N_k, P and reduce_ind; tests check D6a, D6b exactly on them and on the E4 chain sets.

  D10, domain restricted. As frozen, D10 allowed any nonnegative float operands; then the float zeta can
  overflow before any bound applies. Counterexample (golden `float_domain.overflow_witness`): n = 2, the
  other operand (max_float, max_float, 0, 0): its k_down coordinate F = max + max = +inf in float64
  (likewise in float32). D10 now holds only on the domain Dom_u:
  - 2 ≤ n ≤ 256; every entry of every a_j finite and ≥ 0 (and a float32 value in the float32 run); the
    exact sum s_j of each operand in [1 − 4u, 1 + 4u]. Operands rounded entrywise from an admissible
    exact quadit lie in Dom_u (|s_j − 1| ≤ u).
  - On Dom_u (proof §A1): every intermediate of the frozen algorithm is finite with magnitude ≤ 8, no
    overflow occurs, Q ≤ (1 + 4u)^{n−1} ≤ 1 + γ_{4n}, and the D10 bound 4 Q (γ_{3n} + 3 N_min) holds.
  - Outside Dom_u the E4 float harness computes nothing: it records the case as rejected (`FLOAT_DOMAIN`,
    an E4 status, not an API error code) and HOLD for any claim about it. Frozen negative boundaries
    (golden `float_domain.reject`), each must be rejected: a NaN entry; a +inf entry; a negative entry;
    s_j = 1 + 8u; s_j = 1 − 8u; the overflow witness; n = 257; in the float32 run an entry that is not a
    float32 value. Frozen accepted boundaries (golden `float_domain.accept`), each must be accepted and
    satisfy the bound: the float roundings of e_N, of (¼, ¼, ¼, ¼) and of (1/3, 1/3, 1/6, 1/6), and s_j at
    exactly 1 + 4u and 1 − 4u.
  - Gates: G3 adds D6a/D6b on `vanishing.mixed` and on the E4 chains; G6 adds that every frozen
    out-of-domain case is rejected and every accepted boundary case meets the bound. D10 is not claimed
    for any input outside Dom_u.

- A2, 2026-12-24 (Codex review of PR #6 at `b00a5f0c48a0124af87a1d7cbf0b8d776c6abfa5`, two findings,
  both confirmed; OWNER: "Готовить A2"; G0 stays HOLD). No hypothesis, operation, type, error code or
  distribution domain changes.

  G5, equivalent mutant replaced. All four ops are commutative (i ∘ j = j ∘ i from the bit rules), so
  C_op[k, j, i] = C_op[k, i, j] for all 64 entries of each op (golden `a2.commutativity`), and the mutant
  "A_b built from C_op[k, j, i]" is equivalent: it changes no Jacobian for any input. It is withdrawn
  from the kill requirement and listed as equivalent. Replacement, non-equivalent mutant: "A_b built
  from the tensor of the paired op (kjoin ↔ kmeet, tand ↔ tor)"; it differs from A_b already at b = e_N
  for every op (golden `a2.mutant_witness`). Every other G5 mutant is unchanged; none is equivalent
  (A_b is not symmetric, a ≠ b separates the swap of J_a and J_b, golden witnesses cover the rest).

  Difference probes off the simplex. §2.1 defines derivatives of the polynomial extensions, but the
  exact differences of §7 and §9 cannot run through `lift2` / `reduce_ind`: a central probe at a vertex
  leaves the simplex (a = e_N, u = e_F − e_N, h = 1 gives the probe (2, −1, 0, 0), which `WeightedQuad`
  refuses with `NEGATIVE`). The §7 row "exact finite differences on SVA-02 `lift2` / SVA-03
  `reduce_ind`" is replaced by a test-only polynomial evaluator, frozen here:
  - module `tests/sva04/_poly.py`, test code only: not in `src/`, not exported, never imported by the
    oracle or the checker; it takes and returns plain tuples of 4 exact numbers (int / Fraction; float,
    bool, None and other types refused with `TypeError`), never a `WeightedQuad` or `Direction`;
  - `poly_lift2(op, x, y)` = Σ_{i,j} [i ∘ j = k] x_i y_j from its own bit rules (bilinear extension);
    `poly_reduce(op, xs)` = left fold of `poly_lift2` (n ≥ 2); `poly_reuse(op, x)` = Σ_i [i ∘ i = k] x_i;
  - agreement test: on admissible inputs they equal `lift2(op, declare_independent(…))`, `reduce_ind`
    and `lift2(op, couple_diagonal(…))` exactly (E4 grid and chain sets);
  - all exact differences of D2, D4 and D7 in tests and E4 use these evaluators; the API and the
    distribution domain are unchanged (`lift2`, `reduce_ind` still refuse signed vectors).
  Golden `a2.offsimplex_probe` records the vertex probe and its exact central difference for every op.

- A3, 2026-12-24 (Codex review of PR #6 at `759543ed38aa8bafc27dcead60aff8fdacbf2a2d`, one finding,
  confirmed; corrects a sentence of A2; G0 stays HOLD). PROOFS §A2 stated that central differences are
  exact "for any probe" for D2 and D4. That holds for D2 (bilinear, degree 2) and D7 (linear), but not for
  D4 when several operands of a reduction move at once: reduce_ind is multilinear of degree n along such
  a direction, and the central difference keeps the odd terms of degree ≥ 3. Counterexample (golden
  `a3.joint_probe`): kjoin, four operands at e_N, each moved along e_F − e_N, h = 1: central difference
  (−8, 8, 0, 0), directional derivative Σ_k jac_reduce(k) u = (−4, 4, 0, 0). Rule frozen: exact
  differences for D4 move one operand at a time with the others fixed (reduce_ind is linear in each
  operand, so the central and the forward difference both equal jac_reduce(k) u for every h ≠ 0; golden
  `a3.single_operand_probe`); D2 may use joint probes (exact); no exactness check uses a joint probe of a
  reduction with n ≥ 3.

- A4, 2026-12-24 (OWNER review "Nemo" of PR #6 at `ab85422983c4125c2e4e8567f126b96b6988e765`; G0 stays
  HOLD). D10 wording and the rounding lemma of A1 assumed that nonzero masses are normal floats. Corrected
  without widening D10:
  - Arithmetic model, stated for all finite operands, normal or subnormal, and applied to each result:
    fl(x ± y) = (x ± y)(1 + δ), |δ| ≤ u, exact when the result is subnormal; fl(x y) = x y (1 + δ) + η,
    |δ| ≤ u, |η| ≤ η_min, δ η = 0 (η_min = 2⁻¹⁰⁷⁵ float64, 2⁻¹⁵⁰ float32). The D10 proof (steps 1–3 and
    the underflow case) uses only this model; it does not assume that inputs, zeta coordinates or nonzero
    masses are normal. Dom_u (A1) is unchanged and contains subnormal entries.
  - The A1 sentence "Operands rounded entrywise from an admissible exact quadit lie in Dom_u
    (|s_j − 1| ≤ u)" is replaced by: rounding a mass x ≥ 0 to nearest gives |fl(x) − x| ≤ u x + η_min
    (relative in the normal range, at most half the subnormal spacing below it, including rounding to 0),
    so |s_j − 1| ≤ u + 4 η_min ≤ 2u and the rounded operand lies in Dom_u.
  - Golden `a4`: accepted operands with subnormal masses (float64 and float32: smallest subnormal,
    subnormal masses next to 1, a mass that rounds to 0, and a long chain whose partial products underflow),
    each with the exact sum, Dom_u membership, the measured maximal Jacobian error and the D10 bound; tests
    require error ≤ bound on each.

- A5, 2026-12-24 (OWNER review "Nemo" of PR #6 at `883b4464d8a0d655b8bdb1aa1437b1300e93bb23`, narrow
  acceptance of A4; G0 stays HOLD). Editorial clarification of PROOFS §A4, step 2: the sentence "a subnormal
  factor simply sends the product into that case" is corrected. A subnormal factor need not give a subnormal
  rounded product (the previous partial product can be slightly above 1, so a factor near N_min can round to
  a normal result); the case split is on the actual rounded partial product only, as stated in the same step.
  No hypothesis, bound, domain, fixture, gate or experiment changes.

- A6, 2026-12-24 (Codex review of PR #6 at `7da0f7087c906e1ae4b54daad62f07dc7aa1203d`, one finding,
  confirmed; G0 stays HOLD). Corrects A4 and A5: a normal rounded product does not guarantee the relative
  model. Counterexample in both formats: N_min × (1 − u) is exactly halfway below N_min and rounds (ties to
  even) to N_min with relative error u/(1 − u) > u; its absolute error is η_min. The arithmetic model and
  step 2 of the D10 proof now decide relative versus absolute treatment by the exact product of the
  computed operands (below N_min: absolute, |η| ≤ η_min), not by the rounded result (PROOFS §A6). The D10
  bound and Dom_u are unchanged. Golden `a6`: the boundary multiplication in both formats and the Dom_u
  example (kjoin, n = 3, operands (N_min, 1, 0, 0), (1 − u, u, 0, 0), every op), each with measured error
  ≤ bound.
- A7, 2026-12-24 (OWNER review "Nemo" of PR #6 at `aa6ec44d7b95878e282a29867e3acfa1d644e91e`, narrow
  acceptance of A6; G0 stays HOLD). Editorial correction of the PROOFS §A4 rounding lemma: the relative case
  is decided by the exact value x ≥ N_min (finite, no overflow), not by "fl(x) is normal"; below N_min the
  error is at most η_min. The exact x = N_min (1 − u) rounds to N_min with relative error u/(1 − u) > u and
  absolute error η_min (PROOFS §A7). The combined bound u x + η_min, Dom_u, the D10 bound, the criteria and
  the fixtures are unchanged; the exact-value form governs every earlier statement of the model.
