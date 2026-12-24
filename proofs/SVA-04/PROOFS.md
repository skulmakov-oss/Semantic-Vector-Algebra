# SVA-04 proofs (contract `docs/spec/SVA-04-CONTRACT.md`)

Notation as in SVA-02/SVA-03: states N, F, T, S, index 2t + f; C_op[k, i, j] = 1 iff i ∘ j = k; P the
negation permutation; Z = Z_κ, M = M_κ = Z⁻¹ for a kind κ; ⊙ the pointwise product; 1 = (1, 1, 1, 1);
|·|₁, |·|_∞ vector norms, ‖·‖_∞ the induced matrix norm (maximum absolute row sum). Nothing here is new
(prior art in the contract preamble); the proofs fix conventions and constants for this algebra.

## D1. Linear maps

neg(w) = P w, L-joint(J)_k = Σ_{i,j} C_op[k, i, j] J[i, j], zeta(w) = Z w, mobius(g) = M g are linear on
ℚ⁴ (ℚ¹⁶ for J), so each derivative is the constant matrix of the map and each VJP its transpose:
⟨ū, L x⟩ = ⟨Lᵀ ū, x⟩. QED.

## D2. L-ind

f(a, b)_k = Σ_{i,j} C_op[k, i, j] a_i b_j is bilinear. Fixing b, a ↦ f(a, b) is linear with matrix
A_b[k, i] = Σ_j C_op[k, i, j] b_j; fixing a, b ↦ f(a, b) is linear with B_a[k, j] = Σ_i C_op[k, i, j] a_i.
Bilinearity gives, for all u, v, h:
f(a + h u, b + h v) = f(a, b) + h (f(u, b) + f(a, v)) + h² f(u, v) = f(a, b) + h (A_b u + B_a v) + h² f(u, v).
Central difference: [f(+h) − f(−h)] / 2h = A_b u + B_a v exactly (the h⁰ and h² terms cancel).
Forward difference: [f(+h) − f(a, b)] / h = A_b u + B_a v + h f(u, v). Bound: |f(u, v)_k| ≤
Σ_{i,j} C_op[k, i, j] |u_i| |v_j| ≤ Σ_{i,j} |u_i| |v_j| = |u|₁ |v|₁, because each (i, j) contributes to one k.
VJP: ā = A_bᵀ ū, ā_i = Σ_k Σ_j C_op[k, i, j] b_j ū_k = Σ_j b_j ū_{i∘j}; symmetrically b̄_j = Σ_i a_i ū_{i∘j}.
QED.

## D3. Transform-path derivative

SVA-03 T2 holds on all of ℚ⁴, not only on the simplex: both sides of Z(f(a, b)) = Z a ⊙ Z b are
bilinear in (a, b), and on basis pairs Z e_{i∘j}(x) = [i ∘ j ⪯ x] = [i ⪯ x][j ⪯ x] = (Z e_i ⊙ Z e_j)(x),
where ⪯ is the relation of κ = kind_of(op) (for a join, i ∘ j ⪯ x iff both are ⪯ x; for a meet with an
`up` kind, i ∘ j ⪰ x iff both are ⪰ x; SVA-03 PROOFS T2). Hence f(a, b) = M (Z a ⊙ Z b) =
M diag(Z b) Z a for all a, so the linear map a ↦ f(a, b) has matrix M diag(Z b) Z = A_b; by symmetry of
⊙, M diag(Z a) Z = B_a. With the wrong kind the basis identity fails (SVA-03 T3), so the matrices differ;
golden `transform_wrong_kind` lists one witness per op. QED.

## D4. Chain rule for reductions

reduce_ind(a_1, …, a_n) = M (⊙_j Z a_j) is multilinear; fixing all operands but a_k it is
a_k ↦ M diag(⊙_{j≠k} Z a_j) Z a_k, linear, giving `jac_reduce`. The left fold Y_1 = a_1,
Y_m = f(Y_{m−1}, a_m) equals reduce_ind as a polynomial on (ℚ⁴)ⁿ (D3 applied at every step, Z Y_m =
Z Y_{m−1} ⊙ Z a_m). Chain rule on the fold: ∂Y_m/∂Y_{m−1} = A_{a_m}, ∂Y_m/∂a_m = B_{Y_{m−1}} (D2), and
a_m enters Y_n only through Y_m, so ∂Y_n/∂a_m = A_{a_n} ⋯ A_{a_{m+1}} B_{Y_{m−1}} (m ≥ 2), and
∂Y_n/∂a_1 = A_{a_n} ⋯ A_{a_2}. The product ⊙_{j≠k} is commutative, so `jac_reduce(k)` does not depend on
the order of the other operands. VJP: transpose, Zᵀ diag(⊙_{j≠k} Z a_j) Mᵀ ū. QED.

## D5. Tangent closure

Each (i, j) has exactly one k with C_op[k, i, j] = 1, so Σ_k f(a, b)_k = Σ_{i,j} a_i b_j = (Σ a)(Σ b).
Column sums: (1ᵀ A_b)_i = Σ_k Σ_j C_op[k, i, j] b_j = Σ_j b_j = Σ b, which is 1 for admissible b; likewise
1ᵀ B_a = (Σ a) 1ᵀ. So 1ᵀ A_b u = Σ u = 0 for u ∈ T, and A_bᵀ (c 1) = c (1ᵀ A_b)ᵀ = c 1. For `jac_reduce`:
1ᵀ M diag(d) Z = (Π_{j≠k} Σ a_j) 1ᵀ, because Σ_k reduce_ind_k = Π_j Σ a_j (induction on the fold), which is
1 on the simplex. P is a permutation: 1ᵀ P = 1ᵀ. For the square parameterisation,
Σ_i (2θ_j / S)(δ_ij − p_i) = (2θ_j / S)(1 − Σ_i p_i) = 0. QED.

## D6. Vanishing and saturation

Fix κ = kind_of(op), τ its normalising coordinate (top of the order for `down`, bottom for `up`), and
e_τ the absorbing state (S, N, T, F for kjoin, kmeet, tor, tand: e_τ ∘ x = e_τ). For admissible a_j:
(Z a_j)(τ) = 1 and 0 ≤ (Z a_j)(x) ≤ ρ_j ≤ 1 for x ≠ τ. Also Z e_τ = e_τ as a coordinate vector
([τ ⪯ x] holds only at x = τ).

Value: Π_j Z a_j − Z e_τ vanishes at τ and has entries in [0, Π_j ρ_j] elsewhere, so
|reduce_ind − e_τ|_∞ = |M (Π_j Z a_j − Z e_τ)|_∞ ≤ ‖M‖_∞ Π_j ρ_j = 4 Π_j ρ_j (‖M‖_∞ = 4, SVA-03 T8).

Gradient: for u ∈ T, (Z u)(τ) = Σ u = 0. With d = ⊙_{j≠k} Z a_j, (d ⊙ Z u)(τ) = 0 and
|(d ⊙ Z u)(x)| ≤ (Π_{j≠k} ρ_j) |(Z u)(x)| for x ≠ τ, so |jac_reduce(k) u|_∞ ≤ 4 (Π_{j≠k} ρ_j)
max_{x≠τ} |(Z u)(x)|; Z has 0/1 entries, so |(Z u)(x)| ≤ |u|₁.

kjoin value of ρ: (Z_k↓ w)(N) = w_N, (F) = w_N + w_F, (T) = w_N + w_T; maximum w_N + max(w_F, w_T) =
1 − w_S − min(w_F, w_T).

Decay witness (kjoin): a_j = (1 − s) e_N + s e_S gives Z a_j = (1 − s, 1 − s, 1 − s, 1), d = (c, c, c, 1)
with c = (1 − s)^{n−1}. u = e_N − e_S: Z u = (1, 1, 1, 0), d ⊙ Z u = c (1, 1, 1, 0), and Möbius gives
w_N = c, w_F = c − c = 0, w_T = 0, w_S = 0 − c − c + c = −c, so jac_reduce(k) u = c u, |·|_∞ = (1 − s)^{n−1}
= ρ^{n−1}: the geometric rate is attained (up to the constant 4 |u|₁ / |u|_∞ = 8 of the bound).

No-decay witness (kjoin): a_j = (1 − p) e_N + p e_F gives Z a_j = (1 − p, 1, 1 − p, 1), so ρ_j = 1, and
d = (q, 1, q, 1), q = (1 − p)^{n−1}. u = e_F − e_T: Z u = (0, 1, −1, 0), d ⊙ Z u = (0, 1, −q, 0), Möbius:
(0, 1, −q, −1 + q), |·|_∞ = 1 for every n.

Other ops: σ: N ↔ S, F ↔ T reverses ≤_k (kjoin(σx, σy) = σ kmeet(x, y)); φ: (t, f) ↦ (t, 1 − f) maps ≤_k
onto ≤_t (kjoin ↦ tor). Conjugating by these permutations carries both witnesses to kmeet (σ), tor (φ)
and tand (φσ), with the same constants; golden `vanishing` lists all four. QED.

## D7. Dependent inputs

Reuse a ∘ a is the distribution of X ∘ X with X ~ a, i.e. L-joint of J = diag(a): f(a)_k = Σ_i C_op[k, i, i] a_i,
linear, Jacobian D_op[k, i] = C_op[k, i, i]. Each op is a lattice operation, hence idempotent (i ∘ i = i),
so D_op = I. The L-ind map at (a, a) has derivative A_a + B_a (product rule, D2), the derivative of an
independent copy, not of the reused variable. Witness a = (¼, ¼, ¼, ¼): for kjoin
A_a[k, i] = #{j : i ⊕ j = k} / 4, and A_a + B_a ≠ I (golden `dependence_witness`, all ops). Marginals do
not determine a coupling (SVA-01 marginal-loss example; SVA-02 §4), so no derivative with respect to
marginals is defined without one: `UNDETERMINED`. QED.

## D8. Parameterisations

Square: p_i = θ_i² / S, S = Σ θ_j² > 0. p ≥ 0, Σ p = 1. Over ℝ, θ = (√p_i) reaches every p; rational θ
gives every point whose masses are, up to one common factor, rational squares, which is dense and
contains the vertices (θ = e_i) and edge midpoints (θ = e_i + e_j). Derivative:
∂p_i/∂θ_j = (2 θ_i δ_ij S − θ_i² · 2 θ_j) / S² = (2 θ_j / S)(δ_ij − p_i). Null direction θ:
Σ_j (2 θ_j² / S)(δ_ij − p_i) = 2 p_i − 2 p_i = 0 (scaling θ leaves p unchanged). If θ_i = 0, column i is 0,
so for every loss the VJP component i is Σ_r p̄_r · 0 = 0: an exactly zero mass is a stationary
coordinate and no gradient step on θ revives it.

Softmax: p = exp θ / Σ exp θ. ∂p_i/∂θ_j = p_i (δ_ij − p_j), J = diag(p) − p pᵀ. Row i absolute sum:
p_i (1 − p_i) + p_i Σ_{j≠i} p_j = 2 p_i (1 − p_i) ≤ ½. If max_i p_i = p_m ≥ 1 − ε: row m gives
2 p_m (1 − p_m) ≤ 2 ε; every other row has p_i ≤ 1 − p_m ≤ ε, giving 2 p_i (1 − p_i) ≤ 2 ε. So
‖J‖_∞ ≤ 2 ε: gradients through softmax vanish near vertices; p > 0 always, so vertices and edges are
unreachable. These are identities in p, testable on rational p. QED.

## D9. Losses and projection

Brier: L = ½ Σ (w_i − t_i)², ∇L = w − t; on the simplex |w_i − t_i| ≤ 1. Log loss: L = −log w_t,
∂L/∂w_t = −1 / w_t, unbounded as w_t → 0, undefined at 0.

Projection (Held–Wolfe–Crowder; Michelot; Duchi et al.): sort v decreasingly, u_1 ≥ … ≥ u_4; let
r* = max{r : u_r − (Σ_{i≤r} u_i − 1)/r > 0} (r = 1 always qualifies), λ = (Σ_{i≤r*} u_i − 1)/r*,
w = max(v − λ 1, 0). All steps are rational. KKT of min ½|w − v|² s.t. w ≥ 0, Σ w = 1: Σ w = 1,
w_i > 0 ⇒ v_i − w_i = λ, w_i = 0 ⇒ v_i ≤ λ; these hold by construction and characterise the unique
minimiser (strictly convex objective, convex feasible set). For admissible v, λ = 0 and w = v
(idempotence). project_simplex(w − η g) is admissible by construction for any rational η. QED.

## D10. Float bound for the frozen Jacobian algorithm

Model (Higham, ch. 2–3): for normal results fl(x op y) = (x op y)(1 + δ), |δ| ≤ u; products of m factors
(1 + δ_i)^{±1} equal 1 + θ_m with |θ_m| ≤ γ_m; γ_a + γ_b + γ_a γ_b ≤ γ_{a+b}. Additions and subtractions
whose result is subnormal are exact; a multiplication with a subnormal result satisfies
fl(xy) = xy + η, |η| ≤ η_min (η_min = 2⁻¹⁰⁷⁵ in float64, 2⁻¹⁵⁰ in float32). Float32 emulation: an
exact double result of +, −, × of two float32 numbers rounded once to float32 equals the correctly
rounded float32 result (53 ≥ 2 · 24 + 2).

Algorithm: z_j = fast zeta of a_j (two passes of additions); d_x = ẑ_{j1}(x) ẑ_{j2}(x) ⋯ (all j ≠ k in
increasing order, n − 2 multiplications); column c = fast Möbius of v = d̂ ⊙ Z e_c (multiplication by a
0/1 entry is exact).

Step 1 (zeta). Every coordinate of z_j is a sum of nonnegative inputs, each passing through at most two
roundings, so ẑ_j(x) = z_j(x)(1 + θ_2), and z_j(x) ≤ s_j.

Step 2 (product), no underflow: d̂_x = Π_{j≠k} z_j(x) (1 + θ_2)^{n−1} (1 + θ_{n−2}) = d_x (1 + θ_{3n−4}),
so |d̂_x − d_x| ≤ γ_{3n−4} d_x and d_x ≤ Π_{j≠k} s_j ≤ Q.
With underflow: let the first partial product rounded below N_min occur at step m. Before it the relative
model holds; at it, the computed partial p̂ < N_min, so the exact partial p ≤ (p̂ + η_min)/(1 − γ_{3n})
< 2 N_min. Every remaining factor is ≤ max(1, s_j)(1 + γ_2), and every later multiplication adds at most
η_min, so both d_x and d̂_x are at most 2 N_min Q (1 + γ_{3n}) + n η_min Q ≤ 3 N_min Q for n ≤ 256
(n η_min ≤ 2⁻¹⁶ N_min in both formats), and |d̂_x − d_x| ≤ 3 N_min Q.

Step 3 (Möbius). Entry r of the column is Σ_x M[r, x] v_x with at most four nonzero terms, each passing
through at most two roundings: |fl − Σ_x M[r, x] v̂_x| ≤ γ_2 Σ_x |v̂_x| (subnormal additions exact).
Hence |fl(J_k)[r, c] − J_k[r, c]| ≤ Σ_x |M[r, x]| Z[x, c] (|d̂_x − d_x| + γ_2 d̂_x) ≤ 4 Q (γ_{3n−4} + γ_2
(1 + γ_{3n−4})) + 4 · 3 N_min Q (1 + γ_2) ≤ 4 Q (γ_{3n} + 3 N_min) after absorbing γ_2 · 3 N_min into
γ_{3n} Q's slack (γ_{3n−2} ≤ γ_{3n} − 2u and 12 γ_2 N_min < 8 u Q). QED.

Remark. The bound concerns the Jacobian for given float operands. The error of rounding exact operands
to float, and of float finite differences, is measured in E4, not bounded here.

## A1 (2026-12-24). Corrections after OWNER review of `24fed50`

### D6a. Exact two-sided gain of `jac_reduce`

Fix k, κ = kind_of(op), τ its normalising coordinate, d = d^{(k)} = ⊙_{j≠k} Z a_j, D_k = max_{x≠τ} d_x.
For u ∈ T put g = Z u. Z is a bijection of ℚ⁴ and g_τ = Σ u = 0, so g ranges over exactly
G = {g : g_τ = 0} as u ranges over T, and jac_reduce(k) u = M (d ⊙ g).
Upper: |M (d ⊙ g)|_∞ ≤ ‖M‖_∞ max_{x≠τ} d_x |g_x| ≤ 4 D_k |g|_∞.
Lower: let x* ≠ τ attain D_k and g = e_{x*} ∈ G. Then M (d ⊙ g) = D_k · (column x* of M). M is
unitriangular in a linear extension of the order (SVA-03 T1), so M[x*, x*] = 1 and |M (d ⊙ g)|_∞ ≥ D_k.
Hence D_k ≤ N_k ≤ 4 D_k. In particular jac_reduce(k) is 0 on T iff D_k = 0, i.e. iff every coordinate
x ≠ τ has some j ≠ k with (Z a_j)(x) = 0; along a sequence of families the gain tends to 0 iff D_k → 0.

### D6b. Exact two-sided distance to the absorbing state

With p = ⊙_j Z a_j and P = max_{x≠τ} p_x: Z (reduce_ind − e_τ) = p − Z e_τ, which is p off τ and 0 at τ
(D6). Upper: |reduce_ind − e_τ|_∞ ≤ ‖M‖_∞ P = 4 P. Lower: P = |Z (reduce_ind − e_τ)|_∞ ≤ ‖Z‖_∞
|reduce_ind − e_τ|_∞ = 4 |reduce_ind − e_τ|_∞ (‖Z‖_∞ = 4: the normalising row is all ones).

### D6c. ρ is sufficient, not necessary

d_x = Π_{j≠k} (Z a_j)(x) ≤ Π_{j≠k} ρ_j for each x ≠ τ, so D_k ≤ Π_{j≠k} ρ_j and P ≤ Π_j ρ_j: the D6 bounds
follow. The converse fails because the maximum in ρ_j is taken per operand and the maximum in D_k per
coordinate: a product of per-operand maxima can stay 1 while every coordinatewise product is small.

Witnesses (kjoin; the other ops by σ, φ as in D6). Z_k↓ e_F = (0, 1, 0, 1), Z_k↓ e_T = (0, 0, 1, 1).
- alternating e_F, e_T, at least two of each (n ≥ 4): every ρ_j = 1 (coordinate F for e_F, T for e_T).
  For any k the remaining operands still contain e_F and e_T, so d_N = d_F = d_T = 0: D_k = 0, N_k = 0,
  P = 0, reduce_ind = e_S exactly.
- alternating a = ½e_N + ½e_F (Z a = (½, 1, ½, 1)) and b = ½e_N + ½e_T (Z b = (½, ½, 1, 1)): every ρ_j = 1,
  d_F = 2^{−#b}, d_T = 2^{−#a}, d_N = 2^{−(n−1)}, counts over j ≠ k: D_k = 2^{−min(#a, #b)} → 0.
- one a = ½e_N + ½e_F and n − 1 copies of c = ½e_N + ½e_S (Z c = (½, ½, ½, 1)): ρ_a = 1, ρ_c = ½;
  D_k = 2^{−(number of c among j ≠ k)} → 0.
- all a = ½e_N + ½e_F: d_F = 1, D_k = 1, no decay (the D6 no-decay witness).

### D10 on the domain Dom_u

Dom_u: 2 ≤ n ≤ 256, entries finite and ≥ 0, s_j = Σ a_j ∈ [1 − 4u, 1 + 4u].
No overflow. Every fast-zeta value is a sum of nonnegative entries of one operand, so
0 ≤ ẑ_j(x) ≤ s_j (1 + γ_2) ≤ (1 + 4u)(1 + γ_2) ≤ 1 + γ_7. Every partial product of at most 255 such factors
is ≤ (1 + γ_7)^{255} (1 + γ_{254}) ≤ 1 + γ_{2040} < 2 (float32: 2040 · 2⁻²⁴ < 1.3 · 10⁻⁴). The Möbius
passes combine at most 4 such values with ±1 coefficients in two passes, so every intermediate is ≤ 8 in
magnitude. The largest finite float exceeds 10³⁸, so no intermediate overflows and the model of D10
(normal results, subnormal handled by N_min) applies. Q = Π_{j≠k} max(1, s_j) ≤ (1 + 4u)^{n−1} ≤ 1 + γ_{4n}.
The D10 proof then applies unchanged.

Rounded admissible operands are in Dom_u: rounding each nonnegative exact mass x to nearest gives
x(1 + δ), |δ| ≤ u (masses here are 0 or normal), so |s_j − 1| ≤ u Σ x = u.

Outside Dom_u nothing is claimed. Overflow witness: n = 2 and an operand (Ω, Ω, 0, 0), Ω the largest
finite float of the format: s_j = 2Ω is outside Dom_u, and the k_down coordinate F = fl(Ω + Ω) = +inf.

## A2 (2026-12-24). Equivalent mutant and off-simplex differences

Commutativity. Each op is bitwise ∨ or ∧ on (t, f) (SVA-02 §2), and ∨, ∧ are commutative, so
i ∘ j = j ∘ i and C_op[k, i, j] = C_op[k, j, i]. Hence a Jacobian built from C_op[k, j, i] equals the one
built from C_op[k, i, j] for every input: the transposition mutant is equivalent and cannot be killed.
The paired-op mutant is not: A_{e_N} for kjoin is the identity (N is the unit of ⊕), while for kmeet
A_{e_N}[k, i] = [i ⊗ N = k] = [k = N], which is not the identity; likewise for tand (unit T) against
tor at e_N, where i ∧ N and i ∨ N differ (F ∧ N = F, F ∨ N = N).

Off-simplex differences. D2 and D4 are identities of polynomials on all of ℚ⁴ (bilinear / multilinear
extensions), so central differences are exact for any probe, inside or outside the simplex, provided
the evaluator is the polynomial itself. On admissible inputs the polynomial coincides with the lift
(same formula), so an agreement test ties the test-only evaluator to the API.

## A3 (2026-12-24). Which differences are exact

The last paragraph of §A2 is corrected. A central difference [g(x + h v) − g(x − h v)] / 2h of a polynomial
g equals the directional derivative for every h iff the terms of odd degree ≥ 3 in h vanish. For L-ind
(bilinear) the expansion stops at h² (D2), and for reuse (linear) at h, so both are exact for any probe.
reduce_ind is multilinear of degree n: along a direction that moves m operands its expansion has degree
m in h, so for m ≥ 3 the h³ term can remain. Example: kjoin, a_1 = … = a_4 = e_N, every operand moved by
u = e_F − e_N, h = 1: the probes are e_F and (2, −1, 0, 0) for all four operands, the polynomial gives
e_F and (16, −15, 0, 0), so the central difference is (−8, 8, 0, 0), while Σ_k jac_reduce(k) u = 4u =
(−4, 4, 0, 0) (golden `a3.joint_probe`). Moving one operand a_k (m = 1) leaves an affine function
of h, so central and forward differences both equal jac_reduce(k) u exactly.

## A4 (2026-12-24). Subnormal operands in D10

Model used everywhere in D10 and §A1, for all finite operands (normal or subnormal) and per result
(Higham §2.1): fl(x ± y) = (x ± y)(1 + δ), |δ| ≤ u, and the result is exact when it is subnormal;
fl(x y) = x y (1 + δ) + η, |δ| ≤ u, |η| ≤ η_min, δ η = 0. No step needs normal inputs:
- Step 1 (zeta) adds nonnegative values only; each addition is exact or relative, so ẑ_j(x) = z_j(x)(1 + θ_2)
  for subnormal entries too.
- Step 2 splits on whether some rounded partial product is below N_min, not on the inputs: if none is, every
  multiplication result is normal and relative; if one is, the underflow case of D10 applies. [Clarified by
  A5, 2026-12-24: a subnormal factor does not by itself decide the case. When the previous partial product is
  slightly above 1, the product of a subnormal factor near N_min can round to a normal number; the branch is
  taken only on the actual rounded partial product, and both branches are covered.] [Superseded by A6: the
  branch is decided by the exact product, not by the rounded result; see §A6.]
- Step 3 (Möbius) uses additions and subtractions only: exact when subnormal, relative otherwise.

Rounding lemma (replaces the last paragraph but one of §A1). For finite x ≥ 0 without overflow and round
to nearest: |fl(x) − x| ≤ u x when the exact x ≥ N_min, and ≤ η_min (half the subnormal spacing, 2⁻¹⁰⁷⁵ or
2⁻¹⁵⁰) when the exact x < N_min, including rounding to 0 and rounding up to N_min. Hence
|fl(x) − x| ≤ u x + η_min, and for an admissible quadit |s_j − 1| ≤ u Σ x + 4 η_min = u + 4 η_min ≤ 2u: the
rounded operand lies in Dom_u. [Corrected by A7, 2026-12-24: the condition read "when fl(x) is normal"; see
§A7.]

## A6 (2026-12-24). Underflow is decided by the exact product

Correction of §A4 (model and step 2) and of its A5 clarification. The relative model fl(x y) = x y (1 + δ),
|δ| ≤ u, needs the exact product x y in the normal range; the branch must therefore be decided by the
exact product of the computed operands, not by the rounded result. Counterexample to a split on the
rounded result: x = N_min, y = 1 − u (both floats in both formats). x y = N_min (1 − u) lies below N_min,
exactly halfway between N_min and the largest subnormal; ties to even rounds it to N_min, a normal number,
with relative error u / (1 − u) > u. Its absolute error is u N_min = η_min, so the absolute model holds.
This occurs inside Dom_u (kjoin, n = 3, operands (N_min, 1, 0, 0) and (1 − u, u, 0, 0): N-coordinate
product).

Model, final form (per operation, for all finite operands): if |x ∘ y| ≥ N_min for the exact result, then
fl(x ∘ y) = (x ∘ y)(1 + δ), |δ| ≤ u; otherwise fl(x ∘ y) = x ∘ y + η with |η| ≤ η_min, and η = 0 for ± (a sum
or difference below N_min is representable).

Step 2, final form: let m be the first multiplication whose exact product p̂_{m−1} ẑ is below N_min. Before
m every exact product is normal and the relative model gives p̂_{m−1} = p_{m−1}(1 + θ). At m:
p̂_m = p̂_{m−1} ẑ + η, |η| ≤ η_min, and p̂_{m−1} ẑ = p_m (1 + θ') < N_min, so p_m < N_min / (1 − γ_{3n}) < 2 N_min
and p̂_m ≤ N_min + η_min. Every later multiplication is either relative (exact product ≥ N_min) or absolute
(≤ η_min), and every later factor is ≤ max(1, s_j)(1 + γ_2); hence d_x and d̂_x are both ≤ 3 N_min Q for
n ≤ 256 exactly as in D10, and |d̂_x − d_x| ≤ 3 N_min Q. If no exact product falls below N_min, every
multiplication is relative. Steps 1 and 3 use ± only (exact below N_min, relative above). The D10 bound
4 Q (γ_{3n} + 3 N_min) on Dom_u is unchanged; golden `a6` records the boundary case in both formats.

## A7 (2026-12-24). Rounding lemma decided by the exact value

Editorial correction of the §A4 rounding lemma, by the counterexample of §A6. The relative case was
conditioned on the rounded value ("when fl(x) is normal"); the exact x = N_min (1 − u) rounds (ties to even)
to the normal N_min with relative error u / (1 − u) > u, so that sentence was false. The case is now decided
by the exact x: relative (|fl(x) − x| ≤ u x) for x ≥ N_min, absolute (≤ η_min) for x < N_min. The absolute
error of the counterexample is u N_min = η_min, so the combined bound |fl(x) − x| ≤ u x + η_min, the Dom_u
inclusion |s_j − 1| ≤ u + 4 η_min ≤ 2u, Dom_u, the D10 bound and the criteria are unchanged. The same
rounding (exact value N_min (1 − u) to N_min, both formats) is already recorded in golden
`a6.boundary_multiplication`; no fixture changes. Wherever an earlier statement of the model (D10, §A1, §A4)
conditions on the result, the exact-value form of §A6 and of this lemma governs.
