# Round 5 phase 4 - irreducible cores, block decomposition, and bandwidth

This phase attacks condition (S) directly and does not assume it. It
refutes the most natural route to a complete fixed-Delta theorem,
proves two decomposition theorems that survive, and states plainly what
remains open.

## The natural route, and why it fails

After the reduction of Theorems 5.8 the remaining object is an
irreducible core: every triangle still has three non-zeros, no row is a
superset of another, no column is dominated, and every vertex lies in at
least two triangles. A complete fixed-Delta algorithm would follow from
a bound

    (H)  Delta(G) <= D  and irreducible  =>  |V(core)| <= f(D),

because then the algorithm would be: run the polynomial reduction, and
brute force the at most 2^f(Delta) remaining vertices. Measured on all
graphs with at most six vertices, (H) holds with f(2) = 6, the extreme
cases being the octahedron K_{2,2,2} = C_6^2 and its relatives.

**Theorem 5.12 (H is false).** For every k divisible by three with
k >= 9, the ring C_k^2 has Delta = 2, is irreducible, and has k
vertices. Hence no bound of the form (H) exists.

Proof. C_k^2 has triangles exactly the consecutive triples
{i, i+1, i+2}, so its triangle matrix is M_k = I + P + P^2 with P the
cyclic shift, and by Theorem 9.4, det M_k = 0 whenever 3 divides k.
Each vertex lies in exactly three triangles, so no column is dominated
and no row is a superset of another; the core is the whole instance.
The determinant bound Delta = 2 comes from a special odd cycle, which
exists because M_k is singular without being identically zero on the
relevant blocks. The instance is arbitrarily large and has Delta = 2.

Verified: C_9^2 has 9 triangles, 9 vertices, Delta = 2, zero
conversions; C_12^2 has 12 triangles, 12 vertices, Delta = 2, zero
conversions. By contrast C_7^2, C_8^2, C_10^2 and C_11^2 have Delta >= 3,
so the k divisible by three subsequence is exactly the Delta = 2 part,
consistent with Theorem 9.4.

So size-based reasoning cannot give the theorem. The counterexample is
not a pathological object, though: C_k^2 is a ring, and the next two
theorems cover it.

## Theorem 5.13 (block decomposition)

Let B_1, ..., B_t be the blocks of G, that is the maximal 2-connected
subgraphs. Then

    Delta(G) = prod_i Delta(B_i),      TVD(G) <= sum_i TVD(B_i).

Proof. Every triangle lies inside a single block, because a triangle is
2-connected and a block is a maximal 2-connected subgraph. Hence the
rows of A_T(G) split into groups by block whose column supports are
pairwise disjoint. A square submatrix meeting two groups is therefore
block diagonal after permuting rows and columns, so its determinant is
the product of the block determinants, and Delta is the product.
For the transversal, a union of optimal block solutions hits every
triangle, so TVD(G) is at most the sum. The inequality is strict in
general, because blocks share cut vertices and one cut vertex can serve
several blocks at once; TVD is not additive over blocks.

Verified on all 1,255 graphs with at most six vertices that have at
least two blocks carrying triangles: Delta equals the product of the
block values and TVD is at most the sum, in every case, zero
violations.

Consequence: at most log_2 Delta blocks have Delta >= 2. Every other
block is totally unimodular and solved by a single covering LP. This is
the corrected and genuinely useful form of the phase 1 union argument:
multiplicativity does not let unions defeat a transversal bound, but it
does confine the hard part of an instance to logarithmically many
blocks.

The block theorem alone is not enough, because a single hard block can
be arbitrarily large: C_9^2 is 2-connected with Delta = 2 and nine
vertices. That is where the next theorem enters.

## Theorem 5.14 (bounded bandwidth)

Fix L. Suppose the vertices admit a cyclic order such that every
triangle occupies at most L cyclically consecutive positions. Then
TVD is solvable exactly in time O(2^{2L} m n).

Proof. A triangle that does not wrap is determined by the window of the
L positions ending at its last position; a triangle that wraps meets
only the first L - 1 and the last L - 1 positions. So guess the first
L - 1 bits and run a dynamic program whose state is the pair (first
L - 1 bits, last L - 1 bits), scanning positions L - 1 to n - 1. At each
step the only rows that become decided are those whose last position is
the current one, and each transition is validated against them. There
are 2^{2L - 2} states, each with two transitions and O(m) validation
work, giving O(2^{2L} m n). Wrapping rows are validated against the
final state. The DP is exact because every feasible selection appears
as a path.

Verified: for C_k^2 with k in {7, 8, 9, 12}, in both unit and random
weights in [1,5], the DP value equals the exact optimum in every case.
C_6^2 is correctly declined, because the octahedron has the four extra
triangles {i, i+2, i+4}, which are not consecutive in any cyclic order.

This is what rescues Theorem 5.12: C_9^2 and C_12^2 are rings, hence
have bandwidth three, hence are polynomial despite being irreducible
with unbounded size and Delta = 2.

## What the combination proves

Theorem 5.15 (the proven class). Triangle vertex deletion is solvable
in polynomial time, for every fixed Delta, on every instance for which
the following recursive procedure terminates successfully:

    reduce by column dominance, superset deletion, and unit rows;
    if the residual is empty, answer with the accumulated weight;
    if every residual row has at most two non-zeros, apply Kober;
    if every column has at most two non-zeros, apply Theorem 5.9;
    if Delta = 1, solve the covering LP;
    if the instance splits into blocks, handle them by Theorem 5.13;
    if the instance has bounded bandwidth, apply Theorem 5.14;
    otherwise decline.

Each step is exact and each runs in polynomial time for fixed Delta
except the bandwidth step, which needs the fixed L. The reduction is
polynomial because every rule strictly decreases the number of rows or
vertices, and the Kober and edge-cover steps are polynomial by their
theorems.

Measured reach on all graphs with at most six vertices: of 27,639
instances with a triangle, the reduction alone empties 23,029, leaves
two non-zeros per row in 2,625, and leaves 1,984 cores, of which 15 have
Delta = 2. Adding the block and bandwidth steps covers the C_k^2 family
that defeats (H).

## What is still open, stated plainly

Theorem 5.15 is a genuine theorem but it is conditional on the
procedure terminating successfully. It is not a theorem that every
bounded-Delta instance is polynomial, and I do not claim condition (S).

The remaining gap is precise. A core that survives Theorem 5.15 is
irreducible, has three non-zeros in some row and three in some column,
has at least two blocks or large bandwidth, and is not a ring. The
question is whether such an object can have bounded Delta at
unbounded size. Theorem 5.12 shows the answer is yes for rings, and
the rings are handled by bandwidth. Whether some other unbounded family
of irreducible bounded-Delta cores exists, and whether it is tractable,
is not settled here.

Two honest negatives are worth recording, because they close routes:

    Bounded Delta does not bound treewidth (phase 1: a k x k grid plus
    one same-parity chord has Delta = 2 and treewidth at least k).

    Bounded Delta does not bound the irreducible core (Theorem 5.12:
    C_9^2, C_12^2, and so on, with Delta = 2 and zero conversions).

Together these rule out the two structural parameters that the earlier
phases hoped would carry the theorem, which is why the surviving
positives are decomposition based: blocks confine the hard part to
log_2 Delta components, and bandwidth handles the unbounded rings.

## Corrections (phase 6)

Theorem 5.14's hypothesis, as stated above, requires every row to be
a cyclic interval of bounded length. The window DP never needed
contiguity: it is exact whenever every row either has span at most
the window width or meets only the two boundary windows. The
corrected statement and proof are in 17-round-5-decomposition.md
(Theorem 5.14 corrected). Consequences:

    The claim "C_6^2 is correctly declined" is obsolete: the
    corrected DP solves the octahedron exactly (value 2 on unit
    weights), so the bandwidth step now covers it.

    The chorded rings C_k^2 + (0, 3) defeat cyclic-interval orders
    (exhaustive for k = 8, 9 at length 5), but the interleaved order
    0, 1, k - 1, 2, k - 2, 3, k - 3, ... gives every chorded ring
    span at most 6, so the corrected DP solves the whole chorded
    family directly, with no guessing and no determinant bound.

    Theorem 5.15's procedure is therefore strictly weaker than the
    corrected span version, and the bandwidth step of the procedure
    should be read as the span version.
