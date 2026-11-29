# Implicit representations of reachable subset sums: progression descriptions, their exact query cost, and their unconditional limit

Session `20261129T151216Z-arithmetic-progression-representations`. Claims use
the labels of `research/PROTOCOL.md`. No `P = NP` claim is made and none is
implied. The constructive content is a representation whose query cost is
polynomial in its length, two exact algorithms for genuine instance classes,
and an unconditional statement about when no such representation can be short.

## 1. The question, stated so it can be answered

The two-row family `a x = t` with nonnegative integer `a` is positive subset
sum, so deciding reachability of a target `t` in the reachable set
`R(a) = {sum of a_i over i in S : S subset of [n]}` is the hard core of
unrestricted BIP (`geometric/notes/16-log-delta-and-the-unrestricted-objective.md`).
The previous session closed residue-class dominance and one-pass prefix
summaries at the target magnitude, and proved that every exact one-pass summary
needs a state per distinguishable reachable set. That is a bound on *states*,
not on *descriptions*: a set of exponential cardinality can have a short
description, and a set of small cardinality can require a long one.

This note separates three quantities for a finite set `X` of nonnegative
integers:

- the **state cardinality** `|X|`;
- the **representation length** `ell(X)`, the least number of arithmetic
  progressions whose union is exactly `X`;
- the **trace length**, the size of a checkable derivation of `X` from the
  empty prefix.

The questions are whether `ell` can be small when `|X|` is large, whether a
description of length `r` supports exact queries in time polynomial in `r`
rather than in `|X|`, and when `ell` is provably large.

## 2. Descriptions and their exact query cost

A **component** `(b, d, ell)` denotes `{b, b+d, ..., b + ell d}` with `d >= 1`
and `ell >= 0`, and an **arithmetic-progression description** of `X` is a
family of components whose union is exactly `X`. Write `ell(X)` for the
minimum family size. Every finite set has such a description, since singletons
are components, so `ell(X) <= |X|`, and `ell(X) >= 1` for nonempty `X`.

**Theorem 1 (the residue-class description is exact).** Fix a multiset `a` of
nonnegative integers, an integer `d >= 1`, and a cap `C >= 0`. For each residue
`r` modulo `d` let

```text
Q_r = { q >= 0 : r + d q is a subset sum of a, and r + d q <= C }.
```

Then the dynamic program of `apsets.describe_by_step`, which starts from
`Q_0 = {0}`, `Q_r = {}` for `r != 0` and replaces each class by its union with
a shifted class when an element `v` is processed, computes every `Q_r` as a
sorted list of maximal integer intervals.

*Proof.* Induction on the number of processed elements. For the empty prefix
`R = {0}`, so `Q_0 = {0}` and all other classes are empty. Suppose the
invariant holds for a prefix with reachable set `R`. Adding `v` gives
`R' = R union (R + v)`. If `v = 0` nothing changes. If `v > C` then every
subset using `v` has sum at least `v > C`, so `R' intersect [0, C]` equals
`R intersect [0, C]`. Otherwise, a new value with residue `r` modulo `d` comes
from a source `s` with `s + v = r (mod d)`, that is `s = (r - v) mod d`, and
its quotient rises by `floor((s + v)/d) = (v div d) + [s + (v mod d) >= d]`,
which is exactly the shift the program applies. Clipping at
`qmax(r) = floor((C - r)/d)` and merging touching intervals gives the maximal
interval form of a union of two disjoint sorted interval lists, so the
invariant is preserved. Square.

Two consequences are used below. Every integer lying in a described interval
is genuinely a subset sum, because the program only shifts and unions reachable
values; and every subset sum at most `C` lies in some described interval, by
completeness. So the description is exact, not merely sound.

**Theorem 2 (queries cost the length, not the cardinality).** Let a description
of `R(a) intersect [0, C]` with `r` components be given.

1. Membership of `t` in `[0, C]` is decided in `O(r)` integer operations, or
   `O(log r)` after sorting components by base and using a binary search.
2. The smallest and the largest reachable value in any interval
   `[lo, hi] subset of [0, C]` are computed in `O(r)` integer operations, and
   the attained value is a reachable number, so a witness can be recovered
   separately by deletion.
3. For a component `(b, d, ell)` the nearest component element to a window edge
   is `b + d * floor((min(b + ell d, hi) - b) / d)` for the maximum and
   `b + d * ceil((max(b, lo) - b) / d)` for the minimum, and a candidate counts
   only when it lies in `[lo, hi]`.

*Proof.* By Theorem 1 the union of the components is exactly the reachable set
inside `[0, C]`, so an extreme over components is an extreme over reachable
values. The formulas pick the nearest point of an arithmetic progression, which
is a component element, and the window test excludes spurious candidates from
components that straddle the window without meeting it. Square.

This is the sense in which the representation answers exact feasibility
queries "without explicit state enumeration": the query cost is linear in the
description, which can be exponentially smaller than `|R(a)|`.

## 3. Representation length is not a function of state cardinality

**Theorem 3 (incomparability).** For every `n >= 1`:

1. `R(1, 2, 4, ..., 2^{n-1}) = [0, 2^n - 1]`, so `|R| = 2^n` and `ell(R) = 1`.
2. `R(1, 3, 9, ..., 3^{n-1})` has `|R| = 2^n` and `ell(R) = 2^{n-1}`.

So two families with the *same* state cardinality `2^n` have representation
lengths `1` and `2^{n-1}`. In the other direction `ell = 1` holds for every
interval and for the block families of Theorem 5, whose cardinality `2(m+1)` is
unbounded in `m`. Hence cardinality does not bound length from below or above
beyond the trivial `ell <= |R|`.

*Proof.* (1) Subset sums of the powers of two are exactly the integers in
`[0, 2^n - 1]`, by binary representation, so one component with `d = 1`
suffices, and one component is necessary for a nonempty set.

(2) Distinctness of the sums is uniqueness of base-`3` expansions with digits
in `{0, 1}`, so `|R| = 2^n`. For the upper bound, write
`R' = 3 * R(1, 3, ..., 3^{n-2})`, so `R'` consists of multiples of `3`. Then
`R = union over y in R' of {y, y+1}`: every subset of the powers of three either
omits `1` or contains it, and the two cases give `y` and `y + 1` for a sum `y`
of the remaining elements. Each `{y, y+1}` is a component with `d = 1`, and the
components are disjoint because the `y` are multiples of `3`. So
`ell(R) <= 2^{n-1}`. For the lower bound, Theorem 4 states that `R` has no
nontrivial three-term arithmetic progression, and a component with three or more
elements `b, b+d, b+2d` would be one. So every component has at most two
elements, and at least `|R|/2 = 2^{n-1}` components are needed. Square.

**Theorem 4 (the ternary sum set is three-term-progression free).** Let
`D = {sum over i of eps_i 3^i : eps_i in {0,1}}`. If `x, y, z` lie in `D` and
`x + z = 2y`, then `x = y = z`.

*Proof.* Write each number in base three. The digits of `x + z` are
`x_i + z_i`, each in `{0, 1, 2}`, and no carry occurs because every digit sum
is at most two. The digits of `2y` are `2 y_i`, each in `{0, 2}`, again with no
carry. Equality of the two numbers forces `x_i + z_i = 2 y_i` digit by digit.
If `y_i = 0` then `x_i = z_i = 0`; if `y_i = 1` then `x_i = z_i = 1`. Hence
`x = z = y`. Square.

**Corollary (unconditional exponential length).** For `a = (1, 3, ..., 3^{n-1})`
every arithmetic-progression description of `R(a)` has at least `2^{n-1}`
components, while `|R(a)| = 2^n`. The bound holds for components with arbitrary
per-component differences, not only for a common difference.

This is the decisive limit of the representation class. It is not a statement
about all algorithms; it says that this implicit representation cannot be short
on that family, for any choice of the differences, and therefore no polynomial
time construction of a short description exists there.

## 4. Where the representation is short: block families

**Theorem 5 (separated block).** Let `v >= b_0 + 2`, `b_0 >= 2`,
`gcd(v, b_0) = 1`, `m >= 1`, and `a = (v repeated m, b_0)`. Then

1. `R(a) = {k v : 0 <= k <= m} union {b_0 + k v : 0 <= k <= m}`, so
   `|R(a)| = 2(m+1)`;
2. the description with `d = v` has exactly two components;
3. the description with `d = 1` has exactly `2(m+1)` components;
4. `ell(R(a)) = 2`.

*Proof.* (1) A subset of the multiset chooses `k` copies of `v` and either
contains `b_0` or not. Distinctness: `k v = b_0 + k' v` would give
`b_0 = (k - k') v`, impossible because `0 < b_0 < v`. Hence the two
progressions are disjoint and each has `m+1` elements.

(2) All copies of `v` are congruent to `0` modulo `v`, and `b_0` is not, so the
residue classes `0` and `b_0` each receive one interval of quotients `[0, m]`.
That is two components.

(3) Consecutive elements inside one progression differ by `v >= 2`, and the
smallest positive difference between the progressions is
`min(b_0, v - b_0) >= 2`. So no two elements of `R(a)` are adjacent integers,
every maximal interval component is a singleton, and there are `|R(a)|` of them.

(4) Two components are exhibited by (2). One component is impossible: a
component containing `0` and `v` has difference dividing `v`, and if it also
contains `b_0` its difference divides `b_0`, hence equals `1`; but a component
with difference `1` containing `0` and `v >= 2` contains `1`, and `1` is not in
`R(a)` because `1 < b_0` and `1` is not a multiple of `v`. Square.

The gap is exactly `m+1`: the interval description needs one component per
reachable value, while the progression description with `d = v` needs two. The
verifier records `182` interval merges for `d = 1` against `25` for `d = v` at
`v = 7`, `b_0 = 2`, `m = 12`, a ratio of `m+1` again.

**Proposition 6 (general block).** If `v > sum(B)` for a multiset `B`, then
`R(B) + {0, v, ..., m v}` has exactly `|R(B)|` components with difference `v`
and exactly `(m+1)|R(B)|` elements. The `d = 1` description has one component
for each maximal run of consecutive integers in the set, which equals
`(m+1)|R(B)|` when no two elements of `R(B)` are consecutive.

*Proof.* Every element of `R(B)` lies in `[0, sum(B)] subset [0, v)`, so
distinct elements give distinct residues modulo `v`, each class receiving the
quotient interval `[0, m]`. The translates are disjoint because their residues
differ. Adjacent integers inside a translate differ by `v >= 2`, so runs are
governed by adjacency between translates, which happens exactly when two
elements of `R(B)` are consecutive. Square.

The verifier confirms the proposition for `B = {3, 5}`, `{2, 5}`, `{4, 7, 9}`
with `v = 100` or `50` and `m = 1, 2, 4, 7`: four or eight components against
`4(m+1)` or `8(m+1)` elements, and the strict inequality for `B = {3, 5, 7}`,
where `7` and `3 + 5 = 8` are consecutive.

## 5. Checkable derivations and their scope

**Theorem 7 (trace certificates).** A trace is a sequence of snapshots
`C_0, ..., C_n` in which `C_0` describes the empty prefix and `C_{i+1}` is the
shift-and-merge update of `C_i` by `a_{i+1}`.

1. If a trace passes the step-by-step check of `apsets.verify_trace`, then
   `C_n` describes `R(a) intersect [0, C]` exactly, so the answer to any
   membership or extreme query follows.
2. A trace has `O(n D)` components and is verified in `O(n D L)` bit
   operations, where `D` is the largest snapshot size and `L` the input bit
   length. Verification needs no search.

*Proof.* (1) is Theorem 1 applied to each step: the checker recomputes the
unique successor of a snapshot and compares, so acceptance means the trace is
the derivation of Theorem 1. (2) counts one merge pass per element over at most
`D` intervals, with integer endpoints of at most `L` bits. Square.

**Corollary (the limit is unconditional).** For `a = (1, 3, ..., 3^{n-1})`
with `C` equal to `sum(a)`, every trace has at least `2^{n-1}` components in
its final snapshot, hence `Omega(n 2^{n-1})` size. So no polynomial-size
verified derivation exists for that family.

**Complexity remark, conditional and not used as evidence.** If every two-row
SUBSET-SUM instance admitted a trace of size polynomial in its encoding length,
then the complement of SUBSET-SUM would lie in `NP`, so `NP = coNP`. The
corollary shows the hypothesis fails, so this remark draws no conclusion about
`NP` and `coNP`; it only locates the representation question inside the
standard complexity landscape.

## 6. A span-free exact algorithm for bounded distinct values

The progression description is not the only implicit representation. The
following one avoids both state enumeration and coefficient magnitude.

**Theorem 8 (bounded distinct values).** Let `a` have distinct values
`v_1 < ... < v_k` with multiplicities `m_1, ..., m_k` and `n = sum m_j`. For any
integer interval `[lo, hi]` the extreme subset sum inside the interval, and a
witness attaining it, are computed exactly in

```text
O( (n+1)^{k-1} * k )  arithmetic operations,
O( (n+1)^{k-1} * k * L )  bit operations,
```

where `L` is the input bit length. For fixed `k` this is polynomial in `n` and
`log(max v_j)`; for `k = 2` it is `O(n L)`. The exponent `k-1` is inherent in
the method, and `k = n` recovers the general problem.

*Proof.* A subset corresponds to a multiplicity vector `(c_1, ..., c_k)` with
`0 <= c_j <= m_j` and sum `sum c_j v_j`, and distinct vectors give distinct
sums because the values are distinct with fixed multiplicities. Let `j*` be an
index of maximum multiplicity and enumerate every choice of the remaining
`k-1` coordinates. There are at most `(n+1)^{k-1}` of them, since each factor
`m_j + 1` is at most `n + 1`. For a fixed partial sum `P` the admissible
`c_{j*}` form the integer interval

```text
[ ceil((lo - P) / v_{j*}), floor((hi - P) / v_{j*}) ] intersect [0, m_{j*}],
```

which is computed in constant many integer operations, is nonempty exactly when
some subset with that partial assignment lies in the window, and the extreme
over the interval is attained at an endpoint. Every feasible vector is
considered, because its other-coordinates tuple is enumerated and its `c_{j*}`
must lie in the computed interval, so the maximum and minimum over all tuples
are the true extremes. The attaining vector is the witness. Square.

This is exact and span free: the running time does not involve `max v_j` or the
total sum, only the number of columns and the number of distinct values. It
therefore decides instances that every dynamic program in this repository
cannot reach. The trusted reference is limited to twenty columns, so the
verifier checks a two-thousand-column instance of this form against an
independent bitmask dynamic program over the reachable sums, and checks
six-column instances with coefficients of one hundred fifty to two hundred
fifty bits through the evaluator.

## 7. Bit complexity of construction

**Theorem 9.** For a fixed step `d` and cap `C`, building the description costs
`O(n D)` interval merges and `O(n D L)` bit operations, where `D` is the largest
snapshot size. Since components are disjoint nonempty subsets of `[0, C]`,
`D <= C + 1` and `D <= |R(a) intersect [0, C]|`. Choosing among the candidate
steps `{1} union {v_j} union {gcd of all values except one}` multiplies the cost
by the number of candidates, at most `2n + 1`.

The bound is output sensitive. It is polynomial exactly when the description is
short, and Theorem 4 shows that no choice of steps is short on the ternary
family. The construction is therefore not a polynomial-time algorithm for
unrestricted BIP, and the note claims none.

## 8. What the session establishes and what it does not

**Established.**

- The residue-class description is exact, and queries and extremes on it cost
  `O(r)` in the description length, not the state cardinality (Theorems 1, 2).
- State cardinality and representation length are incomparable, with the exact
  values `1` against `2^{n-1}` at the same cardinality (Theorem 3).
- The ternary sum set has no nontrivial three-term progression, so
  `2^{n-1}` components are necessary and sufficient there, for components with
  arbitrary differences (Theorem 4).
- Separated blocks have description length two against cardinality `2(m+1)`
  (Theorem 5), with the general block count in Proposition 6.
- Traces are checkable certificates whose size is `O(n D)`, and the ternary
  family forces `Omega(n 2^{n-1})` size (Theorem 7).
- Bounded distinct values are solvable exactly in time polynomial in `n` for
  each fixed `k`, independent of coefficient magnitude (Theorem 8).

**Not established.**

- No polynomial-time algorithm for unrestricted BIP, and no `P = NP`
  conclusion. The representation class examined here provably cannot be
  universal, which narrows the search rather than settling it.
- No lower bound on the *ephemeral* memory of arbitrary algorithms. Theorem 4
  is about descriptions of the reachable set, not about all decision procedures.
- No claim that the exponent `k-1` in Theorem 8 can be reduced to a constant.
- No claim that the candidate steps of Theorem 9 always find the shortest
  description; they are a sufficient family for the block structure proved here.

**The answer to the session's question.** Implicit progression descriptions do
support exact feasibility queries in time polynomial in the description, and
they are short on complete sequences, on separated blocks with small base
reachable sets, and on any family whose sum set is an interval or a union of
few progressions. They cannot be short in general: the ternary family forces
exponential length unconditionally. Universal polynomial-size descriptions with
polynomial-time queries and polynomial-time construction would decide subset
sum in polynomial time, which is the original objective restated, so the
representation question is not a weaker problem.

## 9. Computational evidence

`verify_ap_representations.py` exits 0 with exact integers and reports:

- 138901 membership comparisons, 90650 component reachability checks, and
  1847062 extreme comparisons against full enumeration over multisets with at
  most five elements and values at most six, for steps one through seven and
  four caps each;
- 375 accepted traces and 1260 rejections of single-step tampering;
- 3730 optimum windows for the bounded-distinct-value method against
  enumeration;
- 26 evaluator instances with verdict `correct` across equality subset sum,
  knapsack, superincreasing, and modular-twin families;
- six huge-coefficient instances with coefficients of 151 to 251 bits, all
  verdict `correct`, at roughly thirty microseconds each;
- 26 evaluator instances with verdict `correct` while the enumeration guard is
  set to one, which forces the description path;
- one 1400-column dense instance decided against an independent bitmask
  dynamic program at seven targets, including both sides of the maximum sum.

Reproducible evaluator configuration:
`experiments/ap-representations.json` with its recorded run.

Finite checks falsify code and examples. The universal statements are the
proofs above.

## 10. Next steps

- The ternary family is the obstruction for progression descriptions. A
  representation that compresses it must use a different operation than union
  with a shift, for example a product or a digit-wise structure; the note
  records no such representation.
- Theorem 8's exponent `k-1` suggests a fixed-parameter question: is reachability
  solvable in time `f(k) poly(n, log max v)` with `f` singly exponential? Lenstra's
  fixed-dimension integer programming gives such a bound for the integer
  variables `c_j` with bounds, and the elementary enumeration above gives
  `n^{k-1}`; closing that gap is a concrete target that does not bear on the
  unrestricted objective.
- The trace certificate could be paired with a branch-and-bound search over
  snapshots; the ternary family bounds any such search by Theorem 4, so a
  positive result must use a representation outside this class.
