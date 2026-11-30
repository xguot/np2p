# Known barriers and scope limits

## The unrestricted target

The project seeks an exact deterministic polynomial-time algorithm for all
binary integer programs, equivalently a proof of P = NP. A uniform
polynomial dependence on input length and log max(1, Delta) is already
this full objective. A polynomial dependence on Delta is only pseudo-polynomial for
the rank-one two-row SUBSET-SUM encoding. The proof is in
[geometric note 16](geometric/notes/16-log-delta-and-the-unrestricted-objective.md).

## Sequential Gomory–Chvatal reasoning

Pudlak's unconditional interpolation lower bound forces a superpolynomial
line count on the clique-coloring family for every sequential CG proof,
including the tableau cuts produced by the Gomory candidate. Arbitrarily
large coefficients, a different pivot rule, or removal of a fixed cut cap
cannot evade a line-count lower bound for that proof system and family.
This is a proof-system limitation, not a lower bound for all algorithms.

Polynomial CG rank is compatible with exponential sequential proof length:
a rank round applies all valid cuts at once, while proof length charges
individual derived inequalities. Polynomial rank does not give an efficient
closure representation. First-closure optimization is NP-hard. See
[geometric note 17](geometric/notes/17-pudlak-proof-length-and-escape-routes.md)
and [note 16](geometric/notes/16-log-delta-and-the-unrestricted-objective.md).

The Gomory implementation also has separate implementation limits: a
fixed cut budget and a pivot cap in its exact Bland-rule simplex. Removing
those limits removes only the wrapper restrictions. The uncapped Bland
method has exponential worst-case basis count; a polynomial pivot or cut
bound does not follow from coefficient bit-growth estimates.

## Determinants and triangle transversals

The C8d counterexample has Delta = 2 and unbounded special odd-cycle
transversal. Determinant packing therefore cannot yield a determinant-only
transversal budget or the associated residual-LP enumeration. Bounded
Delta also does not imply bounded graph treewidth or exactness of the
natural cover LP. The valid Fulkerson–Hoffman–Oppenheim implication is
one-way: balanced matrices have integral covering polyhedra; the converse
uses all submatrices. See
[geometric audit](geometric/AUDIT.md) and
[combinatorial audit](combinatorial/AUDIT.md).

The C8d family does not prove fixed-Delta Triangle Vertex Deletion hard.
On the private-witness family, an objective-preserving weighted stable-set
reduction is tractable at fixed Delta. General fixed-Delta TVD remains
open; bounded cores, pair rows, rings, and supplied interfaces are
restricted classes, not a universal decomposition.

### Bounding Delta excludes the NP-hard formulations (proved)

The fixed-`Delta` programme cannot reach the primary objective through the
formulations the repository actually has, because neither hardness family has
bounded `Delta`. Two facts, both proved in
[geometric note 18](geometric/notes/18-bounded-delta-cannot-capture-np-hardness.md):

- The two-row SUBSET-SUM encoding of
  [note 16](geometric/notes/16-log-delta-and-the-unrestricted-objective.md)
  has `Delta = max_i a_i`, exponential in the weight bit length.
- The standard vertex-cover formulation has `Delta(M_G) >= 2^{floor(n/3)}`,
  because `m` vertex-disjoint triangles give a block-diagonal submatrix of
  absolute determinant `2^m`. Connectedness does not help, and triangles are
  not the only source: the triangle-free Petersen graph already has
  `Delta = 4`.

Consequently, if the Shevchenko conjecture holds then either `P = NP` or no
NP-hard language reduces to bounded-`Delta` instances — so a proof of the
conjecture would not prove `P = NP`. Conversely, exhibiting a polynomial-size
bounded-`Delta` formulation of any NP-hard problem would refute the
conjecture and prove `P = NP`. That dichotomy, not any particular `Delta`,
is the open question.

Correction recorded with this result: vertex cover does **not** have
`Delta = 2`. The tempting argument "vertex cover is NP-hard, its matrix has
subdeterminants at most 2, and `Delta <= 2` is polynomial, hence `P = NP`" is
invalid on its second premise. It confuses the oriented node-arc incidence
matrix (`Delta = 1`, totally unimodular) with the unoriented `0/1` edge-vertex
matrix used by vertex cover, which is totally unimodular exactly when the
graph is bipartite and otherwise has unbounded `Delta`.

## Layered cut rank, order decomposition, and the permutation-matrix family `J_k`

**Proved, mechanism-specific.** For a Boolean function `f` and an order, the
cut matrix at cut `i` has rank at most the width of any layered linear
program computing `f`; the bound is exact by a forward/backward reduction.
On the permutation-matrix BIP family `J_k` (`k^2` items of weight
`B^i + B^{k+j}`, target `sum_u B^u`, `B = 2^{ceil(log2(k+1))} > k`), every
order has a balanced cut with an explicit identity minor of order
`2^{floor(k/12)}`. Hence every division-free layered linear program over the
original variables has width `2^{Omega((L/log L)^{1/3})}` on a polynomial-size,
trivially feasible instance. This rules out the no-auxiliary certified layered
elimination mechanism as a polynomial-time BIP algorithm. It is not a lower
bound for non-order-based reductions or general proof systems (such as
`IdealProofTrace`, which p-simulates Extended Frege), and it is not a proof of
`P != NP`. See
[the Stage 4 layered synthesis note](algebraic/investigations/stage4-certified-layered-synthesis.md).

**Proved, broader (closes order-based prefix summarization).** The same family
`J_k` defeats every exact deterministic prefix summarisation. If state sets
`Q_i` with transitions along an order satisfy that the state determines the
answer on every completion, then `|Q_i| >= rank H_i(f)` at every cut, so some
cut needs `2^{Omega(k)}` states in every order. The state representation is
unrestricted: nonlinear, infinite, set-valued, hashed, or algebraic. Zero-error
randomisation is covered branch by branch. Exact existential extensions are
also constrained: `t` auxiliary bits plus layered width `w` obey
`t + log_2 w >= Omega(k)` on `J_k`. Since `J_k` is in `P` by minimum-cost
assignment, the polynomial-time domain of every order-based prefix-summarizing
mechanism (including pure state-DAG CCED without global non-order reductions)
is a strict subset of `P`. See
[the Stage 5 order-decomposition note](algebraic/investigations/stage5-order-decomposition-limits.md).

**Proved exact growth and audit.** The balanced-cut rank is `2^{Theta(k)}`.
The universal upper bound is `C(2k,k) <= 4^k`, because a live prefix has
every digit in `{0,1}`. The row-major order attains `C(k,k/2)` for even `k`
and `C(k+1,(k+1)/2)-1` for odd `k`; diagonal orders attain the Catalan
numbers on the measured range `k = 3..11`. An adversarial audit found no
broken Stage 5 theorem. It corrected the distinctness justification in Lemma
2.2, corrected Remark 4.2 (a trailing-auxiliary slice is not constant), and
confirmed the Stage 5 ranks `5, 6, 19, 20` by independent Gaussian
elimination. The barrier concerns exact prefix representations, not the
existence of polynomial-size circuits: the canonical circuit for `T_{J_k}`
is polynomial in `L`, while its prefix normalisation is exponential. See
[the audit](algebraic/investigations/stage5-adversarial-audit.md).

**Proved, non-bipartite relative.** `J_k` is bipartite, so the Birkhoff
polytope makes its LP relaxation integral. The matching family `M_k` on
`K_{2k}` closes that loophole: its degree-constraint LP has a half-integral
vertex that violates an odd-set inequality and has no perfect matching in its
support, with a strict integrality gap. `M_k` is still decidable in polynomial
time by blossom, and its cut rank is `2^{Omega(k)}` at a proved cut and
`2^{Theta(k)}` by measurement, so it defeats order decomposition at least as
strongly as `J_k`. Every-order exponential rank for `M_k` is measured on five
orders at `k <= 8` and remains conjectural in general, unlike the proved
`J_k` every-order bound. See
[the Stage 6 note](algebraic/investigations/stage6-blossom-gate.md).

**Measured, adaptive branching.** Adaptive variable-ordering does not rescue
prefix-based search on `J_k`: most-constrained-variable and degree-ordered
branching both grow like the static search on the infeasible relative, and
only structure-aware propagation (Hall or blossom) decides quickly. This is
finite evidence, not a theorem. See
[the Stage 6 report](algebraic/investigations/stage6-report.md).

**Empirical baseline acid test (`stage4_cced_certifier` on `J_k`, `k = 3..6`).**
On both unweighted (`c = 0`) and weighted (`c != 0`) `J_k`, as well as
infeasible Hall-violator relatives (`J_k_hall`, blocking rows `{0,1}` from
columns `{1..k-1}`), every Stage-4 global pre-filter stalls on the compressed
base-`B` equality: LP relaxation is fractional/feasible (`int=False`,
continuous borrowing across digits breaks Birkhoff integrality and hides Hall
defects), Mod-`q`/SNF is blind (`gcd(a) = 1`), 1-step affine Split-and-Reduce
is blind (no uniform offset), local `<=4`-var `F_2` extraction is blind (dense
support `k^2`), and treewidth is `k^2 - 1`. Falling back to order-based CCED
yields state counts `45 -> 240 -> 1,185 -> 4,145 (budget_exceeded -> unknown)`
for `J_3..J_6` (and `5 -> 36 -> 206 -> 1,050` for `J_3_hall..J_6_hall`),
directly confirming why Stage 5 needed non-order-based certified reductions
(`stage5_non_order_certifier`, which clears `J_k` and `J_k_hall` via global
carry-free radix unpacking + Birkhoff/Hungarian/Hall compilation and shifts the
next `P`-time boundary to non-bipartite matching `M_k` and `T_r`).

## Numeric size, proximity, and algebraic encodings

The Cook–Gerards–Schrijver–Tardos proximity bound has linear dependence on
Delta, and naive neighborhood enumeration is exponential in coefficient
bit length on SUBSET-SUM. Dense generating functions are pseudo-polynomial;
small moduli can alias distinct sums; positional integer encodings can have
bit length proportional to the numeric target. These failures do not rule
out every algebraic method. Review
[the geometric audit](geometric/notes/16-log-delta-and-the-unrestricted-objective.md)
and [the algebraic audit](algebraic/AUDIT.md).

### Fixed residue and symmetric-moment views

For Subset Sum, a procedure whose complete instance view consists only of
residues modulo a fixed **finite** instance-independent modulus set cannot
decide every input. A second proved collision applies to exact symmetric
power sums through degree `k`: a Prouhet–Thue–Morse pair with `2^k` items
agrees on all these moments and has opposite answers. The pair can be
translated and scaled so every item and target has the same bit length on
both instances while retaining the moment collision and collapsing all
residues in any prescribed finite modulus set. Explicit ideal pairs extend
the moment barrier to degree `n-1` for item counts `n=2,...,6` in this
repository. Ideal integer PTE solutions are reported for sizes `n <= 10` and
`n = 12` and for no other size (Coppersmith et al., Math. Comp. 93 (2024);
Borwein–Lisoněk–Percival, Math. Comp. 72 (2003) for the size-11 height-2000
search). A proved translation-to-target argument in the algebraic note
converts any ideal pair into a Subset Sum barrier of degree `n-1`, so the
reported sizes `7,...,10,12` follow from existence alone, without importing
witnesses. Padding the size-12 pair gives a degree-11 barrier for every item
count `n>=12`. Sizes `n=11` and `n>=13` are open: no ideal solution is known,
and no nonexistence proof exists.

These are information limits for the specified views. They do not cover
raw-value-dependent moduli, raw coefficient access, or unrestricted BIP
algorithms. The fixed-modulus theorem requires a finite global modulus set;
it must not be stated for arbitrary infinite sets.

Residue-adaptive moduli are covered. A procedure may choose each modulus as an
arbitrary function of the residue answers it has already received, may apply
different moduli to different coordinates, and may use any number of rounds:
none of this helps. Run the procedure on `(1,0,...,0)` with target 1, collect
the moduli it emits, and perturb the inspected coefficient by their lcm `L`;
the whole dialogue repeats identically while the answer flips, and
`bitlength(L)` is at most the total number of bits the procedure emitted, so
the adversary instance is no larger than the procedure's own transcript. The
distinction that matters is therefore not "adaptive" versus "fixed" but
residue-only versus raw-value-dependent: a modulus such as `p = a_1 + 3`
requires reading `a_1`, which is already outside every residue view. See
[the adaptive-moduli note](algebraic/investigations/adaptive-moduli-barrier.md).

See the full proofs and failed-composition audit in
[the algebraic barrier note](algebraic/investigations/moment-and-residue-barriers.md).

### Convex duality and Boolean-ideal certificates

For positive one-row SUBSET-SUM with `gcd(a)` dividing the target and an
interior target, Smith normal form confirms an integer affine coset, and the
cube LP is feasible even on no-instances. The convex hull of that integer
coset is the full real hyperplane `a^T x = t`, which meets the cube at
`x = (t/sum(a)) 1`, so no strict linear separator between the coset and the
cube exists. Verified on 5,595 gcd-one weight vectors and 77,058 interior
no-instances; smallest counterexample `a = (1,3)`, `t = 2`, with binary sums
`{0,1,3,4}` and integer solution `(2,0)`. This rules out only the
SNF-plus-Farkas route; cuts or certificates combining the cube and lattice
constraints nonlinearly are not excluded. See the
[coset duality audit](algebraic/investigations/coset-dual-collapse.md).

The canonical inverse Nullstellensatz certificate also has an exponential
expanded monomial count on the linear-size family
`2x_1 + 3x_2 + 2x_3 + ... + 2x_n = 1`: its unique multilinear multiplier has
all `2^n` squarefree coefficients nonzero, since for every nonempty `S` the
Mobius coefficient is `(-1)^(|S|+1)[1 + integral_0^1 (1 - prod_{i in S}
(1-u^{a_i}))/u^2 du]` with a strictly positive integrand when all `a_i >= 2`.
Verified by Mobius inversion up to `n = 6`. This is a lower bound for
explicit monomial-list certificates of that form, not for arithmetic
circuits, circuit verification, or stronger proof systems.

### Certificate systems and the inverse Nullstellensatz

A certificate system for BIP infeasibility with polynomial-size certificates and
deterministic polynomial-time verification would put infeasibility in `NP`, hence
give `NP = coNP`; if certificates are also constructible in polynomial time it
gives `P = NP`. Compact certificates are therefore not a weakening of the
objective, and reporting that they exist is not progress unless construction is
addressed.

The canonical inverse-Nullstellensatz candidate is circular rather than merely
large. For `f(x) = sum_i a_i x_i - t`, `f` is a unit of the Boolean quotient ring
`F[x]/(x_i^2 - x_i)` exactly when no Boolean point is a root, that is, exactly
when the instance is infeasible; and the unique multilinear inverse equals `1/f`
at every cube point. The only available compact description is `1/f`, which is
defined only when invertibility already holds, so it presupposes the answer.

The `2^n` support bound proved in the affine-coset session bounds *expanded
monomial lists*, not circuit size, and does not by itself rule out a compact
circuit. What rules out the compact-circuit route as an algorithm is the
circularity, not the support count. This distinction has been misread in both
directions and is recorded here to prevent it. See
[certificate limits](algebraic/investigations/certificate-limits.md).

### Completeness radius: a tractable class with a proved boundary

Sorting the gcd-normalised coefficients and splitting greedily into an absorbed
part `B` and a stalled part `C` gives `sum(B) = [0, R]` exactly, so
`t` is a subset sum if and only if some subset sum of `C` lies in `[t - R, t]`.
That is an exact equivalence, not a sufficient condition. It yields a
polynomial-time exact algorithm whenever `|C| = O(log n)` or `sum(C)` is
polynomially bounded, covering complete sequences, superincreasing families, and
gcd-normalised progressions.

The boundary is sharp: `(a, t) -> (2a, p ; 2t)` for an odd prime `p` not dividing
`gcd(a)` preserves the answer, forces minimum element at least 2 and gcd 1, and
then the greedy absorbs nothing. So the residual case is NP-hard and cannot be
reached by sharpening the window argument. The same map is a cheap test: any
proposed boundary class that it destroys cannot be a general boundary. See
[completeness radius](algebraic/investigations/completeness-radius.md).

### Boolean-ideal normalization and proof traces

For a BIP feasibility predicate `T`, Boolean-ideal membership over `F_2` is
equivalent to vanishing on the cube. General exact normalizers currently have
exponential output bounds: `O(6^n poly(s,n))` by repeated one-variable
division and `O((s+1)2^n poly(n))` by simultaneous interpolation for an
`s`-gate circuit. These are upper bounds for explicit constructions, not lower
bounds against all circuits.

`CUBE-ZERO` is coNP-complete. A compact predicate circuit, a compact circuit
for a quotient class, or definitional gate variables do not remove that zero
test. Uniform deterministic polynomial-time construction of multilinear
normal forms would have strong randomized or counting consequences under the
stated bit-length hypotheses; bare per-instance circuit-size existence is not
used as a complexity collapse. A division-gate inverse such as `1/(a^T x-t)`
is not a division-free polynomial-ideal certificate because nonvanishing on
the cube is the original decision problem.

The `5c29e11` local trace compilers are exact for named Farkas,
bounded-treewidth, guarded modular-equality, and one-sided carry cases. They
do not give an unrestricted polynomial-size refutation system or compiler.
The coefficient-bit transfer circuit is a polynomial-size representation of
single-row Subset Sum, but zero-testing that representation is coNP-complete.
The prime-denominator lower bound applies only to division-free `Q`-circuits
with charged rational-constant bit lengths on its stated family. The alleged
base-8 transfer of Polynomial Calculus degree lower bounds is not included
without an explicit proof-system reduction. See the
[consolidated Boolean-ideal audit](algebraic/investigations/boolean-ideal-baseline.md).

### Every modulus is blind to the residual's hardness

For any modulus `q >= 2` and any prime `p` coprime to `q`, the map
`(a, t) -> (q a_1, ..., q a_n, p ; q t)` preserves the answer and makes exactly
one image element non-zero modulo `q`. Proof: a subset containing `p` sums to
`p mod q`, which is non-zero, while `q t` is zero, so only subsets avoiding `p`
can witness the target, and those correspond to subsets of `a`. The image also
has `gcd 1` and minimum element at least 2, so it lies in the residual of the
completeness-radius reduction.

Consequence: at every modulus the hard image has the same degenerate residue
profile, all zeros except one entry. No choice of modulus, no matter how large
or how adaptively chosen, exposes structure that a residue-only view can use.
The universal adaptive-modulus barrier already rules residues out; this says why,
and it is the reason the design space is closed rather than merely unbounded.

`q = 2` is the parity special case: the image has exactly one odd element, so
splitting by parity is valid, and the odd class is exactly the original instance,
which is why parity splitting makes no progress.

**Reflection adds nothing.** SUBSET-SUM is invariant under `t -> sum(a) - t`,
and this is tempting as an extension of the tractable region. It is already
built in: with `sum(a) = R + sum(C)`, the reflected window
`[sum(C) - t, sum(C) - t + R]` is the image of the forward window under
`s -> sum(C) - s`, so the two windows are the same set. No new targets are
decided. See [residue invisibility](algebraic/investigations/residue-invisibility.md).

A stronger proof system, implicit cut representation, certificate family,
or oracle is only a research direction until its construction, queries,
arithmetic, correctness, and worst-case bit costs are proved polynomial.
No restricted proof-system progress establishes P = NP.

### Stage-4 order-independent state-DAG barrier and proof-search boundary

Two sharper barriers are proved in
[Stage 4 constructive synthesis](algebraic/investigations/stage4-constructive-synthesis.md):

- **Order-independent partial-sum / overlap state barrier (proved unconditionally):**
  Unlike the ascending-order ternary example `a_i = 3^i` (which collapses to
  `O(n)` states in descending order), the shifted-ternary family `F_k`
  (`a_i = (3^{2k+1}+1) + 3^{i-1}` for `i=1..2k`, `t = k(3^{2k+1}+1) + 2*3^k`,
  `L = Theta(k^2)`) is infeasible, LP-feasible, and satisfies
  `gcd_{i in V} a_i = 1` for every subset `V` of size at least `k`. Under
  **every** variable permutation `pi in S_{2k}` and every block partition with
  block size `<= floor(k/2)`, every exact partial-sum or overlap state DAG —
  even with exact LP/Farkas window pruning and exact Mod-`q`/SNF pruning —
  retains at least `2^{ceil(k/2)} - 2 = 2^{Omega(sqrt(L))}` live states.
  While 1-step Certified Split-and-Reduce collapses `F_k` to `O(k)` states,
  the toroidal grid 3-XOR 3-SAT family `H_r` (`n=3r^2`, `m=8r^2`) has
  `2^{Omega(r)}` exact partial-sum states under every ordering, treewidth
  `Omega(r)`, LP feasibility at `1/2`, and zero equality rows (SNF blind).
- **Explicit vs. implicit state compression dichotomy (proved; automatability conditional):**
  Because `IdealProofTrace` over `F_2` p-simulates Extended Frege and verifies
  deterministically in linear time, universal polynomial-size proof existence
  is equivalent to `NP = coNP` and deterministic polynomial-time compilation
  from implicit circuits (such as the `O(K n^3)` bit-sliced carry-transfer
  circuit) is equivalent to `P = NP`. Under the external cryptographic
  non-automatability theorem for Extended Frege (Krajíček–Pudlák 1998), even
  finding short `IdealProofTrace` proofs whenever they exist cannot be done in
  deterministic polynomial time unless factoring/RSA is in `P`.

### Stage-5 non-order separating family `T_r` (inside `P`) and beyond-`P` barriers

While Stage-5 non-order carry-free radix unpacking + global bipartite/LP/Farkas
compilation clears the entire `J_k` family (canonical, weighted, Hall-infeasible,
and arbitrary non-power-of-2 bases `B > k`) in polynomial time directly into
verified `IdealProofTrace` over `F_2`, three concrete barriers remain (proved in
[Stage 5 non-order certified reductions](algebraic/investigations/stage5-non-order-certified-reductions.md)):

- **Next concrete separating family inside `P`: non-bipartite Tutte-barrier
  perfect matching `T_r` (proved unconditionally against Stage-5 compiler).**
  For `r >= 1`, `T_r` consists of `r` hub vertices fully joined to the apex
  vertices of `r + 2` disjoint triangles (`|V| = 4r + 6` even, `|E| = (r+3)(r+2)`),
  encoded either as its `|V|`-row degree-1 system `M x = 1` or radix-packed into
  one base-`B` equality. Every `T_r` is:
  1. in `P` (decided in `O(|V|^3)` by Edmonds' blossom algorithm, 1965);
  2. infeasible (removing the `r` hubs leaves `r + 2` odd components, Tutte
     defect `2`);
  3. **LP-feasible even after exact radix unpacking**: setting `x(hub, apex) =
     x(a, b) = x(a, c) = 1/(r+2)` and `x(b, c) = (r+1)/(r+2)` satisfies `M x = 1`
     with `0 < x < 1`, so no unpacked Farkas certificate exists;
  4. **Mod-`q`/SNF blind even after exact unpacking**: `M x = 1` admits an
     explicit integral solution in `Z^{|E|}` (assign `+1, +1, -1` on the last
     hub's edges to the last 3 triangles, pairing remaining triangles to the
     first `r-1` hubs, and setting `x(b,c)=1` on matched triangles and `x(a,b)=x(a,c)=1, x(b,c)=0` on unmatched ones), so `M x = 1 (mod q)` is feasible for
     every integer `q >= 2`;
  5. **non-bipartite and GF(2)-blind**: `M` contains odd cycles (not 2-colorable),
     and every degree row is satisfied by the integral `Z`-solution mod 2.
  Clearing `T_r` in polynomial time into `IdealProofTrace` requires compiling
  rank-1 Edmonds odd-set / blossom cuts `sum_{e in delta(U)} x_e >= 1` (`|U|` odd)
  — i.e., non-order certified Chvátal-Gomory / matching-polytope cut compilation.
- **Carry-entangled single-row Subset Sum (beyond `P`, NP-hard).** Whenever
  `sum_i (w_i mod M) >= M` for every modulus `M >= 2` (for example, dense
  near-equal modular weights or `F_k` after adding dense cross-digit noise),
  no global carry-free radix boundary exists; unpacking returns a single block
  and cannot factor the constraint.
- **High-treewidth non-affine 3-SAT (beyond `P`, NP-hard).** Sparse CNF clauses
  with no radix packing, half-integral LP feasibility, no global equality rows,
  and non-linearizable clauses remain outside every known polynomial-time
  `IdealProofTrace` compiler.

### Target-dependent answer-preserving LP feasibility reductions

Allowing a rational LP `L(a, t)` to depend on the target `t` and dropping
coordinate projection onto `conv{x in {0,1}^n : a^T x = t}` escapes all
non-uniform slack-matrix / extension-complexity barriers (including Rothvoss's
`2^{Omega(k)}` facet bound on `M_k`), because non-uniformly every instance has
an answer-preserving 1-variable LP of `O(1)` bits. Uniformly, however, three
unconditional barriers govern concrete reductions (proved in
[target-dependent Subset Sum LP feasibility](algebraic/investigations/subset-sum-lp-feasibility.md)):

- **Flow / state-DAG blowup:** The universally exact pruned residual flow LP
  `L_flow(a, t)` has `>= C(k, k/2) = 2^{Theta(sqrt(L))}` live path vertices on
  the sorted gcd-1 family `a_exp^(k)` with `R = 0`.
- **Gatewise carry-hull diagonal intersection:** The target-pinned bit-sliced
  full-adder `0/1`-hull LP `L_carry(a, t)` accepts the gcd-1 no-instance
  `a = (1, 3), t = 2` at `u = (1/2, 1/2), c_0 = 1/2`, where the two half-adder
  diagonals `conv{(0,0),(1,1)}` and `conv{(1,0),(0,1)}` meet at `(1/2, 1/2)`.
- **Coupled carry-hull + unpacking + bounded Sherali–Adams (`L_{hybrid, r}`):**
  At `r = 1`, the 4-variable carry-entangled gcd-1 no-instance
  `a = (2, 3, 4, 7), t = 8` (`sum_i (a_i mod M) >= M` for all `2 <= M <= 7`,
  Bezout solution `(-1, 2, 1, 0)`) is feasible over `Q` at denominator-10
  marginals `(2/5, 3/5, 3/10, 3/5)`. For arbitrary fixed `r >= 1`, the base-`B`
  Subset Sum encoding of 1-factor matching on `T_{1, 2r+2}` (`1` hub joined to
  apexes of `3` disjoint `K_{4r+5}` cliques) is infeasible (Tutte defect `2`),
  `Z`-feasible even after full unpacking (SNF/Mod-`q` blind for all `q >= 2`),
  and feasible in `L_{hybrid, r}`. By Farkas duality, closing this soundness gap
  in `poly(L)` size requires a pre-selected `poly(L)`-dimensional polynomial
  basis capturing `-1` in its ideal+cone span on every no-instance (`Missing
  Lemma 5.2`), whose non-uniform truth implies `NP = coNP` and whose uniform
  deterministic truth is equivalent to `P = NP`.
- **Blossom-augmented LP (`L_blossom`) beyond odd-threshold carry-entangled instances:**
  Adding all Cut-Polytope odd-cycle blossom cuts (`4 C(q,3)` triangles / `O(q^3)`
  signed-2-lift separator), unary/pairwise conflict fixing, cardinality
  hypermetrics, and bit-0 carry-parity `{0, 1/2}`-blossom cuts clears
  `w = (2, 3, 4, 7), t = 8`, clears all `q <= 4` instances (via the `SA_1`
  quadratic kernel `E[(c^T x - t')^2] = 0` + `CUT(K_5)` facets), and decides the
  infinite carry-entangled class `K_{EC-1}` (`o_0 + o_1 > t'`) exactly. Once
  `o_0 + o_1 <= t'`, however, odd-cycle blossom cuts alone fail at `n = 4` on
  `w = (4, 5, 6, 7), t = 8` (`u = (1/2, 1/4, 1/2, 1/4)`), and full `L_blossom`
  fails at `n = 6` on the certified carry-entangled mod-4 contradiction
  `w = (3, 4, 7, 8, 11, 12), t = 17` (`u = (92/127, 363/508, 60/127, 45/127,
  25/127, 155/508)`), which rides the bit-0 parity-blossom facet with equality
  while hiding the 3-item `mod 4` carry overflow `3 + 7 + 11 = 21 > 17`. See
  [blossom inequalities on carry-entangled Subset Sum](algebraic/investigations/blossom-carry-entangled.md).

### Bilateral cut-grouping and dissociated carry-entangled frontier blowup

Regrouping variables across a cut escapes fixed-cut Myhill–Nerode / flow-width
barriers when the two sides share an external modular divisor, sumset collision,
or non-carrying radix boundary: `BCGE-Reduce` (`O(L^7)` bit ops, `<= 2n` state
entries) collapses the `C(k, k/2)`-rank middle cut of `(a_exp^(k), t_exp^(k))`
and `(a_live^(k), t_exp^(k))` as well as Stage 4's `F_k` without Phase-5
enumeration. Nevertheless, on the shifted-binary dissociated family `D_k`
(`w_i^(k) = 2^{2k-1} + 2^{i-1} - 1` for `1 <= i <= 2k`, `t_no^(k) = k * 2^{2k-1} + 1`,
`k >= 4`, `L_k = Theta(k^2)`), three properties hold simultaneously:
1. all `2^{2k}` subset sums are pairwise distinct (`|S_P| = 2^{|P|}` on every
   subgroup `|P| <= k - 2`);
2. every complement of `|P| <= k - 1` items has `gcd = 1` (blinding singleton,
   pairwise, and `<= (k-1)`-arity external-GCD elimination across any cut); and
3. `sum_{i=1}^{2k} (w_i^(k) mod M) >= M` for **every** `2 <= M <= sum w_i^(k)`
   (blinding every carry-free radix and quotient-remainder split), while
   `(-t_no^(k), +t_no^(k), 0, ..., 0)` satisfies `w^T z = t_no^(k)` over `Z`.

Consequently, `BCGE-Reduce` terminates at Round 1 without merging or pruning a
single variable (`m = 2k`), and Phase-5 bilateral frontier join must materialize
`|A_L|, |A_R| >= 2^k - 2k - 2 = 2^{Theta(sqrt(L_k))}` states across **every**
balanced cut (`Theorem 4.3`, refuting `Conjecture 4.2`). A two-band variant
`D_k^(2)` preserves `>= 2^{2k-2} - 1` spread against any single affine shift
`w_i - B` (`Proposition 4.4`). See
[bilateral cut-grouping and elimination](algebraic/investigations/bilateral-cut-elimination.md).
