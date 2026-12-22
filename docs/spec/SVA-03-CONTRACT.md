# SVA-03 — Coordinate transforms (zeta and Möbius): frozen contract

Status: FROZEN before implementation (branch `research/sva-03-transforms`).
Base: `main` @ `b6d4878` (SVA-02 merged on OWNER word, 2026-12-22).
Roadmap item SVA-03 of issue #1. Implementation (oracle, checker, tests, E3) starts only after OWNER
review of this contract and an explicit OWNER GO (§10 gate 0). Any later change to this file is a
dated amendment in §12, never a silent edit.

Depends on: SVA-01 domains (`WeightedQuad`; ADR-001 PROPOSED, not frozen here) and SVA-02 (lifts,
`IndependentPair`, ADR-002 ACCEPTED). No change to SVA-01, SVA-02 or the Semantic quad.

Prior art, cited in every SVA-03 artifact: zeta and Möbius functions of a poset (Rota, "On the
foundations of combinatorial theory I", 1964); fast zeta/Möbius transforms and semilattice
convolution on subset lattices (Yates 1937; Björklund, Husfeldt, Kaski, Koivisto, "Fourier meets
Möbius: fast subset convolution", 2007); probabilistic four-valued conjunction forcing independence
(Klein, Majer, Rafiee Rad, arXiv:2003.07408, 2020). SVA-03 claims no novelty for the transforms or
for the convolution identity; it records them for this algebra with exact orientation, domain,
dependence limits, numerical behaviour and operation counts.

## 1. Question

Which coordinate transforms turn each SVA-02 binary lift under independence into a pointwise
product, on which domain is the transform and its inverse valid, where does it fail, how does it
behave numerically, and what does it cost compared with the direct paths?

## 2. Orders and transform kinds

Index 0..3 = N, F, T, S; bits (t, f) as in SVA-02 §2. ≤_k is bitwise on (t, f) (bottom N, top S);
≤_t is bitwise on (t, 1 − f) (bottom F, top T). Four kinds, each a linear map Z: ℚ⁴ → ℚ⁴:

| kind | g(x) = Σ w(y) over | diagonalises | normalising coordinate (= 1 on the simplex) |
|---|---|---|---|
| `k_down` | y ≤_k x | `kjoin` | g(S) |
| `k_up` | y ≥_k x | `kmeet` | g(N) |
| `t_down` | y ≤_t x | `tor` | g(T) |
| `t_up` | y ≥_t x | `tand` | g(F) |

`k_down` is the lower zeta of SVA-MODEL-v0 §4. The 0/1 matrices Z and their inverses M (Möbius,
entries in {−1, 0, 1}) are frozen in `fixtures/sva03/golden.json` `matrices` (rows = coordinate x,
columns = state y).

## 3. Type domains

SVA-01 and SVA-02 domains reused unchanged. New domains, separate types, no implicit conversion:

| Domain | Carrier | Admissible iff | Meaning |
|---|---|---|---|
| `Transformed` | (kind, g), g ∈ ℚ⁴ | g = Z_kind w for an admissible `WeightedQuad` w, i.e. normalising coordinate = 1 and M_kind g ≥ 0 | coordinates of one quadit in one transform |
| `IndependentFamily` | tuple of n ≥ 2 `WeightedQuad` | each admissible | the caller's explicit statement that the n operands are mutually independent |

`Transformed` is built only by `zeta`, `tmul` or `from_coordinates` (which checks the domain);
`IndependentFamily` only by `declare_independent_family`. Floats are not accepted (SVA-01 §4).

## 4. Operations (exact oracle)

1. `zeta(w: WeightedQuad, kind) -> Transformed`: fast zeta, one pass per bit (§6 T9).
2. `mobius(g: Transformed) -> WeightedQuad`: fast Möbius, one pass per bit.
3. `tmul(g, h) -> Transformed`: pointwise product; same kind required.
4. `from_coordinates(values, kind) -> Transformed`: checks the image domain (T4).
5. `kind_of(op) -> kind` for op ∈ {kjoin, kmeet, tand, tor}.
6. `lift2_transform(op, x: IndependentPair) -> WeightedQuad` = mobius(tmul(zeta(a), zeta(b))).
7. `declare_independent_family(ws) -> IndependentFamily`; `reduce_ind(op, fam) -> WeightedQuad` =
   mobius of the pointwise product of the n transforms.

A `JointQuad2` is not accepted by `lift2_transform`, even when it happens to equal a bᵀ: values do
not declare independence (AGENTS.md; ADR-002). Operand distributions alone stay `UNDETERMINED`.

## 5. Invalid input policy

Reused codes: `ARITY`, `TYPE`, `NEGATIVE`, `SUM`, `DOMAIN`, `OP`, `UNDETERMINED`. New code:

- `KIND`: unknown kind name, `tmul` of two different kinds, or `lift2_transform` / `reduce_ind`
  attempted with a transform kind that does not diagonalise the op (internal guard).

`from_coordinates`: normalising coordinate ≠ 1 → `SUM`; M g with a negative component → `NEGATIVE`;
wrong length → `ARITY`; float → `TYPE`. Direct construction of `Transformed` or `IndependentFamily`
→ `DOMAIN`; a `JointQuad2` given to `lift2_transform` → `DOMAIN`; a family of fewer than 2 → `ARITY`.
No clipping, rounding or renormalisation.

## 6. Hypotheses (T) and falsification criteria

Evidence class in brackets (METHODOLOGY.md). Proofs in `proofs/SVA-03/PROOFS.md`.

- T1 [theorem + exact test] Each Z_kind is invertible with M_kind = Z⁻¹ given by the Möbius function
  μ(y, x) = (−1)^{rank x − rank y} on the 2 × 2 lattice; zeta and mobius are mutually inverse on all
  of ℚ⁴, and map the simplex onto the image domain of T4. F: any round-trip mismatch.
- T2 [theorem + exact test] Convolution under independence: Z_{kind(op)}(a op b) =
  Z_{kind(op)}(a) ⊙ Z_{kind(op)}(b) for every op and every admissible a, b; hence
  `lift2_transform(op, declare_independent(a, b))` = SVA-02 `lift2(op, declare_independent(a, b))`.
  F: any mismatch with the SVA-02 oracle, the SVA-02 checker or C1.
- T3 [counterexample test] Orientation: the wrong kind does not diagonalise. Frozen basis witnesses
  (golden `orientation_counterexamples`): kjoin with `k_up` on (F, T); kmeet with `k_down` on (F, T);
  tand with `t_down` on (N, S); tor with `t_up` on (N, S). F: a witness value differs, or any code
  path uses a kind other than `kind_of(op)`.
- T4 [theorem + exact test] Image domain: g is the transform of an admissible quadit iff its
  normalising coordinate is 1 and M g ≥ 0; the domain is closed under ⊙ (T2). F: `from_coordinates`
  accepts a vector outside the domain or rejects one inside it.
- T5 [theorem + exact test] Long reductions: for a declared independent family,
  `reduce_ind(op, fam)` equals the left fold of SVA-02 lifts with `declare_independent` at each step,
  and is invariant under permutation of the family. F: any mismatch.
- T6 [theorem + exact test] Negation duality: Z_k↓(¬w)(x) = Z_k↓(w)(¬x), Z_k↑(¬w)(x) = Z_k↑(w)(¬x),
  Z_t↑(¬w)(x) = Z_t↓(w)(¬x), Z_t↓(¬w)(x) = Z_t↑(w)(¬x). F: any mismatch.
- T7 [counterexample test] Dependence limit: for a coupling that is not a product the transform
  identity fails. Witness (golden `dependence_counterexample`, from SVA-02 `dependence_witness.json`):
  kjoin, J₁ = {N,F: ½; S,T: ½}: Z(out) = (0, ½, 0, 1) ≠ Z(a) ⊙ Z(b) = (0, ¼, ¼, 1). F: an API path
  applies the transform identity to a `JointQuad2`, or the witness differs.
- T8 [theorem, perturbation] Conditioning of the inverse: ‖M_kind‖_∞ = 4 for every kind, so for any
  perturbation δ of the coordinates |M(g + δ) − M g|_∞ ≤ 4 |δ|_∞; relative error of a small mass is
  unbounded (golden `cancellation_corner`). This is a statement about exact linear maps, not a
  floating-point bound for the whole algorithm. E3 measures float behaviour; no float claim (as
  SVA-02 K9).
- T9 [count, exact test] Operation counts of the declared reference algorithms on exact numbers
  (golden `op_counts`): binary table enumeration 16 mul + 16 add; binary transform path 4 mul + 8
  add + 4 sub; chain of n operands: table 16(n − 1) mul + 16(n − 1) add, transform 4(n − 1) mul +
  4n add + 4 sub. Counts are not timings; no speed claim follows from them. F: an instrumented run
  of the oracle counts differently.

## 7. Evaluation paths compared

| path | used for | uses Z or M |
|---|---|---|
| SVA-02 table enumeration (oracle) | reference for T2, T5 | no |
| SVA-02 sparse tensor, C1 closed form | parity | no |
| SVA-02 independent checker (filter products) | parity | no (its own predicates) |
| transform path (this oracle) | T2, T5 | yes, fast passes |
| independent transform checker (§8) | parity for zeta, mobius, product | no shared code |

Parity is exact equality of rationals. Float paths exist only inside E3 (§9), measurement only.

## 8. Independent checker (gate 3)

New module `checker_transform.py`, separate from the oracle, sharing no helper, table or fixture with
it or with SVA-02 code. It computes each coordinate by summing masses over the states that satisfy
the order predicate written in the checker, inverts by the explicit inclusion–exclusion formulas of
`PROOFS.md` T1, and multiplies pointwise. It must reproduce golden `matrices` from the predicates.
Its separation is audited as in SVA-02 (static allowlist {fractions}, runtime import/open trap,
substitution with a poisoned oracle and fixture, smuggling controls). Disagreement is HOLD.

## 9. Experiment E3 (frozen before execution)

- Basis: 16 pairs × 4 ops; transform path vs SVA-02 oracle.
- Grid: all w with entries k/12 (455 points): round trips for 4 kinds; all ordered pairs × 4 ops:
  T2 against SVA-02 oracle, SVA-02 checker and the transform checker.
- Domain: all 4-vectors with entries k/6 in [0, 1] and normalising coordinate 1, 4 kinds: T4
  classification against the checker.
- Chains (exact): seeds 20261222, 20261223, 20261224; per seed, op and n ∈ {2, 4, 8, 16, 32, 64}:
  20 families; masses = 4 integers in [0, 1000] normalised exactly (all-zero redrawn): T5 against
  the SVA-02 fold, plus one permuted order.
- Float controls (measurement only): float64 and float32 (`struct` 'f', rounding after every
  operation) of the transform path and of the direct table path on the same chains for
  n ∈ {2, 4, …, 256} (exact reference by the transform path in rationals, which T5 ties to the SVA-02
  fold for n ≤ 64); corner family w_ε = (1 − 3ε, ε, ε, ε), ε = 10^−j, j = 1..15, 4 kinds round trip and
  binary ops. Report max absolute error, max relative error of the smallest mass, mass drift and
  count of negative components. No threshold, no claim.
- Timing (measurement only): float64, pure Python, same list-of-4 layout, conversion included and
  reported separately, binary op and chains n ∈ {2, 16, 256}; 7 repetitions, median and spread;
  written to a separate `timing.json` that is not compared between runs. No speed claim.
- Outputs: metrics JSON (compared byte for byte between two runs), raw JSONL (gzip mtime 0),
  timing JSON, environment, commands, exit codes, SHA256SUMS.

## 10. Gates

- G0: OWNER review of this contract, `PROOFS.md`, `golden.json` and ADR-003, then explicit OWNER GO
  for implementation. CPU only, standard library, no installs.
- G1: `golden.json` passes through the oracle and through the checker.
- G2: every error code of §5 (new and reused) is triggered by at least one negative test.
- G3: T1, T2, T4, T5, T6 hold on the E3 exact sets in unit tests; T3, T7 witnesses as tests; T9
  counts verified with an instrumented number type.
- G4: the transform checker agrees with the oracle on the grid and domain sets; the transform path
  agrees with the SVA-02 oracle, SVA-02 checker and C1.
- G5: mutation run, each killed: wrong kind for an op (one per op); Möbius sign error; zeta pass over
  one bit only; `from_coordinates` without the normalising check; without the M g ≥ 0 check;
  `tmul` without the kind check; `lift2_transform` accepting a `JointQuad2`; negation duality with
  the identity permutation; pointwise product of masses instead of transforms.
- G6: E3 recorded with SHA256SUMS; metrics identical across two runs. Missing evidence means HOLD.

## 11. Toolchain and non-claims

Python 3.13 standard library only. No installs, no Rust, no Semantic compiler, CPU only.
No claim of novelty (prior art in the preamble), of speedup from diagonalisation, of a float error
bound beyond T8's exact statement, of calibration or learning. No change to the Semantic quad,
SVA-01, SVA-02 or their evidence.

## 12. Amendments

None.
