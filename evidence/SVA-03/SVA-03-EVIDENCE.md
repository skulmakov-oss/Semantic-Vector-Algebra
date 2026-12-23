# SVA-03 evidence (implementation after OWNER acceptance of the contract, gate G0, 2026-12-23)

Code at `be134b09142f919ae7c66f1657afadc8c56ca672` (local branch `research/sva-03-transforms` over `main` 5f63b86, not pushed).
Contract `docs/spec/SVA-03-CONTRACT.md` (accepted, merged in #4). Python 3.13 standard library, CPU
only, no installs.

| gate | evidence | result |
|---|---|---|
| G1 golden fixtures, oracle and checker | `tests/sva03/test_golden.py` | pass |
| G2 error codes (KIND, SUM, NEGATIVE, ARITY, TYPE, DOMAIN, OP, UNDETERMINED) | `tests/sva03/test_errors.py` | pass |
| G3 T1 T2 T4 T5 T6 on E3 exact sets; T3 T7 witnesses; T9 counts | `test_properties.py`, `test_witnesses_counts.py` | pass |
| G4 checker and SVA-02 parity | 828 100 pair-op cases: transform path = SVA-02 oracle = SVA-02 checker = C1 = transform checker; 1 820 round trips; 1 372 domain vectors | 0 mismatches |
| G5 mutants | `mutants.json`: 12/12 contract mutants, 5/5 extra controls killed (fast tier, subsets of E3 sets) | pass |
| G6 E3 | `e3_metrics.json`, two byte-identical runs, `exact_failures_total` = 0 | pass |
| checker audit | `test_checker_audit.py`: static, runtime, substitution layers pass; 5 smuggling variants flagged | pass |

Float measurements (no threshold, no claim; contract T8, section 9):
- Random chains, n = 2..256, float64: max absolute error ≤ 2.9e-15 on both the transform and the
  table path; float32 ≤ 1.7e-6. No negative component on chains. In float32 the smallest mass of
  long chains often underflows to 0 (relative error 1.0) on both paths.
- Corner family w_ε = (1 − 3ε, ε, ε, ε): the transform path loses the small masses through
  cancellation, as T8 predicts. float64 relative error of the smallest mass in the kjoin transform
  path is 1.6e-14 at ε = 1e-3, 2.2e-5 at ε = 1e-12 and 8.0e-4 at ε = 1e-15, against ≤ 2.2e-16 on
  the table path. In float32 the `t_up` round trip and the tand transform path return negative
  masses for ε ≤ 1e-8; nothing is clipped.
- Timing (`e3_timing_run-*.json`, float64 pure Python, measurement only): binary op about equal
  on both paths; chains n = 16 and 256 faster through transforms in this setting. Not a hardware
  or general speed claim.

Raw float file: committed in review R2 as `e3_float_chains.jsonl.gz` (198 148 bytes, run-a copy, byte-identical to
run-b; sha256 of both runs in `e3_runs_sha256.txt`). Provenance in `e3_raw_provenance.md`; check with
`python3 -I -B experiments/sva03/verify_e3_raw.py` (hash, strict schema, recomputation, refusal when missing).

Earlier history: at b074b51 the file was left out of git by the `*.gz` rule while `SHA256SUMS` listed it;
correction R1 (0cc41e5) removed that entry; review R2 commits the file itself.

Review R2 receipts (`review-R2/`, exact tree 75232503dbbcde3d3cb51560df9a8d76789f2b30): full suite 31/31,
mutants 17/17 (12/12 contract), raw verifier OK, negative checks 81/81 on two runs that are equal apart from
temporary paths (sections A-E: the 61 cases of the external review package, unchanged; section F: 20 raw-file cases).

Not claimed: novelty, a float error bound, a speedup. ADR-001 stays PROPOSED.
