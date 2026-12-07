# SVA engineering rules

OWNER: skulmakov-oss. Independent curator: ChatGPT. Implementation agent: assigned by OWNER.

- Start only after OWNER authorization. Dedicated research branch; small reviewable commits and draft PR. No implementation directly to main, merge, issue closure, publishing, license/access changes without approval.
- Read README, ROADMAP, METHODOLOGY, SVA-MODEL-v0, RELATED_WORK and master issue. Freeze type/domain contract, independent oracle, hypotheses and failure criteria before code.
- Keep normalized distributions, unnormalized scores, discrete quad and embeddings separate. No implicit normalization, dependency assumption or conversion. Do not silently collapse N/S or infer confidence from T/F. Explicit joint input for correlated operations; repeated evidence is not independent by default.
- Prove properties with assumptions, verify exact basis parity and independent tests, include negative cases and numerical error analysis. Do not claim continuous fixed-point convergence from finite discrete rank, novelty from known zeta transform, or training from a fixed algebra.
- Compare equivalent conventional representations, algorithms, and optimized baselines; separate numerical, model, language, and hardware effects. No cherry-picking.
- Respect upstream Semantic rules (including graph/RAG retrieval), verify pinned source and compiler identities if used; no modifications to production, GodMode, SNP, SFC, TON618, Andromeda, sealed evidence or shared caches/RAG. No unverified SemCode.
- CPU first, synthetic fixtures, no parallel heavy builds or extra agents. D scratch and >=100 GiB reserve; no installations/reindexing or large benchmark without approval. Do not disrupt ongoing qualification.
- Evidence: reproducible commands, exact source/compiler identities, raw outputs, seeds, precision, tolerances, failure cases, machine-readable metrics and SHA256 receipts. Missing evidence means HOLD. No personal data or secrets. Stop at checkpoint for OWNER GO.
