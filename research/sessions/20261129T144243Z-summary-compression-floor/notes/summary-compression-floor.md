# Summary compression in subset sum: a refuted residue DP and an exact run-merged solver

Session `20261129T144243Z-summary-compression-floor`. Claims use the labels of
`research/PROTOCOL.md`. No claim about `P = NP` is made, and none is implied.

## 1. Question

Unrestricted binary integer programming is already hard on the two-row family
`a x = t` with nonnegative `a` and binary `x`, which is positive subset sum
(`research/geometric/notes/16-log-delta-and-the-unrestricted-objective.md`).
Any exact solver for that family must decide membership in the subset-sum set
`R(a) = {sum over S of a_i : S subset of [n]}` for a target `t` whose binary
length is part of the input. The measured failures of residue views,
generating functions, and lattice cosets are recorded in `KNOWN-BARRIERS.md`.

The question of this session is narrower and constructive: can a solver
compress its state below the target magnitude?

Write `A = max a_i`, `S = sum a_i`, and call a *summary* any state that is
updated one element at a time and from which the decision is read off. Two
natural summaries suggest themselves:

1. the residue-class summary: for each class modulo `q`, keep the largest
   reachable value at most `t`;
2. the coverage summary: keep only whether `R(a)` meets a window around `t`.

Section 2 refutes the first with an exact iff-theorem, Section 3 proves a
state lower bound for the whole one-pass summary family, Section 4 proves the
gap lemma that closes the second, and Section 5 records the exact algorithm
that survives and the bounds it does achieve.

## 2. The residue-class dominance dynamic program

Fix an instance `a` of positive integers, a target `t >= 0`, and a modulus
`q >= 1`. Define `M_i(r)` for `i = 0..n` and `r` in `Z_q` as the largest
subset sum of `a_1..a_i` that is at most `t` and congruent to `r` modulo `q`,
or `-infinity` when there is none. The dominance dynamic program is

```text
M_0(0) = 0,  M_0(r) = -infinity for r != 0
M_{i+1}(r) = max(M_i(r), M_i(r - a_{i+1}) + a_{i+1})   [second term if <= t]
answer: M_n(t mod q) == t
```

This is the natural way to compress the classical reachability table, which
uses `t + 1` states, down to `q` states. The residue-invisibility barrier of
session `20261129T142554Z` covers procedures that read residues only; this
program also keeps an order relation, so that barrier does not apply to it and
the family needed its own analysis.

**Theorem 1 (soundness).** If the program answers feasible, then `t` is a
subset sum.

*Proof.* Induction on `i` shows that every finite `M_i(r)` is the sum of a
subset of `a_1..a_i`. The answer `M_n(t mod q) == t` therefore exhibits such a
subset. No step uses the modulus. Square.

**Theorem 2 (exactness threshold).** The program is exact on every instance
with target `t` if and only if `q >= t`.

*Proof.* Sufficiency: if `q >= t`, two distinct values in `[0, t]` are never
congruent modulo `q`, so each class holds at most one value at most `t`, and
`M_n(r)` is the exact maximum of the class. In particular
`M_n(t mod q) = t` exactly when `t` is reachable.

Necessity: let `q < t` and consider the two-element instance `a = (q, t)`.
The program processes `q` first, so `M_1(0) = q`. Processing `t` would need
`M_1(0) + t = q + t <= t`, which fails, so the transition is skipped and the
final value of class `t mod q` is `q` when `t mod q = 0` and `-infinity`
otherwise. Either way the answer is infeasible, while `t` is the sum of the
single element `t`. Square.

Consequently the state count of any exact member of this family is at least
`t + 1`: the mechanism does not compress at all, and its exact form is the
classical reachability table. This is the sharp form of the failure observed
in the session probe, and it corrects the conjecture with which the session
started.

**Refuted conjecture (recorded).** The session began from the guess that the
program is exact whenever `q` exceeds the largest coefficient, because a
blocked transition appeared to require an element at least `q`. That guess is
false. The smallest counterexample found by exhaustive search is
`a = (2, 2, 3, 3)`, `t = 6`, `q = 4`: here `A = 3 < q`, `6 = 3 + 3` is
feasible, and the program answers infeasible. The failure mechanism is that
the largest value in a class can block a smaller value of the same class that
is the only usable partner, and no bound on the coefficients prevents it. The
exhaustive scan in the session verifier records 3519 such failures among
49168 `(instance, target, modulus)` triples, all with `q <= t`, none with
`q > t`, and no false feasible answer. The corrected threshold is the target,
not the coefficient magnitude, and Theorem 2 proves it.

## 3. A state lower bound for one-pass summaries

Theorem 2 closes one summary. The next question is whether any element-wise
summary can compress below the target. The following model is deliberately
generous: the state may be an arbitrary finite set, the update for an element
may be an arbitrary function, and the algorithm may compute without cost
bounds. The only restriction is that it reads the elements once, in the given
order, and then answers for a target it is given at the end.

**Model.** A *prefix-summary algorithm* for target `t` is a finite set `Q` with
a start state, a family of maps `delta_v: Q -> Q` indexed by element values,
and a map `out: Q x Z -> {0, 1}`. On an instance `a` it computes
`sigma = delta_{a_n}(... delta_{a_1}(sigma_0))` and answers `out(sigma, t)`.
Correctness means the answer equals `[t in R(a)]` for every instance and
every extension of every instance.

For a multiset `P` of positive integers write `R_P` for its subset sums and

```text
D_P = { t - s : s in R_P, s <= t }.
```

**Theorem 3 (summary bound).** Let the algorithm be correct in the model.

1. If `t` is in `R_P`, then the answer is feasible for every extension of `P`,
   so all such prefixes may share one state.
2. If `t` is in neither `R_P` nor `R_{P'}` and `D_P != D_{P'}`, then the states
   of `P` and `P'` differ.

*Proof.* For (1), the empty extension already reaches `t`, and adding elements
preserves reachability, so the answer is feasible for every suffix. For (2),
choose `s` with `t - s` in the symmetric difference, so `s <= t` and `s` lies
in exactly one of `R_P`, `R_{P'}`. Let the suffix be the single element
`t - s >= 0`. For the prefix that reaches `s` the answer is feasible; for the
other it is infeasible, because a subset sum of the extended multiset either
lies in the prefix reachable set, which does not contain `t`, or equals
`s + (t - s) = t` with `s` in that set, which was excluded. A correct
algorithm must answer differently on the two runs, so the states differ.
Square.

**Corollary.** Let `a` be the powers of two `1, 2, ..., 2^{m-1}` and let
`t = 2^m - 1`. Every sub-multiset of `a` has a distinct reachable set, hence a
distinct key `D_P` by the injectivity of `s -> t - s`, and only the full set
reaches `t`. So the algorithm needs at least `2^m` states on inputs of `m`
elements with `t = 2^m - 1`. Any exact prefix-summary algorithm therefore has
exponentially many states in the worst case, which is the cost of the
classical table. The verifier checks the key count `128 = 2^7` and separates
1109 key pairs by their singleton suffixes on the eight-element family.

Scope: the model excludes reordering, re-reading, and algorithms that branch
on the target while reading. It is a statement about compression, not about
algorithms in general; interval branch and bound, lattice reduction, and
cutting planes are outside it.

## 4. The gap lemma and the coverage summary

**Lemma 4 (gap lemma).** Let `a` be a nonempty multiset of positive integers
with `A = max a` and `S = sum a`, and let `s_0 < s_1 < ... < s_M` be its
distinct subset sums, so `s_0 = 0` and `s_M = S`. Then `s_{j+1} - s_j <= A`
for every `j < M`.

*Proof.* Let `X` be a subset with sum `s_j`. If `s_j < S` then the complement
of `X` is nonempty; pick any element `v` of it. Then `s_j + v` is a subset sum
strictly larger than `s_j`, and `v <= A`, so the smallest subset sum above
`s_j` satisfies `s_{j+1} <= s_j + v <= s_j + A`. Square.

**Corollaries.** With `A`, `S` as above:

1. every maximal run of values in `[0, S]` that are not subset sums has length
   at most `A - 1`;
2. for every `t` in `[0, S]` there is a subset sum in `[t, min(S, t + A - 1)]`,
   and by reflection one in `[max(0, t - A + 1), t]`;
3. the largest subset sum at most `t` is at least `t - A + 1`, so the
   integrality gap of `max {a x : a x <= t, 0 <= x <= 1}` is smaller than `A`;
4. a procedure whose only primitive is "does `R(a)` meet `[t, t + W]`" with
   `W >= A - 1` answers yes for every `t` in `[0, S]` and therefore carries no
   information about `t`.

Sharpness: the single element `(A)` has the unreachable run `[1, A-1]` of
length `A - 1`, and `t = A - 1` has largest reachable value `0 = t - (A - 1)`.

Corollary 4 closes the coverage summary: resolution at the scale of the
largest coefficient is vacuous, and resolution below that scale is not
available from coverage alone. The verifier checks 248247 windows over all
multisets with `n <= 6` and values at most 10, and checks the sharpness
family for `A = 2..20`.

## 5. The exact run-merged solver

The positive result of the session is an exact algorithm whose cost is governed
by the number of runs of the reachable set rather than by the target.

**Algorithm.** Maintain the reachable subset sums of the processed prefix as a
sorted list of maximal closed integer intervals inside `[0, cap]`. Start from
`[(0, 0)]`. For each value `v`, shift every interval by `v`, truncate at `cap`,
and merge the shifted list with the original by a linear sweep. The decision
is a membership test, and a witness is recovered by walking the stored
histories backwards.

**Theorem 5 (correctness).** For every nonnegative integer list `v`, every
integer interval `[lo, hi]`, and every choice of smallest or largest, the
algorithm returns the exact extreme reachable value in `[lo, hi]` together
with a binary witness, or reports correctly that the interval holds no
reachable value.

*Proof.* The invariant is that after processing a prefix the list is exactly
the set of maximal runs of its reachable values in `[0, cap]`. The update is
the image of the reachable set under adding `v`, truncated, which is the union
of the old list and the shifted list; merging adjacent runs preserves the set
because an integer point in a union of two touching intervals is in their
merged interval. Backwards reconstruction is exact because a target `u` is
reachable either without the last element, in which case the earlier history
contains it, or only with it, in which case `u - v` is reachable earlier.
Truncation at `cap` never removes a witness for a target at most `cap`, since
all values are nonnegative. Square.

**Exact reductions.** Three preprocessing steps preserve the answer and shrink
`cap`; each is proved, not assumed.

1. Drop every value above `hi`: a subset containing it has sum at least that
   value, which exceeds `hi`.
2. Let `g` be the gcd of the retained values; all subset sums are multiples of
   `g`, so replace the interval by its intersection with `g Z` and divide the
   values by `g`.
3. Reflect: `sum(X) -> S - sum(X)` is the complement map, so the reachable set
   is symmetric about `S/2`, `[lo, hi]` holds a reachable value exactly when
   `[S - hi, S - lo]` does, and the extremes map by `y -> S - y`.

**Cost.** One element costs one linear merge over `R` runs, so the unit-cost
time is `O(n R)` and the history memory is `O(n R)`, where `R` is the largest
run count encountered. Every endpoint is at most `S`, so the bit cost is
`O(n R L)` with `L` the input bit length. Since each run contains at least one
integer and runs are disjoint inside `[0, cap]`, `R <= cap + 1`; the algorithm
is therefore never worse than the classical table on the same cap and is
`O(n)` unit steps when `R = 1`. Complete sequences have `R = 1`; the powers of
two give one run, while the even dissociated family `2 * 3^j` gives one run
per subset sum, so `R = 2^n` there and no polynomial bound on `R` exists. The
verifier checks `R = 1` and `R = 1024 = 2^10` on those two families.

**Worst case.** The bound is polynomial in `n` and in `R`, and `R` is
exponential in `n` on dissociated instances. On the two-row family with
`A = 2^{Theta(L)}` the cap is exponential in the input length, so the
algorithm does not meet the unrestricted objective. Theorem 2 shows that the
same ceiling applies to every exact residue-class summary, and Section 3 shows
that it applies to every exact one-pass summary, so the surviving improvement
is structural rather than asymptotic.

## 6. Computational evidence

`verify_summary_floor.py` runs with exact integers and exits 0. It checks:

- 49168 `(instance, target, modulus)` triples for the dominance program, with
  3519 failures all at `q <= t`, none at `q > t`, and no false feasible answer,
  plus the two-element family for every `q` from 1 to 40;
- 128 distinct summary keys on 255 prefixes, with 2 absorbing prefixes and
  1109 separating suffix pairs;
- 248247 gap-lemma windows and 1.5 million interval decisions of the
  run-merged solver against enumeration, with witness sums and binary range
  checked on every one;
- run counts 1 and 1024 on the dense and dissociated families;
- six instances of `subset_sum_equality_bip` through the trusted evaluator,
  all verdict `correct`.

The reproducible evaluator run is `experiments/summary-floor.json` with its
recorded output under `experiments/runs/`. Finite checks falsify code and
examples; they do not prove the universal statements, which are argued above.

## 7. What this does not establish and what to try next

No polynomial-time algorithm for unrestricted binary integer programming is
proposed, and no `P = NP` conclusion is drawn. The session closes two summary
families with proofs and one with an exact threshold, and it records an exact
solver whose cost is linear in the run count.

The next falsifiable step is a mechanism that is not an element-wise summary
and not a coefficient-scale window. Two routes survive the barriers above, and
neither is an exact solver yet.

The first is lattice reduction. Lagarias and Odlyzko convert an instance to a
short-vector problem and run the Lenstra-Lenstra-Lovasz reduction
[Lagarias-Odlyzko 1985]. Their algorithm always halts in polynomial time but
does not always find a solution when one exists, so it is one-sided: it can
exhibit a witness and cannot certify infeasibility. Their rigorous statement
is for almost all instances of density `d = n / log2(max a_i)` below `1/n`,
with computational evidence for a larger cutoff. Turning it into an exact
method would require an independent infeasibility certificate, which is the
whole difficulty.

The second is branch and bound whose bound is a run-merged relaxation. Its
correctness is immediate but its worst-case tree is unbounded; a proof of a
polynomial tree would be a proof about the instance family, not about the
relaxation.

Each route needs its own correctness proof, a bit-complexity bound, and an
explicit failure family before any of it can be called progress on the
objective.

## References

* J. C. Lagarias and A. M. Odlyzko, "Solving low-density subset sum problems",
  Journal of the ACM 32(1), 1985, DOI `10.1145/2455.2461` (conference version
  FOCS 1983, DOI `10.1109/sfcs.1983.70`). Bibliographic fields and abstract
  verified through Crossref and OpenAlex on 2026-11-29: the algorithm runs in
  polynomial time, need not find an existing solution, and defines density as
  `n / log2(max a_i)`. This is the only external claim in the note.
