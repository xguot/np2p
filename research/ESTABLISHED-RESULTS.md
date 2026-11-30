# Established results

This index gives the status and scope of results across the three research
directions. Detailed proofs and exact citations remain in the linked notes.

## Unrestricted binary integer programming

**Proved equivalence, not a solver.** A uniform exact deterministic BIP
algorithm running in time polynomial in input length L and log of
max(1, Delta), where Delta is the maximum absolute subdeterminant, exists
if and only if P = NP. Hadamard's bound makes this logarithm polynomial in
L. In the reverse direction, positive
integer SUBSET-SUM reduces to the two opposing rows a^T x <= t and
-a^T x <= -t; the matrix has rank one and Delta = max_i a_i. The full
argument and its implications are in
[geometric note 16](geometric/notes/16-log-delta-and-the-unrestricted-objective.md).

**Proved limit on the fixed-Delta programme.** Polynomial solvability for
every fixed `Delta` is a weaker statement than the objective above and does
not by itself imply `P = NP`. The standard vertex-cover formulation has
`Delta(M_G) >= 2^{floor(n/3)}`, since `m` vertex-disjoint triangles give a
block-diagonal submatrix of absolute determinant `2^m`, so vertex cover is
not a bounded-`Delta` family. More generally, if every fixed `Delta` admits a
polynomial algorithm then either `P = NP` or no NP-hard language reduces to
bounded-`Delta` instances; the two alternatives are exhaustive, so a proof of
the Shevchenko conjecture would not prove `P = NP`. Conversely a polynomial
size bounded-`Delta` formulation of any NP-hard problem would refute the
conjecture and prove `P = NP`. This also corrects a tempting error: vertex
cover does not have `Delta = 2`. See
[geometric note 18](geometric/notes/18-bounded-delta-cannot-capture-np-hardness.md).

## Geometry, covering, and Triangle Vertex Deletion

**Proved determinant identities.** For the private-witness graph built from
a triangle-free graph H, its triangle incidence matrix is [B_H | I],
Delta = 2^ocp(H), and the minimum special-cycle transversal equals
oct(H). This gives Delta = 2 with unbounded transversal on Escher-wall
families, refuting C8d, C8g, and C8i. An explicit finite certificate and
the independent later combinatorial audit are in
[geometric note 12](geometric/notes/12-c8d-refutation.md) and
[combinatorial note 13](combinatorial/notes/13-round-5-c8d-audit.md).
C8h is unconditionally open; the source reduction shows it is incompatible
with UGC under the usual P != NP assumption. See
[geometric note 13](geometric/notes/13-c8g_i-and-private-witness-tractability.md).
**Proved C8f equivalence sharpening:** for triangle-incidence matrices, total
unimodularity implies odd-hole-freeness because odd cycles have determinant 2,
so C8f ("no special odd cycle iff TU", with "special odd cycle" pinned to the
odd-hole condition where witness vertices need not be distinct) is an
equivalence whose open direction is the converse, verified exhaustively through
`n = 6` in
[the C8f note](combinatorial/investigations/c8f-special-odd-cycles-and-tu.md).

**Proved restricted algorithms.** On the private-witness family, weighted
TVD has an exact objective-preserving reduction to weighted stable set;
bounded Delta bounds odd-cycle packing and the cited fixed-packing
algorithm applies. A fixed number q of core triangles is tractable at fixed
Delta by Kober's two-sparse-most theorem and by an explicit 3^q branch.
Further proved classes include private triples plus arbitrary pair rows,
rank-two-column covering via maximum-weight matching, bounded interaction
treewidth, supplied bounded interfaces, and cyclic-window covering
programs. The triangle-ring family has unbounded q at Delta = 3 and a
constant-state weighted dynamic program. Detailed source-branch proofs are
in [notes 13–15](geometric/notes/README.md); the later combinatorial
audit and expanded span-window result are in
[combinatorial note 14](combinatorial/notes/14-round-5-reductions.md), [note 17](combinatorial/notes/17-round-5-decomposition.md), and [note 18](combinatorial/notes/18-round-5-representation.md).

**Proved covering integrality implication.** Balanced 0/1 matrices have
integral covering polyhedra by Fulkerson–Hoffman–Oppenheim. The converse
requires integrality for every submatrix; integrality of one full covering
polyhedron is not enough.

## CG rank and sequential proof length

**Externally established.** Every rational polytope in the 0/1 cube has
polynomial Chvatal-Gomory rank. Eisenbrand–Schulz give O(n^2 log n);
Del Pia gives a sharper quadratic upper bound, and Rothvoss–Sanita give a
matching quadratic-order lower bound for maximum rank. Rank counts
simultaneous closure rounds, not the number of inequalities in a sequential
proof. Optimizing over the first CG closure is NP-hard, including for
polytopes in the cube.

**Externally established lower bound for a restricted proof system.**
Pudlak's clique-coloring family requires superpolynomially many lines in
every sequential Gomory–Chvatal refutation, without a coefficient-size
restriction. The tableau Gomory cuts in this repository are CG cuts after
integral slack substitution, so the lower bound rules out a polynomial
line-count bound for a solver that proves infeasibility solely by such a
trace on that family. It is not a lower bound on unrestricted algorithms.
See [geometric note 17](geometric/notes/17-pudlak-proof-length-and-escape-routes.md)
and the corrected [round-2 theorem note](combinatorial/notes/04-theorems-round-2.md).

**Proved arithmetic bound.** After T tableau Gomory cuts, derived row
coefficient bit length is O(B0 + T log(m+T+1)). This controls coefficient
growth conditional on T; it gives no polynomial bound on iteration count.
Exact derivation and scope are in
[geometric note 17](geometric/notes/17-pudlak-proof-length-and-escape-routes.md).

## Algebraic direction

Exact generating-function, bounded-slack, mixed-radix, and lattice-embedding
identities are established with counterexamples to several proposed
algorithmic consequences. The algebraic audit distinguishes valid
identities from exponential dense state spaces, modular aliasing, and
unproved optimization steps. For Subset Sum, fixed finite-modulus views and
bounded-degree exact symmetric-moment views have proved indistinguishability
barriers; ideal moment pairs reach the maximal `n-1` moment budget for item
counts 2–6 by explicit repository witnesses, and for every item count
`n <= 10` and `n = 12` by the reported PTE literature plus the proved
target-separation transform. Sizes 11 and 13 and above remain open. These
are limits of named encodings, not lower bounds for unrestricted algorithms.
See the [algebraic claim audit](algebraic/AUDIT.md) and
[moment/residue barrier proof](algebraic/investigations/moment-and-residue-barriers.md).

**Proved exact reduction and tractable class for SUBSET-SUM.** Gcd-normalise,
sort, and split greedily into an absorbed part `B` with `sum(B) = [0, R]` and a
stalled part `C`. Then `t` is a subset sum iff some subset sum of `C` lies in
`[t - R, t]`, exactly. This decides in polynomial time whenever `|C| = O(log n)`
or `sum(C)` is polynomially bounded. The residual case is NP-hard: the
answer-preserving map `(a,t) -> (2a, p ; 2t)` for an odd prime `p` not dividing
`gcd(a)` forces minimum element at least 2 and gcd 1, after which the greedy
absorbs nothing. See
[completeness radius](algebraic/investigations/completeness-radius.md).

**Proved limit on compact infeasibility certificates.** A certificate system for
BIP infeasibility with polynomial-size certificates and deterministic
polynomial-time verification gives `NP = coNP`; with polynomial-time
construction it gives `P = NP`. The canonical inverse-Nullstellensatz candidate
is circular: its certificate exists exactly when the instance is infeasible, and
its compact description `1/f` presupposes that. See
[certificate limits](algebraic/investigations/certificate-limits.md).

**Proved Boolean-ideal characterization and restricted trace compilers.** Over
`F_2`, `F_2[x]/<x_i^2+x_i>` is the ring of functions on the Boolean cube, so a
BIP predicate is infeasible exactly when it belongs to this ideal. One-variable
division and simultaneous interpolation construct exact multipliers and the
multilinear residual with exponential general bounds; definitional gate
variables can be removed with polynomial circuit overhead but leave the same
input-only residual. Candidate-side local proof traces give exact compilers for
LP-infeasible instances with integer Farkas certificates, bounded-treewidth
instances, guarded explicit modular-equality contradictions, and some
low-support carry contradictions. No unrestricted completeness or polynomial
bound is established. See the
[consolidated Boolean-ideal audit](algebraic/investigations/boolean-ideal-baseline.md).

**Proved compact coefficient-bit representation, coNP-complete residual.** A
single-row binary Subset Sum feasibility predicate has a polynomial-size
bit-sliced transfer-circuit representation that preserves each item's choice
across all coefficient bits. Zero-testing this circuit family is coNP-complete;
the compact representation alone is not a solver. An explicit partial-sum graph
can construct exact local certificates but is exponential in the worst case.
Finite candidate-evaluator results remain empirical.

**Proved Stage-4 synthesis (CCED, Extended Frege p-simulation, and exponential separations).**
Combining symbolic elimination, compositional state DAGs, and deterministic
`IdealProofTrace` over `F_2` yields the Certified Compositional Elimination-DAG
(CCED) mechanism: XOR-merged shared state wires and balanced binary XOR
segment-tree Partition-of-Unity propagation compile every infeasible CCED DAG
into a verified `IdealProofTrace` of length
`O((|V|+|E|)(mW + log(|V|+2)) + m n^2 W)` (zero PIT, zero rational denominators,
reusing existing ripple-carry adder gates) and project it to exact input-only
`F_2` multipliers `T(x) = sum_i Q_i(x)(x_i^2+x_i)`. With opposing-row overflow
pruning, monotonic inequality `SAT`-clamping, and completeness-radius ordering,
CCED unifies LP-Farkas, Mod-`q` splits, divisibility-free overlap DAGs (fixing
the archived `overlap.py` verifier defect via formal `IdealProofTrace.verify()`),
completeness-radius absorption, and power-of-2 carry pruning. Furthermore:
(1) `IdealProofTrace` over `F_2` with Tseitin extension gates p-simulates
Extended Resolution and hence Extended Frege (using Cook–Reckhow 1979),
escaping Pudlák's Cutting Planes bound, Polynomial Calculus degree bounds, and
the `Omega(2^{sqrt(L)})` rational `Q`-denominator bound; (2) on the explicit
shifted-ternary family `F_k` (`a_i = (3^{2k+1}+1) + 3^{i-1}`, `t = k(3^{2k+1}+1)+2*3^k`),
Certified Split-and-Reduce + CCED achieves an unconditional exponential
separation (`O(k)` states and `poly(L)` verified trace lines vs `>= 2^k - 2`
live states for every exact partial-sum/overlap DAG under every variable order);
and (3) on the toroidal grid 3-XOR 3-SAT family `H_r` (`n=3r^2`, `m=8r^2`,
LP-feasible at `1/2`, zero equalities, treewidth `Omega(r)`), local `<=4`-variable
symbolic `F_2` extraction + Gaussian elimination compiles a verified
`IdealProofTrace` in `O(r^4)` lines. See
[Stage 4 constructive synthesis](algebraic/investigations/stage4-constructive-synthesis.md).

## Certified layered elimination and its width barrier

**Proved exact width.** For a Boolean function `f`, a fixed variable order,
and the cut matrix `H_i(f)[u,v] = f(uv)`, the minimum width at cut `i` of a
layered linear program over `F_2` computing `f` is exactly `rank H_i(f)`.
A deterministic forward/backward basis reduction attains the bound
simultaneously at all cuts. The cut-rank width `W` is therefore canonical,
not a compiler-specific artifact. Proof in
[the Stage 4 synthesis note](algebraic/investigations/stage4-certified-layered-synthesis.md).

**Proved parameterized compiler.** Symbolic elimination, the gatewise
compositional state DAG, and the Boolean-ideal trace
`C + P = sum_i Q_i (X_i^2 + X_i)` combine into a total deterministic compiler
for every BIP. It returns an optimal assignment or an infeasibility refutation
with a locally checkable trace in bit cost `poly(L,W)`, where `W` is the
maximum cut rank over all source-gate functions and `W <= 2^{floor(n/2)}`.
The compiler is polynomial on bounded pathwidth, polynomial carry chains,
fixed column types, and block-separable instances; the carry-chain product
bound reduces to the maximum frontier.

**Proved representation barrier.** The permutation-matrix family `J_k` has
`k^2` variables, one equality with `O(k log k)`-bit positive weights, and
input length `Theta(k^3 log k)`. For every variable order, some cut has rank
at least `2^{floor(k/12)}`; the compiler's bit cost is
`2^{Omega((L/log L)^{1/3})}`. The exponential width cannot be removed by any
order or division-free circuit over the original variables. The family is
trivially feasible, so this is not an NP-hardness result and does not
establish `P != NP`. It refutes the no-auxiliary layered-linear mechanism as
a polynomial-time BIP algorithm; the Stage 5 result below extends this to all
exact deterministic prefix summarizations and bounded-auxiliary layered
extensions.

**Proved order-decomposition limit.** The barrier does not depend on
linearity or on the field. Any exact deterministic method that reads the
variables in a fixed order and summarises each prefix by a state, with the
state determining the answer on every completion, needs `2^{Omega(k)}`
states at some cut on `J_k` in every order. Any exact existential extension
with `t` auxiliary bits and layered width `w` satisfies
`t + log_2 w >= Omega(k)` on `J_k`. Because `J_k` is solvable in polynomial
time by minimum-cost assignment, the set of instances the mechanism decides
in polynomial time is a strict subset of `P`. The mechanism therefore cannot
decide all of `P`, and no amount of work inside order decomposition can yield
the target algorithm. Detail in
[the Stage 5 note](algebraic/investigations/stage5-order-decomposition-limits.md).

**Proved sharpened rank.** The balanced-cut rank of `T_{J_k}` is
`2^{Theta(k)}`. Every order and every cut satisfy
`rank <= C(2k,k) <= 4^k`: a live prefix has every base-`B` row and column
digit in `{0,1}`, and distinct live prefixes have distinct digit vectors. The
row-major order attains `C(k,k/2)` for even `k` and
`C(k+1,(k+1)/2)-1` for odd `k`, i.e. `2^{k-o(k)}`. Exact values for
`k = 3..11` are `5, 6, 19, 20, 69, 70, 251, 252, 923` in row-major order
and `5, 14, 42, 132, 429, 1430, 4862, 16796, 58786` in diagonal order; the
latter are the Catalan numbers on the measured range. The Stage 5 growth-rate question is resolved in favour of
`2^{Theta(k)}`, not `2^{Theta(k log k)}`. An adversarial audit confirms the
four Stage 5 theorems, corrects two presentation defects, and packages the
family as the `J_k` gate. See
[the audit](algebraic/investigations/stage5-adversarial-audit.md) and
[`jk_filter.py`](algebraic/experiments/jk_filter.py).

**Proved Stage-5 non-order-based certified reductions (clears `J_k` into `IdealProofTrace`).**
Global carry-free radix / mixed-base unpacking (power-of-2 bit-block scan in
`O(n L)` plus arbitrary integer radix peeling via pairwise/suffix gcds with
strict no-carry check `sum(w_i mod M) < M`), composed with exact `O(k^3)`
Birkhoff/Hungarian primal-dual assignment & Hall-violator extraction, unpacked
LP/Farkas, unpacked Mod-`q`, and unpacked local `<=5`-var `F_2` symbolic
extraction (`stage5_non_order_certifier`), clears `J_k` (canonical `c = 0`,
arbitrary weighted `c != 0`, and every infeasible bipartite subgraph / Hall
violator `J_k_hall`, in both power-of-2 and arbitrary integer bases `B > k`)
in deterministic polynomial time without variable ordering or prefix state
DAGs. Direct zero-carry bit-block decomposition inside `BitSliceBuilder` and
4-Farkas/4-bridge arbitrary-radix peeling compile both Hall infeasibility
(`T in I_n`) and Hungarian dual global optimality (`T * [c^T x <= C* - 1] in I_n`)
directly into deterministically verified `IdealProofTrace` certificates of
polynomial size over `F_2`. The next concrete separating family inside `P` is
proved to be the non-bipartite Tutte-barrier matching family `T_r` (`4r+6`
vertices, infeasible, LP-feasible even unpacked, admitting an explicit integer
`Z`-solution so Mod-`q`/SNF blind). See
[Stage 5 non-order certified reductions](algebraic/investigations/stage5-non-order-certified-reductions.md).

**Proved post-`J_k` non-bipartite matching gate (`M_k` and `T_r`).** Two
independent constructions converge on the non-bipartite matching / Edmonds
blossom boundary inside `P`. Besides the infeasible Tutte-defect-2 family `T_r`
above, the feasible family `M_k` is perfect matching on `K_{2k}` under the
carry-free encoding `sum_e (B^a + B^b) x_e = sum_v B^v` with `B > 2k-1`. It has
`n = k(2k-1)` variables, input length `Theta(k^3 log k)`, is decidable in
polynomial time by the blossom algorithm, and has an explicit pairing witness.
Its cut rank equals the number of vertex subsets covered by a prefix matching
whose complement is covered by a suffix matching; at the cut after the `k(k-1)`
inside-half edges of the `splitclique` order the rank is at least
`2^{floor(k/2)}` for every `k`, and every order satisfies `rank <= 2^{2k-1}`.
The degree-constraint LP is fractional: the half-integral point on two disjoint
triangles satisfies every degree constraint, violates the odd-set inequality for
`{0,1,2}`, has no perfect matching in its support, and has an integrality gap
of exactly one. Thus a candidate that clears `J_k` through the Birkhoff
polytope fails `M_k` and `T_r`. See
[the Stage 6 note](algebraic/investigations/stage6-blossom-gate.md) and
[`mk_filter.py`](algebraic/experiments/mk_filter.py).

**Measured, adaptive branching.** On `J_k` and its infeasible relative, two
standard adaptive order heuristics (most-constrained-variable and
degree-ordered) do not reduce the decision tree: node counts grow `16, 70,
355, 2116, 14674, 116446` for `k = 3..8` with increasing ratios, and the
heuristics track or worsen that. Matching-aware propagation (Hall's condition)
decides at the root in one node. This is *empirical* on four rules and does not
prove that no adaptive strategy succeeds; see
[the Stage 6 report](algebraic/investigations/stage6-report.md).

**Proved characterization and barriers for target-dependent answer-preserving Subset Sum LP reductions.**
Dropping coordinate projection and allowing target-dependent LPs escapes
non-uniform extension-complexity lower bounds (`M_k` requires `2^{Omega(k)}`
projecting facets by Rothvoss 2017, yet admits `O(1)` non-uniform answer-only
LPs and a uniform `poly(L)` reduction via unpacking + Edmonds blossom), while a
uniform deterministic `poly(L)` reduction from arbitrary binary-encoded Subset
Sum to rational LP feasibility remains equivalent to `P = NP`. Two explicit
target-dependent reductions separate size blowup from soundness:
(1) the pruned residual network-flow LP `L_flow(a, t)` preserves both YES and NO
universally and has `poly(L)` size when `|C| = O(log L)` or `sum(C) = poly(L)`,
but requires `>= C(k, k/2) = 2^{Theta(sqrt(L))}` live states on an explicit
sorted gcd-1 family; and
(2) the uniform `poly(L)`-size coupled hybrid LP `L_{hybrid, r}(a, t)`
(completeness-radius + carry-free radix unpacking + full-adder `0/1`-hull LP +
level-`r` Sherali–Adams) is universally complete and exact when `|C| <= r` or
`A_unp` is totally unimodular (`J_k`, `J_k_hall`), but fails soundness on
`a = (1, 3), t = 2` (carry hull alone), carry-entangled `a = (2, 3, 4, 7), t = 8`
(`r = 1`), and the generalized Tutte-barrier Subset Sum family `T_{1, 2r+2}` for
every fixed `r >= 1`. By Farkas duality, soundness of any syntactically sound
polynomial-basis template LP `L_T(a, t)` is equivalent to uniform
polynomial-basis Positivstellensatz completeness (`Missing Lemma 5.2`). See
[target-dependent Subset Sum LP feasibility](algebraic/investigations/subset-sum-lp-feasibility.md).

**Proved blossom-cut recovery on sub-doubling parity-conflict carry-entangled Subset Sum (`K_{EC-1}`) and exact `n = 4, 6` boundaries.**
Under the Cut-Polytope isomorphism `e_{*,i} = u_i, e_{i,j} = u_i + u_j - 2 y_{ij}`
on `K_{q+1}`, `SA_1` supplies only the `4 C(q, 2)` apex-rooted triangles, omitting
the `4 C(q, 3)` unrooted `{0, 1/2}`-Chvátal–Gomory triangle blossom cuts (which by
chord induction generate all `2^{Theta(q log q)}` odd-cycle blossom cuts of
`CUT(K_{q+1})` and admit an exact `O(q^3)` Barahona–Mahjoub signed-2-lift
separator). Augmenting `L_{hybrid, 1}` with unary/pairwise conflict fixing,
the `4 C(q, 3)` odd-cycle blossom cuts, global cardinality hypermetrics, and
bit-0 carry-parity blossom cuts yields `L_blossom(a, t)` (`O(L^2)` vars, `O(L^3)`
rows, `O(L^5)` construction bit ops), which recovers exact two-way Subset Sum
feasibility on the `O(L^3)`-bit recognizable carry-entangled class `K_{EC-1}`
(certified sub-doubling carry-entanglement across all `2 <= M <= max C`,
complete halved even core `E/2`, and odd threshold `o_0 + o_1 > t'`), strictly
separating `L_blossom` from `L_{hybrid, 1}` across the stationary infinite family
`w^(k) = (2, 3, 4, 8, ..., 2^{k+1}, 2^{k+2}-1), t^(k) = 2^{k+2}` (`k >= 1`).
Outside `K_{EC-1}`, odd-cycle blossom cuts alone fail at `n = 4` on
`w = (4, 5, 6, 7), t = 8`, and full `L_blossom` fails at `n = 6` on
`w = (3, 4, 7, 8, 11, 12), t = 17` (denominator-508 rational witness). See
[blossom inequalities on carry-entangled Subset Sum](algebraic/investigations/blossom-carry-entangled.md).

**Proved bilateral cut-grouping collapse of the pruned-flow blowup family, universal partitioned-sumset invariance, and scalable dissociated frontier barrier.**
On the pruned-flow blowup family `(a_exp^(k), t_exp^(k))` (`k = 2m >= 2`,
`L = Theta(k^2)`) and its live-prime strengthening `(a_live^(k), t_exp^(k))`
(`p_live < t_exp^(k)`), the sorted middle cut `L_cut | R_cut` contains an
explicit `C(k, k/2) x C(k, k/2)` identity submatrix (`Lemma 1.1`), forcing
`>= C(k, k/2) = 2^{Theta(sqrt(L))}` middle-layer states in `L_flow` and in
every fixed-cut Myhill–Nerode summary without cross-cut regrouping. The
deterministic Bilateral Cut-Grouping and Elimination algorithm (`BCGE`)
maintains a Partitioned-Sumset Window State `S = (G, [tau_min, tau_max],
x_fixed, F)` whose answer-preserving invariant `P(S)` and LIFO witness
reconstruction hold universally on all signed inputs `(a, t) in Z^n x Z`
(`Theorem 3.2`). Its polynomial reduction engine `BCGE-Reduce` (bilateral
capacity-window pruning, global GCD + completeness-radius absorption,
singleton and hierarchical cross-cut pair external-GCD grouping under
`|S_{ij}| <= |I_i| + |I_j| + 1`, sumset-collision coalescing, and non-carrying
quotient-remainder pruning) runs in `O(n^5 L^2) subseteq O(L^7)` bit operations
with `sum_r |S_r| <= 2n < 2L` (`Theorem 4.1`), collapsing `(a_exp^(k), t_q^(k))`,
`(a_live^(k), t_q^(k))`, and Stage 4's `F_k` in `O(k)` live entries without
entering Phase-5 frontier enumeration (`Theorem 2.2`, `Proposition 2.3`).
However, the shifted-binary dissociated family `D_k` (`w_i^(k) = 2^{2k-1} +
2^{i-1} - 1` for `i=1..2k`, `t_no^(k) = k * 2^{2k-1} + 1`, `k >= 4`) has `2^{2k}`
distinct subset sums, external GCD `1` for all `|P| <= k - 1`, carry-entanglement
across all `2 <= M <= sum w_i^(k)`, stalls `BCGE-Reduce` at Round 1, and forces
`>= 2^k - 2k - 2 = 2^{Theta(sqrt(L_k))}` Phase-5 frontier states across **every**
balanced cut (`Theorem 4.3`). See
[bilateral cut-grouping and elimination](algebraic/investigations/bilateral-cut-elimination.md).

## Experiments

Exhaustive finite scans, randomized checks, and stored counterexamples
validate the tested implementations and examples only. They do not prove a
universal structural claim or a polynomial-time algorithm. The evaluator
and verification scope are recorded in
[combinatorial verification](combinatorial/VERIFICATION.md) and the
[geometric migration verification](geometric/VERIFICATION.md).
