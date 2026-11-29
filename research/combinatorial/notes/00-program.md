# Research program

Investigate whether exact polynomial-time algorithms exist for binary
integer programming (BIP), i.e. whether the class of problems

    min c^T x  subject to  A x <= b,  x in {0,1}^n          (BIP)

with integer coefficients is decidable in polynomial time in the input
bit length. Because BIP includes NP-complete subset sum and its decision
form is in NP, an affirmative answer is equivalent to P = NP. The
program is an attack on P versus NP from the integer programming side.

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
    round 3 audit, 07-audit-o1.md. What survives: the
    DFT identity, the exactness condition q > 2^n, and a polynomial
    time one-sided NO certificate (residue_no_certifier).

The round 2 register lives in 04-theorems-round-2.md: C5 (exact
rational simplex, proven), C6 (CG rank of the stable set polytope of
K_n is ceil(log_2(n - 1)), proven), and C7 (the full CG rank of every
0/1 relaxation is polynomial, but this does not give an algorithm for
constructing or optimizing over the closures). Note 16 proves that a
uniform exact BIP algorithm polynomial in input length and log Delta
exists if and only if P = NP; this sharpens the target but does not
resolve it. Note 17 records Pudlák's unconditional exponential CP-proof
lower bound: it applies to any sequential Gomory--Chvátal trace on the
clique--coloring BIP family, but not to unrestricted algorithms that do
not produce CP proofs.

The round 4 register lives in 08-round-4-plan.md and
09-theorems-round-4.md: C8 (triangle vertex deletion is poly-time
for fixed Delta on totally Delta-modular triangle incidence
matrices), C8a (clique obstructions, corrected after the census
refuted omega <= Delta + 1), C8b (packing bound over disjoint
triangle vertex sets, proven), C8c (balanced => integral covering
polyhedron, classical), C8d (transversal <= Delta, refuted in
12-c8d-refutation.md), C8e (determinant
structure catalogue, open), C8f (no special odd cycle implies TU
for triangle hypergraphs; verified through n = 7, open).

The phase-2 follow-up claims C8g–C8i are audited in
`13-c8g_i-and-private-witness-tractability.md`: C8g (fractional
special-cycle transversal <= Delta) and C8i (exponential determinant
growth in the transversal) are refuted by the unbounded Escher-wall
family. C8h (integrality gap <= 3) would imply P=NP under the UGC-hard
OCT gap reduction, so it is conditionally refuted under UGC and P != NP,
but is not unconditionally refuted here. The same note proves a weighted
fixed-Delta tractability theorem for the private-witness family via a
reduction to weighted stable set at bounded odd-cycle packing number.
Note 14 extends that reduction to any fixed number of core-only triangle
rows using Kober's two-sparse-most IP theorem, and gives a separate
bounded-interaction-treewidth algorithm. Note 15 records the explicit
3^q branch to the private-witness solver, repairs the all-minors proof for
the triangle-ring determinant bound, gives a linear-time weighted algorithm
for the ring, and proves tractability for private triples mixed with
arbitrary pair rows at fixed Delta. It also gives matching and
bounded-interface composition theorems. These constructive subclasses do
not settle C8 for general triangle incidence matrices; deriving a suitable
decomposition from Delta alone remains open.

## Consolidation and redirect

The research record, analysis code, tests, persistent data, and source Git
history are consolidated under `research/combinatorial/`. The earlier audit
corrections remain part of the record: the FJWH tractability citation, the
span-window dynamic program, the COMPUTED label on the intermediate-minor
bound, and explicit PROVED/COMPUTED classifications.

The active target is unrestricted binary integer programming with universal
correctness and polynomial worst-case bit complexity. The bounded-determinant
results are archived as techniques to reuse only where they generalize; the
knapsack anchor, barrier map, and research protocol still govern the program.

## Ground rules

The evaluator, verifier, and reference solver are never modified.
Verification criteria are never weakened. Counterexamples are
preserved with full provenance. Every negative result is recorded.
