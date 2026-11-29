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

### Boolean-ideal proof construction from coefficient bits

The Boolean quotient and local trace rules are exact, but known general
normalizers are exponential and `CUBE-ZERO` is coNP-complete. The strongest
constructive direction currently available is to combine a polynomial-size
bit-sliced circuit for one-row binary Subset Sum with deterministic local
proof traces. The transfer circuit must keep each item's Boolean variable
shared across every coefficient bit; a support-only carry walk is refuted by
`3x=1`. The `boolean_ideal_certifier` handles only guarded Farkas,
bounded-treewidth, explicit modular-equality, and low-support carry cases.

The next falsifiable question is whether infeasible one-row transfer circuits
admit a deterministic polynomial-size refutation trace that can be
constructed from the raw binary input and checked without cube enumeration or
generic PIT. Prove soundness, completeness, trace-size bounds, constructor
time, and every intermediate bit bound separately. Test malformed traces and
the singleton-solution, sparse ternary, and dense families. Extend to multiple
rows only after accounting for the dimension of the joint carry state. Any complete deterministic polynomial-time version would solve unrestricted
BIP and therefore the project's P-versus-NP objective. Until such a proof is
complete, all class restrictions and unknown outcomes remain explicit. See the
[consolidated Boolean-ideal audit](algebraic/investigations/boolean-ideal-baseline.md)
and the [Stage 4 synthesis monograph](algebraic/investigations/stage4-constructive-synthesis.md).

### Stage-4 synthesis frontier (explicit vs. implicit compilation)

Stage 4 unified symbolic elimination, compositional state DAGs, and
deterministic `IdealProofTrace` over `F_2` into CCED + Split-and-Reduce + local
GF(2) symbolic extraction (`stage4_cced_certifier`), and proved that
`IdealProofTrace` p-simulates Extended Frege. The remaining unrestricted
obstacles are now isolated sharply:

- **Beyond fixed explicit abstractions:** Can a deterministic polynomial-time
  compiler choose adaptive certified state abstractions (generalizing
  Split-and-Reduce and local GF(2) extraction) that avoid exponential state
  width on high-treewidth non-affine 3-SAT / dense Subset Sum instances?
- **Automating `IdealProofTrace` from implicit transfer circuits:** Can
  deterministic local proof traces be compiled directly from polynomial-size
  bit-sliced carry-transfer circuits without enumerating partial-sum states or
  triggering the Extended Frege automatability barrier (Krajíček–Pudlák 1998)?
  Resolving this positively in deterministic polynomial time is equivalent to
  `P = NP`.

The arithmetic-progression, mixed-radix, complete-block, and overlap methods
remain useful exact subroutines on their named classes. In the overlap method,
constant branching follows when lower-block coverage is smaller than the next
block's minimum positive gap. The existing archived overlap checker needs
repair before candidate registration; finite exhaustive runs are not a
substitute for an exact certificate verifier.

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
construction is known. See
[the coset duality audit](algebraic/investigations/coset-dual-collapse.md).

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

See [completeness radius](algebraic/investigations/completeness-radius.md).

## Proof and verification requirements

For every proposed unrestricted method establish: (1) a precise
input/output problem; (2) universal correctness; (3) deterministic
polynomial operation count; (4) polynomial bounds on all intermediate bit
lengths; (5) explicit oracle and reconstruction costs; and (6) independent
finite checks used only to find bugs, never as a substitute for proof.
