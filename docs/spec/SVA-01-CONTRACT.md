# SVA-01 — Weighted quadit: frozen contract

Status: FROZEN before implementation (commit 1 of branch `research/sva-01-weighted-quadit`).
Scope: SVA-01 only. SVA-02 and later stages are not started and need a separate OWNER GO.
Base: `main` @ `3e85abc`. Refines `docs/spec/SVA-MODEL-v0.md` §1–§2; does not change it.
Any later change to this file is an explicit, dated amendment in §11, never a silent edit.

## 1. Question

What exactly do four weights over Q = {N, F, T, S} represent, which encodings carry the same
information, and what is lost when only the two evidence marginals are kept?

## 2. Type domains

All domains are separate types. There are no implicit conversions between them, and none to
`bool` or to the discrete `quad`.

| Domain | Carrier | Admissible iff | Meaning |
|---|---|---|---|
| `Quad` | {N, F, T, S}, evidence bits (p, n): N=(0,0), F=(0,1), T=(1,0), S=(1,1) | always | discrete Semantic quad (reference, unchanged) |
| `WeightedQuad` | (w_N, w_F, w_T, w_S) | each mass is an exact rational, w_x >= 0, sum = 1 | distribution over discrete evidence states |
| `EvidenceCoords` | (p, n, c) | exact rationals with c >= 0, c >= p + n - 1, c <= p, c <= n | marginals of the two evidence bits plus joint mass c = P(p=1 and n=1) |
| `Marginals` | (p, n) | 0 <= p <= 1, 0 <= n <= 1 | the two evidence-bit marginals only (lossy, see §5) |
| `SupportScores` | (s_N, s_F, s_T, s_S) | each s_x exact rational, s_x >= 0 | unnormalized nonnegative support; not a distribution |
| `FeatureTensor` | H in Q^(4 x d), d >= 1 | declared d, finite entries | feature rows; no decoder in SVA-01; never a distribution |

Order of components is always N, F, T, S.

`WeightedQuad` does not mean "probability that a proposition is true". It is a distribution over
which evidence state holds. Weights are not calibrated probabilities by construction.

## 3. Operations defined in SVA-01

1. `embed(q: Quad) -> WeightedQuad`: one-hot vertex.
2. `marginals(w) -> Marginals`: p = w_T + w_S, n = w_F + w_S.
3. `coords(w) -> EvidenceCoords`: (p, n, c) with c = w_S.
4. `reconstruct(e: EvidenceCoords) -> WeightedQuad`: (1 - p - n + c, n - c, p - c, c).
5. `joint_interval(m: Marginals) -> (lo, hi)`: lo = max(0, p + n - 1), hi = min(p, n).
6. `independent_completion(m: Marginals) -> WeightedQuad`: ((1-p)(1-n), (1-p)n, p(1-n), pn).
   This is an explicit, named assumption (independent evidence bits), never a default.
7. `dependence(w) -> delta`: delta = c - p*n (covariance of the two evidence bits).
8. Named readouts, all distinct: `ignorance_mass = w_N`, `conflict_mass = w_S`,
   `entropy_bits(w) = -sum w_x log2 w_x` (0 log 0 = 0). Entropy is irrational in general, so it
   is computed in float64 with tolerance 1e-12 and checked against exact known values only.
9. `normalize(s: SupportScores) -> WeightedQuad`: explicit conversion s / sum(s); sum = 0 is an
   error, never a silent uniform or N fallback.
10. `decode_vertex(w) -> Quad | None`: returns q only when w equals embed(q) exactly; otherwise
    None. No argmax, no rounding.

## 4. Invalid and boundary input policy

The exact oracle accepts `int` and `fractions.Fraction` only. A Python `float` is rejected with a
type error (no implicit conversion). Exact conversion from text or float is a separate explicit
function. Each rejection raises a typed error with one of these codes:

- `ARITY` wrong number of components;
- `TYPE` non-exact numeric type (float, bool, str, None);
- `NEGATIVE` a negative mass or score;
- `SUM` masses do not sum to exactly 1;
- `ZERO_MASS` normalize of an all-zero score vector;
- `INFEASIBLE` (p, n, c) outside the feasible polytope, or p or n outside [0, 1];
- `DOMAIN` an operation applied to the wrong domain (for example a `SupportScores` passed where a
  `WeightedQuad` is required).

No clipping, rounding or renormalization repairs invalid input. Float controls (§7) are a separate
module with declared tolerances and report raw errors, including negative components.

## 5. Hypotheses (H) and falsification criteria (F)

Each hypothesis is labelled with its evidence class (METHODOLOGY.md).

- H1 (theorem + exhaustive test). `coords` and `reconstruct` are mutually inverse bijections
  between `WeightedQuad` and `EvidenceCoords`; the four inequalities of §2 are exactly the four
  nonnegativity conditions. F1: any admissible w with reconstruct(coords(w)) != w, or any
  admissible (p, n, c) whose reconstruction is inadmissible, or any inadmissible one whose
  reconstruction is admissible.
- H2 (theorem + counterexample). `marginals` is not injective. The fiber over (p, n) is exactly the
  segment c in [lo, hi] of §3.5, so the fiber has length hi - lo and is a single point iff p or n
  is in {0, 1}. Required witness: A = (1/2, 0, 0, 1/2) and B = (0, 1/2, 1/2, 0) share
  p = n = 1/2 with c = 1/2 versus 0. F2: a fiber point outside [lo, hi], or an interval endpoint
  that is not attained by some admissible w.
- H3 (theorem + test). w - independent_completion(marginals(w)) = delta * (1, -1, -1, 1).
  Hence the L1 error of the two-channel independent encoding is 4|delta|, total variation 2|delta|,
  and |delta| <= 1/4 with equality exactly at A and B. F3: any admissible w violating the identity,
  or |delta| > 1/4, or another maximizer.
- H4 (exhaustive grid measurement). On the rational grid of denominator D, the two-channel
  independent encoding is exact only on the independence surface delta = 0, which is a vanishing
  fraction of grid points as D grows (reported, not thresholded). F4: none, this is a measurement;
  results are reported as they are.
- H5 (counterexample test). ignorance_mass, conflict_mass and entropy are distinct readouts:
  the S vertex has entropy 0 and conflict 1; the N vertex has entropy 0 and ignorance 1;
  the uniform state has entropy 2 bits with ignorance 1/4 and conflict 1/4. F5: any of these fails.
- H6 (theorem + test). `embed` agrees with the discrete quad: marginals(embed(q)) = bits(q), and
  decode_vertex(embed(q)) = q; decode_vertex of any non-vertex is None. F6: any mismatch.
- H7 (float measurement). Float64 `coords` then `reconstruct`, evaluated as p = w_T + w_S,
  n = w_F + w_S, w_N' = ((1 - p) - n) + c, w_F' = n - c, w_T' = p - c, w_S' = c, has absolute
  error at most 5u + 4u^2 per component against exact rational evaluation of the same formulas on
  the same float inputs, u = 2^-53 (proof P7); float32
  arithmetic on float32-quantized inputs (each operation rounded to binary32) has the same bound
  with u = 2^-24. Negative
  reconstructed components (from cancellation in 1 - p - n + c) are counted, not hidden.
  F7: any error above the declared bound.

## 6. Encodings compared

| Encoding | Reals | Constraints | Lossless on Delta^3 |
|---|---|---|---|
| four masses (w_N, w_F, w_T, w_S) | 4 | 4 nonnegativity + 1 equality | yes |
| (p, n, c) | 3 | 4 linear inequalities | yes (H1) |
| categorical distribution over 4 labels | 4 | same as four masses | yes; identical object, only the bilattice reading of the labels differs |
| two binary channels (p, n) | 2 | box [0,1]^2 | no (H2, H3); exact iff delta = 0 |

## 7. Experiment protocol E1 (frozen before execution)

- Grid: all w in Delta^3 with entries k/D, for D in {12, 24, 60}, enumerated exactly.
- Per point: check H1 round trip, H2 interval membership, H3 identity and bound, delta = 0 count.
- Fiber check (independent of the interval formula): group grid points by (p, n) and compare the
  observed min/max c with [lo, hi] for every (p, n) whose endpoints lie on the grid.
- Random floats: 100000 Dirichlet(1,1,1,1) samples, `random.Random(seed)` with seeds 1, 2, 3;
  float64 and float32 (round-trip through `struct` 'f') round-trip error, negative-component count,
  |delta| quantiles.
- Stress: masses in {0, 1e-300, 5e-324, 1e-17, 1 - 1e-17} combinations normalized exactly in
  Fraction then converted to float.
- Outputs: metrics JSON, raw JSONL, environment, commands, exit codes, SHA256SUMS.

## 8. Tests and gates

- G1: all golden fixtures in `fixtures/sva01/golden.json` pass (values computed by hand).
- G2: every typed error code of §4 is triggered by at least one negative test.
- G3: H1, H3, H6 hold on every grid point of D = 24 in unit tests.
- G4: an independent checker (`checker_bits.py`, evidence-bit enumeration, no shared helpers with
  the oracle) agrees with the oracle on all grid points of D = 24.
- G5: mutation run: each of the predeclared mutants of the oracle is detected by the test suite.
- G6: E1 results recorded with SHA256SUMS; H7 bounds hold.

Missing evidence for any gate means HOLD.

## 9. Toolchain

Python 3.13 standard library only (`fractions`, `unittest`, `random`, `struct`, `math`, `json`,
`hashlib`). No installs, no Semantic compiler, no Rust in SVA-01.

## 10. Non-claims

No claim of novelty (four-valued probabilities: arXiv 2003.07408 and related work in
RELATED_WORK.md), of calibration, of learning, or of speed. No change to the Semantic quad.

## 11. Amendments

None.
