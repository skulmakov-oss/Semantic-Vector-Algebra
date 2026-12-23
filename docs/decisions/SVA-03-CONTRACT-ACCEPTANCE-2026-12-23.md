# SVA-03 contract acceptance record

Date: 2026-12-23. Reviewer: OWNER. Object: commit `da5f105` on `research/sva-03-transforms`.
OWNER decision, verbatim: "Да, принять и слить" (2026-12-23 05:38 UTC), answering the option "accept the
SVA-03 contract, push, merge its PR, then implement".

| object | sha256 |
|---|---|
| `docs/spec/SVA-03-CONTRACT.md` | 469f93c211acf200fd7edfd9ed651b0d92ab537c082d32c62ea9bdaf95c281ab |
| `proofs/SVA-03/PROOFS.md` | 82f7d7cc5aa4a9e6f1dc0943f346877da52b6b125309ad45b89f94de874018a4 |
| `fixtures/sva03/golden.json` | dc69be45a77bb71f2080b22261251a195337c86abf5c69178c713c698bf6acb1 |
| `docs/decisions/SVA-ADR-003-transform-api.md` before this record | c8b08ec3ecf70063927aa6ce1268b39f25208a5deacd9ff0b7d8108db073dcf0 |

Decisions:
1. SVA-03 contract accepted as frozen; later changes only as dated amendments in its §12.
2. ADR-003 accepted as proposed (items 1–6). ADR-001 stays PROPOSED.
3. Gate G0 passed: implementation (oracle, checker, tests, E3) may start, CPU only, standard library,
   no installs. Push, PR and merge of the implementation remain OWNER decisions.

Evidence at acceptance (outside the repository, throwaway, stdlib only): fixtures checked by a
second method, 58/58, two identical runs; 6/6 single-value corruptions caught.
