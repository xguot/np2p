# Independent claim audit

This audit distinguishes theorem-level statements from finite verification
and from hypotheses. The imported archive is research material, not evidence
that P = NP.

## Proved mathematical statements

- For a binary matrix `A`, the vector product
  `product_i (1 + y^(A_i))` has coefficient at `y^b` equal to the number of
  **common assignments** with `Ax=b`. Inequalities have a corresponding
  bounded-slack product. The argument also works with signed integer
  coefficients and Laurent exponents.
- The mixed-radix construction is injective on the stated bounded box because
  each row-difference digit satisfies `|d_j| <= D_j`, while the radix is
  `2D_j+1`. The scalar exponent bit length is polynomial in the input size;
  the numeric degree and support can still be exponential.
- At a fixed prefix stage, equal exact vector sums give identical feasible
  completions because the undecided suffix is the same. The carry recurrence
  is sound when item identity is retained. A carry-only graph can be
  unsound because it can use incompatible per-column item choices.
- For nonnegative items and fixed target `t`, two distinct reachable sums in
  `[0,t]` can be separated by a one-item suffix. This proves a lower bound
  only for state policies required to work uniformly over suffixes (and the
  stated target model); it does not lower-bound arbitrary algorithms on one
  fixed instance.
- The paired-tag construction has distinct subset sums, by its high-bit tags.
  Its state-count consequences apply to the stated prefix DP models, not to
  every algorithm.
- The exact DFT identity sums coefficients in a residue class. The examples
  in `verify_generating_function.py` are computed in floating point, but the
  modular alias identity itself is exact. A small modulus is a relaxation.
- The finite-field Fermat indicator counts common assignments modulo `p`.
  If `p` exceeds every residual magnitude and `2^n`, the resulting count
  distinguishes zero from positive **after the count has been computed**;
  the direct sum still has `2^n` terms.
- The signed Subset Sum sign split is an exact polynomial-time equivalence.
  Sorting and one-element two-pointer scans do not solve unrestricted
  Subset Sum; scanning all subset sums is meet-in-the-middle.
- The [affine-coset formulation](investigations/coset-gap.md) converts
  inequalities to binary equalities with polynomially many slack bits and
  proves an exact `1/2` versus `3/2` infinity-distance gap. It also embeds
  the resulting integer kernel into an SVP-infinity lattice with minimum
  norm one exactly on feasible BIP instances and minimum norm at least two
  otherwise. A sub-two approximation on that structured family would solve
  BIP. This is a reduction, not an approximation or BIP algorithm.
- The [Stage 4 synthesis](investigations/stage4-certified-layered-synthesis.md)
  proves the exact cut-rank width characterization for layered linear
  programs over `F_2`, a total deterministic BIP compiler with bit cost
  `poly(L,W)`, the Boolean-ideal trace, and the graded optimization DAG.
  It also proves an every-order identity-minor barrier of order
  `2^{floor(k/16)}` for the permutation-matrix family at input length
  `Theta(k^3 log k)`. This refutes the no-auxiliary layered-linear mechanism
  as a polynomial-time BIP algorithm; the instance is easy and the result is
  not a `P != NP` claim.
- The [Stage 5 adversarial audit](investigations/stage5-adversarial-audit.md)
  confirms all four Stage 5 theorems and corrects two presentation defects:
  the distinctness justification in Lemma 2.2 and Remark 4.2 (a
  trailing-auxiliary slice is not constant; the counterexample has values
  `1,1,0,0`). It proves the balanced-cut rank is `2^{Theta(k)}` with universal
  upper bound `C(2k,k) <= 4^k` and exact row-major formula `C(k,k/2)` for even
  `k`. Exact ranks extend to `k = 11`: row-major `5, 6, 19, 20, 69, 70, 251,
  252, 923`, diagonal the Catalan numbers. The Stage 5 verifier's width check
  is tautological and its rank regression is self-referential; the audit
  replaces both with independent Gaussian elimination and a local exhaustive
  check. No Stage 5 numerical value is wrong.
- The [Stage 6 note](investigations/stage6-blossom-gate.md) proves that the
  non-bipartite matching family `M_k` on `K_{2k}` has a compact carry-free
  encoding, polynomial-time decidability, cut rank at least `2^{floor(k/2)}`
  at one proved cut (and `2^{Theta(k)}` by measurement on five orders), and a
  fractional degree LP with an odd-set violation and integrality gap exactly
  one. The every-order exponential rank for `M_k` is *conjectural*; only the
  `J_k` every-order bound is proved. The adaptive-branching probe on `J_k` is
  *empirical*: node counts for four rules at `k <= 8`. Neither result is a
  `P = NP` or `P != NP` claim.
- The [Stage 5 note](investigations/stage5-order-decomposition-limits.md)
  improves the exponent constant to `1/12`, proves that every exact
  deterministic prefix summarisation needs `2^{Omega(k)}` states on the same
  family in every order regardless of how states are represented, and proves
  the auxiliary tradeoff `t + log_2 w >= Omega(k)` for exact existential
  extensions with `t` auxiliary bits and layered width `w`. It follows that
  the mechanism's polynomial-time domain is a strict subset of `P`, because
  the separating family is solved by minimum-cost assignment. The
  measurements `5, 6, 19, 20` at `k = 3,4,5,6` show the proved bound is loose
  there; they do not establish the true growth rate.

## Conditional, randomized, and number-theoretic claims

- Under Dirichlet GRH, Bach's least-quadratic-nonresidue bound supports the
  deterministic scan for an irreducible quadratic over an odd prime field.
  With `L=ceil(log2 p)`, the stated `O(L^5)` schoolbook bit bound is
  conservative. This is a finite-field construction, not a BIP algorithm.
- The imported RH/GRH note limits the formalized statement to zeta and
  Dirichlet L-functions. It correctly leaves the general-degree
  Adleman–Lenstra hypothesis unresolved; the wider effective-Chebotarev
  input has not been reduced here to Dirichlet GRH.
- GRH prime-count statements give existence and can support expected-time
  Las Vegas sampling. Exhaustive search up to a numeric polynomial in a
  modulus may be exponential in the modulus bit length.
- Valiant–Vazirani isolation is a randomized reduction, not a deterministic
  worst-case BIP solver.
- Coster et al.'s `0.9408` low-density figure is an “almost all” result
  conditional on access to shortest nonzero lattice vectors. It is not a
  universal deterministic LLL guarantee. The imported LLL rates are finite
  measurements on planted instances.

## Empirical or heuristic evidence only

- Local-search success rates, branch-and-bound node counts, LLL output norms,
  Babai CVP success, finite sphere-decoder node counts, phase plots, hash
  divergence frequencies, and birthday-collision estimates describe the
  tested inputs and implementation. None proves a worst-case complexity
  bound.
- `verify_lattice_separation.py` and `verify_cvp_frontier.py` use a floating
  LLL routine. The direct-CVP kernel basis uses a fixed penalty `10^8`; it is
  not a certified basis algorithm for arbitrary binary coefficients.
- `verify_cvp_gap.py` uses floating Gram–Schmidt arithmetic, and its sphere
  search does not subtract the target component orthogonal to the kernel
  span. Its node counts are not counts for a certified exact CVP search.
- The `verify_phase_transition.py` finite grid cannot identify a complexity
  phase boundary. A small measured state set or observed LLL success is not
  evidence that the associated method is polynomial on an input class.
- The checked paired-tag orderings establish the construction's prefix sum
  counts, not a lower bound against all instance-adaptive algorithms. The
  exact proof is the construction argument in `theory.org`.
- `verify_rank.py` checks a finite identity submatrix. The identity pattern
  follows from its construction for the stated dimensions, but it does not
  prove a lower bound on the running time of unrestricted BIP algorithms.
- `verify_degree.py` checks finite differences for one symmetric rational
  function. It demonstrates full multilinear degree for that function, not
  a general coefficient-extraction lower bound.

## Autonomous session audit: moment and residue barriers

The independent review is recorded in
[moment-and-residue-barriers.md](investigations/moment-and-residue-barriers.md).
The fixed-modulus proof is valid only for a finite global modulus set; the
earlier session wording about arbitrary index sets/infinite moduli was too
broad. This is not a cosmetic condition: if the modulus set is infinite, take
all primes, and agreeing modulo every prime forces equal integers, because a
nonzero integer has finitely many prime divisors. An infinite fixed-modulus
view is injective, so the barrier is a statement about finite modulus sets
only.

Equal-bit-length witnesses now rule out encoding-length leakage in
that restricted model. The Prouhet pair contains `2^k` items, not
`2^(k+1)`; the latter is the ambient value interval length. The corrected
barrier is incomplete at degree `k <= floor(log2 n)` for every item count
`n`, after zero padding.

The ideal-pair structure, Newton signs, and explicit witnesses for sizes
2–6 are proved and checked with exact arithmetic. Cited PTE literature reports
ideal integer solutions for sizes `n <= 10` and `n = 12`, and for no other
size (Coppersmith–Mossinghoff–Scheinerman–VanderKam, Math. Comp. 93 (2024),
arXiv:2304.11254); a proved common-translation argument turns any nontrivial
ideal pair into an equal-bit-length Subset Sum separation witness, extending
the externally supported barrier through those sizes. Size 11 is open at
degree 10. The original
`verify_ideal_pte_barrier.py` failed because its polynomial coefficient
recurrence/indexing was wrong and its size-4 sign was wrong; the session
fixed those issues, and an independent consolidated verifier passes. The
reported size-7 scan through `[0,40]` was rerun in this audit and reproduced
exactly (62,891,499 signatures, no collision), so it is a checked negative
result for that box; it remains a finite check, not a general bound.

Every shared witness is classical, not novel. The size-6 pair
`{0,3,5,11,13,16}/{1,1,8,8,15,15}` is the worked example in Caley
(arXiv:1011.1262), and a second pair from the same scan,
`{0,5,6,16,17,22}/{1,2,10,12,20,21}`, is Tarry's 1912 solution. The session's
"new here" label is withdrawn. The application of ideal pairs as
indistinguishability witnesses for Subset Sum was not located in the
literature, but Coppersmith et al. state the equivalent algebraic criterion
`(x-1)^(m+1) | sum_i (x^(a_i) - x^(b_i))`, so it is plausibly folklore and no
novelty is claimed.

In the Cartesian-composition note, equality through
`min(k,l)` is proved, but a universal “never higher” or “cannot produce an
ideal pair” conclusion is not: the exact next-moment statement is proved for
unequal-size ideal inputs only. A signed cross-product composition does
provably add moment orders, but its output size grows as twice the product of
the input sizes.

The exact-moment vector through degree `n` determines the multiset, but its
storage is `O(n log n+n^2 B)` bits for `B`-bit coefficients, not generally
the same order as the `O(nB)`-bit input. This is a representation statement,
not a polynomial-time Subset Sum algorithm. No session result establishes
P=NP or an unrestricted BIP algorithm.

## Claims narrowed in the migrated copy

- The old phrase “CVP is inapproximable within polynomial factors” was too
  broad. A primary quantitative hardness result proves NP-hardness to
  approximate Euclidean CVP within `n^(c/log log n)` for a constant `c>0`;
  that is not a proof of hardness for every polynomial approximation factor.
  Exact CVP is NP-hard, but the complexity of a particular approximation
  guarantee must be stated precisely.
- The claimed universal `Omega(2^(n/2))` sphere-decoding lower bound is not
  established by the finite runs. It is now described as experimental
  behavior only.
- The “exponentially shrinking spectral gap” line for Ising/adiabatic
  approaches has no proof or supporting experiment in this archive. It is
  retained as a motivation to investigate, not as an established general
  theorem.
- The phrase “no adaptive ordering can reduce the state count” is scoped to
  the paired-tag prefix-state model; it does not rule out non-DP algorithms.
- The “three-frontier phase transition” is a hypothesis/measurement, not a
  theorem that an exponential hard core has been identified.
- The Stage 4 compiler is universally correct with `poly(L,W)` bit cost, but
  `W` is superpolynomial on the permutation-matrix family. Do not cite the
  parameterized bound as a polynomial-time BIP algorithm or as evidence for
  `P = NP`.
- The Stage 5 measurements are exact ranks at one cut of one family. They
  confirm the counting code and the shape of the construction. They are not
  evidence for or against `P = NP`, and they do not establish how the cut rank
  grows with `k`.

## Boolean-ideal and circuit certificates

The current cross-session review is in
[boolean-ideal-baseline.md](investigations/boolean-ideal-baseline.md). The
Boolean quotient characterization, exact one-variable and simultaneous
normalizers, and gate-variable simulation are proved, with exponential general
construction bounds. `CUBE-ZERO` is coNP-complete. Candidate-side local traces
are exact for named Farkas, bounded-treewidth, guarded modular-equality, and
one-sided carry cases; they do not provide unrestricted completeness.

The review corrects three overstatements from session reports: mere
per-instance polynomial-size normalizers do not imply the stated uniform
complexity collapses; a division-gate rational inverse is not a division-free
ideal certificate; and base-8 carry vanishing does not transfer a Polynomial
Calculus degree lower bound without an explicit reduction. The `5c29e11`
trace verifier's missing-premise arity hole was fixed and regression-tested.
The separate overlap recursion is exact under its partition assumptions, but
its archived certificate verifier and witness budget have defects, so that
implementation is not promoted.

## Primary references retained or checked

- [Coster et al., Improved Low-Density Subset Sum Algorithms](https://www-users.cse.umn.edu/~odlyzko/doc/arch/better.low.density.pdf).
- [Dinur et al., Approximating CVP to Within Almost-Polynomial Factors is NP-Hard](https://doi.org/10.1007/S00493-003-0019-Y).
- [Adleman–Lenstra, Finding Irreducible Polynomials over Finite Fields](https://pub.math.leidenuniv.nl/~lenstrahw/PUBLICATIONS/1986a/art.pdf).
- [Waterloo's checks of the RH and Dirichlet-GRH Lean developments](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/).
