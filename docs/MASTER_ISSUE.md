# SVA-00 — Master research program

OWNER: skulmakov-oss. Initial status: PLANNED. The central question is whether an explicitly typed continuous extension of four-valued evidence states, algebra-preserving tensor lifts, coordinate transforms and learning can provide measurable computational or representational benefits. Four-valued probabilities and zeta transforms have prior mathematical foundations; novelty must be established by evidence, not asserted. No change to existing Semantic discrete quad.

# SVA research roadmap v0

All stages PLANNED. This is a separate private research program, not a change to the Semantic quad contract. Each stage requires a frozen mathematical contract, independent oracle and controls, falsification cases, reproducible evidence and OWNER review before advancing.

## SVA-01 — Weighted quadit
Question: what exactly do four weights represent?
Define the normalized probability simplex over N/F/T/S and its one-hot embedding. Distinguish a probability distribution over discrete evidence states, independent nonnormalized support scores and feature embeddings; specify units, admissibility and zero/invalid input behavior separately. Define evidence marginals p=w_T+w_S and n=w_F+w_S, joint mass w_S, and uncertainty of the distribution. Prove why marginals alone lose dependence: half N plus half S versus half F plus half T. Derive the feasible joint interval max(0,p+n-1)<=w_S<=min(p,n). Compare four masses, two marginals plus joint coordinate, ordinary categorical encoding and two binary channels. Test exact rational examples, vertices, edges, interior, invalid values and reconstruction. Exit: unambiguous type contracts and independent executable oracle; no claim that weights are calibrated probabilities by construction.

## SVA-02 — Vector and tensor algebra
Lift the five canonical operations (negation, knowledge join/meet, truth AND/OR) using a permutation matrix and operation-specific 4x4x4 indicator tensors. For independent inputs compute the pushforward of their product distribution; for dependent inputs accept an explicit joint table. Derive exact basis preservation, mass preservation, nonnegativity and algebraic properties where valid. Test exhaustive discrete cases, rational fixtures, randomized mixtures, dependent pairs, repeated operands and negation involution. Explain why independent-copy lift is not idempotent for arbitrary mixtures and why a reused variable is not an independent draw. Compare table enumeration, sparse tensor and direct closed forms. Exit: correct operations, dependence contract, counterexamples and reproducible parity.

## SVA-03 — Coordinate transforms and optimization
Study zeta/Mobius transforms for the knowledge and truth lattices. For join convolution on independent inputs derive Z(a join b)=Z(a) elementwise-multiplied by Z(b), with inverse and domain restrictions. Derive dual meet transform and verify exact orientation/order. Analyze numerical cancellation, precision, associativity, long reductions, storage and operation counts; compare dense tensor, sparse table, direct formulas and transformed kernels fairly. Test round trips, all 16 basis pairs, seeded rational/float cases, ill-conditioned corners and large chains. Exit: proof plus independent exact/float comparisons; no assumed speedup from diagonalization.

## SVA-04 — Differentiable logical operations
Derive Jacobians and vector-Jacobian products of tensor lifts and coordinate transforms. Specify simplex parameterization (e.g. softmax or explicit constrained optimization), loss, boundary behavior and derivative convention; no conflation of smooth expected operations with discrete execution. Compare analytical derivatives with finite differences and existing automatic differentiation when installed/approved. Test vertices, interior, near-zero masses, chain rule, gradient stability and dependent-input limitations. Establish whether gradients vanish or saturate under repeated join/meet. Exit: verified derivatives, explicit error bounds/tolerances and failure cases.

## SVA-05 — Trainable multidimensional states
Define separate 4xd feature tensors, weights and optional learned basis maps, explicit decoding and algebra-compatible transformations. Do not interpret arbitrary embeddings as probabilities. Formulate objectives, initialization, parameter budgets, data splits, loss and regularization; compare ordinary multi-output/categorical networks, two-channel plus dependence coordinate, and matched feature architectures. Synthetic tasks with missing/conflicting inputs, correlations and generalization; report fit, held-out quality, calibration when defined, seeds, stability and resource costs. Exit: reproducible learning or negative result; basis semantics and invariants checked, no claims of intrinsic meaning.

## SVA-06 — Vector semantic fields
Combine independently defined vector primitives with an isolated SFC-style field, not a mandatory dependency. Define local transfer, evidence coupling, dependence tracking, context, provenance, update schedule and convergence metric. Continuous simplex has infinite height: discrete 2n strict-update bound does not carry over. Independent probabilistic join can amplify repeated evidence and drive saturation; handle duplicates and correlation explicitly. Study synchronous/asynchronous schedules, fixed points, cycles, contraction/monotonicity where proven, tolerances and stopping rules. Compare exact small joint models, mean-field approximation and discrete/bitplane SFC controls. Exit: validated semantics, convergence or counterexamples, bounded experiments, no unsupported distributed determinism claim.

## SVA-07 — Formation of meaning atoms
Define operational equivalence relative to declared context, observations and intent/task. Explore stable vector configurations, compositional representations, invariance to equivalent inputs, hypergraph motifs and candidate tensor geometry (tesseracts optional). Contrast graph/embedding/symbolic baselines; test perturbations, context shifts, representation changes, spurious similarity and false equivalence. Separate mathematical stability from semantic interpretation. Exit: measurable criteria and reproducible examples/counterexamples; no consciousness or AGI claim, Andromeda integration proposal only.

## SVA-08 — Packed execution / TON618
Map accepted algebra to CPU scalar, vectorized and batched kernels; compare Python reference, optimized array implementation if available, Rust native and verified Semantic where exposed. Benchmark direct vs transformed operations and dense vs sparse fields with same precision, layout, task and tolerance. Measure actual arithmetic, memory traffic, temporary tensors, peak RSS, throughput, warm/cold timing, compile/verify/execute and numerical stability. Verify actual Semantic API exposure; do not imply that discrete packed quad stores continuous weights. Propose SIMD/GPU/TON618 mapping only after evidence, no production changes. Exit: reproducible qualification matrix and integration ADR proposal.

## Dependencies
01 -> 02 -> 03 -> 04 -> 05 -> 06 -> 07 -> 08. Research revisions require OWNER review; no automatic progression. SNP and SFC are conceptual peers, not mandatory runtime dependencies. No change to existing quad, VM, Harness or GodMode.


## Acceptance tracker
- [ ] SVA-01 weighted quadit, type domains and dependence
- [ ] SVA-02 vector/tensor operations and joint-input semantics
- [ ] SVA-03 coordinate transforms and numerical qualification
- [ ] SVA-04 verified differentiable operations
- [ ] SVA-05 trainable multidimensional states
- [ ] SVA-06 vector semantic fields and convergence
- [ ] SVA-07 operational meaning-atom hypotheses
- [ ] SVA-08 packed/accelerated execution and TON618 proposal
- [ ] OWNER final review and independent qualification

Read AGENTS.md, docs/METHODOLOGY.md, docs/spec/SVA-MODEL-v0.md and docs/RELATED_WORK.md. Each checkpoint delivers precise assumptions, independent reference, executable tests, proof obligations, counterexamples, exact source/toolchain identities, commands, raw metrics, seed/config, SHA256 manifest, limitations and draft PR. Missing evidence is HOLD. No implementation launch authorized by repository setup; OWNER assigns agent and starts each checkpoint. No publication, upstream changes, merge or issue closure without approval.
