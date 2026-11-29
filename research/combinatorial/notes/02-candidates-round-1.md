# Round 1 candidates

Three research candidates, all deliberately one-sided: each either
returns a provably correct answer or declines with unknown. A
candidate that can err cannot be the basis of a correctness proof for
P = NP; soundness is mandatory, completeness is the research
question.

## JointResidueCertifier

Registered name joint_residue_certifier.

Design
    For each pair of rows (i, j) and each small prime p, count the
    binary points whose row sums fall in each residue pair by cyclic
    convolution of (1 + z^{a_it} w^{a_jt}) over Z_p x Z_p. Let
    R_i be the residue classes of the interval [L_i, b_i] of row
    values allowed by row i. When every cell in R_i x R_j has count
    zero, no binary point satisfies both rows, so the instance is
    infeasible. Also check the trivial bound L_i > b_i per row.

Correctness
    The soundness lemma in 01-theorems-round-1.md. The certificate is
    one-sided by construction: it fires only when a count of feasible
    points is provably empty. The implementation dropped the x_t = 0
    branch of the convolution in its first version, and the unit test
    caught the resulting false infeasibility before any claim was
    made; the fix keeps both branches and the soundness test now
    passes on 40 random instances.

Complexity
    Six primes up to 13, at most 600 row pairs, O(n p^2) big-integer
    additions per pair and prime: polynomial in the input size.

Failure mode
    Returns unknown whenever no pair certificate fires. Pigeonhole
    pairs provably never fire (corrected Theorem 2), so the candidate
    is blind to pigeonhole infeasibility by construction of its
    pair-only information model. The modular twins of Theorem 3 are
    indistinguishable through coefficient residues, but this
    certificate machinery reads interval bounds, not only residues,
    so Theorem 3 does not formally block it: at M = 2 the certifier
    separates the twins (pair certificate modulo 11 fires on the
    unsolvable twin), while at M = 30030 both twins happen to stay
    unresolved. The unresolved verdicts are therefore artifacts of
    the pair-only table and of the specific modulus choice, not a
    proven limit of the residue information model.

## DftKnapsackSolver

Registered name dft_knapsack_solver.

Design
    For a single-constraint instance whose objective is a negative
    multiple of the row, c = -lambda a with lambda > 0, minimizing
    c x is equivalent to maximizing the row value a x subject to
    a x <= b. Count the number of binary points at each achievable
    weight exactly: choose a prime p larger than the weight span, a
    prime q > 2^n with q == 1 (mod p), and a primitive p-th root of
    unity omega in F_q, then apply the DFT formula of Theorem 4.
    The count vector decides the optimum and drives witness recovery
    by residual counting.

Correctness
    Theorem 4 in 01-theorems-round-1.md: the congruence computes the
    exact count because 0 <= C(w) <= 2^n < q. Witness recovery uses
    only exact counts of residual suffix problems, so the returned
    point has the optimum weight. The evaluator confirmed exactness
    against brute force on every accepted instance.

Complexity
    O(n p^2) multiplications in F_q for the weight range, O(n^2 p)
    for witness recovery, bit complexity polynomial in n and log q.
    Pseudo-polynomial: p must exceed the coefficient span and q must
    exceed 2^n. Guard limits n <= 22, p <= 512, and a bounded prime
    scan for q; outside the guards the candidate declines with
    unknown rather than misbehave.

Failure mode
    This is a novel exact counting construction, but its complexity
    class matches classical capacity dynamic programming: polynomial
    in n and the coefficient span, not in the bit length. It
    therefore does not advance C0. Its value is the exact
    number-theoretic route to subset-sum counting and the precise
    tradeoff recorded as Theorem 4 and observation O1.

## SuperincreasingGreedy

Registered name superincreasing_greedy.

Design
    For a single-constraint instance with c = -lambda a and positive
    row coefficients, check whether the coefficients are strictly
    super-increasing after sorting ascending, s_k > s_1 + ... +
    s_{k-1} for all k >= 2. When they are, apply the greedy rule
    largest first: take s_k when it fits in the residual capacity.
    Otherwise return unknown.

Correctness
    Exchange argument: let G be the greedy point and O any feasible
    point, and consider the largest index k where they differ. G
    took s_k, so the greedy residual before s_k is at least s_k. O
    agrees with G on all larger indices and cannot take s_k, so O's
    value from the remaining smaller elements is at most
    s_1 + ... + s_{k-1} < s_k. Replacing those smaller elements of O
    by s_k keeps the sum within capacity (by the greedy residual)
    and strictly increases the value, so O is not optimal. Hence the
    optimum agrees with G at every index. Classical result, included
    as a rigorous baseline: the algorithm is exact on a recognizable
    subclass and is polynomial in the bit length there, since all
    arithmetic stays within the input coefficients. A capacity below
    zero makes the instance infeasible (coefficients are positive),
    and the candidate returns infeasible in that case; the initial
    version missed this guard and would have claimed an infeasible
    point as optimal, which the audit caught.

Complexity
    O(n log n) integer operations, strongly polynomial on the class.

Failure mode
    Only super-increasing instances are solved; everything else is
    declined. The class is tiny and classical (Merkle-Hellman style),
    included to keep a provable partial result in the record rather
    than as a candidate for C0.

## Scope of this round

No candidate in this round argues through the LP relaxation or an
extended formulation of the 0/1 hull, respecting the extension
complexity barriers. All three are one-sided, so the evaluator can
only ever return correct, unresolved, or (if a soundness bug exists)
a counterexample verdict, which the framework archives.
