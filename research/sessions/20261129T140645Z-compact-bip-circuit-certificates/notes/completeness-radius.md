# The completeness-radius reduction: an exact algorithm with a sharp boundary

Session 20261129T140645Z-compact-bip-circuit-certificates. Claims are labeled
with `research/PROTOCOL.md` vocabulary.

## Summary

This note gives a constructive mechanism for SUBSET-SUM, proves it exact, and
proves that its boundary is exactly an NP-hard core. The mechanism is a
reduction, not a polynomial algorithm for the general problem; what it yields is
a genuine polynomial-time exact algorithm on a class, and a proof that the
complement of that class cannot be reached by the same idea.

## The mechanism

Let `a = (a_1, ..., a_n)` be positive integers and `t` a target. Work with the
multiset.

**Preprocessing.** Let `g = gcd(a)`. If `t` is not divisible by `g`, answer NO.
Otherwise replace `a` by `a/g` and `t` by `t/g`. This is exact because every
subset sum is divisible by `g`. From here assume `gcd(a) = 1`.

**Greedy split.** Sort `a` ascending. Set `R = 0`. Process in order:
if `x <= R + 1`, add `x` to `B` and set `R := R + x`; otherwise add `x` to `C`.
`B` is the *absorbed* part, `C` the *stalled* part.

**Lemma 1 (proved).** `sum(B) = [0, R]` exactly.

Proof. All elements are nonnegative, so `sum(B) <= [0, R]` is immediate. For the
reverse inclusion, `B` in processing order satisfies `b_1 <= 1`, hence `b_1 = 1`,
and `b_j <= 1 + sum_{i<j} b_i` for every `j`, by the rule that absorbed elements
satisfy `x <= R + 1` with `R` the running absorbed total. The classical complete
sequence criterion then gives `[0, R] <= sum(B)`. Square.

**Theorem 3 (proved): exact reduction.** With `B`, `C`, `R` as above,

    t is a subset sum of a   <=>   some subset sum s of C satisfies  t - R <= s <= t.

Proof. Subsets of `a` split uniquely into a subset of `B` plus a subset of `C`,
so `sum(a) = sum(B) + sum(C)` as a Minkowski sum. Hence `t = b + s` with
`b in sum(B)`, `s in sum(C)`. By Lemma 1, `b in sum(B)` is equivalent to
`0 <= b <= R`, i.e. to `t - R <= s <= t`. Square.

This is an equivalence, not a sufficient condition. Two corollaries are
immediate.

- If `t < 0` or `t > R + sum(C) = sum(a)`, answer NO.
- If `t <= R`, answer YES.

**Algorithm.** Normalise by the gcd; split greedily; apply the two trivial
cases; otherwise decide whether `sum(C)` meets `[t - R, t]` by enumerating the
subset sums of `C`, or by a dynamic program over `[0, sum(C)]` when `sum(C)` is
smaller than `2^{|C|}`. Time

    O(n log n + n * min(2^{|C|}, sum(C))).

**Corollary 3.1 (proved poly-time classes).** The algorithm is exact and runs in
time polynomial in the input length whenever `|C| = O(log n)`, or whenever
`sum(C)` is polynomially bounded.

Corollary 3.1 is a real tractability statement, and the class is natural:
instances with a unit element and few stalls. It covers, for example, all
instances whose sorted normalised coefficients form a complete sequence, where
`C` is empty and the answer is YES exactly for `t <= sum(a)`.

## The boundary is sharp

The mechanism does nothing when `C` is the whole multiset, which happens exactly
when nothing is absorbed. Since `R = 0` initially, the first element is absorbed
iff it equals 1, and if it does not, no later element is absorbed either.

**Lemma 2 (proved).** The greedy absorbs nothing if and only if `1` is not an
element of `a` after gcd normalisation.

Proof. If `1 in a`, sorting puts it first and `1 <= 0 + 1`, so it is absorbed.
If `1 not in a`, every element is at least 2; the first satisfies `2 <= 1`
falsely, so `R` stays 0, and then every subsequent `x >= 2 > 1` also stalls.
Square.

So the residual case of the mechanism is the family of normalised instances with
no unit element. The next result shows that family is not a technicality.

**Theorem 4 (proved): the residual family is NP-hard.** For an odd prime `p`
with `p` not dividing `g = gcd(a)`, define

    T_p(a, t)  =  ( 2a_1, ..., 2a_n, p ;  2t ).

Then:

1. `T_p` preserves the answer: `2t` is a subset sum of `(2a, p)` iff `t` is a
   subset sum of `a`.
2. All elements of the image are at least 2, and its gcd is 1.
3. Hence by Lemma 2 the image has an empty absorbed part, so the reduction is
   the identity on it and decides nothing.

Proof of 1. Elements `2a_i` are even and `p` is odd, so any subset containing
`p` has odd sum, while `2t` is even. So a subset summing to `2t` must omit `p`,
and then its sum is `2 * (subset sum of a)`. Doubling is injective on integers,
so `2t` is achievable iff `t` is. Proof of 2. `2a_i >= 2` and `p >= 3`;
`gcd(2a_1, ..., 2a_n, p) = gcd(2g, p) = 1` because `p` is odd and `p` does not
divide `g`. Proof of 3 is Lemma 2. Square.

**Corollary 4.1 (proved).** SUBSET-SUM with `gcd 1` and no unit element is
NP-hard. Consequently the residual case of the radius mechanism is NP-hard, and
no amount of additional reasoning about the window `[t - R, t]` can make the
mechanism complete: when `R = 0` the window is a point and the question is the
original one.

Corollary 4.1 is the honest limitation of this note. The mechanism is exact and
extends the tractable class, but it cannot be pushed to all instances by
sharpening the window argument, because the case where the window has zero width
is already NP-hard.

## A falsification test for structural claims

Theorem 4 is more useful as a *method* than as a result about this one
mechanism. It says that `T_p` is answer-preserving, polynomial-time computable,
and destroys any property that depends on the presence of a unit element.

**Corollary 4.2 (method).** Let `C` be a class of instances and suppose a claim
asserts that `C` is polynomial-time solvable and that `C` covers a substantial
part of the problem. If `T_p` maps some instance out of `C`, then the claim's
coverage does not extend to the image, and if `T_p` maps *every* instance out of
`C` then `C` cannot be a boundary for the whole problem. In particular any class
defined by "contains 1", "is a complete sequence", "the greedy absorbs", or "the
minimum element is 1" is destroyed by `T_p` and cannot be a general boundary.

This is a cheap check, and it applies to several natural proposals. It does not
refute a claim that a class is tractable; it refutes claims that such a class is
*the* boundary.

## Verification

`verify_certificate_and_radius.py`, exact integer and `Fraction` arithmetic:

    python3 -B verify_certificate_and_radius.py     # exit 0

Checks:

- `sum(B) = [0, R]` exactly, over 116,279 multisets with `n <= 7`, entries
  `<= 14`.
- The reduction agrees with direct enumeration on 686,867 (multiset, target)
  pairs, `n <= 6`, entries `<= 12`. This is the exactness of Theorem 3.
- `T_p` preserves the answer on 2,001 instances, and the image always has
  minimum at least 2, gcd 1, and empty absorbed part. This is Theorem 4.
- The invertibility criterion of the companion note on 28,312 pairs, and that
  the multilinear inverse equals `1/f` at every cube point.
- Residual sizes for structured families, after gcd normalisation: complete
  `1..n` gives `|C| = 0`; superincreasing from 1 gives `|C| = 0`; the
  progression `3,6,9,...` normalises by gcd 3 to a complete sequence with
  `|C| = 0`; and a "no unit" instance gives `|C| = n`, confirming Lemma 2.

One defect was found while writing this note and is recorded rather than
hidden: the first version of the `T_p` check omitted the doubling of the
coefficients, so it tested `(a, p ; 2t)` instead of `(2a, p ; 2t)` and failed on
`a = (1)`, `t = 1`. The theorem is stated above in the corrected form, and the
check now matches it.

## Status

- Lemma 1 (`sum(B) = [0, R]`): proved, checked.
- Theorem 3 (exact radius reduction): proved, checked exhaustively.
- Corollary 3.1 (poly-time classes): proved.
- Lemma 2 (absorption starts only at a unit): proved.
- Theorem 4 and Corollary 4.1 (NP-hard residual): proved, checked.
- Corollary 4.2 (falsification test): proved.
- A polynomial-time algorithm for unrestricted SUBSET-SUM or BIP: not achieved,
  and Corollary 4.1 explains why this mechanism cannot reach it.
