# Final report

Session `20261129T144243Z-summary-compression-floor`, branch
`research/session/20261129T144243Z-summary-compression-floor`. Claims use
`research/PROTOCOL.md` vocabulary. No `P = NP` claim is made, and no
polynomial-time algorithm for unrestricted binary integer programming is
proposed.

## Question and claim

Unrestricted BIP is already hard on the two-row family `a x = t`, which is
positive subset sum with a target whose binary length is part of the input.
This session asked a narrower question with a constructive target: can an exact
solver compress its state below the target magnitude, and what survives when
compression is impossible?

The session examined two summary families and one replacement algorithm.

1. Refuted: the residue-class dominance dynamic program, which keeps the
   largest reachable value per residue class, is not exact below the target.
2. Proved: that program is exact exactly when the modulus is at least the
   target, so the family does not compress at all.
3. Proved: every exact one-pass summary algorithm needs a state that
   determines the reachable set below the target, so the family is closed with
   an exponential worst case.
4. Proved: the gap lemma, which bounds every unreachable run by the largest
   coefficient and makes coverage summaries at that resolution vacuous.
5. Proved and registered: an exact run-merged interval solver whose cost is
   linear in the number of runs of the reachable set, with three exact
   reductions, validated through the trusted evaluator.

The unrestricted objective is untouched: the surviving solver is
pseudo-polynomial in the target, and Theorems 2 and 3 prove that the two
compression families cannot do better.

## Classification

- **Refuted, with a correction of the session's own starting conjecture:**
  the dominance program is exact whenever the modulus exceeds the largest
  coefficient. Smallest counterexample `a = (2, 2, 3, 3)`, `t = 6`, `q = 4`.
  The program answers infeasible while `6 = 3 + 3`.
- **Proved (Theorem 2):** the dominance program is exact on every instance
  with target `t` if and only if `q >= t`; the two-element family `(q, t)` errs
  for every `q < t`.
- **Proved (Theorem 1):** the dominance program is sound, so its failures are
  always false infeasibility, never false feasibility.
- **Proved (Theorem 3):** any exact prefix-summary algorithm, in the one-pass
  model with the target supplied at the end and arbitrary per-element update
  maps, must distinguish prefixes by their reachable set below the target;
  prefixes that already reach the target collapse to one absorbing class. The
  powers of two give `2^n` such classes, so the state is exponential in the
  worst case.
- **Proved (Lemma 4):** consecutive distinct subset sums differ by at most the
  largest coefficient. Consequences: unreachable runs are shorter than it, the
  greedy fill is within it, the integrality gap of the weight-only knapsack LP
  is smaller than it, and coverage summaries with that resolution are vacuous.
- **Proved (Theorem 5):** the run-merged interval solver returns the exact
  extreme reachable value in any integer interval, with a binary witness, or
  correctly reports that the interval holds none.
- **Proved (reductions):** dropping values above the upper end, dividing by the
  common divisor, and reflecting through the total sum preserve the answer and
  its extremes.
- **Empirical:** 51 evaluator instances correct with zero counterexamples; the
  session verifier passes; the repository suites pass.
- **Unresolved:** an exact deterministic polynomial-time algorithm for
  unrestricted BIP, and any mechanism that beats the two closed families.
- **Outcome label:** `refuted`, describing the session's leading candidate
  claim. The objective remains unresolved.

## Correctness argument or counterexample

**Theorem 1.** Every finite table entry is the sum of a subset of the processed
prefix, by induction on the number of processed elements. The answer exhibits
such a subset, so no infeasible instance is called feasible.

**Theorem 2, sufficiency.** If `q >= t`, two distinct values in `[0, t]` are
never congruent modulo `q`. Each class then holds at most one value at most
`t`, so the class maximum is the exact maximum, and the class of `t` contains
`t` exactly when `t` is reachable.

**Theorem 2, necessity.** Let `q < t` and take `a = (q, t)`. Processing `q`
gives `M_1(0) = q`. Processing `t` needs `q + t <= t`, which fails, so that
transition is skipped and the class of `t mod q` ends at `q` when `t mod q = 0`
and at `-infinity` otherwise. The program answers infeasible, while the single
element `t` sums to `t`.

**Theorem 3.** Let `D_P = {t - s : s in R_P, s <= t}` for a prefix `P` with
reachable set `R_P`. If `t` is in `R_P` the answer is feasible for every
extension, so such prefixes may share one state. Otherwise, if
`D_P != D_{P'}`, choose `s <= t` in exactly one of `R_P`, `R_{P'}` and extend
by the single element `t - s`. The prefix that reaches `s` answers feasible and
the other answers infeasible, because a subset sum of the extension either lies
in the prefix reachable set, which does not contain `t`, or equals
`s + (t - s) = t` with `s` reachable, which was excluded. Correctness forces
distinct states.

**Lemma 4.** Take a subset with sum `s_j < S`. Its complement is nonempty; pick
an element `v` of the complement. Then `s_j + v` is a subset sum above `s_j`
and `v <= A`, so the next subset sum is at most `s_j + A`. Sharp for the
single element `(A)`, whose unreachable run `[1, A-1]` has length `A - 1`.

**Theorem 5.** The run list is exactly the set of maximal runs of reachable
values in `[0, cap]`, maintained by induction: the update is the union of the
old list and its shift by the new value, truncated, and merging touching runs
preserves the represented set. Backwards reconstruction is exact because a
target is reachable either without the last element, in which case the earlier
history contains it, or only with it, in which case the target minus the value
is reachable earlier.

All proofs are written out in
[`notes/summary-compression-floor.md`](notes/summary-compression-floor.md).

## Worst-case bit complexity

**Dominance program.** `O(n q)` additions and comparisons on integers of at
most `log2(t)` bits, so `O(n q L)` bit operations with `L` the input length.
Theorem 2 makes exactness require `q >= t`, so the exact member of the family
has `t + 1` states and the bound is `O(n t L)`: the classical table, with no
compression.

**One-pass summaries.** Theorem 3 gives a lower bound of one state per
distinguishable reachable set. The powers-of-two family requires `2^m` states
on `m` elements with target `2^m - 1`, so no exact member of the family is
polynomial. The classical table attains the bound with `t + 1` words, whose
contents distinguish all classes, so the lower bound is tight up to the
encoding of the state.

**Run-merged solver.** One element costs one linear merge over the current run
count `R`, so `O(n R)` unit operations and `O(n R)` stored intervals for
witness recovery. Endpoints are at most the total sum, so the bit cost is
`O(n R L)` and the memory is `O(n R L)` bits when histories are kept. Since
runs are disjoint and nonempty inside `[0, cap]`, `R <= cap + 1`; the solver is
therefore never worse than the classical table on the same cap, and it is
`O(n L)` when `R = 1`. `R` is unbounded: the powers of two give one run, while
the even dissociated family `2 * 3^j` gives one run per subset sum, `2^n` of
them. On the two-row hard family the cap is exponential in the input length,
so the solver does not meet the unrestricted objective, and Theorems 2 and 3
say that the two compression families cannot either.

## Computational checks and limitations

Commands, all run inside the session worktree:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 -B research/sessions/20261129T144243Z-summary-compression-floor/verify_summary_floor.py
python3 tools/np2p_research.py experiment run \
  research/sessions/20261129T144243Z-summary-compression-floor/experiments/summary-floor.json \
  --output research/sessions/20261129T144243Z-summary-compression-floor/experiments/runs/summary-floor
```

Results:

- Combinatorial suite: 222 tests, `OK`, 4 skipped because SciPy is absent.
- Top-level suite: 13 tests, `OK`.
- Algebraic verifier: 105840 exhaustive tiny signed BIP cases and 600 random
  instances passed.
- Session verifier: exit 0. Dominance: 49168 triples, 3519 failures all at
  `q <= t`, none at `q > t`, no false feasible answer, and the two-element
  family errs for every `q` from 1 to 40. Summary keys: 255 prefixes, 128
  distinct keys, 2 absorbing prefixes, 1109 separating suffix pairs. Gap
  lemma: 248247 windows over all multisets with `n <= 6` and values at most 10,
  sharpness checked for `A = 2..20`. Run solver: 1503496 interval decisions
  against enumeration with witness sums and binary range checked. Run counts:
  1 for the powers of two, 1024 for `2 * 3^j`, `j < 10`.
- Evaluator run: 51 instances across five families, `run_interval_solver`
  correct 51 of 51, `brute_force` correct 51 of 51, zero counterexamples.

Defects found in my own checks during the session, recorded because they
mattered:

- The first summary-key check asserted that distinct prefixes always have
  distinct keys. It failed, and the failure was correct: two prefixes that both
  reach the target are behaviourally identical for that target. The theorem was
  restated with the absorbing class, and the check now verifies the restated
  form.
- The first separating-suffix check used the distance `t - s` where the suffix
  value is the complement `s`, producing a false failure. The check was wrong,
  not the argument.
- The first hole-run check compared a running global maximum against a
  per-instance bound, and the first run-count check assumed that distinct
  subset sums are never adjacent, which fails for the odd dissociated family.
  Both checks were corrected; the family was replaced and the bound was made
  per instance.

Limitations. The checks are finite and falsify code and examples only; the
universal statements rest on the proofs. The candidate declines with `unknown`
outside the parallel-row shape and above its cap or interval budget, so its
evaluator record covers only the families it accepts. The evaluator, verifier,
reference solver, and verdict criteria were not modified. No agent or provider
process was launched; the session record carries no provider budget and no
spending claim.

## Literature and provenance

One external claim is load-bearing, and it appears only as positioning for the
next step. J. C. Lagarias and A. M. Odlyzko, "Solving low-density subset sum
problems", Journal of the ACM 32(1), 1985, DOI `10.1145/2455.2461`
(conference version FOCS 1983, DOI `10.1109/sfcs.1983.70`): bibliographic
fields and abstract were verified through Crossref and OpenAlex on
2026-11-29. The verified abstract states that the algorithm always halts in
polynomial time, need not find an existing solution, converts the instance to
a short-vector problem, and defines density as `n / log2(max a_i)`; its
rigorous locating guarantee is stated for almost all instances of density
below `1/n`, with computational evidence for a larger cutoff. The note uses
that only to say the lattice route is one-sided and is not an exact solver as
it stands.

Everything else is proved in this repository: Theorem 16.1 of
`geometric/notes/16-log-delta-and-the-unrestricted-objective.md` for the
hardness of the two-row family, the residue-invisibility barrier of session
`20261129T142554Z` for what the dominance program is not covered by, and the
theorems above. The gap lemma, the exactness threshold, the summary bound, and
the run-merged solver are elementary and proved here; no primary source was
consulted for them, and no novelty in the literature is claimed for them.

## Remaining questions

- Is the run-merged solver's run count bounded by a function of the instance's
  additive structure, such as the number of distinct coefficient values or the
  largest coefficient, on families of interest? No such bound is known here,
  and the `2 * 3^j` family proves that no bound in `n` alone exists.
- Can a branch-and-bound method with a run-merged relaxation have a provably
  polynomial tree on a non-trivial family? That would be a family-specific
  theorem.
- Can the one-pass bound of Theorem 3 be extended to algorithms that reorder
  or re-read the coefficients, which is where every practical solver lives?
  The model deliberately excludes them, and no bound is claimed there.
- Does any exact mechanism achieve sub-target resolution without solving the
  original instance? Theorems 2 and 3 say the two families examined here
  cannot; they say nothing about mechanisms outside them.

## Integrate before trusting

Re-run `verify_summary_floor.py` and the two suites, check Theorems 1 to 5 and
Lemma 4 against `PROTOCOL.md`, then record in `research/KNOWN-BARRIERS.md` that
residue-class dominance summaries and one-pass prefix summaries are closed at
the target magnitude, and in `research/OPEN-PROBLEMS.md` that the next step is
a mechanism outside both families. The new candidate is registered as
`run_interval_solver`; review `run_dp.py` independently before any integration.
Nothing here should be merged into a base branch without that review, and
nothing here should be described as progress on `P = NP`.
