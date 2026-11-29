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

## Theorem 5b (tableau Gomory cuts are integral CG cuts)

Let the current system be integral, Ax <= b with x >= 0 integral, and
introduce integer slacks s = b - Ax. Write the tableau multipliers against
the current rows as u in Q^m, absorbing row-normalization signs, and set
v_i = frac(u_i), so v lies in [0,1)^m. The tableau fractional cut, after
substituting the slacks, is exactly

    floor(v^T A) x <= floor(v^T b),

with coordinatewise floors. It is an integer Gomory-Chvatal cut of the
current integer system, valid for all feasible integer x and violated by
the current fractional basic solution.

Proof. In tableau variables the fractional cut is

    sum_j frac(u^T A_j) x_j + sum_i frac(u_i) s_i >= frac(u^T b).

Write u = v + k with k integral. Since A and b are integral,
frac(u^T A_j) = frac(v^T A_j) and frac(u^T b) = frac(v^T b).
Substitute each slack s_i = b_i - A_i x. The coefficient of x_j becomes
v^T A_j - frac(v^T A_j) = floor(v^T A_j), and the right-hand side becomes
v^T b - frac(v^T b) = floor(v^T b). For nonnegative integral x,
floor(v^T A_j) x_j <= (v^T A_j) x_j termwise. Thus the integral left-hand
side is at most v^T A x <= v^T b, and so is at most floor(v^T b). This
proves validity. At the current vertex the nonbasic variables vanish and
the selected basic right-hand side is fractional, so the tableau cut
separates that vertex. Every added row is integral, so the argument
continues after each cut.

Bit growth. If the current system has m rows and maximum entry magnitude
C >= 1, Hadamard's bound places the bit length of basis determinants,
tableau fractions, and exact floors at O(m(log C + log m)). Each
coefficient and right-hand side in the next rounded row has magnitude at
most m C + 1. With one new row per cut, after T cuts the maximum row entry
has bit length O(B0 + T log(m+T+1)), where B0 is the initial row bit
length. This is polynomial when T is polynomial, but does not bound T.
The fuller proof-system and scope analysis is in
[geometric note 17](../../geometric/notes/17-pudlak-proof-length-and-escape-routes.md).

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

## Theorem 7 (CG rank versus algorithmic closure)

Every rational polytope P contained in [0,1]^n has polynomial
Chvatal-Gomory rank. Eisenbrand and Schulz prove an O(n^2 log n) upper
bound; Del Pia gives a sharper quadratic upper bound, and Rothvoss and
Sanita prove a matching Omega(n^2) lower bound for the maximum rank in the
cube. The earlier claim in this note that 0/1 polytopes can have
exponential CG rank is withdrawn. See
[geometric note 16](../../geometric/notes/16-log-delta-and-the-unrestricted-objective.md)
for the full correction and references.

Polynomial rank is not a polynomial-time procedure for applying the full
closure: one round may contain exponentially many inequalities.
Optimizing over the first CG closure is NP-hard even for a polytope in the
unit cube. Thus polynomial closure depth gives no generic polynomial
algorithm for unrestricted BIP.

The pure sequential CG proof system has a different limitation. Pudlak's
clique-coloring family requires superpolynomial proof length even when
coefficients are unrestricted. This applies to Gomory procedures whose
infeasibility reasoning is a sequential CG trace, but does not lower-bound
algorithms using another proof system or no explicit CG proof. See
[geometric note 17](../../geometric/notes/17-pudlak-proof-length-and-escape-routes.md).

Natural-space scope. The round-2 candidates add cuts in the original
n-variable space and do not assume a compact extended formulation of the
0/1 hull. Extension-complexity lower bounds are not by themselves lower
bounds on the number of CG rounds or on unrestricted algorithms; the direct
rank and proof-length statements above have the narrower scopes stated.

Pigeonhole observation. The LP relaxation of the pigeonhole BIP is already
infeasible: summing the pigeon equalities gives total occupancy k+1, while
the hole constraints allow at most k. Its CG rank is therefore zero. The
difficulty of this family for some cutting-plane systems is a
derivation-length phenomenon, not a CG-rank lower bound.
