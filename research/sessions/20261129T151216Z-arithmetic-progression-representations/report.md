# Final report

Session `20261129T151216Z-arithmetic-progression-representations`, branch
`research/session/20261129T151216Z-arithmetic-progression-representations`.
Claims use `research/PROTOCOL.md` vocabulary. No `P = NP` claim is made and no
polynomial-time algorithm for unrestricted BIP is proposed.

## Question and claim

The previous session proved that every exact one-pass summary of reachable
subset sums needs a state per distinguishable reachable set, which is a bound
on *states*. This session asked the strictly different question whether
reachable subset sums admit an implicit combinatorial representation that
answers exact feasibility queries in time polynomial in the *description*
rather than in the state count, and when such a representation provably cannot
be short.

The representation studied is a union of arithmetic progressions: a component
`(b, d, l)` denotes `{b, b+d, ..., b+ld}`. Its length `ell(X)` is the fewest
components whose union is exactly `X`.

Answers, all proved:

1. The residue-class description is exact, and membership and extreme-value
   queries on it cost `O(r)` integer operations in the description length `r`.
2. State cardinality does not determine representation length in either
   direction: `|R| = 2^n` with `ell = 1` for the powers of two, and
   `|R| = 2^n` with `ell = 2^{n-1}` for the powers of three.
3. The exponential case is unconditional: the ternary sum set has no
   nontrivial three-term arithmetic progression, so every union of
   progressions describing it, with arbitrary per-component differences, needs
   at least half as many components as elements.
4. Separated block instances have `ell = 2` against `|R| = 2(m+1)`, so the
   length can be exponentially smaller than the cardinality on a natural
   family.
5. Derivation traces are checkable certificates of size `O(nD)` with
   `O(nDL)` bit-operation verification, and the ternary family forces
   `Omega(n 2^{n-1})` trace size.
6. Bounded distinct coefficient values are solvable exactly in time polynomial
   in the column count for each fixed number of distinct values, with no
   dependence on coefficient magnitude at all.

A registered candidate implements items 1, 4, and 6.

## Classification

- **Proved (Theorem 1):** the residue-class description is exact for every
  multiset, every step `d >= 1`, and every cap, by induction on the shift and
  merge rule; every described integer is a genuine subset sum and every subset
  sum within the cap is described.
- **Proved (Theorem 2):** queries and extremes on a description cost `O(r)`
  integer operations, with the nearest-component-element formulas.
- **Proved (Theorem 3):** cardinality and representation length are
  incomparable, with exact values `1` and `2^{n-1}` at the same cardinality
  `2^n`.
- **Proved (Theorem 4):** the ternary sum set is three-term-progression free,
  by a base-three digit argument.
- **Proved (Corollary):** unconditionally `ell >= 2^{n-1}` for the ternary
  family, so no polynomial-size progression description exists there.
- **Proved (Theorem 5):** for `v >= b_0 + 2`, `b_0 >= 2`, `gcd(v, b_0) = 1`,
  the block instance has `|R| = 2(m+1)`, `ell = 2`, and interval description
  length `2(m+1)`.
- **Proved (Proposition 6):** for `v > sum(B)` the difference-`v` description
  has exactly `|R(B)|` components and the set has `(m+1)|R(B)|` elements.
- **Proved (Theorem 7):** traces certify the exact reachable set, are verified
  in `O(nDL)` bit operations, and need `Omega(n 2^{n-1})` size on the ternary
  family.
- **Proved (Theorem 8):** the bounded-distinct-value extremum is exact in
  `O((n+1)^{k-1} k L)` bit operations, independent of coefficient magnitude.
- **Proved (Theorem 9):** description construction costs `O(nDL)` bit
  operations, output sensitive in the snapshot size.
- **Conditional, stated as a scope remark and not used as evidence:** if every
  two-row SUBSET-SUM instance had a polynomial-size verified trace then
  `NP = coNP`; the corollary shows the hypothesis fails, so nothing about
  `NP` versus `coNP` follows.
- **Empirical:** 55 evaluator instances correct with zero counterexamples; the
  session verifier passes; the repository suites pass.
- **Unresolved:** unrestricted BIP remains open. This representation class is
  provably not universal, which narrows the search rather than settling it.
- **Outcome label:** `restricted`. Universal correctness and polynomial bit
  complexity are established for the bounded-distinct-value class and for the
  description-based query model, not for unrestricted BIP.

## Correctness argument or counterexample

**Theorem 1.** Induction over the processed prefix. The empty prefix has
`R = {0}`, so class `0` holds the single quotient `0` and all other classes are
empty. Adding `v` replaces `R` by `R union (R + v)`. A value of `v = 0` changes
nothing; `v > C` can never appear in a subset whose sum is at most `C`, because
all values are nonnegative; otherwise a new value in class `r` comes only from
class `s = (r - v) mod d`, and its quotient rises by
`floor((s + v)/d) = (v div d) + [s + (v mod d) >= d]`, which is the shift the
program applies. Clipping at `floor((C - r)/d)` and merging touching intervals
produces the maximal-interval form of the union. Hence each class is exact, and
the two consequences follow: described integers are reachable because the
program only shifts and unions, and reachable integers are described because
the induction covers every subset.

**Theorem 2.** Each component is a subset of the reachable set, so any
component element in the window is a valid answer; every reachable value in the
window lies in a component, so the extreme over components is the true extreme.
The nearest point of an arithmetic progression to a window edge is
`b + d * floor((min(b + l d, hi) - b)/d)` from above and
`b + d * ceil((max(b, lo) - b)/d)` from below, and a candidate counts only when
it lies in the window, because a component can straddle a window without
meeting it.

**Theorem 3.** Powers of two give every integer in `[0, 2^n - 1]`, one
component. Powers of three have `2^n` distinct sums by uniqueness of base-three
expansions with digits in `{0,1}`. Upper bound for the ternary family: every
sum either omits `1`, giving a multiple of `3`, or contains it, giving that
multiple plus one, so `R` is the disjoint union over `y` in `3 R` of the pairs
`{y, y+1}`, which is `2^{n-1}` components. Lower bound: Theorem 4 forbids
three-term progressions, so each component has at most two elements.

**Theorem 4.** In base three, the digits of `x + z` are `x_i + z_i` in
`{0,1,2}` and no carry occurs; the digits of `2y` are `2y_i` in `{0,2}` with no
carry. Equality forces `x_i + z_i = 2y_i` in every position, hence
`x_i = z_i = y_i`, hence `x = z = y`.

**Theorem 5.** See the note, Section 4. The four points are distinctness of the
two progressions from `0 < b_0 < v`, disjointness of the residue classes
modulo `v`, the gap lower bound `min(b_0, v - b_0) >= 2` that makes every
interval component a singleton, and the argument that one component containing
`0`, `v`, and `b_0` would have difference dividing `gcd(v, b_0) = 1`, hence
would contain `1`, which is not in `R`.

**Theorem 7.** A trace is accepted only when each snapshot equals the unique
successor of the previous one under the shift and merge rule, which is exactly
the induction step of Theorem 1, so acceptance implies the final snapshot is
the exact description. Cost: one merge pass per element over at most `D`
intervals with `L`-bit endpoints.

**Theorem 8.** Enumerate the multiplicities of every value except one of
maximum multiplicity; for each partial sum `P` the remaining multiplicity is
confined to an integer interval computed by one ceiling and one floor, and the
extreme is at an endpoint. Every feasible multiplicity vector has its
enumerated coordinates in the enumeration and its remaining coordinate in the
computed interval, so the extreme over the enumeration is the global extreme.

## Worst-case bit complexity

- Description construction: `O(n D)` integer merges and `O(n D L)` bit
  operations for a fixed step, multiplied by at most `2n + 1` candidate steps.
  `D <= min(C + 1, |R intersect [0,C]|)`, so the bound is output sensitive and
  exponential in the worst case by Theorem 4.
- Queries: `O(r)` integer operations per membership or extreme query, or
  `O(log r)` for membership after sorting; `O(r L)` bit operations.
- Witness recovery: at most `n` description rebuilds, so `O(n^2 D L)` bit
  operations.
- Trace verification: `O(n D L)` bit operations and `O(n D)` stored components.
- Bounded distinct values: `O((n+1)^{k-1} k L)` bit operations, `O(n L)` for
  `k = 2`, with no dependence on `max v_j` or on the total sum.
- Unconditional lower bound: `ell >= 2^{n-1}` and trace size
  `Omega(n 2^{n-1})` for `a = (1, 3, ..., 3^{n-1})`.

## Computational checks and limitations

Commands, all run in the session worktree:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 -B research/sessions/20261129T151216Z-arithmetic-progression-representations/verify_ap_representations.py
python3 tools/np2p_research.py experiment run \
  research/sessions/20261129T151216Z-arithmetic-progression-representations/experiments/ap-representations.json \
  --output research/sessions/20261129T151216Z-arithmetic-progression-representations/experiments/runs/ap-representations
```

Results:

- Combinatorial suite: 221 tests, `OK`, 4 skipped because SciPy is absent,
  including 19 new tests for this session.
- Top-level suite: 13 tests, `OK`.
- Algebraic verifier: 105840 exhaustive tiny signed BIP cases and 600 random
  instances passed.
- Session verifier: exit 0. 138901 membership comparisons, 90650 component
  reachability checks, and 1847062 extreme comparisons against full
  enumeration; 375 accepted traces and 1260 single-step tampers rejected; 3730
  optimum windows for the bounded-distinct-value method; 26 evaluator instances
  correct; six huge-coefficient instances with 151 to 251 bit coefficients
  correct at roughly thirty microseconds each; 26 instances correct with the
  enumeration guard forced to one, which exercises the description path; a
  1400-column dense instance decided at seven targets against an independent
  bitmask dynamic program.
- Evaluator run: 55 instances across five families, `ap_summary_solver`
  correct 55 of 55, `brute_force` correct 55 of 55, zero counterexamples.

Defects found in my own work during the session, recorded because each was
caught only by the exhaustive checks:

- The description update indexed a target class that need not exist yet, which
  raised `KeyError` on the first new class; fixed with a default empty list.
- The extreme query first snapped the answer to the window edge, which is wrong
  for steps greater than one because component elements are spaced; it then
  accepted components whose endpoints straddled a window with no element
  inside. Both were caught by 1.8 million comparisons and fixed by snapping to
  the nearest component element and testing the window.
- The witness expansion complemented the wrong polarity for positive direction
  entries, so every optimum was rejected by the feasibility guard.
- The objective-alignment test in the shape reduction multiplied by the pivot
  entry, which is only `+-1` for unit directions; a mixed-sign primitive
  direction such as `(2, -3)` was wrongly rejected as unsupported. Replaced by
  cross-multiplication.
- The test helper that computes a minimum progression cover added one to a
  missing branch and omitted singleton components, so it reported crashes
  rather than covers. Both were fixed; the helper now computes an exact minimum
  cover that allows overlaps.

Limitations. The checks are finite and falsify code and examples only; the
universal statements rest on the proofs. The candidate declines with `unknown`
outside the parallel-row shape, above its enumeration span, above its
description work budget, and above its component guard, so its evaluator record
covers only accepted instances. The trusted evaluator, verifier, reference
solver, and verdict criteria were not modified. No agent or provider process
was launched; the session record carries no provider budget and no spending
claim.

## Literature and provenance

One external citation is used, and only in the closing suggestion:
J. K. Lenstra, "Integer programming with a fixed number of variables",
Mathematics of Operations Research 8(4), 1983, DOI `10.1287/moor.8.4.538`,
verified through Crossref on 2026-11-29 for title, author, journal, and 1983
issue date. It is cited only to say that a bound singly exponential in the
number of distinct values may be available for the bounded-distinct-value
problem, contrasting with this session's elementary `(n+1)^{k-1}` enumeration.
No theorem of the session depends on it.

Everything else is proved here. The exactness threshold and one-pass state
bound of the previous session
(`research/sessions/20261129T144243Z-summary-compression-floor`) are cited for
continuity, and the theorems of this note are elementary and self-contained. No
novelty in the literature is claimed for progression decompositions of
subset-sum sets; the specific statements and their combination are what this
session records.

## Remaining questions

- The ternary family is the obstruction for progression descriptions. Is there
  a representation whose primitive operation is a product or a digit-wise
  combination rather than a union with a shift, and which compresses that
  family? Nothing in this session proposes one.
- Theorem 8's exponent `k-1` is the honest cost of enumeration. Is reachability
  solvable in `f(k) poly(n, L)` with `f` singly exponential, and is the
  dependence on `k` removable to a constant? A positive answer for fixed `k`
  does not touch the unrestricted objective, since `k` can equal `n`.
- Can the trace certificate be paired with a search over snapshots that is
  provably small on a family outside the progression class? Theorem 4 bounds
  any such search inside the class.
- Does the block structure of Proposition 6 compose? Iterating separated blocks
  gives a mixed-radix description whose length is the product of the base
  reachable-set sizes; whether that product can be kept polynomial on a
  nontrivial family is open.

## Integrate before trusting

Re-run the session verifier and the two suites, check Theorems 1 to 9 against
`PROTOCOL.md`, then record in `research/KNOWN-BARRIERS.md` that
arithmetic-progression descriptions of reachable subset sums are exact and
query in their own length but are unconditionally exponential on the ternary
family, and in `research/OPEN-PROBLEMS.md` that the next representation must
use an operation other than union with a shift. The candidate is registered as
`ap_summary_solver`; review `apsets.py` independently before integration.
Nothing here should be merged into a base branch without that review, and
nothing here should be described as progress on `P = NP`.
