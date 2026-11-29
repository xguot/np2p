# Open problems and roadmap

The primary objective is an exact deterministic polynomial-time algorithm
for unrestricted binary integer programming, equivalently proving P = NP.
Every restricted result is a tool only if its hypotheses can be removed or
its algorithm generalized with a polynomial worst-case bit bound.

## Primary problem: unrestricted BIP

Solve
    min {c^T x : A x <= b, x in {0,1}^n}
with a deterministic algorithm that is universally correct and uses a
number of bit operations polynomial in the complete binary input length.
The algorithm must handle the rank-one two-row SUBSET-SUM encoding with
arbitrary binary coefficients. Account for every oracle, iteration,
intermediate bit length, and witness reconstruction step.

## Geometric and combinatorial directions

- Find a constructive algorithm or complexity obstruction for general
  fixed-Delta Triangle Vertex Deletion. C8d, C8g, and C8i are refuted;
  C8h is open unconditionally and incompatible with UGC under the
  assumptions stated in geometric note 13.
- Derive a decomposition depending only on Delta, or refute one, for
  arbitrary numbers of core triangles. The known 3^q branching, Kober
  fixed-(D,q) reduction, private-triple-plus-pair solver, ring DP, matching
  reduction, and supplied bounded-interface algorithms retain extra
  hypotheses.
- Resolve C8e and C8f as defined in the geometric and combinatorial audits.
  Do not infer bounded transversal, treewidth, or LP exactness from Delta.
- For CG methods, seek an alternative computational representation or
  inference system with polynomial construction and query bit complexity.
  Pudlak rules out polynomial sequential CG proof length on its hard family;
  first-closure optimization is NP-hard. Any proposal must state clearly
  which barrier it avoids and why.

## Algebraic direction

Find a compressed exact representation for subset sums or general BIP with
polynomial representation size, evaluation, bit length, and decision cost.
The current generating-function and lattice identities are valuable, but
known modular aliasing and exponential state-space failures must be
addressed.

The order-decomposition route is closed. On the permutation-matrix family
`J_k`, every exact deterministic prefix summarisation needs `2^{Omega(k)}`
states in every order, every layered linear program needs `2^{Omega(k)}`
width, and every exact extension with `t` auxiliary bits and width `w` obeys
`t + log_2 w >= Omega(k)`. Since `J_k` is in `P` by assignment, the mechanism
cannot decide all of `P`. Do not reopen order-based dynamic programming,
layered cut-rank compilation, or bounded-auxiliary carry extensions as a
route to the unrestricted objective without a new hypothesis that avoids
these barriers.

- Sharpened and partially settled: the balanced-cut rank of `T_{J_k}` is
  `2^{Theta(k)}`. The universal upper bound is `C(2k,k) <= 4^k`; the
  row-major order attains `C(k,k/2)` for even `k`, and diagonal orders give
  the Catalan numbers. Exact ranks for `k = 3..11` are recorded in
  [the audit](algebraic/investigations/stage5-adversarial-audit.md). What
  remains is the exact every-order minimum, the smallest max-over-cuts rank
  over all orders. The evidence suggests the row-major order attains it, but
  no proof is known. The mechanism's cost keeps the same form,
  `2^{Omega((L/log L)^{1/3})}`.
- Use the `J_k` gate
  ([`jk_filter.py`](algebraic/experiments/jk_filter.py)) to reject
  order-based candidates early. Passing the gate is necessary, not
  sufficient: the family is easy by assignment.

- Use the `M_k` gate
  ([`mk_filter.py`](algebraic/experiments/mk_filter.py)) together with `J_k`.
  `M_k` is non-bipartite, so its degree LP is fractional and odd-set cuts are
  required; a candidate that clears `J_k` through total unimodularity fails
  `M_k`.
- Prove an every-order exponential cut rank for `M_k`, matching the `J_k`
  result. The proved bound is one cut and one order; the measurements cover
  five orders at `k <= 8`. The observed exponent constant ranges from about
  `1.35` (row-major) to `2` (random), against a proved `1/2`.
- Explain the gap between the proved `2^{floor(k/2)}` block bound and the exact
  ranks `10, 38, 126, 452, 1716, 6470, 24310, 92252` at the splitclique
  boundary cut.
- Decide whether some adaptive strategy with polynomial per-node work decides
  `J_k^-` in polynomial nodes. Four rules were measured and none helps;
  matching-aware propagation succeeds at the root, which suggests the escape
  is structural rather than order-theoretic.
- Characterise which polynomial-size Tseitin extensions have a projection
  decidable in polynomial time by structure rather than search. Theorem 5.1
  leaves polynomial extensions open; the projection is NP-hard in general.
- Find a lower-bound technique for exact algorithms that do not summarise
  prefixes. This is the only remaining shape a positive result can take
  inside the algebraic direction.

## Proof and verification requirements

For every proposed unrestricted method establish: (1) a precise
input/output problem; (2) universal correctness; (3) deterministic
polynomial operation count; (4) polynomial bounds on all intermediate bit
lengths; (5) explicit oracle and reconstruction costs; and (6) independent
finite checks used only to find bugs, never as a substitute for proof.
