# RH/GRH reopening audit for the Subset Sum work

Date: 2026-11-28

## Scope of this audit

The source archive worktree had no root Git metadata; its history was stored
under `.research-git/.git` and is preserved in
[`../provenance/subset-sum-research.bundle`](../provenance/subset-sum-research.bundle).
At the time of this audit, the available theory.org, attack_prompt.md,
carry_dag_demo.py, and other scripts contained no claim explicitly
conditional on RH or GRH. Their number-theory touchpoints are small-prime
hashes, modular/CRT coefficient filters, and a birthday-collision heuristic
for random shifted bit patterns. Their stated blockers are combinatorial or
information-loss issues, not a missing prime-existence theorem.

That limits what can be claimed about “previously abandoned” work: deleted
branches or notes are unavailable here, so this is an inventory of the
present research files and the conditional literature they point toward.
The number-theoretic lines to reopen are:

| Line | Original conditional assumption | Status after the formalized result |
|---|---|---|
| Adleman–Lenstra Algorithm A: deterministic exact-degree irreducible polynomial over F_p | Their Theorem 1 assumes “extended Riemann hypothesis”; Proposition 3 bounds a prime q with q=1 mod n and a prescribed inertness condition, where d=p^e n. | Degree 2 is recovered directly from Dirichlet GRH and a least-quadratic-nonresidue bound. Arbitrary degree is not shown to follow: the q-selection input may use Chebotarev for a nonabelian extension. |
| Prime in a prescribed arithmetic progression | Explicit short-interval existence and prime-count estimates under Dirichlet GRH. | Within scope. Existence and expected-time random construction are recovered; deterministic worst-case construction in the modulus bit length is not. No current Subset Sum file explicitly depends on this line. |
| Other current graph, fingerprint, CRT/DFT, and random-collision approaches | No RH/GRH premise appears in their derivations. | Not reopened by RH/GRH; their blockers are consistency, exponentially many states, aliasing, or input-distribution assumptions. |

Adleman–Lenstra also give an unconditional deterministic Algorithm B for an
irreducible polynomial whose degree is between d/(c log p) and d; it does not
solve the exact-degree construction problem. Prime-distribution facts used
there are unconditional and do not depend on Alpöge's theorem.

The conditional constructive line recovered from the literature is
Adleman–Lenstra's deterministic construction of exact-degree irreducible
polynomials over finite fields. Its degree-two case is now discharged by
Dirichlet GRH. The arbitrary-degree theorem cannot yet be declared discharged:
its 1986 paper calls its hypothesis “extended Riemann hypothesis” without
defining it there, and the effective Chebotarev input in the cited
Bach–Shallit machinery can require RH for Dedekind zeta functions of
nonabelian number fields. Alpöge's formalized GRH is explicitly only for
Dirichlet L-functions. This boundary needs to be respected.

## What the November 20 proof says

The Lean FRO/Mathlib joint statement endorses Alpöge's proof of Mathlib's
RiemannHypothesis. The independent Waterloo statement records the five
top-level results and their checked Lean statements:

* RH for the Riemann zeta function.
* `LFunction_ne_zero_of_half_lt_re`: for every modulus, every Dirichlet
  character (primitive or not), and every s with Re(s)>1/2, L(s,χ) is
  nonzero, except for the principal-character pole at s=1.
* `LFunction_eq_zero_re` and its primitive-character version: every zero in
  0<Re(s)<1 lies on Re(s)=1/2. This is GRH for Dirichlet L-functions.

The Lean FRO/Mathlib joint statement, published November 21 after the
November 20 announcement, certifies that the RH statement and proof match
Mathlib's vetted `RiemannHypothesis`. Waterloo's independent audit reports
that all 175,187 modules compiled, the five top-level theorems use only Lean's
three standard axioms, Lean's kernel replay accepted every module, and the
independent nanoda kernel checked the theorem dependency closure. “GRH” here
means GRH for Dirichlet L-functions. It does not assert GRH for arbitrary
Dedekind zeta, Hecke, Artin, or automorphic L-functions. The proof's use of
advanced machinery internally does not enlarge the theorem it proves.

Sources: [Lean FRO/Mathlib joint statement](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/),
[Waterloo's proof and verification page](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/),
[Waterloo's independent Lean audit and exact theorem statements](https://mrubinst.github.io/grh-lean-verification/).

## Reconstructed conditional construction: prime in an arithmetic progression

Dudek–Grenié–Molteni prove explicit short-interval prime results assuming
Dirichlet GRH, exactly within the newly proved scope. Their Theorem 1.2,
using natural logarithms, says that for q >= 3 and gcd(a,q)=1 a prime
p == a (mod q) lies within h of x when

    h >= phi(q) (1/2 log(q^2 x) + 15) sqrt(x),
    x >= (8 phi(q) log(q) loglog(q))^2.

With the stronger hypotheses

    h >= phi(q) (1/2 log(q^2 x^3) + 15) sqrt(x),
    x >= (15 phi(q) log(q) loglog(q))^2,

the interval contains at least sqrt(x) such primes. The theorem removes
the conditional existence obstacle for a prime in the progression.

It does not by itself give a deterministic worst-case construction in the
bit length of q. The theorem bounds the value of a prime by a quantity
polynomial in q, whereas the input contains only L=ceil(log2 q) bits. A
deterministic scan of the progression can therefore take exponential time in
L. The prime-count clause does give an expected-time Las Vegas construction.
Here is a bit-complexity version that avoids computing real logarithms:

1. Let L=ceil(log2 q), set x=(15 q L^2)^2, and let b=ceil(log2 x).
   Since ln(q) <= L and ln(ln(q)) <= L for q>=3, x satisfies the theorem's
   lower bound x >= (15 phi(q) ln(q) ln(ln(q)))^2.
2. Set B=ceil((2L+3b)/2+15) and h=q B sqrt(x). Since
   ln(q^2 x^3) <= (2L+3b)ln(2) < 2L+3b and phi(q)<=q, this integer h
   satisfies the theorem's stronger h lower bound.
3. Replace a by its least nonnegative residue modulo q. Compute the first and
   last progression indices k for which p=a+kq is positive and |p-x|<h, then
   compute their count N. Sample an index uniformly from this range (using
   rejection from a power-of-two range), form p, run AKS, and return it if
   prime; otherwise repeat. This does not enumerate the whole candidate range.

All quantities in these steps are computed with O(L)-bit integers. We have
sqrt(x)=15qL^2 and B=O(L); since a residue class has spacing q, the number
of candidates satisfies N<=2h/q+2=O(qL^3). The theorem guarantees at least
sqrt(x)=15qL^2 prime candidates. A uniform trial therefore succeeds with
probability Omega(1/L); the expected number of trials is O(L). AKS takes
deterministic time polynomial in the O(L)-bit candidate
length, so total expected bit time is polynomial in L. The algorithm always
returns a certified prime when it stops, and stops with probability 1, but
has no deterministic worst-case time bound. Any fixed retry cap restores a
worst-case cap only by allowing a nonzero failure probability.

This is the relevant distinction for any root-of-unity or prime-modulus
proposal: RH/GRH can prove a useful prime exists and can support efficient
randomized sampling, but a numeric upper bound alone does not make a
deterministic search polynomial in the number of input bits.

Source: [Dudek, Grenié, and Molteni, *Explicit Short Intervals for Primes in
Arithmetic Progressions on GRH*](https://sites.unimi.it/molteni/research/papers-pdf/42-molteni-Explicit_short_intervals_for_primes_in_arithmetic_progressions_on_GRH.pdf),
Theorem 1.2. It states the interval as |p-x|<h and the prime count as at
least sqrt(x). AKS is the deterministic primality test of [Agrawal, Kayal,
and Saxena](https://annals.math.princeton.edu/2004/160-2/p12).

## Recovered finite-field construction: quadratic case

For an odd prime p, let chi_p be the quadratic Dirichlet character modulo
p. Using natural logarithms, a GRH bound due to Bach gives a quadratic
nonresidue with a representative a < 2(ln p)^2 (any finite small exceptional
range can be checked directly). This assumption is only RH for zeta and GRH
for chi_p, both now covered by the formalized theorem. Assume p is supplied
as prime; if it is not certified, deterministic AKS primality testing adds
only polynomial bit time.

The deterministic construction is:

1. Let L=bit_length(p) and set the integer bound B=2L^2. Since
   ln(p)<=L, this covers Bach's range a<2(ln p)^2.
2. For each integer a=2,...,B, compute a^((p-1)/2) mod p.
3. Stop at the first result p-1 and output X^2-a in F_p[X].

Correctness: Euler's criterion says a^((p-1)/2) == -1 (mod p) exactly
when a is a nonsquare modulo p. A quadratic polynomial X^2-a over F_p is
irreducible exactly when a is a nonsquare. The GRH bound guarantees that the
scan finds one.

Worst-case bit cost: with L = ceil(log_2 p), there are O(L^2) tests.
Binary modular exponentiation uses O(L) modular multiplications per test;
schoolbook L-bit arithmetic costs O(L^2) bit operations per multiplication.
The total is O(L^5) bit operations and O(L) working bits, plus the O(L)-bit
output. This is deterministic and worst-case polynomial under the proved
Dirichlet GRH. For p=2, use X^2+X+1.

This recovers the degree-two case explicitly singled out by Adleman–Lenstra:
they note that removing their ERH condition for Algorithm A would give
deterministic irreducible quadratics, quadratic nonresidues, and square-root
construction. Here the needed degree-two result follows directly from the
Dirichlet character theorem, without importing a broader Chebotarev
assumption.

Sources: [Bach, *Explicit Bounds for Primality Testing and Related
Problems*](https://doi.org/10.1090/S0025-5718-1990-1023756-8), for the GRH
least-nonresidue bound; and [Adleman–Lenstra (1986)](https://pub.math.leidenuniv.nl/~lenstrahw/PUBLICATIONS/1986a/art.pdf),
for the degree-two implication they identify.

## Arbitrary-degree irreducible polynomials: the scope boundary

Adleman–Lenstra's Algorithm A takes a prime p and degree d, writes
d = p^e n with gcd(p,n)=1, and chooses a prime q such that

    q == 1 (mod n),
    p is inert in the degree-n subfield of Q(zeta_q).

The Gauss-period construction then gives an irreducible polynomial of degree
n; an Artin–Schreier tower handles the p^e factor. Their Proposition 3
uses ERH to guarantee such a q < C n^4(log(np))^2, making exhaustive search
polynomial in d and log(p). Their Theorem 1 consequently gives a
deterministic exact-degree construction under its ERH hypothesis.

Do not silently identify that entire hypothesis with the just-proved
Dirichlet GRH. The 1986 paper does not define ERH in the theorem statement.
Its cited prime-selection route uses effective Chebotarev for relatively
abelian extensions; the Bach–Shallit treatment states its least-prime input
under RH for a Dedekind zeta function of the relevant extension. Such an
extension need not be abelian over Q, and its Dedekind zeta function is not
covered merely by proving every Dirichlet L-function. Dirichlet GRH does imply
RH for Dedekind zeta functions of abelian extensions of Q, by their
factorization into Dirichlet L-functions; the cited relative extension is the
scope gap that still needs a special reduction or a stronger hypothesis.
The new proof therefore recovers the quadratic case, but it does not, on the
sources checked here, certify the general-n Adleman–Lenstra prime bound.
To claim more, first replace that input with a theorem whose exact hypotheses
are Dirichlet GRH, or independently reduce each relevant field to that scope.

This does not make finite fields themselves hard to construct:

* Exact-degree irreducibles over F_2 already have an unconditional
  deterministic polynomial-time construction (Shoup's bound is polynomial in
  the degree when the characteristic is fixed).
* For general F_q, randomized expected-polynomial construction is available;
  Rai (2024) gives a pseudo-deterministic expected
  O-tilde(d^4 log^4(q)) construction without RH. It is not a deterministic
  worst-case algorithm.
* The unresolved deterministic exact-degree problem for arbitrary large
  characteristic is distinct from mere field existence, which is
  unconditional.

Sources: [Adleman–Lenstra (1986), *Finding Irreducible Polynomials over Finite
Fields*](https://pub.math.leidenuniv.nl/~lenstrahw/PUBLICATIONS/1986a/art.pdf),
[Bach–Shallit (1989), *Factoring with Cyclotomic
Polynomials*](https://www.ams.org/journals/mcom/1989-52-185/S0025-5718-1989-0947467-1/S0025-5718-1989-0947467-1.pdf),
[Shoup, deterministic irreducible-polynomial construction](https://www.shoup.net/papers/detirred.pdf),
[Rai (2024), ECCC TR24-147](https://eccc.weizmann.ac.il/report/2024/147/).

## Consequences for the Subset Sum approaches

| Approach | Original derivation and failure | Effect of RH/GRH |
|---|---|---|
| Carry-only DAG | Per-column counts s_j are chosen independently, so different columns can use inconsistent item identities. For a=[5], t=4, it accepts although no subset works. | None. Prime distribution does not restore identity consistency. |
| Identity carry-DAG | A state remembers the selected item set and carry; its soundness follows from the column recurrence, but its state space can be exponential. | None. The vertex equivalence and state count are combinatorial. |
| Count-per-type compression | It merges selected items only when their remaining suffix values coincide. The birthday estimate assumes independent uniform input values; paired tags give a deterministic no-collision witness. | None. This is not a prime-distribution assumption. |
| Graph optimization | Reachability/shortest path on an explicit DAG costs O(V+E). The issue is that the sound graph can have exponentially many states; a quotient must preserve all accepting continuations. | None. RH neither shrinks V,E nor validates a lossy quotient. |
| Small-prime modular fingerprints | Residues are useful rejection filters, not exact future-feasibility states. A subset can sum to t+kq, so collisions remain. | None. Better prime selection cannot make a small residue injective on exponentially many sums or bound the number of candidates that exact verification must retain. |
| CRT/DFT coefficient extraction | Modulus M returns the sum of coefficients with exponents t+rM. Exact coefficient recovery from a single cyclic convolution needs M>sum_i a_i; this is pseudo-polynomial/exponential in the bit length. Separate existential tests modulo several primes can also pass on different witnesses. | Prime roots of unity may be easier to guarantee or sample, but aliasing and the required transform length remain. |
| Finite-field evaluation | A field can provide arithmetic or a fingerprint, but field construction alone does not isolate the coefficient or preserve integer equality. | Degree-two irreducible construction is now deterministic poly-bit under Dirichlet GRH; fixed-characteristic fields such as F_(2^k) were already constructible unconditionally. No Subset Sum solver follows. |

For an exact residue DP modulo M, retaining all reachable residues takes
O(nM) Boolean updates and O(M) bits. If M>sum_i a_i, residue equality
implies integer equality, but M can be Theta(n 2^m), so this is exponential
in m. If M is polynomial in the input length, it is only a relaxation.
Neither conclusion changes when M is prime.

### Reconstructing the carry graph and its bit cost

For a selected set X, binary addition obeys

    s_j(X) + c_j = t_j + 2 c_(j+1),
    s_j(X) = sum_i x_i * bit_j(a_i),   c_0 = 0.

More explicitly, let F_j contain the items whose least significant one-bit is
j. At layer j, the identity graph state is (c_j,X), where X is the selected
subset among items already activated at lower columns. Choose Y subset F_j
and set

    u = sum_(i in X) bit_j(a_i) + |Y| + c_j - t_j.

There is an edge to (u/2, X union Y) exactly when u is a nonnegative even
integer. Every item is given one binary choice exactly once, at its least
significant one-bit, and that choice remains in X thereafter. For a genuine
solution, its selected items define one such Y at each layer and the usual
addition carries give a path. Conversely, the edge equations across all
columns sum to the integer equality; requiring terminal carry zero makes the
path a genuine subset-sum witness. This proves soundness and completeness of
the identity graph. Zero-valued items can be deleted before building it.

The naive graph records only c_j and chooses the count s_j independently in
each column. For a=[5] (binary 101) and t=4 (100), it may choose s_0=0 and
s_2=1, although the only subset with bit 2 set is {5}, which also has bit 0
set. This is the concrete identity-consistency failure repaired by the state
construction above.

If F_j is the set of items first decided at column j (their least significant
one-bit is j), the graph has at most (n+1)2^n states per layer: at most n+1
carry values and 2^n selected subsets. A state has at most 2^|F_j| outgoing
choices. Since previously decided items and F_j are disjoint, there are at
most (n+1)2^n transitions per layer as well. For m columns,

    V = O(m(n+1)2^n),   E = O(m(n+1)2^n).

Reachability or a shortest path on an already explicit DAG takes O(V+E)
graph operations. In bit complexity, a state label or graph reference takes
O(n+log m) bits (the n-bit selected-item set plus carry, layer, and ID).
Using direct-address tables indexed by the item bitset and carry makes state
deduplication deterministic; encoding an index, generating a transition, and
accessing the table cost O(n+log m) bit operations up to standard arithmetic
factors. The direct construction and traversal has
worst-case time O(m(n+log m)(n+1)2^n) bit operations and full-graph space
O(m(n+log m)(n+1)2^n) bits. Layered reachability reduces space to
O((n+log m)(n+1)2^n) bits, but not the worst-case exponential work.
Integer-weighted shortest path additionally pays for addition/comparison on
the edge-weight bit lengths. The familiar O(V+E) bound is not polynomial in
the Subset Sum input length when V and E are exponential.

The exact-sum state is sound at any fixed stage: the undecided suffix R is
common, and a partial sum S can be completed exactly when t-S is a subset
sum of R. Merging equal S is therefore valid even if the carry values differ.
The carry is determined from selected low residues when the low-bit
congruence is satisfied, but it is not generally determined by the full
partial sum. A value DP keeps sums up to t and has O(n(t+1)) Boolean bit
updates and O(t) bits of storage; t may be exponential in its binary length.
This is a sound representation improvement over identity-carry states, not
a polynomial-time algorithm in the worst-case bit model.

For any graph quotient, exactness requires preserving acceptance for every
continuation from the merged states. Prime choices cannot validate a quotient
that violates this condition. A filter may still be used as a heuristic if
all ambiguous cases are retained for exact verification; in that design the
cost is the number of survivors, and no worst-case saving follows from
Dirichlet GRH.

## Carry-DAG derivation to retain

For a selected set X whose items have been decided before column j,
the sound recurrence is

    s_j + c_j = t_j + 2 c_(j+1),
    c_j = (sum_(i in X)(a_i mod 2^j) - (t mod 2^j)) / 2^j,

whenever the lower j bits match. The formula pins carry from the sum of
the selected low residues. It does not say that the carry is a function of
the exact total S_X=sum_(i in X) a_i; indeed the existing example with
a=[9,5,7,31,25,11,4], t=11, and S_X=25 has two different carries
at column 1.

At a fixed stage, however, equal exact totals do imply equal future
feasibility: the undecided set R is common, and completion asks whether
t-S_X is a subset sum of R. An exact sum-state DP can therefore process
items in least-set-bit order and add newly decided item values, while pruning
states whose low bits disagree with t. This is a separate representation
from the carry-only graph. For a fixed nonnegative target, states with
S_X>t are all dead and can be merged; lower-bound claims must specify
whether the DP is uniform over suffixes/targets or adaptive to the fixed
instance. Do not use the current blanket “coarsest state equivalence”
wording as a fixed-instance lower bound.

## Reopening decision

1. Reopen the exact degree-two finite-field constructor and its use of a
   quadratic nonresidue; provide the deterministic scan and bit bound above.
2. Audit any proposal needing primes in progressions separately as
   existence, Las Vegas expected-time construction, and deterministic
   worst-case construction.
3. Keep carry-DAG compression, shortest-path graph optimization, small-modulus
   fingerprints, and CRT/DFT aliasing closed unless a new argument addresses
   their combinatorial or information-loss barrier directly.
4. Do not advertise the general Adleman–Lenstra exact-degree algorithm as
   unconditional from Alpöge's result until its ERH/zero-family hypothesis is
   shown to be Dirichlet-only.
