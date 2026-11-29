# Research program

Investigate whether exact polynomial-time algorithms exist for binary
integer programming (BIP), i.e. whether the class of problems

    min c^T x  subject to  A x <= b,  x in {0,1}^n          (BIP)

with integer coefficients is decidable in polynomial time in the input
bit length. An affirmative answer implies P = NP, so the program is
equivalently an attack on P versus NP from the integer programming
side.

## Protocol

Iterate the following cycle, recording every step in this directory
and in the persistent record store.

1. Formulate a precise, falsifiable conjecture.
2. Implement a candidate algorithm that embodies it.
3. Evaluate the candidate with the independent framework: the exact
   brute force reference for n <= 20, verdict classification, and
   counterexample archiving. The evaluator is never modified and
   verification criteria are never weakened.
4. Analyze every counterexample and every unresolved case.
5. Attempt a correctness proof and a worst-case bit complexity
   analysis; prove whatever partial statements hold.
6. Record findings, failures, and unresolved obstacles.

Empirical success is never treated as mathematical proof. A candidate
whose claimed running time is polynomial must come with a proof; a
candidate that is only exact on a subclass must name the subclass and
prove exactness there.

## Barrier map

Three known obstructions shape the search space.

Hardness anchor
    Subset sum with n variables and B-bit coefficients reduces to a
    two-row BIP: a x <= t and -a x <= -t. Subset sum is NP-complete,
    and the reduction is polynomial. Therefore any exact algorithm for
    BIP that runs in polynomial time in the bit length must in
    particular solve subset sum in poly(n, B) time. The framework
    knapsack family is exactly this shape, so it is the first
    falsification target for any claimed polynomial-time candidate.
    This anchors the program: no candidate can avoid the knapsack
    family.

Extension complexity
    The convex hull of feasible points of a BIP, conv{x in {0,1}^n :
    A x <= b}, in general admits no polynomial-size linear extended
    formulation. Known results: Yannakakis (1991) for symmetric
    formulations; Fiorini, Massar, Pokutta, Tiwary, de Wolf (2015) for
    the TSP, cut, and correlation polytopes; Rothvoss (2017) for the
    perfect matching polytope, extension complexity 2^{Omega(n)}.
    Consequence: a candidate whose correctness relies on solving an LP
    over a polynomial-size extended formulation of the 0/1 hull cannot
    work for general BIP. The framework matching family is totally
    unimodular (the LP is integral there), while the odd_cycle and
    vertex_cover families witness the integrality gap of the natural
    relaxation. Candidates in this program never argue through the LP
    hull unless the polytope is provably integral.

Rounding from the relaxation
    The LP relaxation optimum is generally fractional, and the gap
    families above show rounding cannot be made exact by local fixes.
    Any candidate that begins from the LP relaxation must therefore
    cross the integrality gap by an argument stronger than the
    relaxation itself.

## Conjecture register

C0 (the standing target)
    There exists a deterministic algorithm that solves BIP exactly in
    polynomial time in the input bit length. Open. All subsequent
    conjectures are attack plans toward or against C0.

C1 (single-row residue triviality)
    For a single constraint a x <= b, every sound residue-class
    certificate of infeasibility is equivalent to the trivial
    minimum-weight check min_x a x > b. Proved as Theorem 1 in
    01-theorems-round-1.md. Status: proven.

C2 (pigeonhole rigidity, corrected)
    For the pigeonhole BIP, no pair-residue certificate fires for any
    modulus, but certificates over larger row subsets do fire once
    p >= k + 2, by residue separation of the occupancy values; the
    full-row table has size p^{Theta(sqrt n)}, subexponential in n.
    Proved (corrected) as Theorem 2. Status: proven in corrected
    form; the original two claims were refuted by audit with
    explicit counterexamples.

C3 (modular occlusion)
    For every finite set of moduli there exist two subset-sum
    instances, one solvable and one not, that are indistinguishable
    through coefficients and targets reduced modulo each modulus.
    Consequently no decision procedure whose output depends only on
    such residue data can decide subset sum. Proved as Theorem 3.
    Status: proven.

C4 (DFT counting tradeoff, refuted)
    The conditional O*(2^{n/5.2}) subset-sum algorithm via
    finite-field DFT residue counting is false: residue counts cannot
    certify solutions (aliasing, Theorem 8), and the modulus search
    costs at least 2^{n/2} poly(n) even under GRH. Refuted by the
    round 3 audit, notes/07-audit-o1.md. What survives: the
    DFT identity, the exactness condition q > 2^n, and a polynomial
    time one-sided NO certificate (residue_no_certifier).

The round 2 register lives in 04-theorems-round-2.md: C5 (exact
rational simplex, proven), C6 (CG rank of the stable set polytope of
K_n is ceil(log_2(n - 1)), proven), and C7 (poly-round CG closure
completeness, refuted by the exponential-rank barrier).

The round 4 register lives in 08-round-4-plan.md and
09-theorems-round-4.md: C8 (triangle vertex deletion is poly-time
for fixed Delta on totally Delta-modular triangle incidence
matrices), C8a (clique obstructions, corrected after the census
refuted omega <= Delta + 1), C8b (packing bound over disjoint
triangle vertex sets, proven), C8c (balanced <=> integral covering
polytope, classical), C8d (transversal <= Delta, the open reduction
step; verified exhaustively through n = 7), C8e (determinant
structure catalogue, open), C8f (no special odd cycle implies TU
for triangle hypergraphs; verified through n = 7, open).

Round 5 audit, notes/13-round-5-c8d-audit.md. The limit of
the determinant-only approach is now settled:

C8d is REFUTED. A triangle-free graph H with odd cycle packing p
gives a penalty graph G_H whose triangle matrix is [B_H | I], so
Delta(G_H) = 2^p and the special cycle transversal is the odd cycle
transversal of H. Subdividing K_5 gives Delta = 2 with transversal 3.
Disjoint unions multiply Delta and add tau, so k copies give
Delta = 2^k and tau = 3k: that refutes tau <= Delta for k <= 3 and
refutes C8i for k >= 3, but not a general tau <= f(Delta).

C8g is REFUTED. The twisted wall of order (3,4) has Delta = 2 and a
feasible dual certificate of value 64/25 for the fractional special
cycle transversal.

C8i is REFUTED. Delta = 2 with transversal 4 violates
Delta >= 2^floor(tau/2).

C8h SURVIVES (tau <= 3 tau*_spec), worst observed ratio 25/16, but
it is no longer sufficient for anything because its premise C8g is
the part that fails.

Two further routes fail and are recorded so they are not retried:
bounded Delta does not bound treewidth (a k x k grid plus one
same-parity chord has Delta = 2 and treewidth >= k), and the natural
covering LP is not exact at Delta = 2 (120 of the 747 graphs with
Delta = 2 on at most six vertices have a strict gap).

Round 5 phase 2, notes/14-round-5-reductions.md. Constructive
reductions toward C8, with proofs rather than obstruction bounds:

Lemma 5.1 (private-vertex conversion): if v lies in exactly one
triangle {v,a,b} and w_v >= min(w_a,w_b), then replacing that triangle
by the pair {a,b} and deleting v preserves the optimum exactly.
Lemma 5.2: a row that is a strict superset of another row is
redundant. Lemma 5.3: a unit row forces its vertex.

Theorem 5.4: iterating these rules terminates, preserves the optimum,
and yields an instance whose matrix is a submatrix of A_T(G), so
Delta never increases. Corollary 5.5: if no three-non-zero row
survives, TVD is equivalent to a minimum weight vertex cover problem
with two non-zeros per row and maximum subdeterminant at most
Delta(G), hence solvable in strongly polynomial time for fixed Delta
by Kober, arXiv:2411.15282, Theorem 4. Verified exact on all 27,639
graphs with at most six vertices, in both unit and random weights,
with zero failures.

Lemma 5.7 (line graphs, corrected in phase 3): for triangle-free G
the triangle matrix of L(G) has one row per triple of edges at a
common vertex, so it has three non-zeros per row and is never an
incidence matrix. The identity A_T(L(G)) = B_G^T holds exactly when
every degree is three; it then gives Delta = 2^ocp(G) and a minimum
edge cover. Minimum degree three is still not enough: a degree-four
vertex supplies a J_4 - I_4 block, so Delta >= 3 with ocp = 0, as
K_{1,4} and K_{4,4} witness. The phase 2 claim was false and is
retracted.

Round 5 phase 3, notes/15-round-5-dominance.md. Constructive
tractability results with proofs:

Theorem 5.8 (column dominance). If every row through v also contains
u and w_u <= w_v, deleting v and shrinking its rows preserves the
optimum exactly. Private-vertex conversion is the special case of a
one-row support, so this strictly generalizes the phase 2 rule, and
it is the rule that does the work: with it the reduction solves 23,029
of the 27,639 graphs on at most six vertices outright and leaves only
1,984 unclassified, of which 15 are at Delta = 2. Exactness checked on
all of them in unit and random weights, zero failures.

Theorem 5.9 (degree-two instances are edge covers). If every vertex
lies in at most two triangles, TVD equals the minimum weight edge
cover of the graph whose nodes are the triangles and whose tokens are
the instance vertices, hence is polynomial. The hypothesis involves no
bound on Delta at all, so this is an unconditional polynomial class.
Verified on the 14,983 instances on at most six vertices that satisfy
it, zero failures.

Theorem 5.10 (bounded Delta bounds the clique number).
Delta(G) >= 3^floor(omega(G)/4), so omega <= 4 log_3 Delta + 3.
Verified on all 5,209 graphs on at most six vertices with clique
number at least four, zero violations. Contrast with phase 1: at
Delta = 2 the treewidth is unbounded but the clique number is at most
three.

Corollary 5.11. Delta multiplies over disjoint unions, so at most
log_2 Delta components are non-totally-unimodular. This is the
corrected form of the phase 1 union argument: multiplicativity
destroyed the refutation of tau <= f(Delta) and instead bounds how
many components carry determinant mass.

Round 5 phase 4, notes/16-round-5-cores.md. Condition (S) is
attacked directly, and its most natural form is refuted.

Theorem 5.12. Bounded Delta does NOT bound the irreducible core.
For k divisible by 3 and k >= 9 the ring C_k^2 has Delta = 2, every
vertex in exactly three triangles, no dominated column and no
subsumed row, so the core is the whole instance: arbitrarily large at
Delta = 2. C_9^2 and C_12^2 verified exactly (9 and 12 vertices,
Delta = 2, zero conversions). The hoped-for bound "irreducible and
Delta <= D implies |V(core)| <= f(D)" is therefore false, and with
it the brute-force-the-core route to a complete theorem.

Theorem 5.13 (block decomposition). Triangles lie inside blocks, so
Delta is the PRODUCT of the block values and TVD is at most the sum.
Verified on all 1,255 small graphs with two or more triangle-carrying
blocks, zero violations. Consequence: at most log_2 Delta blocks have
Delta >= 2, and every other block is totally unimodular and solved by
one covering LP. TVD is not additive over blocks, because blocks share
cut vertices; only the inequality holds.

Theorem 5.14 (bounded bandwidth). If the vertices admit a cyclic
order in which every triangle occupies at most L consecutive
positions, TVD is exact in time O(2^(2L) m n), by a DP whose state is
the first and last L - 1 bits. Verified on C_k^2 for k = 7, 8, 9, 12
in unit and random weights. This rescues Theorem 5.12, since the
rings have bandwidth 3.

Theorem 5.15 records the resulting proven class: reduction, Kober
(2 nonzeros per row), edge cover (2 nonzeros per column), TU blocks,
block decomposition, and bandwidth. Each step is exact and polynomial
for fixed Delta. The theorem is conditional on the procedure
terminating, and the general fixed-Delta question remains open.

Two structural parameters are now ruled out as carriers of the
theorem: treewidth (unbounded at Delta = 2, phase 1) and core size
(unbounded at Delta = 2, Theorem 5.12). The surviving positives are
decomposition based.

Round 5 phase 5, notes/17-round-5-decomposition.md.
The ring structure is completed analytically, the penalty family is
resolved, and a second obstruction family is found. The phase 6
revision corrects the penalty citation and the bandwidth hypothesis;
all statements are now labelled PROVED or COMPUTED.

Theorem 5.12a-e (ring determinants). For M_k = I + P + P^2 the
eigenvalues give det M_k = 3 when gcd(k, 3) = 1 and det M_k = 0 with
rank k - 2 when 3 | k; the null space is the 3-periodic zero-sum
vectors. (I - P) M_k = I - P^3, so the column differences are the
totally unimodular oriented incidence of the step-three cycle. For
3 | k every (k-2)-minor equals the product of the two 2x2 null-basis
minors on the deleted pairs, so every maximal minor is +-1. These
parts are PROVED. The values Delta(C_k^2) = 2 for 3 | k (k >= 9) and
3 for gcd(k, 3) = 1 (k >= 7) are PROVED as lower bounds (special
5-cycle of determinant 2; full determinant 3) and COMPUTED as upper
bounds: exhaustively for k <= 9, by small sizes plus all maximal
minors plus sampling through k = 18. The upper bound on the
non-maximal minors is a computational observation, not a theorem;
this gap is stated explicitly. Theorem 5.12f: C_k^2 is irreducible
for every k >= 7 (PROVED), so the core is the whole instance; this
covers the k = 15 case that timed out in phase 4 and adds the
Delta = 3 residue class.

Theorem 5.16 (penalty family tractable, corrected). The transversal
identity is PROVED and self-contained: for any odd cycle transversal
X of H, mvc(H) = min over T subset X of |T| + |N(X-T) outside X| +
bipartite mvc of the residual, by Konig. The phase 5 premise that
ocp <= p implies an odd cycle transversal of bounded size is
RETRACTED: Lovasz and Schrijver's Escher walls have ocp = 1 and
oct = Omega(sqrt n), and Reed's theorem is the correct dichotomy
(large oct at small ocp forces a large Escher wall). The correct
tractability theorem is Fiorini, Joret, Weltge and Yuditsky,
arXiv:2106.05947: weighted stable set, hence vertex cover, on graphs
with at most k vertex-disjoint odd cycles is polynomial for every
constant k (previously known only for k <= 1), via the
Kawarabayashi-Reed OCT algorithm in the small-oct case and Escher
wall structure otherwise. So the penalty family is polynomial at
every fixed Delta = 2^p, through FJWH, not through a bounded
transversal. The identity is verified on all 33,861 graphs on at
most six vertices, zero failures, and the census shows ocp = 1
implies oct <= 3 at n <= 6 with K_5 as the worst case; the census
constant does not extend because Escher walls are large.

Theorem 5.17 (guessed deletions). If a set X exists such that every
row projects onto V - X inside the window condition (span), then the
covering problem is exact in O(2^|X| 2^(2w) m n): guess X, delete
the rows it hits, force projected unit rows, and run the window DP.

Chorded rings (second obstruction, then resolved by span). C_k^2
plus the chord (0, 3) is irreducible with Delta = 4 (exhaustive for
k <= 9) and unbounded size, and no cyclic order makes every row an
interval of length at most 5 for k = 8, 9 (exhaustive over all
orders; a fact about cyclic-interval orders). The interleaved order
0, 1, k - 1, 2, k - 2, 3, k - 3, ... gives every chorded ring span
at most 6 (cycle edges span 2, square edges span 4, chords span at
most 6), so the corrected window DP at w = 6 solves the whole
chorded family directly and unconditionally: no guessing, no bound
on the chord count, no determinant bound. Verified for k = 7..12
with one chord and k = 12, 15, 16 with two chords, unit and random
weights, zero failures. Theorem 5.18 remains true as a determinant
fact: a chord (a, a+3) completes K_4 on {a..a+3}, whose four
triangle rows give a J_4 - I_4 block of determinant 3, so c disjoint
chords give block diagonal minors of determinant 3^c; two chords at
distance six have Delta = 9 exactly (exhaustive, 16 x 12 matrix).
The phase 4 bandwidth DP also carried a latent bug (head-window rows
were never validated), fixed and regression-tested.

Condition (S) is still not proved and is not assumed. It is replaced
by the sharper question recorded as (S') in the phase 5 document:
is every irreducible bounded-Delta core either a ring with O(log
Delta) local perturbations or a bounded-size clique-like core?

Round 5 phase 6, notes/18-round-5-representation.md. The
decomposition machinery is a property of the constraint hypergraph,
not of triangles. Theorem 6.1 (span covering, PROVED): a covering
binary program whose rows, in some cyclic order, each lie within w
consecutive positions or meet only the two boundary windows of width
w is solved exactly in O(2^(2w) m n) by the window DP; rows need not
be intervals. Corollary (PROVED): if the rows are triangles of a
graph of bandwidth b, the DP applies at w = 2b. Theorem 6.2: with a
deletion set X the guessed form runs in O(2^|X| 2^(2w) m n).
Verified against brute force on random span instances with arbitrary
row subsets, wraps, and small n: zero failures, pinned in
tests/test_interval_cover.py. The open representation question (R)
is recorded in that document: which programs admit a small deletion
set X; the two constructive mechanisms known so far are graph
bandwidth (the interleaved order covers every chorded ring) and odd
cycle packing (Theorem 5.16 through FJWH).

C8 itself remains open. What the audits establish is where the
difficulty lives: TVD at Delta = 2 contains vertex cover on every
triangle-free graph with bounded odd cycle packing, and that
subfamily is now known to be polynomial (Theorem 5.16), so any
hardness witness must be a non-penalty instance; any resolution must
also avoid obstruction transversals, treewidth, and LP exactness,
which the phase 1 audits ruled out. The open sufficient condition is
recorded as (S') in the phase 5 document.

## Ground rules

The evaluator, verifier, and reference solver are never modified.
Verification criteria are never weakened. Counterexamples are
preserved with full provenance. Every negative result is recorded.
