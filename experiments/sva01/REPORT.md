# SVA-01 — Weighted quadit: checkpoint report

Branch: `research/sva-01-weighted-quadit` (local), base `main` @ `3e85abc`.
Stage scope: SVA-01 only. SVA-02 not started.
Authorization basis: OWNER message of 2026-12-18 asking that research start on the issue in each
repository. This checkpoint treats it as authorization for SVA-01 only and asks OWNER to confirm.
Verdict: READY FOR OWNER / CURATOR REVIEW. Not qualified, not accepted.

## 1. Order of work

1. `f65008f` contract, proofs, golden fixtures, ADR-001, frozen before any code.
2. `9e0e15b` exact rational oracle, independent bit-table checker, 25 tests, 14 predeclared mutants.
3. `fbbdcd9` experiment E1 script (protocol from contract §7).
4. this commit: evidence receipts and report.

## 2. Results per hypothesis

| H | Class | Result | Evidence |
|---|---|---|---|
| H1 (w <-> (p,n,c) bijection; polytope = nonnegativity) | theorem + exhaustive | holds | P1; 0 round-trip failures on 455 / 2925 / 39711 grid points; 17^3 lattice test of the polytope |
| H2 (marginals lose c; fiber = [lo, hi]) | theorem + counterexample | holds | P2; A/B witness; 0 fiber endpoint mismatches on every grid |
| H3 (two-channel loss = delta (1,-1,-1,1); abs(delta) <= 1/4 only at A, B) | theorem + exhaustive | holds | P3; 0 identity failures; maximizers exactly A and B on all grids |
| H4 (two-channel exact only on delta = 0) | measurement | as stated | exact fraction 14.3% (D=12), 5.1% (D=24), 1.2% (D=60) |
| H5 (ignorance, conflict, entropy distinct) | counterexample | holds | P4; tests |
| H6 (embedding agrees with discrete quad) | theorem + test | holds | P5; tests |
| H7 (float round-trip error <= 5u + 4u^2) | measurement | holds | max 1.75u (float64), 1.72u (float32) over 3 x 100000 samples; stress max 5.9e-17 |

Gates: G1–G4 pass (25/25 tests), G5 pass (14/14 mutants killed), G6 pass (E1 run twice,
`metrics.json` and all raw files byte-identical).

## 3. What the findings mean

- Four masses and (p, n, c) are the same information. The joint coordinate c is the only thing a
  pair of marginals drops, and its feasible range over fixed (p, n) is
  [max(0, p + n - 1), min(p, n)], a Frechet-type bound for two bits.
- delta = c - p n = w_N w_S - w_F w_T is the covariance of the two evidence bits. Completing (p, n)
  by assuming independence is off by exactly delta in each component with alternating sign.
  The worst case is total variation 1/2, at "half N, half S" versus "half F, half T".
- On a uniform random point of Delta^3 the median abs(delta) is 0.055 and the mean total variation
  of the independent completion is about 0.13; only about 1.2% of samples have abs(delta) < 1e-3.
  Independence is a special case, not a safe default.
- A categorical distribution over four labels is literally the same state space (P6). Any
  difference between "four masses" and an ordinary categorical encoding can only come from the
  operations defined on top (SVA-02 onward), not from the representation.

## 4. Numerical findings (float controls)

- The bound of P7 holds everywhere; observed errors stay below 2u.
- Stress inputs exposed two effects that are not arithmetic errors of the pipeline:
  - 55 of 624 stress inputs reconstruct with a tiny negative mass. In every one of them the float
    input already sums to more than 1 (tiny masses below half an ulp of 1 cannot be represented
    next to a mass near 1), so the exact formula is negative too. The float pipeline created no
    negative on inputs whose float values sum exactly to 1.
  - 292 stress inputs lose a positive mass below about 1e-17 entirely (absolute error within the
    bound, relative error 100%) because p = w_T + w_S absorbs it before p - c is formed.
  Consequence for later stages: tiny masses near the vertices need either exact arithmetic or a
  storage form that keeps the four masses, not (p, n, c). Nothing was clipped or renormalized.

## 5. Related work check (primary source)

Klein, Majer, Rafiee Rad, "Probabilities with Gaps and Gluts" (arXiv 2003.07408v1, 2020), read
from the paper: their four-valued probability (b, d, u, c) per formula with b + d + u + c = 1 and
their Theorem 2 translation from (p(phi), p(not phi), p(phi and not phi)) are, for one proposition,
the same bijection as H1 (with b = w_T, d = w_F, u = w_N, c = w_S). H1 is therefore known and is not
claimed as new. The same paper notes that Dunn's (2010) truth-functional conjunction formulas
amount to an independence assumption; this is directly relevant to the SVA-02 independent-copy
lift. The other two leads in RELATED_WORK.md were not reviewed in this checkpoint.

## 6. Limitations

- Oracle, checker and tests were written by the same implementation agent. The checker shares no
  code with the oracle and uses a different formulation (2 x 2 bit table), but independence is
  conditional. Independent review by the curator is still required by AGENTS.md.
- Entropy is float64 only; it is checked against exactly known values (0, 1, 2 bits), not proven.
- Grids cover rational points with D <= 60; claims about all of Delta^3 rest on the proofs.
- `FeatureTensor` is declared and type-checked only; it has no decoder or operations in SVA-01.
- No Semantic compiler, Rust or benchmark was used; no speed or learning claim is made.

## 7. Decisions needed from OWNER

1. Confirm that the 2026-12-18 message is the GO for SVA-01 (this checkpoint).
2. Accept, revise or reject SVA-ADR-001 (type domains; four masses as storage, (p, n, c) for
   analysis).
3. Publication: push this branch, open a draft PR, and post a summary on issue #1.
4. SVA-02 (tensor lifts and joint-input semantics) needs a separate GO.

## 8. Reproduce

```
python3 -I tests/sva01/run_tests.py -v
python3 -I tests/sva01/mutants.py evidence/SVA-01/mutants.json
python3 -I experiments/sva01/run_e1.py OUT_DIR
```

Python 3.13 standard library only. Receipts in `evidence/SVA-01/`; raw E1 outputs are kept outside
the repository (`*.gz` is ignored) and listed with SHA256 in `evidence/SVA-01/e1_raw_sha256.txt`.

## Erratum (2026-12-18, QUAL-01)

The sentence in §4 "The float pipeline created no negative on inputs whose float values sum
exactly to 1" holds for the 624 E1 stress inputs only. The independent boundary sweep found
negative components down to −2.5 u on inputs with an exactly unit float sum, all within the P7
bound. H7 is unaffected. Details and reproducer: `experiments/sva01/qualification/QUALIFICATION.md`.
