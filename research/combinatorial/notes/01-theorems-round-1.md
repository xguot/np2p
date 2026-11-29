# Round 1 theorems

All statements are about integer BIP instances min c^T x subject to
A x <= b, x in {0,1}^n, A in Z^{m x n}, b in Z^m. Write a_i for row i
of A and L_i = sum_j min(0, a_ij) for its minimum over the binary box.

## Residue certificates

Fix a modulus p >= 2 and a row subset S of {1..m}. Define the group
count

    N_S(r) = #{ x in {0,1}^n : a_i x == r_i (mod p) for all i in S }

computed by cyclic convolution of the factors (1 + z^{a_ij}) over the
group (Z_p)^S. Let R_i = { w mod p : L_i <= w <= b_i } be the residue
classes hit by the interval of row values allowed by row i.

Lemma (soundness)
    If N_S(r) = 0 for every r in prod_{i in S} R_i, then no binary
    point satisfies every row in S.
Proof
    If x satisfies every row in S then w_i = a_i x lies in [L_i, b_i]
    for each i, so r = (w_i mod p)_{i in S} lies in the product of the
    R_i, and x is counted in N_S(r) >= 1. Contraposition gives the
    claim.

The certificate fires exactly when every cell of the residue table
that could contain a feasible point is empty.

## Theorem 1 (single-row residue certificates are trivial)

Statement
    For |S| = 1 the residue certificate fires if and only if
    L_i > b_i, the trivial minimum-weight check.
Proof
    If L_i > b_i the interval [L_i, b_i] is empty and the certificate
    fires vacuously, and L_i > b_i is exactly the statement that even
    the row minimum violates the bound. Conversely suppose
    b_i >= L_i. Take x* with x*_j = 1 if and only if a_ij < 0. Then
    a_i x* = L_i lies in [L_i, b_i], so the cell r = L_i mod p lies
    in R_i and contains x*, hence N(r) >= 1 and the certificate
    cannot fire.
Consequence
    Single-row modular filtering carries no information beyond the
    minimum-weight bound. Modular certificates can only gain power
    from joint statistics of two or more rows. This disproves the
    naive first candidate idea of this program: per-row congruence
    filters are provably vacuous.

## Theorem 2 (pigeonhole rigidity, corrected)

Statement
    Let PHP(k) be the BIP with k + 1 pigeons, k holes, variables
    x_{p,h}, rows "pigeon p occupies exactly one hole" as a pair of
    inequalities, and "hole h holds at most one pigeon". PHP(k) is
    infeasible, and no pair-residue certificate fires on PHP(k) for
    any modulus p >= 2.

Correction note
    An earlier version of this theorem claimed every strict subset of
    the rows is satisfiable. That claim is false: delete only the
    upper-bound row sum_h x_{p0,h} <= 1 of one pigeon p0. The
    remaining system forces p0 to occupy at least one hole and the
    other k pigeons exactly one hole each, so total occupancy is at
    least k + 1, while every hole row still caps occupancy at one,
    so total occupancy is at most k. Contradiction. Subset
    satisfiability is therefore the wrong structural fact.

Proof of the pair statement
    The certificate fires exactly when every cell of R_i x R_j has
    count zero, so it suffices to exhibit one cell with count at
    least one for every pair of rows. Do this by row type, writing
    t_p for pigeon p's occupancy and p - 1 for the residue of -1.

    (P_p^+, P_p^-): the cell (1, p - 1) is attained by t_p = 1, since
    1 in R_p^+ = {0, 1} and -1 mod p in residues([-k, -1]).
    (P_p^-, P_q^-) with p != q: cell (p - 1, p - 1), attained by
    t_p = t_q = 1. (P_p^+, P_q^+): cell (0, 0), attained by the zero
    point. (H_h, H_h'): cell (0, 0), attained by the zero point.
    (P_p^+, P_q^-): cell (1, p - 1), attained by t_p = t_q = 1.
    (P_p^+, H_h): cell (0, 0), attained by the zero point.
    (P_p^-, H_h): if k >= 2, cell (p - 1, 0) is attained by giving p
    one hole other than h; if k = 1, cell (p - 1, 1) is attained by
    giving p its only hole. In every case a cell of R_i x R_j has a
    nonzero count, so no pair certificate fires for any modulus.

    The certificate fire requires all cells empty; a single attained
    cell blocks it.

Status of larger certificates
    Certificates over three or more rows can fire. Example: PHP(2),
    rows S = {P0^-, P1^-, P2^-, H0, H1}, modulus p = 5. The allowed
    residue sets are {3, 4} for each pigeon lower row (occupancy in
    {1, 2}) and {0, 1} for each hole row. Any counted point would
    need each of the three pigeons to occupy 1 or 2 holes and each
    hole to hold 0 or 1 pigeons, so total occupancy is at most 2 but
    at least 3, and every cell of the product is empty: the
    certificate fires. The same argument fires for every p >= k + 2
    on PHP(k), since residues then distinguish all occupancy values
    in {0, ..., k + 1}; for p <= k + 1 residue collisions keep some
    cells nonempty. The framework's JointResidueCertifier builds pair
    tables only, and pairs provably never fire (proof above), so the
    shipped candidate remains sound; a future k-row extension would
    correctly start firing on pigeonhole for large p. A certificate
    over all m = 3k + 2 rows has a residue table of size p^m =
    p^{Theta(sqrt n)} in n = k(k + 1), subexponential in n, so the
    modular direction pays size p^{Theta(sqrt n)} at best on this
    family.

## Theorem 3 (modular occlusion)

Statement
    For every integer M >= 1, define the twin subset-sum instances
    T1 = (a = (M, 3M), t = 4M) and T2 = (a = (3M, 2M), t = 4M).
    T1 is solvable (x = (1, 1)) and T2 is unsolvable (3 x1 + 2 x2 = 4
    has no binary solution). For every modulus q dividing M both have
    a == (0, 0) and t == 0 modulo q. Hence for any finite modulus set
    {M_1, ..., M_k}, taking M = lcm(M_1, ..., M_k), the two instances
    are indistinguishable through coefficients and targets reduced
    modulo every M_i, and any deterministic decision procedure whose
    output depends only on that residue data gives the same answer on
    both, and is wrong on exactly one of them. A randomized procedure
    errs with probability at least 1/2 on one of the pair.
Proof
    Direct computation. T1: M + 3M = 4M. T2: 3 x1 + 2 x2 = 4 forces
    x2 = 2 - 3 x1 / 2, taking values 2 and 1/2 for x1 in {0,1},
    neither binary. The congruence claims are immediate since every
    coefficient is a multiple of M. The group-count tables N_S for any
    modulus p dividing M are identical on the two instances, so the
    obstruction covers all residue-based certificates built in this
    document.
Scope
    The theorem delimits the information model of residue-based
    filters exactly. It does not obstruct algorithms that also read
    coefficient magnitudes, order, or other statistics. The twins have
    equal variable count, equal target, and coefficients of comparable
    magnitude, so the failure is not an artifact of size mismatch.

## Theorem 4 (finite-field DFT counting)

Statement
    Let a in Z^n and w in Z with sum_j min(0, a_j) <= w <=
    sum_j max(0, a_j). Let p be a prime with p > sum_j |a_j|, q a
    prime with q == 1 (mod p) and q > 2^n, and omega a primitive
    p-th root of unity in F_q. Then the exact count
    C(w) = #{ x in {0,1}^n : a x = w } satisfies

        C(w) = p^{-1} sum_{k=0}^{p-1} omega^{-k w}
               prod_{j=1}^{n} (1 + omega^{k a_j})   (mod q)

    and since 0 <= C(w) <= 2^n < q the congruence determines C(w)
    exactly.
Proof
    Expand the product: prod_j (1 + omega^{k a_j}) = sum_x omega^{k a x}.
    Summing against omega^{-k w} over k applies the orthogonality
    relation sum_k omega^{k (s - w)} = p [s == w (mod p)]. Because
    |a x| <= sum_j |a_j| < p, distinct sums a x are distinct modulo
    p. For w inside the weight span the extracted coefficient is
    exactly C(w), divided by p, in F_q. Outside the span the formula
    instead counts #{ x : a x == w (mod p) }, which is not C(w); the
    hypothesis is essential (a = (1, 2), p = 5, q = 11, w = 6 is a
    counterexample: the formula returns 1 while C(6) = 0). The code
    restricts to the weight span.
Complexity
    As implemented, each (j, k) term uses a modular exponentiation,
    giving O(n p log p) multiplications in F_q; the iterative-power
    trick omega^{k a_j} = (omega^{a_j})^k reduces this to O(n p).
    The full weight range over the span costs O(p^2) evaluations
    after the precompute, and witness recovery O(n^2 p log p) as
    coded. Bit complexity is polynomial in n and log q. The
    algorithm is exact for every accepted instance and
    pseudo-polynomial: p grows with the coefficient span and q
    with n.

## Observation O1 (refuted; see 07-audit-o1.md)

O1 as originally recorded claimed a conditional O*(2^{n/5.2})
subset-sum algorithm. The round 3 audit reconstructs the derivation
and refutes the claim in every regime: residue counts cannot certify
solutions (modular aliasing, Theorem 8), so the construction does
not decide subset-sum; and the modulus search costs at least
2^{n/2} poly(n) even under GRH, with no proven unconditional bound,
so the counting subroutine reaches meet-in-the-middle level at best.
The parts that survive are the DFT identity itself, the exactness
condition q > 2^n, and the polynomial-time one-sided NO certificate
implemented as the residue_no_certifier candidate. Full analysis,
literature comparison, and the corrected proofs live in
07-audit-o1.md.
