# Round 5 phase 6 - the span representation of covering binary programs

The round 5 decomposition theorems were developed for triangle vertex
deletion, but nothing in their mechanism is about triangles. This
phase states the representation-level generalization and verifies it.
The phase 6 revision replaces the earlier circular-interval
hypothesis with the weaker span hypothesis that the DP actually
needs.

## The representation

A covering binary program

    min c^T x  subject to  A x >= 1,  x in {0,1}^n          (CIP)

is exactly a hypergraph covering problem: every row of A is a set of
variables that the chosen set must meet. The window DP takes a set of
rows and validates each row when its last position is scanned, so it
solves (CIP) exactly under the following hypothesis: in a given
cyclic order, every row either lies within w consecutive positions
(decided by the window ending at its last position) or meets only
the first w and the last w positions (validated at the end). Rows
need not be intervals; any subset of a window qualifies. Nothing in
the DP uses the row size.

Theorem 6.1 (span covering, PROVED). Under that hypothesis the
window DP solves the covering binary program exactly in
O(2^(2w) m n) arithmetic operations on the exact coefficients.
Proof: the state is the first w bits and the trailing window of w
bits; a row with span at most w has its whole support inside the
window ending at its last position, and a row meeting only the two
boundary windows has its whole support inside the head and tail
windows of the final state; every feasible selection appears as a
path, so the minimum over states is the optimum.

Corollary (graph bandwidth, PROVED). If the rows are the triangles
of a graph of bandwidth b in some vertex order, then every triangle
has span at most 2b in that order, so the window DP solves triangle
vertex deletion in O(2^(4b) m n).

Theorem 6.2 (guessed deletions, PROVED). If there is a set X such
that every row, restricted to V - X, satisfies the window condition
of Theorem 6.1 in some cyclic order of V - X, the program is solved
exactly in O(2^|X| 2^(2w) m n) by the guessed-deletion DP: guess the
selected subset of X, delete every row it meets, force the vertices
of projected unit rows, and solve the residual with the window DP.

The hypothesis check is polynomial (it is a per-row span test), so
both theorems give recognizable, exactly solvable classes for fixed
w, without any determinant bound, unimodularity, or triangle
structure.

## The interleaved order

For the ring families the interleaved order
0, 1, k - 1, 2, k - 2, 3, k - 3, ... realizes the hypothesis with a
small w: every edge of C_k^2 has span at most 4 and every chord
(a, a + 3) has span at most 6, so every triangle of any chorded ring
has span at most 6. The window DP at w = 6 therefore solves the
entire chorded family directly and unconditionally. This supersedes
the guessed-chord DP and the determinant lower bound of Theorem 5.18
for this family, both of which remain true.

## Verification

The DP was checked against brute force on random span instances with
arbitrary row subsets of cyclic windows (most rows are not
intervals), instances smaller than the window, wrapping rows, and
random weights: zero failures. The guessed-deletion form was checked
on random instances whose rows become span windows after deleting a
random set X: zero failures. The interleaved order was checked on
chorded rings k = 7 through 12 with one chord and k = 12, 15, 16
with two chords, in unit and random weights: zero failures. All of
this is pinned in tests/test_interval_cover.py and
tests/test_tvd_cores.py. The phase 5 DP carried two latent edge
cases, found while generalizing: head-window rows were not validated
(phase 5 fix), and instances with n below the window width now take
an exhaustive branch that is constant-size in the fixed-w regime.

## What this means for the program

The decomposition machinery of the round is a property of the
constraint hypergraph, not of triangles. The route from a general
binary program to this representation is the honest open question:

    (R) For which covering binary programs does there exist a
    deletion set X of size bounded by a function of some cheap
    parameter, such that every row satisfies the window condition
    after deleting X?

The two mechanisms known to produce such X are graph bandwidth
(this phase: the interleaved order covers every chorded ring
unconditionally) and odd cycle packing (Theorem 5.16 through FJWH,
arXiv:2106.05947). Bounded Delta supplied no such X in general (the
refutations of C8d, C8g, C8i stand).

The representation does not solve general (CIP): the knapsack anchor
of the program document stands, and no claim beyond the theorems
above is made. What the phase establishes is that the round 5
toolbox transfers unchanged from triangle vertex deletion to
unrestricted covering binary programs under a span hypothesis, which
is the representation the brief asked for.
