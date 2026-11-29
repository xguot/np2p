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
    The uncapped two-phase simplex with Bland's rule, run in exact
    Fraction arithmetic, solves min c^T x subject to A x <= b, x >= 0:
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
    Let Delta_0 be the largest absolute square subdeterminant of [A b],
    or 1 if all such minors vanish. Primal tableau coefficients and
    right-hand sides are ratios of these minors after expanding along
    slack columns. Reduced costs and objective values add a factor
    polynomial in ||c||_infinity and the dimensions. Thus the exact
    numbers have bit length O(log Delta_0 + log(1+||c||_infinity) +
    log(m+n+1)). Each pivot uses polynomially many Fraction operations,
    and Bland's rule bounds the pivot count by the number of bases
    C(n + 2m, m). The worst-case bit complexity is therefore
    C(n + 2m, m) poly(n, m, log Delta_0, log(1+||c||_infinity)); it is
    exponential when both dimensions vary, though polynomial for a
    fixed number of rows. Exact arithmetic preserves input magnitudes
    without floating-point rounding.
Implementation note
    Three bugs were found and fixed during construction, all caught
    by the oracle tests before any evaluation: a reduced-cost sign
    error, surplus variables mislabeled as slacks for negated rows,
    and artificial variables re-entering the basis in phase two. The
    dictionary-equivalence checker and the vertex-enumeration oracle
    are retained as regression tests. The current implementation caps
    each phase at 20,000 pivots and raises an explicit error if the cap
    is exceeded; that capped wrapper is exact when it returns, but is
    not a complete LP algorithm on all inputs.

## Theorem 5b (tableau Gomory cuts become integral CG cuts in x-space)

Statement
    For an integral system A x <= b with x >= 0 integral, introduce
    integer slacks s=b-Ax. Write the tableau row's multipliers against
    the original constraints, absorbing any row-normalization signs,
    as u in Q^m. Its slack coefficients are u_i, structural
    coefficients are u^T A_j, and right-hand side is u^T b. Let
    v_i=frac(u_i), so v_i in [0,1). The pure Gomory fractional cut,
    after substituting s=b-Ax, is exactly
    floor(v^T A) x <= floor(v^T b), with floors taken coordinatewise
    on v^T A. It has integer coefficients and right-hand side, is valid
    for all feasible integer x, and is violated by the current basic
    solution. Thus the cuts appended by the candidate preserve
    integrality of the row system and of its integer-point slacks.
Proof
    In tableau variables, the fractional cut uses fractional parts of
    the nonbasic coefficients and right-hand side; Cramer's rule bounds
    their denominators by the current basis determinant. Write u=v+k
    with k integral and v in [0,1)^m. Including basic variables with
    zero fractional coefficient, the tableau cut is
    sum_j frac(u^T A_j) x_j + sum_i frac(u_i) s_i >= frac(u^T b).
    Because A and b are integral,
    frac(u^T A_j)=frac(v^T A_j) and frac(u^T b)=frac(v^T b). Substituting
    every slack b_i-A_i x into the tableau cut gives coefficient
    v^T A_j-frac(v^T A_j)=floor(v^T A_j) and right-hand side
    v^T b-frac(v^T b)=floor(v^T b). This is valid: for nonnegative
    integral x, floor(v^T A_j)x_j <= (v^T A_j)x_j termwise, so its
    integral left-hand side is at most floor(v^T b). At the current
    vertex all nonbasic variables vanish, so the fractional cut is
    violated.
Bit complexity
    If the current integer system has m rows and maximum entry magnitude
    C >= 1, every standard-form basis determinant has bit length
    O(m(log C + log m)) by Hadamard, so tableau fractions and their exact
    floors have polynomial bit cost. Every new coefficient and right-hand
    side has magnitude at most m C + 1. After T cuts, with one row added
    per cut, the maximum entry is at most C_0 times the product of the
    successive factors m+t+1, 0 <= t < T. Its bit length is therefore
    O(B_0 + T log(m+T+1)), where B_0 is the input coefficient bit
    length. In particular, polynomially many such cuts cause only
    polynomial bit growth. The row magnitudes need not remain bounded by
    the original Delta; the relevant bound depends on the cut count.
Iteration count
    Pudlák's lower bound (audited in
    17-pudlak-proof-length-and-escape-routes.md) applies to every
    sequential CG/Gomory--Chvátal proof on the clique--coloring
    infeasibility family, hence to this
    tableau-row rule when it refutes that family by cuts. It gives no
    lower bound for every BIP input or for algorithms using other
    inference systems. The implemented candidate stops at its fixed
    budget and returns unknown beyond it.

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

## Theorem 7 (CG rank versus algorithmic closure, corrected)

For every polytope $P\subseteq[0,1]^n$, the full Chvatal-Gomory closure
reaches the integer hull in polynomially many rounds. Eisenbrand and
Schulz proved an $O(n^2\log n)$ rank bound. Del Pia's 2026 result gives
the explicit upper bound $12.22n^2+n\log_2 n+2n+4$; together with the
$\Omega(n^2)$ lower bound of Rothvoss and Sanita, the maximum rank in
the cube is $\Theta(n^2)$. Thus the earlier statement that the cited
papers imply exponential CG rank was false and is withdrawn.

Polynomial rank does not give a polynomial-time algorithm for applying
the full closure. Cornuejols, Lee, and Li prove that optimization over
the first CG closure is NP-hard even when the input polytope lies in
$[0,1]^n$ or is a rational simplex. The number of rounds and the cost
of separating or optimizing over each round are different complexity
measures. The bounded-multiplier candidate of round 2 uses only a
restricted subset of cuts and its budget failures do not refute the
full-rank theorem.

References: Del Pia, [A quadratic upper bound on the Chvatal rank of
polytopes in the 0/1-cube](https://arxiv.org/abs/2609.32210); Rothvoss
and Sanita, [0/1 Polytopes with Quadratic Chvatal Rank](https://arxiv.org/abs/1204.4753);
Cornuejols, Lee, and Li, [On the Rational Polytopes with Chvatal Rank 1](https://www.andrew.cmu.edu/user/gc0v/webpub/OnChvatalRank1Polyhedra_112916.pdf).

Respect for extension complexity
    The round 2 candidates add cuts in the natural n-variable space
    only and do not rely on polynomial-size extended formulations of
    the 0/1 hull. Extension-complexity lower bounds therefore remain
    relevant to extended-formulation approaches, but they do not give
    the withdrawn CG-rank barrier. The actual generic closure obstacle
    recorded here is NP-hard separation/optimization.
Pigeonhole observation
    The LP relaxation of the pigeonhole BIP is infeasible: summing
    the pigeon equalities gives total occupancy k + 1, summing the
    hole rows gives at most k. The pigeonhole family therefore has CG
    rank 0 because the LP relaxation is infeasible. Its difficulty for
    other cutting-plane proof systems is a derivation-length phenomenon,
    not a polyhedral rank phenomenon.
