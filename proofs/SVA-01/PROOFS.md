# SVA-01 proofs

Evidence class: theorem with stated assumptions. Notation and domains as in
`docs/spec/SVA-01-CONTRACT.md`. All masses are in N, F, T, S order. Arithmetic in P1–P6 is exact
over the rationals (or reals); P7 is a floating-point error bound.

## P1. Delta^3 and the evidence polytope are in bijection (H1)

Let w be admissible and e = coords(w) = (w_T + w_S, w_F + w_S, w_S). Then
reconstruct(e) = (1 - p - n + c, n - c, p - c, c)
= (1 - w_T - w_F - w_S, w_F, w_T, w_S) = w, using sum(w) = 1.

Conversely let e = (p, n, c) and w = reconstruct(e). Then w sums to 1 identically and
coords(w) = ((p - c) + c, (n - c) + c, c) = e. So the two maps are mutually inverse on the
sets where they are defined.

Admissibility. The components of reconstruct(e) are nonnegative iff
1 - p - n + c >= 0, n - c >= 0, p - c >= 0, c >= 0, which is exactly the four inequalities
c >= p + n - 1, c <= n, c <= p, c >= 0 of the contract. They imply p, n in [0, 1]:
p >= c >= 0, and p <= 1 + c - n <= 1 because c <= n; symmetrically for n. So the polytope needs
no separate box constraint, and inadmissible (p, n, c) map to vectors with a negative component
(they always sum to 1). QED.

## P2. Fiber of the marginals (H2)

Fix (p, n) in [0, 1]^2. By P1 the admissible w with these marginals are exactly reconstruct(p, n, c)
with max(0, p + n - 1) <= c <= min(p, n). The interval is nonempty: p + n - 1 <= min(p, n) because
max(p, n) <= 1, and 0 <= min(p, n). Both endpoints are attained (they satisfy all four
inequalities). Its length hi - lo is zero iff min(p, n) = max(0, p + n - 1):
if min(p, n) = 0 then p = 0 or n = 0; if min(p, n) = p + n - 1 then max(p, n) = 1.
Conversely p or n in {0, 1} makes the length zero. So the fiber is a single point iff p or n is
in {0, 1}.

Witness: A = (1/2, 0, 0, 1/2) and B = (0, 1/2, 1/2, 0) both have p = n = 1/2, with c = 1/2 = hi
and c = 0 = lo. They are the two endpoints of the fiber over (1/2, 1/2). QED.

## P3. Loss of the two-channel independent encoding (H3)

Let delta = c - p n and m = independent_completion(p, n).
- w_N - m_N = (1 - p - n + c) - (1 - p - n + p n) = delta
- w_F - m_F = (n - c) - (n - p n) = -delta
- w_T - m_T = (p - c) - (p - p n) = -delta
- w_S - m_S = c - p n = delta

So w - m = delta (1, -1, -1, 1), the L1 distance is 4|delta| and total variation (half L1) is
2|delta|.

Bound. Using sum(w) = 1,
delta = w_S (w_N + w_F + w_T + w_S) - (w_T + w_S)(w_F + w_S) = w_N w_S - w_F w_T.
Upper side: delta <= w_N w_S <= ((w_N + w_S) / 2)^2 <= 1/4. Equality needs w_F w_T = 0,
w_N = w_S and w_N + w_S = 1, i.e. w = A. Lower side: delta >= -w_F w_T >= -1/4, equality iff
w = B. So |delta| <= 1/4, total variation <= 1/2, attained exactly at A and B.

delta is the covariance of the two evidence bits, so delta = 0 is the independence surface
{w_N w_S = w_F w_T}, a quadric in Delta^3 (the Segre surface of 2 x 2 rank-one tables). QED.

## P4. Readouts are distinct (H5)

Direct evaluation: embed(S) = (0, 0, 0, 1) has entropy 0 and conflict mass 1; embed(N) has entropy
0 and ignorance mass 1; the uniform state has entropy log2 4 = 2 bits, ignorance 1/4, conflict 1/4.
Entropy is a property of the distribution; ignorance and conflict are masses of specific evidence
states. None determines another. QED.

## P5. Embedding agrees with the discrete quad (H6)

embed(q) puts mass 1 on q, so p = [q in {T, S}] and n = [q in {F, S}], which are the evidence bits
of q. decode_vertex returns q only on exact vertices by definition. QED.

## P6. The categorical encoding is the same object

A categorical distribution over 4 labels is a point of the same simplex Delta^3. The difference is
only whether the labels carry the bilattice structure (evidence bits and orders). Any claim of a
representational difference between "four masses" and "categorical over 4" is therefore about
operations defined on top (SVA-02+), not about the state space. QED.

## P7. Floating-point round trip bound (H7)

Model: IEEE 754 round to nearest, fl(a op b) = (a op b)(1 + e), |e| <= u, no underflow to
subnormals in a way that breaks the model (the absolute error of an addition or subtraction is
still at most u times the result, since such results are exact when subnormal). Inputs are floats
w with w_x in [0, 1] and w_T + w_S <= 1, w_F + w_S <= 1; their exact sum need not be 1. The error
is measured against exact rational evaluation of the same formulas on the same float inputs
(p, n, c and w_N = 1 - p - n + c below denote those exact values). The sum defect of float inputs
is a separate quantity, reported in E1.

Evaluation order: p^ = fl(w_T + w_S), n^ = fl(w_F + w_S), c = w_S (exact),
r1 = fl(1 - p^), r2 = fl(r1 - n^), w_N' = fl(r2 + c), w_F' = fl(n^ - c), w_T' = fl(p^ - c),
w_S' = c.

- |p^ - p| <= u p <= u, and likewise for n.
- Rounding is monotone and 1 is representable, so p^ <= 1, 0 <= 1 - p^ <= 1 and |r1 - (1 - p)| <= u + u = 2u.
- |r1 - n^| <= 1, so |r2 - (1 - p - n)| <= 2u + u + u = 4u.
- |r2 + c| <= 1 + 4u, so |w_N' - w_N| <= 4u + u (1 + 4u) = 5u + 4u^2.
- n^ >= c by monotonicity, n^ - c in [0, 1], so |w_F' - w_F| <= u + u = 2u; same for w_T'.
- w_S' is exact.

Float32 is emulated by computing each operation in binary64 and rounding the result to binary32.
For +, - this double rounding returns the correctly rounded binary32 result because
53 >= 2 * 24 + 2 (Figueroa 1995), so the same bound holds with u = 2^-24. QED.
