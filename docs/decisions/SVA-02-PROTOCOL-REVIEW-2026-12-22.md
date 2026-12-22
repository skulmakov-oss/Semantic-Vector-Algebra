# SVA-02 protocol and contract review record

Date: 2026-12-22. Reviewer: OWNER. Base reviewed: `b1dfae6` on `research/sva-02-contract`.
OWNER decision, verbatim: "Принимаю" (2026-12-22 04:40 UTC), given on the pre-gate-4 review
package of 2026-12-19 that this record transcribes. This record is protocol §7 gate 1 and closes the
review steps of gate 2. It does not open gate 4: implementation needs a separate explicit OWNER GO.

## Objects reviewed

| object | sha256 |
|---|---|
| `docs/spec/SVA-02-PROTOCOL.md` (as merged in `main` `4bfed09`) | ef6f1ef0e56ea465a8cf2b751149980d34bb6fab17fe371501c4299a9023b601 |
| `docs/spec/SVA-02-CONTRACT.md` at `b1dfae6` (with A1) | b006bf00abd87daa42a979b06ce68c452c9163dbd4c25fafb427251dc054e2ee |
| `proofs/SVA-02/PROOFS.md` | bee3f728c891345b54a1aac36b8d6e7d9e814a95163c0b239ab4e7793d68f6e6 |
| `fixtures/sva02/golden.json` | 2a26391e0dc42f709718c2c56dc9cc2ad7a01c9af6b653f97823c069f1d15ccc |
| `fixtures/sva02/dependence_witness.json` | 0c8da85873ce47e47eb75fd48a48a06b10a05932ee7947f18707a2886b0b8bf2 |
| `docs/decisions/SVA-ADR-002-binary-lift-api.md` before this record | 8643fdf2033e0b9e2e6f9d33fd90a664500ab0e04e19728708a0310fc079b24b |

The protocol file is part of merged SVA-01 and is not edited; its status line "PROTOCOL DRAFT for
OWNER review" stays as merged and this record supersedes it for gate 1. Acceptance and merge of
SVA-01 confirm SVA-01 only; they are not this review (OWNER, 2026-12-18).

## Decisions

1. Protocol: accepted.
2. Amendment A1 (contract §4 reference "§5 K9" -> "§6 K9"): editorial, accepted (no objection,
   OWNER 2026-12-18).
3. Contract at `b1dfae6`: accepted as frozen. Any change is a dated amendment in its §12.
4. ADR-002 items 1–7: accepted as proposed (one entry point with `IndependentPair`; `UNDETERMINED`
   without coupling; reuse = `couple_diagonal`, `declare_independent(a, a)` = redraw;
   optional `expect_a`/`expect_b` with `MARGINAL_MISMATCH`; `JointQuad3`/`lift3` for K6 only;
   Fréchet/LP range deferred to SVA-03; ADR-001 stays PROPOSED and is not accepted by this).
5. Highest-risk items are 2 and 3. Required tests at implementation:
   - Implicit independence, kjoin, X = (1/2, 0, 0, 1/2), Y = (0, 1/2, 1/2, 0): `lift2` on (X, Y),
     [X, Y], a pair of `Marginals` and `Marginals` raises `UNDETERMINED`; it never returns
     (0, 1/4, 1/4, 1/2). Same marginals, three couplings, three outputs: J_ind (0, 1/4, 1/4, 1/2),
     J_1 (0, 1/2, 0, 1/2), J_2 (0, 0, 1/2, 1/2).
   - Diagonal vs redraw, a = (1/2, 0, 1/2, 0): `couple_diagonal(a)` gives a for all four ops;
     `declare_independent(a, a)` gives (1/4, 0, 3/4, 0) for kjoin and tor and (3/4, 0, 1/4, 0) for
     kmeet and tand. Tests use a mixed a, because on basis states both couplings coincide.
6. Dependency audit of the independent checker (contract §8), adopted for gate-3 evidence:
   - A static: AST allowlist of imports {fractions}; no relative import; no `__import__`, `open`,
     `exec`, `eval`, `compile`, `globals`, `vars`, `getattr`, `__builtins__`, `importlib`; no dunder
     attribute access; no string literal with `golden`, `fixtures`, `.json` or `sva.`;
   - B runtime: fresh `python -I -B` subprocess with an import trap for `sva.*` other than the
     checker and a recording `open` that raises; any record fails;
   - C substitution: with a raising oracle module and a corrupted fixture the checker output on the
     reference inputs is byte-identical to the clean run;
   - controls: smuggling mutants of the checker are each flagged. B and C cover executed paths only;
     A covers the rest. The audit is a review aid, not a sandbox.

## Evidence at review time (outside the repository, throwaway scripts, stdlib only)
- Fixtures: 50/50 checks, two byte-identical runs at `b1dfae6`.
- Negative controls: 5/5 single-value corruptions, each caught by exactly the expected check.
- Counterexamples above recomputed from the bit rules.
- Audit design on toy modules only: clean checker passes A–C; six smuggling mutants flagged by A.

## Not decided here
- Gate 4 (implementation GO), push, PR, merge: OWNER.
- ADR-001: stays PROPOSED; not a gate-4 criterion.
