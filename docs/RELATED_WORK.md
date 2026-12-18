# Related-work investigation register

Preliminary leads from project discussion; not a verified literature review. Verify titles, authors, links, versions and claims from primary sources before relying on them. Record actual assumptions, definitions, results, limitations and differentiators; do not claim novelty solely from using Semantic.

Candidate primary-source leads:
- Probabilities with Gaps and Gluts: https://arxiv.org/abs/2003.07408
- Describing and quantifying contradiction between pieces of evidence: https://proceedings.mlr.press/v215/bilkova23a.html
- Two-layered logics for probabilities and belief functions over Belnap-Dunn logic: https://arxiv.org/abs/2402.12953

Investigate finite bilattices, probability on Belnap-Dunn states, belief functions and evidence fusion, joint distributions/couplings, zeta and Mobius transforms on posets, semilattice convolution, differentiable logic, probabilistic circuits, tensor algebra, constrained learning, graphical models, mean-field approximations and fixed-point dynamical systems. Compare exact definitions; do not equate belief mass with probability over Q without justification.

## Verified in SVA-01 (2026-12-18)
- arXiv 2003.07408v1, Klein, Majer, Rafiee Rad, "Probabilities with Gaps and Gluts" (2020), read from the primary source. Four-valued probability (b, d, u, c) with sum 1 per formula; Theorem 2 gives a bijection with (p(phi), p(not phi), p(phi and not phi)). For one proposition this is the SVA-01 bijection between Delta^3 and (p, n, c) (b = w_T, d = w_F, u = w_N, c = w_S), so SVA-01 H1 is prior art. The paper also shows that Dunn (2010) truth-functional conjunction implies probabilistic independence, relevant to the SVA-02 independent-copy lift. See experiments/sva01/REPORT.md section 5.
