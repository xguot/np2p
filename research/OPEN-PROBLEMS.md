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

- **The decisive question for the fixed-Delta programme.** Does any NP-hard
  problem admit a polynomial-size integer-programming formulation with bounded
  maximum absolute subdeterminant? A yes refutes the Shevchenko conjecture and
  proves `P = NP`; a no shows bounded `Delta` is a tractability boundary that
  provably excludes NP-hardness. Nothing in between bears on the primary
  objective. Settled for the repository's two hardness families, both of which
  have unbounded `Delta`: the two-row SUBSET-SUM encoding
  (`Delta = max_i a_i`) and vertex cover
  (`Delta >= 2^{floor(n/3)}`). See
  [geometric note 18](geometric/notes/18-bounded-delta-cannot-capture-np-hardness.md).
  Do not attempt to prove the Shevchenko conjecture as a route to `P = NP`;
  by the dichotomy above that route is closed unless the harder bounded-Delta
  formulation question is answered first.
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
  For C8f, [the C8f note](combinatorial/investigations/c8f-special-odd-cycles-and-tu.md)
  proves that it is an *equivalence* rather than an implication: TU implies
  odd-hole-freeness because odd cycles have determinant two, so all content is
  in "no special odd cycle implies TU". It also pins "special odd cycle" to the
  odd-hole condition, where witness vertices need not be distinct, and records
  an exhaustive check through n = 6 that finds no counterexample. C8f remains
  open at n >= 7.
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

### Boolean-ideal proof construction and Stage 5 non-order-based reductions

The Boolean quotient and local trace rules are exact, and Stage 4 proved that
`IdealProofTrace` over `F_2` with Tseitin extension gates already p-simulates
Extended Frege while unifying symbolic elimination, compositional state DAGs
(CCED), Certified Split-and-Reduce, and local `F_2` symbolic extraction in
`stage4_cced_certifier`. See
[consolidated Boolean-ideal audit](algebraic/investigations/boolean-ideal-baseline.md),
[Stage 4 constructive synthesis](algebraic/investigations/stage4-constructive-synthesis.md),
and [Stage 5 order-decomposition limits](algebraic/investigations/stage5-order-decomposition-limits.md).

**Order decomposition is closed.** On the permutation-matrix family `J_k`,
every exact deterministic prefix summarisation needs `2^{Omega(k)}` states in
every order, every layered linear program needs `2^{Omega(k)}` width, and every
exact extension with `t` auxiliary bits and width `w` obeys
`t + log_2 w >= Omega(k)`. Since `J_k` is in `P` by minimum-cost assignment, no
order-based prefix-summarizing mechanism can decide all of `P`. Do not reopen
order-based dynamic programming, layered cut-rank compilation, or
bounded-auxiliary carry extensions as a route to the unrestricted objective.

**Active Stage 5/6 constructive frontier (non-order-based certified reductions):**
Because `IdealProofTrace` already p-simulates Extended Frege, the proof system
itself is not the bottleneck. The concrete next research questions are:

- **Non-order-based global reductions into `IdealProofTrace`:** Stage 5 cleared
  the `J_k` gate (canonical, weighted, and infeasible Hall relatives, in
  power-of-2 and arbitrary bases `B > k`) in polynomial time via global
  carry-free radix unpacking + Birkhoff/Hungarian/Hall compilation into
  verified `IdealProofTrace` (`stage5_non_order_certifier`). The next concrete
  constructive target inside `P` is the non-bipartite Tutte-barrier matching
  family `T_r` and its carry-free `K_{2k}` matching gate `M_k` (requiring
  certified rank-1 Edmonds odd-set / blossom cut compilation into
  `IdealProofTrace`); beyond `P`, the frontier is carry-entangled Subset Sum
  (where `sum(w_i mod M) >= M` for all `M >= 2`) and non-affine high-treewidth
  3-SAT. See
  [Stage 5 non-order certified reductions](algebraic/investigations/stage5-non-order-certified-reductions.md).
- **Benchmark gates (`jk_filter.py` and `mk_filter.py`):** Use the `J_k` gate
  ([`jk_filter.py`](algebraic/experiments/jk_filter.py)) to reject order-based
  candidates early, and use the `M_k` gate
  ([`mk_filter.py`](algebraic/experiments/mk_filter.py)) together with `J_k` to
  test post-Birkhoff non-bipartite matching (`M_k` has a fractional degree LP
  requiring odd-set / blossom cuts, so candidates relying solely on total
  unimodularity fail `M_k`).
- **Automating `IdealProofTrace` from implicit circuits and Tseitin extensions:**
  Determine which polynomial-size Tseitin / bit-sliced transfer representations
  admit polynomial-time certified refutation compilation or structurally
  decidable projections (left open by Stage 5 Theorem 5.1; general projection is
  NP-hard) without hitting the Extended Frege automatability barrier
  (Krajíček–Pudlák 1998). A total unrestricted deterministic polynomial-time
  compiler is equivalent to `P = NP`.
- **Secondary structural questions (non-algorithmic):**
  - The balanced-cut rank of `T_{J_k}` is sharpened to `2^{Theta(k)}`
    (`rank <= C(2k,k) <= 4^k`; row-major `C(k,k/2)` for even `k`, diagonal
    Catalan numbers; exact values for `k = 3..11` in
    [the audit](algebraic/investigations/stage5-adversarial-audit.md)). What
    remains is proving whether row-major attains the exact every-order minimum.
  - Prove an every-order exponential cut rank for `M_k`, matching `J_k` (currently
    proved at `2^{floor(k/2)}` for the splitclique boundary cut and measured on
    five orders at `k <= 8` with observed exponent constant `1.35..2`), and
    explain the gap between `2^{floor(k/2)}` and exact splitclique boundary
    ranks `10, 38, 126, 452, 1716, 6470, 24310, 92252`.
  - Decide whether any adaptive branching strategy with polynomial per-node work
    decides `J_k^-` in polynomial nodes (four rules measured in
    [the Stage 6 report](algebraic/investigations/stage6-report.md); only
    matching-aware Hall propagation succeeds at the root).
  - Find lower-bound techniques for exact algorithms that do not summarise
    prefixes.

The arithmetic-progression, mixed-radix, complete-block, and overlap methods
remain useful exact subroutines on their named classes; the archived overlap
verifier defect is resolved inside CCED via formal `IdealProofTrace.verify()`.

Fixed finite-modulus fingerprints and degree-`k` exact symmetric-moment
views are excluded by indistinguishable Subset Sum pairs. The moment view is
proved incomplete for `k <= floor(log2 n)` at every item count `n`. Ideal PTE
solutions are known for sizes `n <= 10` and `n = 12`, which gives the maximal
`n-1` barrier at those sizes; padding the size-12 pair gives a degree-11
barrier for every `n>=12`. Thus the missing frontier is `n=11, k=10` and, for
`n>=13`, `max(11,floor(log2 n)) < k < n`. Both are open: no ideal solution is
known at those sizes and no nonexistence proof exists, and the bounded
repository searches are not used as evidence. Do not extend the session's
bounded search through `[0,40]` to an unbounded claim. See the
[audited barrier note](algebraic/investigations/moment-and-residue-barriers.md).

Residue adaptivity is settled and should no longer be listed as open. Choosing
moduli adaptively from the residue answers, per coordinate, over any number of
rounds, gives no additional power: the adversary perturbs the inspected
coefficient by the lcm of the emitted moduli and the dialogue repeats exactly,
with the adversary no larger than the procedure's own transcript. The open
question is narrower: a modulus that depends on raw values, such as
`p = a_1 + 3`, requires reading `a_1` and is outside every residue view, so it
belongs to the general raw-input question rather than to this barrier. The
adaptive-plus-moment combination remains open. See the
[adaptive-moduli note](algebraic/investigations/adaptive-moduli-barrier.md).

One tempting direction is refuted, not merely unattempted. Exact extraction
of `[z^t] product_i (1+z^(a_i))` is exactly the number of subsets summing to
`t`, so deciding whether it is nonzero is Subset Sum itself: an extraction
routine with a polynomial worst-case bit bound would already prove `P = NP`.
Do not adopt that as an easier subproblem. Further progress needs a genuinely
different encoding, and no candidate is registered.

### Why the PTE frontier is not a route to an algorithm

Resolving the remaining moment cells would not move the primary objective, and
this is worth stating so the direction is not reopened as if it might.

- The moment barrier is a *negative* result about one restricted view. If
  every open cell were closed tomorrow, the outcome would be a stronger
  impossibility theorem for degree-below-`n` symmetric statistics. An
  impossibility theorem for a restricted model cannot yield a polynomial-time
  algorithm for unrestricted BIP; it can only remove a false candidate.
- The remaining cells are a pure number-theory question: does an ideal
  Prouhet–Tarry–Escott solution exist at size 11, and at sizes 13 and above?
  That question is open in the literature and its resolution is independent of
  any complexity question. Further exhaustive search is bounded empirical work
  with no algorithmic consequence.
- The only useful interaction runs the other way: a *proof that no ideal pair
  exists at some size* would weaken the barrier argument at that size and
  reopen the moment view there. But that outcome would not help either, since
  the view is already known to be incomplete at `k <= floor(log2 n)` for
  every `n`, so at most it would leave a gap rather than produce a decider.

Therefore: do not extend the PTE computations as a research objective. Use
them only if a specific algorithmic proposal depends on the exact value of
`K*(n)` at a specific size, which no current candidate does. Effort belongs on
encodings that read the raw instance, since every proved barrier here is a
statement about what a restricted *view* loses.

### Affine-coset and certificate routes

For the affine-coset infinity-gap formulation of one-row SUBSET-SUM, the
direct Smith-normal-form-plus-Farkas separator route is refuted on all
gcd-compatible interior instances: the integer coset's convex hull is the full
equation hyperplane, which intersects the cube, so it cannot separate a
no-instance from its LP relaxation. The canonical inverse Nullstellensatz
multiplier has `2^n` nonzero monomials on the linear-size family
`2x_1 + 3x_2 + 2x_3 + ... + 2x_n = 1`, so an explicit monomial-list certificate
is exponential there.

The remaining question is narrower and still open: can a nonlinear or
otherwise compact certificate combine the integer lattice with the cube-vertex
condition at polynomial bit cost, and can such a certificate be constructed
deterministically and verified efficiently? A circuit route would need both a
compact construction and an efficient deterministic identity check, and no such
construction is known. In linear-programming terms, Farkas duality reduces any
syntactically sound polynomial-basis refutation template directly to a
target-dependent answer-preserving rational LP (`L_T(a, t)`), isolating
uniform polynomial-basis Positivstellensatz completeness (`Missing Lemma 5.2`)
as the exact missing lemma after gatewise carry hulls (`a = (1,3), t = 2`) and
coupled unpacking + bounded Sherali–Adams (`a = (2,3,4,7), t = 8` and
`T_{1, 2r+2}`) are refuted. See
[the coset duality audit](algebraic/investigations/coset-dual-collapse.md),
[target-dependent Subset Sum LP feasibility](algebraic/investigations/subset-sum-lp-feasibility.md), and
[blossom inequalities on carry-entangled Subset Sum](algebraic/investigations/blossom-carry-entangled.md)
(which recovers exact LP feasibility on the `O(L^3)`-recognizable sub-doubling
parity-conflict class `K_{EC-1}` via `{0, 1/2}` blossom cuts, and refutes the
unrestricted degree-2 blossom extension on `w = (3, 4, 7, 8, 11, 12), t = 17`).

### Constructive algorithm design

The completeness-radius reduction gives an exact polynomial-time algorithm on a
class: gcd-normalise, split greedily into an absorbed `B` with `sum(B)=[0,R]` and
a stalled `C`, then decide whether some subset sum of `C` lies in `[t-R, t]`.
Polynomial when `|C| = O(log n)` or `sum(C)` is polynomially bounded.

The open question here is constructive, not a lower bound: can a *different*
structural decomposition avoid the NP-hard residual that this one cannot? The
residual is the family with no unit element, which is NP-hard by an
answer-preserving map, so any proposed decomposition must survive that map to be
a genuine general boundary. Widening the window, recursing on `C`, and
translating the multiset all fail for the reasons recorded in the note.

See [completeness radius](algebraic/investigations/completeness-radius.md) and
[bilateral cut-grouping and elimination](algebraic/investigations/bilateral-cut-elimination.md)
(which proves that polynomial-width bilateral variable grouping `BCGE-Reduce`
collapses the pruned-flow blowup family `a_exp^(k)` and `F_k` in `<= 2n` state
entries, while the shifted-binary dissociated family `D_k` stalls all `<= (k-1)`-arity
external-GCD, collision, and non-carrying radix rules and forces `2^{Theta(sqrt(L))}`
bilateral frontier states across every balanced cut; any polynomial-time Subset Sum
decomposition must therefore compress dissociated, carry-entangled, locally coprime
multisets outside partitioned additive sumsets).

## Proof and verification requirements

For every proposed unrestricted method establish: (1) a precise
input/output problem; (2) universal correctness; (3) deterministic
polynomial operation count; (4) polynomial bounds on all intermediate bit
lengths; (5) explicit oracle and reconstruction costs; and (6) independent
finite checks used only to find bugs, never as a substitute for proof.
