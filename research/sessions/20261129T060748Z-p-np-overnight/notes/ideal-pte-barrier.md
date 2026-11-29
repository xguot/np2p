# Barrier: exact moments up to n-1 cannot decide Subset Sum (ideal PTE pairs)

Session 20261129T060748Z-p-np-overnight. Begun in iteration 4; revised,
verified, and extended in iteration 6 (see `CORRECTIONS.md`). Every claim is
labeled at first use. This note closes the gap left in
`pte-moment-barrier.md` (iteration 3): the Prouhet-Thue-Morse pairing reaches
only degree log2(n). Here we exhibit pairs with the MAXIMAL possible moment
agreement -- s_1..s_{n-1} equal, budget n-1 -- and prove that no larger budget
can ever admit a pair (budget n determines the multiset).

## Model (same as iteration 3)

A symmetric-statistic procedure is a deterministic Subset Sum decider whose
every query value is a fixed function of (s_0..s_k, t), s_m = sum_i a_i^m,
with degree budget k; adaptivity is allowed. Master lemma (proved in
`pte-moment-barrier.md`, reused here): if the view pi(I) = (s_0..s_k, t) is
identical on two instances with opposite answers, every procedure of this
model errs on one of them.

## Structure lemma (proved here)

Lemma 1. Let A, B be n-element multisets with monic polynomials
F(x) = prod_{a in A} (x - a), G(x) = prod_{b in B} (x - b).

(a) s_m(A) = s_m(B) for m = 1..n-2  iff  F - G is a polynomial of degree <= 1.

(b) s_m(A) = s_m(B) for m = 1..n-1  iff  F - G = c is a constant; then
    c = (-1)^n (e_n(A) - e_n(B)) and F' = G' (the two monic polynomials have
    a common derivative). Call such a pair an IDEAL pair when c != 0 (A != B).

    Correction (iteration 6): an earlier draft of this lemma wrote
    c = (-1)^n (e_n(B) - e_n(A)), the negation. The constant term of F is
    (-1)^n e_n(A), so F - G = (-1)^n (e_n(A) - e_n(B)). The same draft's
    n = 4 witness recorded c = 180, which contradicted its own displayed
    polynomials; the correct value is c = -180. Both errors are fixed here
    and are covered by the executed check `verify_ideal_pte_barrier.py`.

(c) s_m(A) = s_m(B) for m = 1..n  implies  A = B. Consequently NO pair can
    agree on n moments, so budget n-1 is the largest budget any barrier
    family can reach; the pairs below are tight.

Proof. Newton's identities (restated in `pte-moment-barrier.md`) give
s_1..s_j -> e_1..e_j and e_1..e_j -> s_1..s_j over Q (char 0). Agreement on
s_1..s_j is therefore equivalent to agreement on e_1..e_j. The coefficient
of x^{n-i} in F is (-1)^i e_i(A); the claims are coefficient comparisons of
F - G, and (c) is "same monic polynomial". For the derivative: F - G = c
gives F' = G'. The formula for c in (b) is the constant term,
(-1)^n e_n(A) - (-1)^n e_n(B).

Lemma 2 (proved). (a) An ideal pair is disjoint: A cap B = empty, since
a shared element x gives 0 = F(x) - G(x) = c != 0. In the degree-<=1 case
(budget n-2) the two multisets share at most one element.

(b) Translation by m preserves ideal-ness (roots shift, difference c is
unchanged), and scaling by L >= 1 maps an ideal pair to an ideal pair with
difference L^n c.

(c) For the linear case F - G = alpha x + beta with A and B DISJOINT,
prod_{a in A} (alpha a + beta) = prod_{b in B} (alpha b + beta)
= (-1)^n prod_{a in A} prod_{b in B} (a - b) != 0.
Disjointness cannot be dropped (correction, audit): A = {0,2}, B = {1,2}
has F - G = x - 2, yet both products equal 0 because the shared root 2
satisfies alpha*2 + beta = 0. With disjoint inputs the conclusion holds; the
disjoint A = {0,3}, B = {1,4} gives -8 = (-1)^2 * (-8).
Proof (disjoint case): at x = a in A the relation F - G = P reads
0 - G(a) = P(a), so P(a) = -G(a); at x = b in B, P(b) = F(b). Multiply over
A and over B and use prod_b (a - b) = (-1)^n prod_b (b - a)... carried out
in full in the iteration log; numeric check below (n = 3, c = 24:
R = prod_{a,b}(a-b) = (-24)^3 = -13824 = (-1)^3 * 24^3).

## Ideal pairs with opposite answers (proved, hand-verified)

For n = 2, 3, 4, 5 the following disjoint n-subsets of nonnegative integers
satisfy 0 in A, 1 in B, min(A minus {0}) >= 3, s_m(A) = s_m(B) for
m = 1..n-1, and opposite Subset Sum answers at t = 1 (B YES because 1 in B;
A NO because the smallest positive element of A exceeds 1 and 0 in A).

n=2  A = {0, 3}          B = {1, 2}          F - G = -2
n=3  A = {0, 5, 7}       B = {1, 3, 8}       F - G = 24
n=4  A = {0, 4, 7, 11}   B = {1, 2, 9, 10}   F - G = -180
n=5  A = {0, 4, 8, 16, 17}  B = {1, 2, 10, 14, 18}   F - G = 5040
n=6  A = {0, 3, 5, 11, 13, 16}  B = {1, 1, 8, 8, 15, 15}   F - G = -14400

The n = 6 witness is a multiset pair (B has repeated values); it was found by
the exhaustive signature scan in `explore_optimal_degree.py`, not by hand.

Verification (exact integer arithmetic, done by hand this iteration):
n=2: s_1 = 3 = 3; F = x^2 - 3x, G = x^2 - 3x + 2.
n=3: s_1 = 12 = 12, s_2 = 74 = 74; F = x^3 - 12x^2 + 35x,
G = x^3 - 12x^2 + 35x - 24.
n=4: s_1 = 22 = 22, s_2 = 186 = 186, s_3 = 1738 = 1738;
F = x^4 - 22x^3 + 149x^2 - 308x, G = F + 180 (so F - G = -180).
n=5: s_1..s_4 = 45, 625, 9585, 153409 on both sides;
F = x^5 - 45x^4 + 700x^3 - 4320x^2 + 8704x, G = F - 5040.
n=6: s_1..s_5 = 48, 580, 7776, 109444, 1584288 on both sides;
F = x^6 - 48x^5 + 862x^4 - 7104x^3 + 26209x^2 - 34320x,
G = F + 14400 (so F - G = -14400).

Newton cross-checks (independent of the products): the identity
s_n(A) - s_n(B) = (-1)^{n+1} n (e_n(A) - e_n(B)) holds for every ideal pair
because the lower Newton terms cancel. With e_n(A) = 0 (0 in A):
n=2: s_2(A)-s_2(B) = 9 - 5 = 4 = (-1)^3 * 2 * (0 - 2).
n=3: 468 - 540 = -72 = (-1)^4 * 3 * (0 - 24).
n=4: 17298 - 16578 = 720 = (-1)^5 * 4 * (0 - 180).
n=5: 2502225 - 2527425 = -25200 = (-1)^6 * 5 * (0 - 5040).
All four agree.

Theorem (proved). For each n in {2, 3, 4, 5, 6} there are two n-element Subset
Sum instances agreeing on s_0..s_{n-1} (hence on every symmetric statistic of
degree <= n-1) and on the target 1, with opposite answers. By the master
lemma, every symmetric-statistic procedure with degree budget n-1 errs on
one of the pair. By Lemma 1(c), no pair can agree on s_1..s_n, so this is
the largest budget that is reachable at all: the model fails at its
information-theoretic ceiling, not because the statistics are too coarse by
a constant factor.

Corollary (proved). The combined barrier extends: scale A and B by
L = lcm of any fixed modulus set, target L. All elements and the target are
0 modulo every modulus (residue agreement, exactly as in iteration 3),
moments agree for m <= n-1 (each side scales by L^m), and multiplication by
L >= 1 is a bijection of subset-sum sets, so the opposite answers at t = 1
carry over to t = L. Fixed-modulus-residue queries plus exact symmetric
statistics of degree <= n-1 still cannot decide Subset Sum, for
n in {2, 3, 4, 5, 6}.

## Why these pairs are not part of an obvious infinite family (proved)

Lemma 3 (naive combination is capped at min(k, l); proved). Let A =_k B
mean equal sizes and s_m(A) = s_m(B) for m = 1..k, and similarly C =_l D.
For every integer h, put

    A + hC = { a + h c : a in A, c in C },   B + hD = { b + h d : b in B, d in D }.

taken as multisets, so |A + hC| = |A||C| = |B||D| = |B + hD| by construction;
a value collision contributes multiplicity, not a size change. Then
A + hC =_{min(k,l)} B + hD. Proof: the binomial expansion

    s_i(A + hC) - s_i(B + hD)
      = sum_{j=0}^{i} C(i,j) h^j [ s_{i-j}(A) s_j(C) - s_{i-j}(B) s_j(D) ]

has every bracket zero when i <= min(k,l): if i - j = 0 the bracket is
s_0(A)s_0(C) - s_0(B)s_0(D) = 0 by equal sizes; otherwise i - j <= i <= k
gives s_{i-j}(A) = s_{i-j}(B) and j <= i <= l gives s_j(C) = s_j(D).

What is proved and what is only observed. The equality at degree min(k,l) is
proved above. Sharpness -- that the difference at degree min(k,l)+1 is
nonzero -- is NOT proved here; it depends on the specific pairs and h. It was
verified on all 24 (pair, h) combinations tried (h in {1,2,3,10},
sizes 2..5), and never failed. So the capping statement is proved; "exactly
min" is proved-cap at min plus empirical sharpness on the tested family.

Consequence (proved). Combining an ideal pair of size n1 (budget n1-1) with
one of size n2 (budget n2-1) yields size n1*n2 at budget at least
min(n1-1, n2-1), which is <= n1*n2/2 - 1, strictly below the ideal budget
n1*n2 - 1 whenever n1, n2 >= 2. So this operation cannot produce ideal pairs
for larger sizes from smaller ones under the tested family; a construction
reaching degree min+1 or beyond at these sizes would have to differ from
this combination.

Corroboration (empirical, exact arithmetic). Combinations of the recorded
pairs for sizes 2,3,4,5 with h in {1,2,3,10} gave an agreeing degree exactly
min(k,l) in all 24 cases (`audit_lemma3.py`); the earlier h in {1,3,10} run
(`scratch_min_compose.py`) gave the same in all 18. No combination showed a
value-collapse size change. Example: k=2, l=4 with h=10 gives size 15 and
agreeing degree 2, not 14.

Raising attempts, all shown to fail this iteration:

(1) Symmetric concatenation A' = A cup (B + m), B' = B cup (A + m) raises
the degree budget by exactly 1: s_j(A') - s_j(B') = sum_{r=1}^{j} C(j,r)
m^r [s_{j-r}(B) - s_{j-r}(A)], which vanishes iff j - r <= n-1 for every
r >= 1, i.e. j <= n. From an ideal pair (budget n-1, size n) this yields
budget n at size 2n, not ideal (2n-1 needed). Adding equal points u = v to
both sides cannot repair j = n+1: the surviving term is (n+1) m
(s_n(B) - s_n(A)) != 0 and u^{n+1} cancels.

(2) Product mixing F*(x) = F(x) G(x - t), G*(x) = G(x) F(x - t):
F* - G* = c (G(x-t) - G(x)), of degree n-1, never constant for n >= 2
(and t != 0; t = 0 is trivial). Correction (audit): an earlier draft said
degree n; for n = 2 and t != 0 the difference is 4x - 8, which is degree 1.
All variants with a linear multiplier (xF - dG, xG - dF and
(x-r)F vs (x-r)G) leave a linear difference c(x + const) != 0.

(3) Reflected (symmetric) ideal pairs. For B = tau - A (translated
mirror), ideal-ness is equivalent to all odd centered power sums
sum (a - tau/2)^m vanishing for odd m <= n-1, i.e. prod (x - d_i)
= x R(x^2) + e with R monic of degree (n-1)/2 and e != 0, d_i = a_i - tau/2.
For even n this forces prod (x - d_i) to be an even polynomial, D = -D, and
the pair is trivial. For odd n nontrivial pairs correspond exactly to
polynomials x R(x^2) + e with e != 0 that split into n distinct integer
roots (our n=3 pair: x^3 - 13x + 12, roots -4, 1, 3; the n=5 pair centered:
x^5 - 110x^3 + 2629x + 2520, roots -9, -5, -1, 7, 8). Appending ANY two
integer roots breaks the odd form: prod (x-d)(x-u)(x-v) has even-degree
terms -(u+v) x^2 R(x^2) + e x^2, which vanish identically only when R is
constant, i.e. n = 1. So the reflected family has no two-root extension
step; the examples are rigid.

Consequence: the ideal pairs exhibited here are not obtainable by the
standard PTE raising moves, and the standard moves provably fail to produce
ideal pairs from ideal pairs.

## Finite search evidence (iteration 6, empirical)

All commands below use exact integer arithmetic and fixed deterministic
order; none of them is a proof.

- Size-6 witness: an exhaustive scan of all 376,740 multisets of size 6 with
  entries in [0, 22] bucketed by the signature (s_1..s_5) yields 8 disjoint
  colliding pairs, all with opposite Subset Sum answers. The note's n = 6
  witness is one of them. This is the first size above 5 and is new here.
- Minimal box-max witnesses (repeated values allowed), both strictly smaller
  than the distinct-element witnesses in the table:
  n = 3: A = {0,3,3}, B = {1,1,4} has max element 4, and no ideal collision
  exists with max element <= 3.
  n = 4: A = {0,3,4,7}, B = {1,1,6,6} has max element 7, and no ideal
  collision exists with max element <= 6.
  n = 5: no ideal collision exists with max element <= 17; the recorded
  witness has max element 18.
  These bounds are exhaustive within the stated box.
- Negative bound at size 7: no two 7-multisets with entries in [0, 40]
  (62,891,499 signatures) agree on s_1..s_6. So an n=7 ideal pair, if it
  exists, needs a maximum element of at least 41.
- Negative bound at size 8: no two 8-multisets with entries in [0, 30]
  (48,903,492 signatures) agree on s_1..s_7. At n = 8 the padded PTE pairs
  already exclude budgets k <= 3, so the first open degree is k = 4.
- Reflection ansatz, direct: scanning all c in [10, 34] for a multiset A with
  s_m(A) = s_m(c - A) for m <= 6 finds nothing.
- Reflection ansatz, meet-in-the-middle: for odd n a reflected pair is
  A = d + c, B = -d + c with s_1 = s_3 = ... = s_{n-2} = 0 on d. Bucketing
  half-blocks by (s_1, s_3, ...) and matching exact negations, the search is
  linear in the number of half-blocks instead of quadratic. For n = 5 it
  reproduces known reflected pairs from |d| <= 10, validating the routine.
  For n = 7 it finds no reflected pair for |d| <= 48 (R = 48; larger R
  exceeds the memory budget of the bucketed search and was stopped). This is
  a structured-subfamily negative result, not a bound on all ideal pairs at
  n = 7.
- Disjointness lemma: exhaustive over all colliding pairs of n-multisets
  with entries in [0, 12] for n = 2,3,4,5 (161, 45, 11, 0 pairs); none
  shares an element. This checks the proof of Lemma 2(a), not a substitute
  for it.
- Lemma 3 sharpness: all 18 combinations of the recorded pairs for sizes
  2..5 with h in {1,3,10} agree on exactly s_1..s_min(k,l) and no further
  degree (`scratch_min_compose.py`); the permanent verifier checks 12 of
  them.

## Verification executed (iteration 6)

All four session verifiers now run to completion with exit status 0:

    python3 -B verify_modular_query_barrier.py
    python3 -B verify_pte_moment_barrier.py
    python3 -B verify_ideal_pte_barrier.py
    python3 -B verify_optimal_degree_barrier.py

The iteration-2 and iteration-3 scripts had two model-legality bugs in the
checks, not in the barrier proofs: a bit probe was tested against a modulus
set that did not contain 2^(b+1) (so the probe lay outside the model), and a
degree-1 adaptive statistic was used at degree budget k = 0. Both are fixed.
The iteration-4 script `verify_ideal_pte_barrier.py` was authored but never
executed; on first execution it failed for two independent reasons, a wrong
coefficient indexing in `elementary()` and a wrong Horner recurrence in
`product_poly()`, and it also carried the n = 4 sign error in c. After the
three fixes it passes. These are recorded as corrections, not silent edits.

## Exact frontier of the symmetric-statistic model

Monotonicity (proved, and used throughout). A budget-k procedure's view is
(s_0..s_k, t). If two instances agree on s_0..s_{k'}, they agree on s_0..s_k
for every k <= k'. So:

- Incompleteness at budget k implies incompleteness at every budget <= k.
  One colliding pair at degree K refutes every budget k <= K at that size.
- Completeness at budget k implies completeness at every budget >= k (up to
  n, where it is trivially complete).

Hence the incompleteness set at a fixed size n is a downward-closed set of
budgets and the completeness set is upward-closed: there is a single
threshold K*(n) with incompleteness exactly for k < K*(n) and completeness
exactly for k >= K*(n). The open question is the value of K*(n).

Now call a budget-k symmetric-statistic procedure complete exact if it is
correct on every instance of size n. "Complete" here is information-
theoretic, not computational: it means the view (s_0..s_k, t) determines the
correct answer, i.e. some deterministic function of the view is a correct
decider. It never means the decider is efficient, and this note makes no
complexity claim about it. Then, for all n >= 1:

- k >= n. Complete, and only trivially so (proved). By Newton's identities
  the view (s_1..s_n, t) determines the multiset, so the representation is a
  re-encoding of the instance: s_m <= n a^m, so s_m has O(m log a + log n)
  bits and storing s_1..s_n exactly costs O(n^2 log a + n log n) bits, the
  same order as the sorted instance. It compresses nothing. So K*(n) <= n.
  (The induced decider is only as fast as solving Subset Sum on the
  reconstructed instance; the point is that the view carries full
  information, so no information-theoretic barrier can apply there.)
- 2^k <= n. Incomplete (proved). Take the Prouhet-Thue-Morse pair of
  size 2^k, which agrees on s_0..s_k with opposite answers at t = 1, and
  append n - 2^k zeros to both members. Zero padding keeps the sizes equal,
  every moment, both subset-sum sets, and the target, so the padded pair
  still collides with opposite answers at budget k. So
  K*(n) > floor(log2(n)).
  (Correction, iteration 6: the size of the PTE pair is 2^k, not 2^{k+1}.
  An earlier draft stated the weaker condition 2^{k+1} <= n, which
  understated the proved region by one in the degree.)
- n in {2,3,4,5,6}. The explicit ideal pairs agree on s_1..s_{n-1}, so by
  monotonicity they refute every budget k <= n-1 at size n. Combined with
  the region k >= n, this gives K*(n) = n exactly: at these five sizes the
  model is completely characterized, and symmetric statistics of every
  degree below n are insufficient. (n = 1 also has K*(1) = 1: the pair
  {0} versus {1} agrees on s_0 and differs on s_1, and budget 0 is the
  Prouhet-Thue-Morse case k = 0.)
- n >= 7. floor(log2(n)) < K*(n) <= n is open. For n = 7 the open budgets
  are 3 through 6; for n = 8, 4 through 7. Equivalently, the open question
  is whether an ideal (degree n-1) pair exists at size n, or more generally
  whether any colliding pair with opposite answers exists at any budget in
  that range.

The precise open question is not whether symmetric statistics help, but
whether K*(n) < n for some n >= 7. Every completion of the gap would be a
new ideal (or nearly ideal) PTE construction with a separating target.

## Status

- Lemma 1 (structure, tightness at budget n-1): proved. Sign corrected.
- Lemma 2 (disjointness, translation/scaling invariance, product identity):
  proved.
- Lemma 3 (naive combination capped at min(k,l)): proved; it shows the
  cartesian route cannot build ideal pairs for larger sizes.
- Theorem (budget n-1 barrier for n in {2,3,4,5,6}): proved by exact
  computation of the polynomials and the Newton identity, and re-checked by
  the executed `verify_ideal_pte_barrier.py` and
  `verify_optimal_degree_barrier.py`. The n = 6 witness is new in iteration 6.
  Its status is proved, not empirical: a single explicit witness whose moment
  equalities and opposite answers are exact integer facts suffices to prove
  the existential theorem instance at n = 6. The search that *found* the
  witness is empirical and is not part of the proof; the witness itself is
  the certificate.
- Raising moves (1)(2)(3): proved to fail.
- Existence of ideal pairs for every n (equivalently a budget n-1 barrier
  for all n, or a complete classification of split x R(x^2) + e): unresolved.
  External literature (not verifiable offline in this archive): ideal PTE
  solutions are known for further sizes (up to n = 10 per Borwein's CECM
  survey "The Prouhet-Tarry-Escott problem", 2002, and Kelly's examples);
  whether ideal solutions exist for every n is, per that survey, a known
  open problem. Treat these citations as memory, not archive evidence.
- Instance-adaptive moduli and non-symmetric raw-value queries remain
  unresolved (inherited from iterations 2 and 3).
- The barrier family and the ideal-pair results are not yet registered in
  the shared KNOWN-BARRIERS.md or OPEN-PROBLEMS.md. That registration is a
  merge-time action for a reviewer, since this session branch does not merge
  automatically.

No P vs NP statement is claimed. The result says: for these sizes, no
compressed exact representation whose view is fixed-modulus residues plus
symmetric statistics of any degree <= n-1 can decide Subset Sum; and no
budget can do better than n-1 without full information (budget n determines
the multiset). Bit complexity: computing s_0..s_{n-1} exactly costs
poly(n, B) bit operations (B = coefficient bit length), so the failure is
information-theoretic, as in iteration 3.
