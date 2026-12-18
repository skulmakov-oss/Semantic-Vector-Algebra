# SVA-02 proofs

Evidence class: theorem with stated assumptions. Notation, domains and tables as in
`docs/spec/SVA-02-CONTRACT.md`. Exact arithmetic over the rationals throughout.
Prior art: Klein, Majer, Rafiee Rad, arXiv:2003.07408 (2020); K4 and C1 restate the independence
construction discussed there and claim no novelty.

Write [P] for 1 if P holds and 0 otherwise. For a binary op ∘ and an admissible J,
(∘J)_k = Σ_{i,j} J[i, j] [i ∘ j = k], since C_∘[k, i, j] = [i ∘ j = k].
Read probabilistically: if (X, Y) has law J, then ∘J is the law of X ∘ Y.

## Lemma 0. Tables and lattice facts

Each op acts bitwise on (t, f) with ∨ or ∧ on each bit, so every op is commutative, associative and
idempotent on Q, and has the unit listed in the contract §2 (for kjoin: N = (0, 0) is the unit of
∨ on both bits; kmeet: S = (1, 1); tand: T = (1, 0), the unit of ∧ on t and of ∨ on f; tor:
F = (0, 1)). (Q, ≤_k) and (Q, ≤_t) are both the Boolean lattice 2 × 2, hence distributive;
kjoin, kmeet are join and meet of ≤_k, and tor, tand are join and meet of ≤_t. So absorption and
distributivity hold pointwise on Q for each lattice pair. Negation swaps the two bits; it is an
order automorphism of ≤_k and an order anti-automorphism of ≤_t. The five tables of the contract
are these bit rules evaluated on the 16 pairs (checked against protocol §2).

## K1. Basis agreement

embed(q₁) embed(q₂)ᵀ is the table with a single 1 at (q₁, q₂). Then
(∘J)_k = [q₁ ∘ q₂ = k] = embed(q₁ ∘ q₂)_k. L-ind gives the same J, hence the same output.
neg(embed q)_k = Σ_i [k = ¬i][i = q] = [k = ¬q]. QED.

## K2. Mass and nonnegativity

Each output component is a sum of products of nonnegative numbers. Σ_k (∘J)_k =
Σ_{i,j} J[i, j] Σ_k [i ∘ j = k] = Σ_{i,j} J[i, j] = 1, because exactly one k equals i ∘ j
(structural invariant). For L-ind, J = a bᵀ ≥ 0 and Σ J = (Σ a)(Σ b) = 1. QED.

## K3. Consistency of the lifts

L-ind is defined as L-joint at J = a bᵀ, so equality is by definition. The proof obligation is
admissibility and marginals: a bᵀ ≥ 0, Σ = 1 (K2), Σ_j a_i b_j = a_i, Σ_i a_i b_j = b_j. QED.

## K4. Filter products and Möbius recovery

Let X ~ a and Y ~ b be independent, Z = X ∘ Y. In any lattice, for the meet ∧_L:
Z = X ∧_L Y ≥ x iff X ≥ x and Y ≥ x; for the join: Z ≤ x iff X ≤ x and Y ≤ x. Independence gives
the products of the contract K4 (kmeet, tand as meets; kjoin, tor as joins of ≤_k, ≤_t).

Bit predicates (all four orders are on two bits):

| filter | x = bottom | atoms | x = top |
|---|---|---|---|
| ≥_k x (U_k) | U_k(N) = 1 | U_k(F) = Pr[f = 1] = n, U_k(T) = Pr[t = 1] = p | U_k(S) = w_S = c |
| ≤_k x (D_k) | D_k(N) = w_N | D_k(F) = Pr[t = 0] = w_N + w_F, D_k(T) = Pr[f = 0] = w_N + w_T | D_k(S) = 1 |
| ≥_t x (U_t) | U_t(F) = 1 | U_t(N) = Pr[f = 0] = w_N + w_T, U_t(S) = Pr[t = 1] = w_T + w_S | U_t(T) = w_T |
| ≤_t x (D_t) | D_t(F) = w_F | D_t(N) = Pr[t = 0] = w_N + w_F, D_t(S) = Pr[f = 1] = w_F + w_S | D_t(T) = 1 |

Möbius inversion on 2 × 2 (μ(x, y) = (−1)^{rank y − rank x} for x ≤ y):

- from U_k: w_S = U(S), w_T = U(T) − U(S), w_F = U(F) − U(S), w_N = 1 − U(F) − U(T) + U(S);
- from D_k: w_N = D(N), w_F = D(F) − D(N), w_T = D(T) − D(N), w_S = 1 − D(F) − D(T) + D(N);
- from U_t: w_T = U(T), w_N = U(N) − U(T), w_S = U(S) − U(T), w_F = 1 − U(N) − U(S) + U(T);
- from D_t: w_F = D(F), w_N = D(N) − D(F), w_S = D(S) − D(F), w_T = 1 − D(N) − D(S) + D(F).

Each is the inclusion–exclusion count of the states in the corresponding filter, so it inverts the
filter map exactly. QED.

## C1. Closed forms

Substitute the bit predicates of K4. kmeet uses U_k: U(T) = p, U(F) = n, U(S) = c, so
p = p_a p_b, n = n_a n_b, c = c_a c_b. kjoin uses D_k: D(F) = 1 − p, D(T) = 1 − n, D(N) = w_N.
tand uses U_t: U(S) = p, U(N) = 1 − n, U(T) = w_T. tor uses D_t: D(N) = 1 − p, D(S) = n,
D(F) = w_F. The third coordinate needed by reconstruct follows from w_N = 1 − p − n + c,
w_T = p − c, w_F = n − c. QED.

## K5. Negation and De Morgan

¬¬ swaps the bits twice, so P² = I. With w' = neg(w) = (w_N, w_T, w_F, w_S):
p' = w'_T + w'_S = w_F + w_S = n, n' = p, c' = c, δ' = c − n p = δ.
Pointwise: ¬(i ∧ j) = (f₁ ∨ f₂, t₁ ∧ t₂) = ¬i ∨ ¬j; ¬(i ∨ j) = ¬i ∧ ¬j;
¬(i ⊕ j) = (f₁ ∨ f₂, t₁ ∨ t₂) = ¬i ⊕ ¬j; ¬(i ⊗ j) = ¬i ⊗ ¬j. Lifted, for ∘ and its dual ∘':
(neg ∘J)_k = Σ_{i,j} J[i, j][¬(i ∘ j) = k] = Σ_{i,j} J[i, j][¬i ∘' ¬j = k]
= Σ_{i',j'} J[¬i', ¬j'][i' ∘' j' = k] = (∘' J¬)_k, since ¬ is a bijection. Holds for every J,
not only products. QED.

## K6. Commutativity and associativity

(∘Jᵀ)_k = Σ J[j, i][i ∘ j = k] = Σ J[i, j][j ∘ i = k] = (∘J)_k by commutativity on Q.
L-ind on three independent X, Y, Z: X ∘ Y is a function of (X, Y), hence independent of Z, so
L-ind(L-ind(a, b), c) is the law of (X ∘ Y) ∘ Z; symmetrically the other bracketing is the law of
X ∘ (Y ∘ Z); they are equal because the two random variables are equal pointwise (Lemma 0).
`lift3`: both bracketings are Σ T[i, j, l] [(i ∘ j) ∘ l = k] and Σ T[i, j, l] [i ∘ (j ∘ l) = k],
equal term by term. Note: L-joint associativity needs the 3-way table T; two successive 4×4 lifts
would need the joint law of (X ∘ Y, Z), which a 4×4 J does not carry. QED.

## K7. Unsupported laws: frozen witnesses

Diagonal coupling restores the laws: under J = diag(a) (and, for three-variable laws, one variable
X ~ a reused, other operands independent of X), every expression is a function of the same X
pointwise, and the laws hold pointwise on Q (Lemma 0). Example: (∘ diag(a))_k = Σ_i a_i [i ∘ i = k]
= a_k by idempotence.

Independent redraw breaks them. Fix a = (½, 0, ½, 0) (support N, T). Redraw a ∘ a' with a'
an independent copy:

| op | a ∘ a' (independent redraw) | hand computation |
|---|---|---|
| kjoin, tor | (¼, 0, ¾, 0) | N∘N = N, other three pairs give T |
| kmeet, tand | (¾, 0, ¼, 0) | T∘T = T, other three pairs give N |

Absorption a ∘₁ (a' ∘₂ u), u the unit of ∘₂, so a' ∘₂ u = a' and the expression reduces to
a ∘₁ a'; with reuse it is a:

| law | u | redraw | reuse |
|---|---|---|---|
| a ⊕ (a ⊗ u) | S | (¼, 0, ¾, 0) | (½, 0, ½, 0) |
| a ⊗ (a ⊕ u) | N | (¾, 0, ¼, 0) | (½, 0, ½, 0) |
| a ∨ (a ∧ u) | T | (¼, 0, ¾, 0) | (½, 0, ½, 0) |
| a ∧ (a ∨ u) | F | (¾, 0, ¼, 0) | (½, 0, ½, 0) |

Distributivity X ∘₁ (Y ∘₂ Z) against (X ∘₁ Y) ∘₂ (X' ∘₁ Z), with Y = Z = e the unit of ∘₁:
the left side is X ∘₁ e = X, law a; the redrawn right side is X ∘₂ X':

| law | Y = Z | left | redraw right | reuse right |
|---|---|---|---|---|
| ∧ over ∨ | T | (½, 0, ½, 0) | (¼, 0, ¾, 0) | (½, 0, ½, 0) |
| ∨ over ∧ | F | (½, 0, ½, 0) | (¾, 0, ¼, 0) | (½, 0, ½, 0) |
| ⊗ over ⊕ | S | (½, 0, ½, 0) | (¼, 0, ¾, 0) | (½, 0, ½, 0) |
| ⊕ over ⊗ | N | (½, 0, ½, 0) | (¾, 0, ¼, 0) | (½, 0, ½, 0) |

Excluded middle and explosion: N ∨ ¬N = N ∨ N = N ≠ T, S ∧ ¬S = S ∧ S = S ≠ F already on Q;
by K1 the lifts return embed(N) and embed(S) on these inputs. QED.

## K8. Dependence matters

The map J ↦ ∘J is not constant on the set of J with fixed marginals: `dependence_witness.json`
gives J_ind, J₁, J₂ with marginals X = ½N + ½S, Y = ½F + ½T and kjoin outputs (0, ¼, ¼, ½),
(0, ½, 0, ½), (0, 0, ½, ½). Hence no function of (a, b) alone equals L-joint, and an API that
answers from (a, b) without a coupling or an independence declaration necessarily assumes one.
QED.

## P8. Float bound (deferred, not SVA-02 scope)

No bound is stated. E2 float controls are measurements.
