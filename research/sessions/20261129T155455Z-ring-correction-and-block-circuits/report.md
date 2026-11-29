# Final report

Session `20261129T155455Z-ring-correction-and-block-circuits`, branch
`research/session/20261129T155455Z-ring-correction-and-block-circuits`.
Claims use `research/PROTOCOL.md` vocabulary. No `P = NP` claim is made, and no
polynomial-time algorithm for unrestricted binary integer programming is
proposed.

## Question and claim

The request was to correct three claims from session `20261129T152900Z`, refine
one of its complexity bounds, and continue developing compact arithmetic
circuits for arbitrary coefficients without explicit orbit enumeration.

Three corrections, all proved, plus a reframing and one new decision procedure.

1. **Coefficient ring.** The unit criterion was stated over `Z` and is false
   there. Over a field it holds. Over `Z` the correct criterion is
   `|f(v)| = 1` at every cube point, which is strictly stronger and useless for
   feasibility. Smallest counterexample: `a = (2, 3)`, `t = 1`, infeasible with
   `f` values `-1, 1, 2, 4` and inverse denominators `1, 2, 4`.
2. **Cube identity versus formal PIT.** `CUBE-ZERO` is `coNP`-complete while
   `PIT` is in `coRP` and is not known `coNP`-hard, so they are different
   problems. They coincide exactly on multilinear-form circuits, so all of the
   hardness is the cost of the multilinear normal form, not identity testing.
3. **Orbit bound.** The previous session concluded "polynomial only for
   `k = O(log n)`" from the lower bound `N >= 2^k`. That inference is
   backwards: the exact maximum is `N <= ((n+k)/k)^k`, so the method is
   polynomial exactly for bounded `k`, quasi-polynomial at `k = Theta(log n)`,
   and exponential at `k = n`.

New content:

4. **Reframing.** A universal `O(n)`-gate certificate circuit exists for every
   instance, namely `1/(a.x - t)`. At `n = 16` it has 17 gates where the orbit
   circuit has 1048592 and the multilinear normal form has 65536 coefficients.
   So circuit size is never the obstruction; verification is the whole problem.
5. **Hierarchical block decomposition.** A new class, decided by a digit walk
   over blocks with one membership query per block, that strictly contains the
   mixed-radix capacity class and the interval-reachable class. It covers
   instances with `Theta(n)` distinct values, where the orbit count is
   `2^{Theta(n)}`.

## Classification

- **Proved (Theorem 1):** `Z[x]/(x_i^2 - x_i) = Z^{2^n}` as a ring, with the
  squarefree monomials as a basis, by iterated Chinese remainder.
- **Proved (Theorem 2):** over any field, `f` is a unit if and only if the
  instance is infeasible, with a unique multilinear inverse equal to `1/f`.
- **Proved (Corollary 1.1):** the integral statement is false, with the explicit
  counterexample `a = (2, 3)`, `t = 1`.
- **Proved (Theorem 3):** `CUBE-ZERO` is `coNP`-complete, by a direct CNF
  reduction.
- **Proved (Theorem 4):** `PIT` is in `coRP` by Schwartz-Zippel and is not known
  `coNP`-hard, so `CUBE-ZERO` and `PIT` are different problems.
- **Proved (Theorem 5):** on multilinear-form circuits the two problems
  coincide, because the subset-evaluation matrix is unit triangular.
- **Proved (Theorem 6, Corollary 3.1):** `2^k <= N <= ((n+k)/k)^k`, with
  polynomial complexity exactly for bounded `k`.
- **Proved (Theorem 7):** the elementary-symmetric basis needs `Omega(N)`
  coefficients, a barrier for that basis only.
- **Proved (Theorem 8):** the universal `n + 1` gate circuit `1/(a.x - t)`
  exists for every infeasible instance.
- **Proved (Theorem 9):** the block digit walk is exact under conditions (C1)
  and (C2), with a unique digit vector and `O(D)` cost.
- **Proved (Theorem 10):** single elements, complete sequences, and geometric
  capacity ladders are constant-time terminal blocks.
- **Proved (Theorem 11):** the block class contains `Theta(n)`-distinct-value
  instances with orbit count `2^{Theta(n)}`.
- **Empirical:** the session verifier passes; the evaluator experiment records
  41 instances with no wrong verdict; the repository suites pass.
- **Unresolved:** unrestricted BIP remains open; no characterisation of which
  circuits admit polynomial-time exact cube verification; no proof that the
  greedy finds every decomposition that exists.
- **Outcome label:** `restricted`. Universal correctness and polynomial bit
  complexity hold for the block class and for the corrected certificate
  statements, not for unrestricted BIP.

## Correctness argument or counterexample

**Theorem 1.** In one variable, `x^2 - x = x(x-1)` and the factors are
comaximal because `x - (x-1) = 1`, so the Chinese remainder theorem gives
`Z[x]/(x^2-x) = Z x Z`. Tensoring with the next variable's one-variable
quotient and iterating gives `Z^{2^n}`, and under that identification the
squarefree monomial `x_S` maps to the indicator of `S`, so those elements form
a basis. Units of a product of rings are tuples of units, and the units of `Z`
are `{+-1}`.

**Corollary 1.1.** `f = 2x_1 + 3x_2 - 1` takes values `-1, 1, 2, 4` at
`(0,0), (1,0), (0,1), (1,1)`. Since `2` and `4` are not units of `Z`, `f` is
not a `Z`-unit, though the instance is infeasible. The rational inverse is
`-1 + 2x_1 + (3/2)x_2 - (9/4)x_1x_2`.

**Theorem 2.** With `F` in place of `Z`, Theorem 1 gives `F^{2^n}`. A unit there
is a tuple of nonzero elements, and `f(v) = 0` exactly when the support of `v`
sums to `t`. Uniqueness is the unique squarefree normal form.

**Theorem 3.** From a CNF, build `D = prod_C (1 - prod_{L in C}(1 - L))`. At a
cube point the inner product is one exactly when no literal of the clause holds,
so the factor is one exactly when the clause is satisfied, and `D(v) = 1`
exactly when `v` satisfies every clause. Hence `D` vanishes on the cube exactly
when the formula is unsatisfiable; membership in `coNP` is by guessing a
satisfying point.

**Theorem 5.** `x_S` evaluated at the indicator of `T` is `[S subseteq T]`. In
any linear order extending inclusion the matrix is triangular with unit
diagonal, hence invertible, so vanishing values force zero coefficients.

**Theorem 6.** `m_j >= 1` gives `m_j + 1 >= 2`. Put `t_j = m_j + 1`; then
`sum_j t_j = n + k` and the arithmetic-geometric mean inequality gives
`prod_j t_j <= ((n+k)/k)^k` with equality exactly when the `t_j` are equal.

**Theorem 8.** `a.x - t` is a linear form, built with `n - 1` additions; one
subtraction and one reciprocal complete the circuit. By Theorem 2 the result is
the multilinear inverse over `Q`, and `(a.x - t) h = 1` holds as a rational
identity, hence at every cube point.

**Theorem 9.** (1) A subset splits uniquely into one subset per block, so the
reachable set is the Minkowski sum of the `w_j R_j`. For uniqueness, if
`sum w_j s_j = sum w_j s'_j` and `j` is the largest index with `s_j != s'_j`,
then `(s_j - s'_j) w_j = sum_{i<j} w_i (s'_i - s_i)`, whose right side is at most
`sum_{i<j} sum_{a in A_i} a < w_j` by (C2), contradiction.
(2) Reducing modulo `w_2` kills every term with `j >= 2` and `s_1 < M_1` by
(C2), so `s_1 = t mod M_1` is forced; subtracting and dividing repeats the
argument at the next level.

**Theorem 10.** A single element is immediate. For a complete sequence the
prefix reaches `[0, U]` and adding `u <= U + 1` extends it to `[0, U + u]`. For
a ladder, `r > c` makes every digit at most `c` a legal base-`r` digit, so the
representation is the base-`r` expansion and is unique.

**Theorem 11.** Take blocks `(w, 2w, 4w)` with weights `1, B, B^2, ...` for
`B > 7` times the block size. Each block is complete, each weight divides the
next, and (C2) holds, while every coefficient is distinct, so `k = n` and
`N >= 2^n` by Theorem 6. The walk has one step per block.

All proofs are written out in
[`notes/corrections-and-block-circuits.md`](notes/corrections-and-block-circuits.md).

## Worst-case bit complexity

- **Block walk.** `D` steps of one remainder and one division on `L`-bit
  numbers: `O(D M(L))` bit operations. Neither the coefficient magnitude nor the
  number of distinct values appears. The extreme query walks the digits once
  and costs the same order.
- **Decomposition.** One sorted scan plus, at each boundary, the gcd of the
  remainder: `O(n log C)` per boundary, `O(n^2 log C)` bit operations overall.
  Polynomial, so detection does not compromise the bound.
- **Witness recovery.** `O(n log n)` per block for the complete-sequence greedy,
  `O(n log n)` overall.
- **Universal circuit.** `n + 1` gates; verification is the original problem.
- **Orbit circuit.** `O(sum_j m_j^2 + N k)` gates with
  `N <= ((n+k)/k)^k`, polynomial exactly for bounded `k`.
- **Orbit barrier.** `Omega(N)` coefficients in the elementary-symmetric basis.

## Computational checks and limitations

Commands, all run inside the session worktree:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 -B research/sessions/20261129T155455Z-ring-correction-and-block-circuits/verify_corrections_and_blocks.py
python3 tools/np2p_research.py experiment run \
  research/sessions/20261129T155455Z-ring-correction-and-block-circuits/experiments/block-circuits.json \
  --output research/sessions/20261129T155455Z-ring-correction-and-block-circuits/experiments/runs/block-circuits
```

Results:

- Combinatorial suite: 242 tests, `OK`, 4 skipped because SciPy is absent,
  including 20 new tests.
- Top-level suite: 13 tests, `OK`.
- Algebraic verifier: 105840 exhaustive tiny signed BIP cases and 600 random
  instances passed.
- Session verifier: exit 0. 16632 ring-criterion pairs with 12494 cases where
  the integral criterion fails while the field criterion holds; the `(2,3), t=1`
  counterexample with denominators `1, 2, 4`; 6651 multilinear coefficient
  assignments; 584 CNF formulas; 78 `(n, k)` orbit-maximum pairs including
  `N = 2^64` at `n = k = 64`; 8009 block families with 671533 queries; the size
  table showing 17 universal gates against 1048592 orbit gates at `n = 16`; 21
  evaluator instances and a 200-instance randomized signed sweep with no wrong
  verdict; and a 192-column block instance with 192 distinct values and a
  58-digit orbit count.
- Evaluator experiment: 41 instances. `block_digit_solver` is correct on 13 and
  returns `unknown` on 28, which is the expected behaviour of a class solver;
  `brute_force` is correct on 41; zero counterexamples.
- Timings: block instances with 6, 12, 24, 96, 192, and 600 columns and equally
  many distinct values are decided in 0.3 to 0.7 microseconds, with orbit counts
  up to 181 decimal digits.

Defects found in my own work during the session, recorded because each was
caught only by the checks:

- The first decomposition module returned a `None` block for the all-zero
  multiset, and `total_reachable` multiplied the block sum by the block weight,
  double counting. Both were caught by the exhaustive comparison.
- Witness reconstruction first tried to align blocks with a global sorted
  cursor, which lost alignment as soon as two blocks shared a value; it was
  replaced by per-block member lists.
- The first capacity-ladder detector contained a dead loop that zeroed its
  iterator; the geometric test was rewritten.
- The extreme queries first ignored that the last block's digit is the whole
  remaining state, and then, for ladders, raised at a position whose higher
  digits were already inadmissible. Both produced wrong extremes on small
  families and were found by 440012 exhaustive queries.
- My first ring check asserted that the integral criterion is *stronger* in the
  wrong direction, and my first orbit-maximum test enumerated combinations of
  distinct sizes rather than compositions. Four test expectations were also
  wrong rather than the code.
- The greedy chose the smallest valid separating weight, which made the
  headline many-distinct-value family fail to decompose; using the gcd of the
  remainder fixed it and raised the number of decomposable families from 10147
  to 10504.

Limitations. The checks are finite and falsify code and examples only; the
universal statements rest on the proofs. The block candidate returns `unknown`
outside its class and when the greedy fails, so its evaluator record covers only
accepted instances. The trusted evaluator, verifier, reference solver, and
verdict criteria were not modified. No agent or provider process was launched;
the session record carries no provider budget and no spending claim.

## Literature and provenance

No external citation is load-bearing. The Chinese remainder argument, the
Schwartz-Zippel bound, the arithmetic-geometric mean inequality, and the
complete-sequence criterion are standard and are stated with their hypotheses
in the note. Theorem 3 is a self-contained reduction, so the correction to the
previous session's verification claim does not rest on any published hardness
result. No citation was fetched during this session, so nothing depends on an
unverified source.

The corrected claims are attributed to branch
`research/session/20261129T152900Z-circuit-constructions-and-verification`,
whose note is preserved unmodified there; the corrected statements here
supersede it. The code from that session was cherry-picked into this branch as
commit `628e009` so the corrections apply to the actual artefacts.

## Remaining questions

- Theorem 8 says verification is the whole problem. Is there a
  verification-friendly normal form cheaper than the multilinear one, in which
  `a.x - t` is provably nonzero on the cube and the check is polynomial,
  without expanding `2^n` coefficients?
- The block decomposition is one way to certify non-vanishing; the
  bounded-distinct-value count is a second and the interval bound a third. A
  taxonomy of such certificates, with the class each covers and the cost of its
  check, would consolidate the line of work.
- Can the greedy decomposition be replaced by an exact search for the coarsest
  decomposition? The conditions are checkable in polynomial time, so the
  question is whether the search can be made polynomial.
- Is there a block-like decomposition that tolerates approximate divisibility,
  for example weights with bounded remainders rather than exact multiples?

## Integrate before trusting

Re-run the session verifier and the three suites, check Theorems 1 to 11 against
`PROTOCOL.md`, and confirm the three corrections against the note on branch
`research/session/20261129T152900Z-circuit-constructions-and-verification`.
Then record in `research/KNOWN-BARRIERS.md` that the unit criterion is a
statement over a field and fails over `Z`, that cube identity testing is
`coNP`-complete while formal PIT is in `coRP` and the two coincide only on
multilinear forms, that a universal linear-size certificate circuit exists so
circuit size is never the obstruction, and that the orbit count is at most
`((n+k)/k)^k` so the orbit method is polynomial exactly for bounded numbers of
distinct values. Record in `research/OPEN-PROBLEMS.md` that the central question
is now which circuits admit polynomial-time exact cube verification. The
candidate is registered as `block_digit_solver`; review `blocks.py` and the
corrected `certificates.py` independently before integration. Nothing here
should be merged into a base branch without that review, and nothing here should
be described as progress on `P = NP`.
