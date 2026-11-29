# Round 2 theorems

Round 2 returns to the original objective: exact binary integer
optimization through continuous relaxation. The constructions are
cutting planes in the natural variable space (no extended
formulations, so the extension complexity barriers apply only via the
rank results below), an exact rational LP engine, and an analysis of
how coefficient magnitudes survive the relaxation.

## Audit corrections to round 1

The independent audit of round 1 found and refuted parts of Theorem 2
and one code defect. Corrections are recorded in
01-theorems-round-1.md: strict subsets of the pigeonhole rows are not
all satisfiable (deleting one pigeon's upper row is infeasible by
total occupancy), and certificates over row subsets of size three or
more do fire on PHP(k) once p >= k + 2, by residue separation of
occupancy values. Pairs provably never fire. Theorem 4 gained its
missing weight-span hypothesis, and the greedy candidate gained a
negative-capacity infeasibility guard. The refutations are preserved
as permanent tests.

## Theorem 5 (exact rational simplex)

Statement
    The two-phase simplex with Bland's rule, run in exact Fraction
    arithmetic, solves min c^T x subject to A x <= b, x >= 0 exactly:
    it reports infeasible, optimal with an exact vertex and objective,
    or unbounded, and never misreports any of the three.
Proof sketch
    Phase one minimizes the sum of artificials over the normalized
    system (negative right-hand sides are negated and carry surplus
    variables), so the optimum is zero exactly when the LP is
    feasible. Phase two optimizes the original objective from the
    resulting feasible basis with artificials excluded from entering,
    so the projection onto the original variables is a true feasible
    region. Bland's rule (smallest index entering, smallest index
    among minimal ratios leaving) prevents cycling with exact
    arithmetic. Each pivot preserves the equivalence of the dictionary
    to the original system; the implementation is validated by a
    randomized dictionary-equivalence checker and against an
    independent vertex-enumeration oracle.
Complexity
    Every tableau entry is a ratio of basis subdeterminants by
    Cramer's rule, so its bit length is O(n log Delta + log b) where
    Delta is the largest n x n subdeterminant of (A, b): coefficient
    magnitudes are preserved exactly, in contrast to floating point
    solvers. Each pivot costs O(m n) Fraction operations, and Bland's
    rule bounds the pivot count by the number of bases C(n + 2m, m):
    the worst-case bit complexity is C(n + 2m, m) poly(n, m, log
    Delta, log b). Exponential in n in the worst case, which is the
    honest limit of exact pivot methods; the n <= 20 framework range
    is practical.
Implementation note
    Three bugs were found and fixed during construction, all caught
    by the oracle tests before any evaluation: a reduced-cost sign
    error, surplus variables mislabeled as slacks for negated rows,
    and artificial variables re-entering the basis in phase two. The
    dictionary-equivalence checker and the vertex-enumeration oracle
    are retained as regression tests.

## Theorem 5b (Gomory cuts preserve magnitudes)

Statement
    At a fractional basic optimum with basis B, the Gomory cut
    generated from any tableau row has coefficients equal to
    fractional parts of tableau entries, hence coefficients in [0, 1)
    whose denominators divide det(B), and a right-hand side whose
    denominator divides det(B). The cut is valid for the integer hull
    and is violated by the current vertex.
Proof
    For the row x_B + sum_j a_j N_j = rhs with rhs fractional, at
    every integer point the left-hand side is congruent to rhs modulo
    1, so sum_j frac(a_j) N_j >= frac(rhs), while nonbasic variables
    vanish at the current vertex, giving violation. Validity needs
    only that structural and slack variables are integers at binary
    points, which holds since A and b are integral. Cramer's rule
    gives the determinant denominator bound.
Consequence
    The cutting loop works exclusively with numbers of bit length
    O(n log Delta + log b): the algebraic method preserves coefficient
    magnitude information throughout, unlike the residue statistics
    of round 1 (Theorem 3), which discard magnitudes by construction.
Iteration count
    No polynomial bound on the number of Gomory iterations is claimed.
    Pure Gomory cutting loops are known to admit exponential lower
    bounds in the literature; the candidate runs a fixed budget and
    declines with unknown beyond it.

## Theorem 6 (CG rank of the fractional stable set polytope of K_n)

Setup
    P_0 = { x in R^n : x >= 0, x_i + x_j <= 1 for all i < j }, the
    LP relaxation of the maximum stable set problem on the complete
    graph. Let P_r be the r-th Chvatal-Gomory closure of P_0. Write
    x(S) = sum_{i in S} x_i and h_r(k) = max{ x(S) : x in P_r } for
    |S| = k; symmetry makes this depend only on k, and the uniform
    point t_r 1 with t_r = 1/(2^r + 1) lies in P_r for all r.

Uniform point lemma
    t_{r+1} 1 lies in P_{r+1} whenever t_r 1 lies in P_r.
Proof
    Take any CG cut a x <= floor(b) of P_r, with a integral and
    a x <= b valid for P_r. Write d = 2^r + 1, A = sum_i a_i. If
    A <= 0, then t_{r+1} A <= 0 <= floor(b) since b >= a 0 = 0. If
    1 <= A < d, then some a_i >= 1, so b >= a e_i >= 1 and
    floor(b) >= 1 > A/(2d - 1) = t_{r+1} A. If A >= d, write
    A = q d + s with 0 <= s < d; then b >= a (t_r 1) = A/d, so
    floor(b) >= floor(A/d) = q >= (q d + s)/(2d - 1) = t_{r+1} A,
    using q(d - 1) >= s, which holds since q >= 1 and s <= d - 1.
    In every case the cut is satisfied.

Upper bounds on h_r
    h_0(k) <= max(1, k/2): sum the C(k, 2) pair rows to get
    (k - 1) x(S) <= C(k, 2). Inductively, for |T| = 2^{r+1} + 1 the
    induction bound gives h_r(T) < 2 while h_r(T) >= 1, so the cut
    x(T) <= floor(h_r(T)) = 1 lies in P_{r+1}; summing over all
    C(k, 2^{r+1} + 1) subsets T of S gives
    h_{r+1}(k) <= k/(2^{r+1} + 1) for k >= 2^{r+1} + 1, and for
    smaller k the single cut x(S) <= floor(h_r(k)) = 1 gives
    h_{r+1}(k) <= 1.

Rank
    Together the two directions give h_r(k) = max(1, k/(2^r + 1))
    for all r and k: the uniform point attains the lower bound on the
    set S, and e_i attains 1. Hence P_r is integral exactly when
    n/(2^r + 1) <= 1, and the CG rank of P_0 is the least r with
    n <= 2^r + 1, namely ceil(log_2(n - 1)) for n >= 3, and 0 for
    n <= 2.
Status
    The logarithmic rank of this family is classical (the Chvatal rank
    of the fractional stable set polytope of K_n is Theta(log n) in
    the literature); the exact value ceil(log_2(n - 1)) with the
    closed form h_r(k) = max(1, k/(2^r + 1)) is proved here
    self-contained. The rank formula is recorded in the stable_set
    generator family metadata and tested.

## Theorem 7 (cutting plane barriers)

Statement
    There exist 0/1 polytopes whose Chvatal-Gomory rank is
    exponential in the dimension (Chvatal, Cook, Hartmann 1989;
    Rothvoss, Sanita 2017). Consequently any candidate defined as
    polynomially many rounds of CG closure followed by an LP solve
    cannot be complete for binary integer programming.
Respect for extension complexity
    The round 2 candidates add cuts in the natural n-variable space
    only. They do not rely on polynomial-size extended formulations
    of the 0/1 hull, so the extension complexity lower bounds
    (Yannakakis 1991; Fiorini et al. 2015; Rothvoss 2017) apply to
    them only through the rank results of Theorem 7, which are
    respected by design: every candidate answers only when its
    bounded cut budget proves the answer.
Pigeonhole observation
    The LP relaxation of the pigeonhole BIP is infeasible: summing
    the pigeon equalities gives total occupancy k + 1, summing the
    hole rows gives at most k. The pigeonhole family therefore has CG
    rank 0; its difficulty for cutting plane proof systems is a
    derivation-length phenomenon, not a polyhedral rank phenomenon.
