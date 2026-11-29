# Audit of Observation O1

O1, as recorded in 01-theorems-round-1.md and conjecture C4, claimed
that counting residue-class multiplicities of subset-sum via
finite-field DFTs yields an exact O*(2^{n/5.2}) subset-sum algorithm,
conditional on effective short-interval prime-in-arithmetic-progression
results. This document reconstructs the derivation from scratch and
reports what is true and what is false in every regime.

## The claim under audit

For a in Z^n and a target t, define N(r) = #{ x in {0,1}^n :
a x == r (mod p) } for a prime p. The claim has three parts:

1. the DFT identity computing N(r) exactly, given a prime q > 2^n
   with q == 1 (mod p);
2. the cost O(n p) poly(log q) of that computation;
3. the conclusion that, with p near 2^{n/5.2}, this yields an exact
   O*(2^{n/5.2}) subset-sum algorithm whose only open obstacle is the
   search for the modulus q.

Parts 1 and 2 are true. Part 3 is false in every reading.

## Part 1: the DFT identity (true)

Lemma
    Let p be prime, q prime with q == 1 (mod p), omega a primitive
    p-th root of unity in F_q. Then for every r,

        N(r) = p^{-1} sum_{k=0}^{p-1} omega^{-k r}
               prod_{j=1}^{n} (1 + omega^{k a_j})   (mod q).

Proof
    Expand the product: prod_j (1 + omega^{k a_j}) =
    sum_x omega^{k a x}. Summing against omega^{-k r} applies the
    orthogonality sum_k omega^{k (s - r)} = p [s == r (mod p)].
    Since 0 <= N(r) <= 2^n < q, the congruence determines N(r)
    exactly. Verified in the test suite against direct cyclic
    convolution for random instances.

Hidden costs checked
    The primitive root omega needs no factorization of q - 1: pick h
    in F_q^* at random and set omega = h^{(q-1)/p}; then omega^p = 1,
    and omega != 1 happens with probability 1 - 1/p, which certifies
    order exactly p because p is prime. The coefficients a_j enter
    only through their residues mod p, costing poly(B) for B-bit
    coefficients. The product needs n multiplications per k, and the
    exponent omega^{k a_j} is computed by iterated powers, so part 2
    holds: O(n p) field operations for one residue, O(n p + p^2) for
    the full vector, each operation poly(log q) bit operations.

## Part 3a: modular aliasing (the decision is impossible)

The counts N(r) carry no YES information. N(t mod p) > 0 only shows
some x with a x == t (mod p); its weight may be t +- k p. This is the
modular aliasing the construction cannot see through.

Theorem 8 (aliasing occlusion)
    For every integer M >= 1 there exist two subset-sum instances of
    equal size, T1 = ((M, 3M), t = 4M) and T2 = ((3M, 2M), t = 4M),
    such that T1 is solvable (x = (1, 1)) and T2 is not
    (3 x1 + 2 x2 = 4 has no binary solution), while for every
    modulus p dividing M both have a == (0, 0) and t == 0 modulo p.
    Consequently the residue count vectors N_p(r) of the two
    instances coincide for every r and every such p, and no
    procedure that observes only these count vectors can tell them
    apart.
Corollary
    Positive counts never certify solutions: on the unsolvable T2,
    N_p(0) = 4 > 0 for every p dividing M. A YES answer would need a
    modulus exceeding the weight span (then the count is the exact
    solution count), i.e. p > sum |a_j| >= n 2^B for B-bit
    coefficients: pseudo-polynomial, a completely different regime
    from 2^{n/5.2}. The one decision the residue counts support is a
    sound NO certificate: N(t mod p) = 0 for any single p proves the
    instance has no solution. This certificate is occludable, as
    Theorem 8 shows, and is implemented as the residue_no_certifier
    candidate: polynomial time, no number-theoretic assumptions,
    never wrong, often unresolved.

## Part 3b: the modulus search (the claimed exponent is unattainable)

The construction needs a prime q > 2^n with q == 1 (mod p).

Linnik does not help
    Linnik's theorem bounds the least prime congruent to 1 modulo p
    by O(p^{5.2}) from zero. For p near 2^{n/5.2} this bound is about
    2^n, which lies at or below the required height: the shifted
    progression argument fails because Linnik's bound is independent
    of the starting residue. Dirichlet's theorem gives existence of
    q but no height bound at all, so no unconditional search bound of
    the form 2^n + 2^{o(n)} is established; the search over any such
    window is not even provably complete unconditionally, only
    heuristically (the expected prime count in [2^n, 2^{n+1}] is
    about 2^{0.81 n} / n).

GRH gives 2^{n/2}, not 2^{n/5.2}
    Under GRH the count of primes congruent to 1 mod p in an interval
    [X, X + Y] is Y / (phi(p) ln X) + O(sqrt(X) ln(pX)), so a prime
    is guaranteed once Y >= c phi(p) sqrt(X) ln^2(pX) =
    c p 2^{n/2} n^2. The window in candidate terms is Y / p =
    2^{n/2} n^2, so the search costs 2^{n/2} poly(n). Balancing the
    compute cost n p against this search gives p* = 2^{n/2} / n and a
    total of O*(2^{n/2}) exactly: the DFT construction, even with
    GRH, reduces to meet-in-the-middle. (The round 1 audit's
    statement that GRH puts q in [2^n, 2^n + O(p^{2+eps})] conflates
    the least-prime-from-zero bound with a near-height bound and is
    incorrect.)

Unconditionally
    The best unconditional short-interval prime-in-AP theorems in the
    needed range give windows polynomially larger than phi(p), so the
    search dominates the computation by a polynomial factor in 2^n
    over 2^{n/2} at best; no unconditional subexponential search
    bound is established at all by the arguments available here.

## Verdict

The conditional O*(2^{n/5.2}) subset-sum algorithm is false:

    as a decision algorithm, because residue counts cannot certify
    YES (Theorem 8) unless the modulus exceeds the weight span,
    which is pseudo-polynomial;
    as a counting algorithm, because the modulus search costs at
    least 2^{n/2} poly(n) even under GRH, and has no proven
    unconditional bound, so the claimed 2^{0.1923 n} is unattainable
    in every regime.

The modulus search is therefore not the only obstacle: modular
aliasing is a second, independent, and more fundamental one, and the
search itself resolves to MITM-level cost under GRH rather than to
the claimed exponent.

## Comparison with the subset-sum literature

Classical meet-in-the-middle (Horowitz-Sahni) runs in O(2^{n/2})
time and space; Schroeppel-Shamir in O(2^{n/2}) time and O(2^{n/4})
space. The representation-technique line improves the decision to
O(2^{0.337 n}) (Howgrave-Graham, Joux) and O(2^{0.291 n})
(Becker, Coron, Joux), with subsequent refinements reported near
2^{0.28 n} depending on the time-memory model. Every one of these
numbers exceeds 2^{n/5.2}, which is an a priori warning that a
2^{n/5.2} algorithm would be a record improvement requiring
exceptional evidence; the evidence fails. The correct statement of
the construction is: exact residue counting via finite-field DFTs
costs MITM-level time under GRH and is unproven unconditionally,
matching classical counting, and it does not decide subset-sum.

## What survives

The DFT identity (Lemma, verified in tests), the exactness condition
q > 2^n, the cost analysis, the aliasing occlusion theorem
(Theorem 8), and the one constructive survivor: the polynomial-time
one-sided NO certificate for equality subset-sum, implemented as the
residue_no_certifier candidate, which carries no number-theoretic
assumptions and is verified never wrong by the independent evaluator.
