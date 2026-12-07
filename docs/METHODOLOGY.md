# SVA research methodology

## Evidence classes
Theorem with stated assumptions; executable property test; empirical measurement; hypothesis; unresolved. Never conflate them. Record prior art and actual differentiator before novelty claims.

## Baselines
Discrete quad and independent two-bit oracle; ordinary categorical distribution; two marginals plus explicit joint parameter; full joint table for dependent inputs; direct table, sparse tensor, closed forms and zeta/Mobius transforms; matched classical differentiable models. Compare same input, precision, algorithm and constraints for implementation claims; compare different model classes separately with parameter/compute budgets.

## Numerical qualification
Exact rational oracle first; float32/float64 or fixed point only with explicit format, rounding and tolerances. Test all vertices/16 pairs, simplex edges/interior, invalid/nonfinite values, zero mass, correlated and repeated inputs, cancellation, long reductions, underflow/overflow, inverse validity and gradient finite differences. Record absolute/relative errors, mass drift, negative components, mismatch counts and tolerances. No clipping or renormalization to hide error; explicit repair policy if needed.

## Experiments
Freeze protocol, fixtures, seeds, train/validation/test and metrics before execution. Include property, mutation, counterexample and independent differential tests. Record source/tree, compiler and artifact hashes, toolchain, dependency versions, CPU/OS, commands and exits, raw logs and SHA256SUMS. Report failed and ignored cases. Training must report loss, parameter budgets, multiple seeds, held-out quality and calibration only where meaningful.

## Performance
Separate conversion, compilation, verification, startup and warm execution. Matched optimized and reference controls, multiple runs with median/spread on idle CPU, memory incl weights, indices and temporaries. Logical Steps are not physical work. A 2-bit discrete quad is not a continuous vector. No acceleration or GPU claim without actual evidence.

## Governance
CPU-first bounded research, D reserve >=100 GiB, one heavy build at a time. No new dependencies or upstream modifications without approval. Preserve prior receipts. Every stage has acceptance and falsification criteria, independent review and OWNER GO. Negative results legitimate.
