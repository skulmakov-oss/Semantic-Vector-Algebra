# SVA mathematical model v0 — proposed contract

This is an initial mathematical specification, not an implemented feature of Semantic or an accepted architecture.

## 1. Three distinct domains
Discrete quad Q={N,F,T,S} with evidence bits (p,n): N=(0,0), F=(0,1), T=(1,0), S=(1,1). Knowledge order is coordinatewise increasing; truth order increases p and decreases n.

A normalized weighted state w=(w_N,w_F,w_T,w_S) belongs to Delta^3 iff each mass is finite and nonnegative and sum=1. It describes a distribution over evidence states, not truth probability of a proposition without further semantics. Its four one-hot vertices embed Q. No normalization of invalid/zero weights by default; any normalization is an explicit separate conversion.

An unnormalized score vector in R^4 (or declared positive cone) has different semantics and must not silently be treated as a distribution. A feature tensor H in R^(4xd) is yet another type; row meaning, dimension, decoder and admissible operations must be specified. No implicit conversions to quad/bool or across these domains.

## 2. Marginals and dependence
p=w_T+w_S; n=w_F+w_S; c=w_S. Reconstruction in N,F,T,S order: (1-p-n+c,n-c,p-c,c), valid iff p,n in [0,1] and max(0,p+n-1)<=c<=min(p,n). Four normalized masses have three degrees of freedom. A pair of marginals is insufficient unless dependence is constrained. Under independent evidence bits c=p*n, which is not assumed in general.
Example A=(1/2,0,0,1/2), B=(0,1/2,1/2,0) have p=n=1/2 but conflict mass 1/2 vs 0. Logical N mass and Shannon entropy of the distribution are distinct. A deterministic S vertex is not uncertain as a distribution, yet encodes contradictory evidence.

## 3. Canonical operations
Knowledge join: (p OR p', n OR n'); meet: (p AND p', n AND n'). Truth AND: (p AND p', n OR n'); truth OR: (p OR p', n AND n'). Negation swaps channels. These are abstract operations, not a claim about native operator spelling.
Negation on w swaps F,T and leaves N,S unchanged; linear permutation.
For operation g:QxQ->Q, C[k,i,j]=1 iff g(i,j)=k. If a,b are independent draws, r[k]=sum_ij C[k,i,j] a[i]b[j]. For a joint J use r[k]=sum_ij C[k,i,j] J[i,j], checking joint marginals and total mass. Reused variables require appropriate coupling; do not multiply marginals by default. All one-hot operations agree with g. Nonnegative mass and total mass preserved for valid probability inputs.
Independence-lift join is associative for independent draws and commutative; not generally idempotent. For a=(1/2,0,1/2,0), independent-copy join yields (1/4,0,3/4,0); a perfectly coupled self-join yields a. Repeated evidence needs provenance/deduplication or an explicit dependency model.

## 4. Zeta coordinates
In N,F,T,S order, lower zeta Z(w)=(w_N,w_N+w_F,w_N+w_T,sum(w)).
Inverse for z=(z0,z1,z2,z3): (z0,z1-z0,z2-z0,z3-z1-z2+z0).
For any x in Q, join(i,j)<=k x iff i<=k x AND j<=k x. Hence Z(join(a,b))[x]=Z(a)[x] Z(b)[x] for the independent product model; not general joint distributions. Identity follows from finite sums. A dual upper transform diagonalizes meet. Domain, floating error, order and repeated-copy caveats must be tested. Transform does not guarantee a faster kernel; compare cost including conversion.
Proof obligations: exact basis parity, valid image/inverse, tensor vs transform agreement, dependence counterexample, long-chain numerical stability.

## 5. Differentiability and fields
For fixed C, derivative wrt a[l] is sum_j C[k,l,j] b[j] (and analogous wrt b); constraints and parameterization require chain rule. No gradient through discrete choice is implied. Derivatives at constrained boundaries require declared convention. Feature tensors need a separate operation/decoder contract.
For a field with n cells, normalized state array has shape n x 4; feature array n x 4 x d. Both are conceptual types. Define topology, joint dependencies, transfer and update rules before discussing convergence; continuous domains are not finite-height lattices. Do not transfer the discrete SFC rank bound to continuous evolution. Keep discrete Semantic quad as the reference, without modifying it.
