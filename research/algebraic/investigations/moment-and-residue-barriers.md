# Exact moment and residue barriers for Subset Sum

Audit record for autonomous session `20261129T060748Z-p-np-overnight`,
reviewed through checkpoint commit `bea55c6` and the associated uncommitted
review edits. The raw session branch and logs remain the provenance record.
These are limitations of restricted summaries for Subset Sum. They do not
give an algorithm or a lower bound for unrestricted BIP.

At this snapshot, the session metadata still said `iterations_completed: 5`
while its progress log described checkpoint 6, and its status remained
`active`. Treat the session report as a checkpoint record, not a finalized
session state.

## Models and status

All results below are **proved** in the stated models. Computational checks
are separate bug checks and are not used as proofs.

For an item multiset `A = (a_1,...,a_n)`, let

    s_j(A) = sum_i a_i^j,     s_0(A) = n.

A degree-`k` moment view consists only of `(s_0,...,s_k,t)`. A procedure may
apply arbitrary deterministic functions to this view and may adapt its
queries, but cannot read other information about the instance. A residue view
uses the ordered coefficient and target residues modulo a **finite,
instance-independent global set** of moduli. A combined view uses both. The
indistinguishability argument applies to any halting procedure whose complete
view is identical on two instances with opposite answers.

## Fixed finite modulus sets

**Theorem.** No procedure that sees an instance only through residues modulo
an arbitrary fixed finite set `M` decides Subset Sum on every input. The
collision can also preserve the number of items and the bit length of every
coefficient and the target.

Let `L = lcm(M)`, with `L = 1` when `M` is empty, and set
`X = 2^bit_length(L)`. Compare the one-item instances `(A,t)=((X),X)` and
`(A',t)=((X+L),X)`. Since `X > L`, both item values have the same bit length.
They are congruent modulo every modulus in `M`, and the target and item count
are identical. The first instance is feasible using its item; the second is
infeasible because its only positive subset sum is `X+L > X`. Their complete
residue views agree, so every procedure restricted to that view returns the
same answer on both.

The finiteness condition matters: an infinite family of moduli need not have a
finite common multiple, and sufficiently rich residue access can reveal the
integer itself. This theorem does not cover instance-dependent moduli, raw
integer comparisons, or algorithms that observe unmodeled input data. In
particular, a fixed bit probe is covered only when its required power-of-two
modulus belongs to the fixed finite set.

## Prouhet–Thue–Morse moment collisions

For `k >= 0`, define

    A_k = {j in [0, 2^(k+1)) : popcount(j) is even},
    B_k = {j in [0, 2^(k+1)) : popcount(j) is odd}.

Each side has `2^k` items; `2^(k+1)` is the size of the value interval, not
the number of items. Define `0^0 = 1`, so `s_0` is the cardinality.

The signed generating polynomial is

    P(z) = product_(i=0)^k (1 - z^(2^i))
         = sum_(j=0)^(2^(k+1)-1) (-1)^popcount(j) z^j.

Each factor has a simple zero at `z=1`, hence
`P(z)=(1-z)^(k+1)Q(z)` with
`Q(1)=2^(k(k+1)/2) != 0`. The Euler operator `z d/dz`, iterated `m` times,
maps `sum c_j z^j` to `sum c_j j^m` at `z=1`. Its derivatives through order
`k` vanish on `P`; the derivative at order `k+1` is
`(-1)^(k+1)(k+1)!Q(1) != 0`. Therefore the two sets agree on `s_0,...,s_k`
and differ on `s_(k+1)`.

At target `1`, `B_k` is YES because it contains `1`; `A_k` is NO because its
smallest positive item is `3` for `k >= 1`. For `k=0`, `A_0={0}` and
`B_0={1}`, giving the same separation. Thus every degree-`k` moment-only
decider fails on an instance with `2^k` items.

Zero-padding both lists extends the collision to every instance size
`n >= 2^k`, without changing any power sum, subset sum, or target answer.
Consequently the moment-only model is incomplete whenever
`k <= floor(log2 n)`.

## Equal-length combined witnesses

The preceding witnesses can hide input-length metadata, even when the model
includes finite fixed moduli and moments. Let `R = 2^(k+1)`, let `L` be the
finite-modulus lcm (or `1`), choose the power of two
`Q = 2^bit_length(LR)`, and set `C = ceil(Q/L)`. Replace each `x` in `A_k`
or `B_k` by `L(C+x)` and use target `t=L(C+1)`.

All transformed coefficients and the target lie in `[Q,2Q)`, so every one
has the same bit length on both instances. The item counts remain `2^k`.
Every transformed value is zero modulo every modulus in the fixed set.
For `m <= k`, binomial expansion expresses the transformed `m`th moment as
a linear combination of the original moments `s_0,...,s_m`; these moments
agree on the two sides. `B_k` contains the transformed target (from `x=1`).
On the A side the transformed zero is smaller than the target, every other
item is larger than the target, and any subset with at least two items
exceeds it. Hence the answers still differ.

The same construction works for the explicit ideal pairs below, replacing
`R` by one plus their maximum value and `k` by `n-1`. It preserves their
degree-`n-1` moments, finite residues, and equal bit lengths.

## Ideal moment pairs and the information ceiling

Newton's identities imply that equality of `s_1,...,s_j` is equivalent to
equality of the first `j` elementary symmetric functions. For two
`n`-multisets, this gives:

- equality on `s_1,...,s_(n-2)` iff their monic root polynomials differ by a
  polynomial of degree at most one;
- equality on `s_1,...,s_(n-1)` iff the monic root polynomials differ by a
  constant `c`; its sign is
  `c = (-1)^n (e_n(A)-e_n(B))`;
- equality on `s_1,...,s_n` forces the multisets to be identical.

Thus `n-1` is the largest possible moment budget for a collision between
distinct `n`-multisets. For an ideal pair, `c != 0`, so the pair is disjoint:
a shared root would make the polynomial difference vanish at that root.
More generally, distinct `n`-multisets agreeing through degree `n-2` share
at most one value. If they shared two, cancelling both would leave
`n-2`-multisets determined by the remaining first `n-2` moments, forcing the
original multisets to be equal. Common translation preserves the moments and
the constant `F-G`; scaling by an integer `L` multiplies `F-G` by `L^n`.

The following nonnegative integer examples have opposite Subset Sum answers
at target `1`. Their first `n-1` moments agree, and `F-G` is the displayed
constant. Repeated values are allowed, as in Subset Sum.

| n | A | B | F-G |
|---:|---|---|---:|
| 2 | `{0,3}` | `{1,2}` | `-2` |
| 3 | `{0,4,5}` | `{1,2,6}` | `12` |
| 4 | `{0,6,7,13}` | `{1,3,10,12}` | `-360` |
| 5 | `{0,4,8,16,17}` | `{1,2,10,14,18}` | `5040` |
| 6 | `{0,3,5,11,13,16}` | `{1,1,8,8,15,15}` | `-14400` |

Additional verified witnesses from the earlier session draft are
`{0,5,7}/{1,3,8}` at `n=3` (`F-G=24`) and
`{0,4,7,11}/{1,2,9,10}` at `n=4` (`F-G=-180`).

Each A contains `0` and has no item `1`; each B contains `1`, so the target
answers are opposite. These explicit examples prove that the degree-`n-1`
moment view fails at its maximum collision budget for `n=2,...,6`. They do
not prove that such a pair exists for every `n`.

In fact, any distinct ideal PTE pair yields a Subset Sum separator after a
common translation. First translate the pair so its entries are nonnegative,
let `U` be the largest entry, and choose a power of two `C>U`. Replace each
item `x` by `C+x` and choose `a in A` as the target offset. The A instance
reaches `C+a` with the singleton `a`. The B side has no matching singleton
because the ideal pair is disjoint; its empty subset is too small, and every
subset of at least two items sums to at least `2C > C+U >= C+a`. All items
and the target lie in `[C,2C)`, so their bit lengths agree. The power-sum
equalities survive translation. Thus an ideal pair of size `n` implies a
degree-`n-1` Subset Sum barrier even if the original pair had no separating
target.

The separation argument only requires an item value in `supp(A) minus supp(B)`;
full disjointness is stronger than necessary. Therefore common-zero padding
of a known ideal pair preserves a nonzero A-only item and yields a
lower-degree moment collision at each larger item count.

**Externally established sizes.** Ideal integer PTE solutions are known for
sizes `n <= 10` and `n = 12`, and for no other size. This is stated verbatim
in the current search paper (Coppersmith, Mossinghoff, Scheinerman and
VanderKam, 2024): "Ideal solutions in the PTE problem over Z are known for
n <= 10 and n = 12." The same paper extends the symmetric searches at sizes
9, 10, 11 and 12 to height 2000 and runs the first extensive searches at
sizes up to 16; it reports no size-11 or size-13-and-above solution. The
quoted height bound traces to Borwein, Lisoněk and Percival: "no symmetric
ideal solutions with size n = 11 exist with height at most 2000", where
height is the largest element in absolute value. That is a bounded symmetric
search, not a nonexistence proof, so `n = 11` and `n >= 13` are open.

The translation theorem below converts any ideal pair into a degree-`n-1`
Subset Sum barrier, so existence for `n <= 10` and `n = 12` settles those
sizes without importing explicit witnesses: `n=7,...,10,12` are covered by
existence alone. Size 11 remains open at degree 10, and no size is known
beyond 12.

The PTE formulation itself confirms two things this note relies on, stated in
the same abstract: a PTE solution is a pair of DISJOINT multisets of size `n`
with identical `k`th moments for `1 <= k <= m`, and "in the ideal case one
requires m = n-1, which is maximal". So disjointness is standard, and `n-1` is
the ceiling for the same reason Lemma 1(c) gives.

Citations, checked at the date of this audit:

- D. Coppersmith, M. J. Mossinghoff, D. Scheinerman, J. M. VanderKam,
*Ideal solutions in the Prouhet–Tarry–Escott problem*, Math. Comp. 93 (2024),
2473–2501, [arXiv:2304.11254](https://arxiv.org/abs/2304.11254). Source of
the by-size status sentence, the definition quoted above, and the search
ranges.
- P. Borwein, P. Lisoněk, C. Percival, *Computational investigations of the
Prouhet–Tarry–Escott problem*, Math. Comp. 72 (2003), 2063–2070,
[AMS page](https://www.ams.org/journals/mcom/2003-72-244/S0025-5718-03-01508-7/).
Origin of the height-2000 size-11 search.
- T. Caley, *The Prouhet–Tarry–Escott problem for Gaussian integers*,
arXiv:1011.1262, Introduction. Independently states the same by-size status
and prints the size-6 example quoted below.

Citation history, recorded because it changed twice. The first draft of this
note cited "Coppersmith et al. (2024)" at DOI `10.1090/mcom/3917` with a
height-3500 search; that DOI resolves to an unrelated paper and the height
figure was wrong, so the citation was withdrawn as unverifiable. It is now
restored with the verified identifier arXiv:2304.11254 and the correct height
of 2000. The lesson is recorded rather than hidden: an unverifiable citation
was replaced by a verified one, and the intermediate withdrawal was itself an
overcorrection.

**Novelty: all of the witnesses are classical.** Three separate findings, all
checked:

- The size-6 witness `{0,3,5,11,13,16} =_5 {1,1,8,8,15,15}` is printed
verbatim as the worked example in Caley's Introduction (arXiv:1011.1262).
- A companion size-6 witness found by the same exhaustive scan,
  `{0,5,6,16,17,22} =_5 {1,2,10,12,20,21}`, is *Tarry's 1912 solution*, listed
  in the standard tables (Chen Shuwen, *Equal Sums of Like Powers*).
- The size-3 and size-4 witnesses are classical as well.

The autonomous session labelled the size-6 pair "new here". That label is
withdrawn: the pair is published, and the scan that rediscovered it also
rediscovered Tarry's 1912 example. Rediscovery by an independent exhaustive
search is a correctness check on the search, not a novel mathematical result.

What this audit did not locate in the literature is the *application*: reading
ideal PTE pairs as indistinguishability witnesses for Subset Sum, together
with the equal-bit-length translation and scaling transforms. The algebraic
mechanism is close to published material — Coppersmith et al. state the PTE
criterion as `(x-1)^(m+1) | sum_i (x^(a_i) - x^(b_i))`, which says exactly
that the subset-sum generating functions of the two sides agree to order
`(x-1)^(m+1)` — so the barrier is plausibly folklore. No novelty claim is
made for it beyond "not located in the sources reviewed here".

Separately, no source was found stating either barrier as a decision-tree or
indistinguishability statement for Subset Sum. The nearest published results
are in different models and do not imply it: Dobkin and Lipton's lower bound
concerns linear search programs, and Meyer auf der Heide's polynomial
linear-search algorithm shows that model is strong, so neither can be
conflated with a fixed-modulus or fixed-moment view.

For every ideal pair, Newton's identity gives the independent check

    s_n(A)-s_n(B) = (-1)^(n+1) n (e_n(A)-e_n(B)).

For the linear case `F-G=alpha*x+beta`, the product identity in the session
note is valid only with its nonzero qualifier restricted to disjoint pairs:

    product_(a in A) (alpha*a+beta)
      = product_(b in B) (alpha*b+beta)
      = (-1)^n product_(a in A,b in B) (a-b).

If the two multisets share a root, both sides can be zero. Ideal pairs are
disjoint, so the nonzero conclusion applies there.

## Compositions: valid bounds and failed claims

Let `A =_k B` and `C =_l D` mean equal-size multisets with equal power sums
through degrees `k` and `l`. The diagonal Cartesian construction

    A' = {a+h*c : a in A, c in C},
    B' = {b+h*d : b in B, d in D}

has equal moments through `min(k,l)` by the binomial expansion. It does not
in general have the degree `k+l+1` claimed by a failed session approach.
For ideal input pairs of **different** sizes, it is exact at the smaller
degree: at the next moment, all terms cancel except the nonzero first
unequal moment of the smaller pair times the other pair's cardinality. The
session checked 18 instances for sizes 2–5 and three positive values of `h`;
those are finite corroborations. When the input sizes are equal, cancellation
at the next moment can occur, so the broad claim that this operation never
goes beyond `min(k,l)` is not established. It is not a proof that all
Cartesian constructions fail to produce ideal pairs.

A different, valid cross construction does add moment orders. Form the
multisets

    A* = {a+h*c : a in A,c in C} union {b+h*d : b in B,d in D},
    B* = {a+h*d : a in A,d in D} union {b+h*c : b in B,c in C}.

Their signed generating polynomials satisfy
`G_(A*)-G_(B*) = (G_A-G_B)(G_C(z^h)-G_D(z^h))`. If the input pairs agree
through degrees `k` and `l`, the factors have zeros of orders at least
`k+1` and `l+1` at `z=1`; the product has a zero of order at least
`k+l+2`. Thus A* and B* agree through degree `k+l+1`. Their size is
`2|A||C|`, so this construction does not reach the ideal degree for the
larger output size in the examples studied. For the displayed positive
witnesses, `A*` has no subset summing to `1` while `B*` contains an item `1`,
so it preserves a separating target. This is a valid PTE construction, not
an algorithm for Subset Sum.

Other explored moves, with corrected scope:

- Symmetric concatenation
  `A union (B+m)` versus `B union (A+m)` raises an ideal degree `n-1` pair
  to degree `n` at size `2n`; the `(n+1)`st moment differs by
  `(n+1)m(s_n(B)-s_n(A))` for nonzero `m`. It does not preserve ideality.
- For `F-G=c`, product mixing gives
  `F(x)G(x-t)-G(x)F(x-t)=c(G(x-t)-G(x))`. For `t != 0` this has degree
  `n-1`, not `n`, and is not constant for `n>=2`; `t=0` is trivial.
- For an odd reflected pair with polynomial `x R(x^2)+e`, `e!=0`, and
  nonconstant `R`, appending two roots `u,v` leaves a nonconstant even part
  `e*x^2-(u+v)*x^2*R(x^2)+euv`. It cannot again have the form
  `x R_2(x^2)+e_2`. This rules out that specific two-root extension, not all
  ways to construct ideal pairs.
- For an even-size pair related by reflection about one center, ideality
  forces the centered root polynomial to be even, so the centered multiset
  is invariant under negation and the reflected pair is the same multiset.
  This rules out nontrivial ideal pairs only within that reflection ansatz.

## Complexity and research boundary

These are indistinguishability results, independent of query count or
evaluation cost within their exact restricted views. They do not rule out
algorithms that adapt queries to the raw input or use other statistics.
For `k<=n`, each `s_j` has at most `O(log n + j B)` bits when coefficients
have at most `B` bits. Storing `s_1,...,s_n` therefore takes
`O(n log n+n^2 B)` bits, which is polynomial but generally a factor of `n`
larger than the `O(nB)`-bit sorted input. Moment degree `n` is
information-complete, not a compression or a polynomial-time Subset Sum
algorithm.

The session's bounded searches are empirical and none of them is relied on
here; nothing in the threshold table depends on a repository search. The
largest one, the size-7 scan through `[0,40]`, was rerun during this audit and
reproduced exactly: 62,891,499 distinct degree-6 signatures, matching
`C(47,7)`, with no collision. That makes it a checked negative result for that
box, still not a general bound. Literature status is kept separate from the
proofs: ideal integer solutions are known for sizes `n <= 10` and `n = 12`,
and no other size. See
[Coppersmith et al., arXiv:2304.11254](https://arxiv.org/abs/2304.11254),
[Borwein–Lisoněk–Percival](https://www.ams.org/journals/mcom/2003-72-244/S0025-5718-03-01508-7/),
and [Caley, arXiv:1011.1262](https://arxiv.org/abs/1011.1262).

## A raw aggregate does not rescue the combined view

The combined barrier covers residues plus low-degree moments. A natural
objection is that a candidate may also read some exact aggregate of the raw
coefficients, such as the weight span `sum(max(0,a_i))`, which is not a
symmetric polynomial and is not determined by residues. The span does defeat
the modular-only pair `(1,0,...)` versus `(1+L,0,...)`; the two spans are
`1` and `1+L`.

It does not defeat the combined pair. Take the scaled Prouhet–Thue–Morse
construction with modulus lcm `L`. For every `k >= 1` the two sides agree on
`s_1`, because `s_1` is one of the moments the construction matches. When all
entries are nonnegative, the weight span is exactly `(0, s_1)`, so the spans
are equal as well. Checked exactly for `k = 0,...,5` with moduli `{2,3,5,7}`:
spans agree at every `k >= 1` and differ only at `k = 0`, that is, at item
count `n = 1`, where the instance is trivially decidable.

So residues plus moments plus the weight span is still incomplete for every
`n >= 2`. The same argument covers any statistic that is a function of
`s_0,...,s_k` alone; what it does not cover is an aggregate that is genuinely
independent of the moments, and no such aggregate is known to help.

## Threshold summary and what not to try next

Write `K*(n)` for the least degree budget at which the moment-only view is
information-complete at size `n`. Section "Ideal moment pairs" proves that
incompleteness is downward closed in the budget, so `K*(n)` is well defined.
Combining the results above:

| sizes | proved incomplete | proved complete | open |
|---|---|---|---|
| `n <= 10` and `n = 12` | `k <= n-1` | `k >= n` | none; `K*(n)=n` |
| `n=11` | `k <= 9` | `k >= 11` | `k=10` |
| `n>=13` | `k <= max(11, floor(log2 n))` | `k >= n` | `max(11,floor(log2 n)) < k < n` |

The `n=11` and `n>=13` entries rest on the size-12 ideal pair: padding it to
size `n` preserves degree-11 agreement. The `n <= 10` and `n = 12` entries rest
on the cited existence of an ideal pair at each of those sizes plus the
translation theorem, not on the repository's bounded searches.

Do not extend the moment-only lower bound as a whole-session objective again.
It is settled at the ceiling wherever an ideal pair is known, and the remaining
open cells are exactly the unknown PTE cells. Further search there is a
number-theory question, not a step toward an algorithm.

**A refuted research direction.** An earlier draft proposed "target-aware,
input-adaptive exact coefficient extraction" of `[z^t] prod_i(1+z^(a_i))`
with a deterministic worst-case bit bound as the next algorithmic step. That
is not a subproblem: the coefficient is exactly the number of subsets whose
sum is `t`, so an algorithm that returns it computes a `#P` function, and
deciding whether it is nonzero is Subset Sum itself. Any such extraction
routine with a polynomial worst-case bit bound would already prove `P = NP`.
Stating it as the next step therefore restates the objective rather than
advancing it. The direction is recorded as refuted, so that a later session
does not adopt it as an easier target.

The honest status is unchanged: these are limits of two named views. Nothing
here produces, or moves toward, an exact deterministic polynomial-time
algorithm for unrestricted BIP.
