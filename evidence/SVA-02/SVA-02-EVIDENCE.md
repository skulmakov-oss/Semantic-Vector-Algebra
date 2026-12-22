# SVA-02 evidence (implementation after OWNER GO on gate 4, 2026-12-22)

Code at `a7ae6ce582dbb51affecab02e40ec6f0539c1df0` (local branch `research/sva-02-contract`, not pushed). Contract frozen at `b1dfae6`;
review record `docs/decisions/SVA-02-PROTOCOL-REVIEW-2026-12-22.md`. Python 3.13 standard library,
CPU only, no installs.

| gate | evidence | result |
|---|---|---|
| G1 golden fixtures | `tests/sva02/test_golden.py` (tables, units, lift_ind, negation, De Morgan, commutativity, associativity, K7 laws, K7 named lifts, K8 witness) | pass |
| G2 error codes | `tests/sva02/test_errors.py`: SHAPE, MARGINAL_MISMATCH, UNDETERMINED, NEGATIVE, SUM, TYPE, ARITY, OP, DOMAIN, every `invalid` case | pass |
| G3 K1 K2 K3 K5 K6 on E2 sets | `tests/sva02/test_sweeps.py` full tier: 455² pairs × 4 ops, 54 264 couplings × 4, 35³ triples × 4, 2 080 cubes × 4 | pass |
| G4 checker / C1 / sparse | same sweeps: checker filter products on all 828 100 pair cases, bit enumeration on all 217 056 coupling cases; C1 and sparse tensor agree | pass |
| G5 mutants | `mutants.json`: 9/9 protocol mutants killed, 5/5 extra controls killed (fast tier, subsets of the E2 sets) | pass |
| G6 E2 | `e2_metrics.json`, two byte-identical runs, `exact_failures_total` = 0; raw sha256 in `e2_raw_sha256.txt` | pass |
| review decision 5 | `tests/sva02/test_review_required.py` (implicit independence, diagonal vs redraw, basis coincidence) | pass |
| review decision 6 | `tests/sva02/test_checker_audit.py`: checker passes static, runtime and substitution layers; 5 smuggling variants each flagged | pass |

Float controls (K9, measurement only, no threshold, no claim): over 30 000 random pairs × 4 ops,
max absolute error float64 ≤ 3.38e-16, float32 ≤ 1.75e-7, no negative component in either.
Raw file (13.6 MB) is kept outside the repository with its sha256 recorded here.
Not claimed: novelty, calibration, learning, speed, any float bound. ADR-001 stays PROPOSED.
