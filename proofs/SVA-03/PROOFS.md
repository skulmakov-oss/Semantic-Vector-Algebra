# SVA-03 proofs (contract `docs/spec/SVA-03-CONTRACT.md`)

Notation: states N, F, T, S with bits (t, f). ≤_k bitwise on (t, f); ≤_t bitwise on (t, 1 − f). Both
orders are the 2 × 2 Boolean lattice {0,1}²; ≤_t is ≤_k with the f bit flipped. A kind is a pair
(order, direction): `down` sums over y ≤ x, `up` over y ≥ x. Prior art: Rota (1964) for zeta and
Möbius functions of a poset; Yates (1937) and Björklund et al. (2007) for fast transforms and
lattice convolution. Nothing here is new; the proofs fix orientation, domain and limits for this
algebra.

## T1. Inverse and Möbius function

Z_down[x][y] = [y ≤ x] is triangular with unit diagonal in any linear extension, hence invertible.
On {0,1}² the Möbius function is μ(y, x) = (−1)^{|x| − |y|} for y ≤ x (product of the Möbius
functions of two chains of length 1), so for `down`: w(x) = Σ_{y ≤ x} (−1)^{|x| − |y|} g(y). Explicitly,
with b = bottom, a₁, a₂ = atoms, u = top of the order:

- w(b) = g(b), w(a₁) = g(a₁) − g(b), w(a₂) = g(a₂) − g(b), w(u) = g(u) − g(a₁) − g(a₂) + g(b).

For `up` the roles of bottom and top swap: w(u) = g(u), w(a_i) = g(a_i) − g(u),
w(b) = g(b) − g(a₁) − g(a₂) + g(u). For ≤_k: b = N, atoms F, T, u = S. For ≤_t: b = F, atoms N, S,
u = T. These reproduce golden `matrices`. Since Z is a bijection of ℚ⁴, zeta and mobius are mutually
inverse on all of ℚ⁴. On the simplex, Σ w = 1 is the coordinate at u (`down`) or at b (`up`),
because that coordinate sums all states. QED.

Fast transforms: Z = (pass over t) ∘ (pass over f). In a `down` pass every x whose bit is at the
upper value of that coordinate adds the value at x with the bit at the lower value; in an `up` pass
every x at the lower value adds the value at the upper one. For ≤_t the f coordinate is reversed
(upper value f = 0). Each pass is 2 additions; the inverse passes subtract in reverse order. This is
the Yates decomposition on {0,1}².

## T2. Convolution under independence

Let X ~ a, Y ~ b independent, Z = X ∘ Y. For `kjoin` (join of ≤_k): Z ≤_k x iff X ≤_k x and Y ≤_k x,
so Pr[Z ≤_k x] = Pr[X ≤_k x] Pr[Y ≤_k x], i.e. Z_k↓(a ⊕ b) = Z_k↓(a) ⊙ Z_k↓(b). `kmeet` is the meet
of ≤_k: Z ≥_k x iff X ≥_k x and Y ≥_k x, giving `k_up`. `tor` is the join of ≤_t (t ∨, f ∧ is
bitwise join on (t, 1 − f)), giving `t_down`; `tand` the meet of ≤_t, giving `t_up`. These are the
filter products of SVA-02 PROOFS K4 read as transforms; applying mobius recovers the SVA-02
L-ind output. QED.

## T3. Orientation witnesses

Point masses: Z_kind(e_s)(x) = [s ≤ x] (`down`) or [s ≥ x] (`up`). kjoin with `k_up` on (F, T):
F ⊕ T = S, Z_k↑(e_S) = (1, 1, 1, 1); Z_k↑(e_F) ⊙ Z_k↑(e_T) = (1, 1, 0, 0) ⊙ (1, 0, 1, 0) = (1, 0, 0, 0)
= Z_k↑(e_N). kmeet with `k_down` on (F, T): F ⊗ T = N, Z_k↓(e_N) = (1, 1, 1, 1); product
(0, 1, 0, 1) ⊙ (0, 0, 1, 1) = (0, 0, 0, 1) = Z_k↓(e_S). tand with `t_down` on (N, S): N ∧ S = F,
Z_t↓(e_F) = (1, 1, 1, 1); product (1, 0, 1, 0) ⊙ (0, 0, 1, 1) = (0, 0, 1, 0) = Z_t↓(e_T). tor with
`t_up` on (N, S): N ∨ S = T, Z_t↑(e_T) = (1, 1, 1, 1); product (1, 1, 0, 0) ⊙ (0, 1, 0, 1) =
(0, 1, 0, 0) = Z_t↑(e_F). In each case the product is the transform of the opposite extreme. QED.

## T4. Image domain

If g = Z w with w admissible then M g = w ≥ 0 and the normalising coordinate is Σ w = 1 (T1).
Conversely, if the normalising coordinate is 1 and w := M g ≥ 0, then Σ w = 1 (T1), w is admissible
and g = Z w. Closure under ⊙ for transforms of the same kind diagonalising some op follows from T2:
Z(a) ⊙ Z(b) = Z(a op b) with a op b admissible (SVA-02 K2). QED.

## T5. Long reductions

For mutually independent X₁ … X_n, the fold Y_k = Y_{k−1} ∘ X_k has Y_{k−1} independent of X_k, so
each step is an SVA-02 L-ind lift and, by T2, Z(Y_n) = ⊙_k Z(a_k). The product is commutative and
associative, hence invariant under permutation; mobius gives the output. QED.

## T6. Negation duality

¬ swaps the bits (t, f) ↦ (f, t). It preserves ≤_k (bitwise order is invariant under swapping
coordinates) and reverses ≤_t (y ≤_t x iff t_y ≤ t_x and f_y ≥ f_x; after the swap this is
¬y ≥_t ¬x). With (¬w)(y) = w(¬y): Z_k↓(¬w)(x) = Σ_{y ≤_k x} w(¬y) = Σ_{y' ≤_k ¬x} w(y') = Z_k↓(w)(¬x);
the same for `k_up`. Z_t↑(¬w)(x) = Σ_{y ≥_t x} w(¬y) = Σ_{y' ≤_t ¬x} w(y') = Z_t↓(w)(¬x), and
symmetrically. QED.

## T7. Dependence limit

The identity of T2 uses Pr[X ≤ x, Y ≤ x] = Pr[X ≤ x] Pr[Y ≤ x], which holds for all x only when the
two filter events are independent. Witness (SVA-02 `dependence_witness.json`): X = (½, 0, 0, ½),
Y = (0, ½, ½, 0), J₁ = {N,F: ½; S,T: ½}: kjoin output (0, ½, 0, ½), Z_k↓ = (0, ½, 0, 1); Z(X) ⊙ Z(Y) =
(½, ½, ½, 1) ⊙ (0, ½, ½, 1) = (0, ¼, ¼, 1), which is Z of the independent output (0, ¼, ¼, ½). QED.

## T8. Conditioning of the inverse

Every M_kind has one row with four entries ±1 (the inclusion–exclusion row) and the other rows have
at most two nonzero entries of absolute value 1, so ‖M‖_∞ = 4 and |M δ|_∞ ≤ 4 |δ|_∞; the bound is
attained by δ = ε·(signs of that row). For w_ε = (1 − 3ε, ε, ε, ε) and `k_down`, w_S = g(S) − g(F) −
g(T) + g(N) = 1 − (1 − 2ε) − (1 − 2ε) + (1 − 3ε) = ε: a coordinate perturbation of size η changes w_S
by up to 4η, so its relative error can reach 4η/ε. This is a property of the exact linear map;
floating-point rounding inside the algorithm is measured in E3 and not bounded here (proof
obligation deferred, as SVA-02 P8). QED.

## T9. Operation counts

Table enumeration under independence accumulates a_i b_j into one of four accumulators for all 16
pairs: 16 multiplications and 16 additions (accumulators start at 0). The transform path: fast zeta
of each operand, 2 passes × 2 additions = 4; pointwise product, 4 multiplications per extra operand;
fast Möbius, 2 passes × 2 subtractions = 4. Binary: 4 mul, 8 add, 4 sub. Chain of n: n zetas (4n
add), n − 1 products (4(n − 1) mul), one Möbius (4 sub), against 16(n − 1) mul and 16(n − 1) add for
the iterated table. Counts of arithmetic operations only; no statement about time. QED.
