# Final report

Session `20261129T160902Z-compositional-block-certificates`, branch
`research/session/20261129T160902Z-compositional-block-certificates`. Claims use
`research/PROTOCOL.md` vocabulary. No `P = NP` claim is made.

## Question and claim

The request was to build compositional Boolean-ideal multipliers by combining
hierarchical decomposition, simultaneous symbolic elimination, Tseitin
projection, and carry-ideal techniques, avoiding circular rational certificates,
orbit enumeration, and exponential expansion.

Five results, all proved, plus an exact decision procedure and its certificate
checker.

1. **Carry-chain factorisation (Theorem 1).** A level structure with weights
   `1 = w_1 | w_2 | ... | w_K` turns `sum_j w_j s_j = t` into the triangular
   chain `s_j + c_{j-1} = d_j + M_j c_j` with `c_0 = c_K = 0`, where `d_j` are
   the mixed-radix digits of `t`. The proof is a telescoping sum. This is the
   Tseitin projection: each level mentions only its own variables plus two
   carries, so the global ideal is the existential projection of the local
   ideals.
2. **Accumulating carry bound (Theorem 2).** `kappa_j` is recursive, not the
   level's own sum divided by the next weight. The naive bound is wrong on
   overlapping levels and produces false infeasibility; an explicit instance
   where the correct bound is 5 and the naive bound is 3 is recorded.
3. **Multiplier size (Theorem 3).** The composed multiplier has
   `O(K * prod(kappa_j + 1))` nodes and `O(K * prod(kappa_j + 1) * L)` bits,
   against `O(6^n (s+1))` and `O((s+1) 2^n)` on the two prior branches. On a
   separated structure it is `O(K)`, and at `n = 64` with 53 levels it is a
   53-node object against a `2^64`-coefficient normal form.
4. **Terminal oracles (Theorem 4).** Single units, complete sequences,
   geometric capacity ladders, and enumerated blocks of at most `B` arbitrary
   units are all constant-time oracles, which removes the fixed-column-type
   restriction at a declared constant cost.
5. **Exact carry decision and certificates (Theorems 5 and 6).** Membership is
   decided by a frontier walk over carry states, exact whether or not the blocks
   separate, and a rejection yields a certificate checked by recomputation with
   no rational inversion, no orbit enumeration, and no monomial expansion.

## Classification

- **Proved (Theorem 1):** the carry-chain equivalence, by telescoping.
- **Proved (Theorem 2):** the recursive carry bounds, including the explicit
  counterexample to the non-recursive bound.
- **Proved (Theorem 3):** the `O(K * prod(kappa_j + 1))` multiplier size and its
  bit complexity.
- **Proved (Theorem 4):** four constant-time terminal oracles.
- **Proved (Theorem 5):** the carry decision is exact on every level structure
  with the divisibility chain.
- **Proved (Theorem 6):** rejection certificates verify in linear time by
  recomputation.
- **Empirical:** 3,178,318 chain decisions and 1,024,933 verified composed
  multipliers with zero failures; 277 combinatorial tests, 13 top-level tests,
  the algebraic verifier, and the session verifier all pass.
- **Unresolved:** unrestricted BIP remains open. `prod(kappa_j + 1)` is not
  bounded in general, level structures exist only for structured coefficient
  multisets, and no circuit-size lower bound is claimed.
- **Outcome label:** `restricted`. Correctness and polynomial bit complexity
  hold for the carry-chain construction and its decision procedure, with the
  carry product as an explicit parameter, not for unrestricted BIP.

## Correctness argument or counterexample

**Theorem 1.** Multiplying equation `j` by `w_j` and summing gives
`sum_j w_j c_{j-1} - sum_j w_j M_j c_j = w_1 c_0 - w_{K+1} c_K = 0`, because
`w_j M_j = w_{j+1}` for `j < K`, `M_K = 1`, and `c_0 = c_K = 0`. What remains is
`sum_j w_j (s_j - d_j) = 0`, which is the original equation since
`t = sum_j w_j d_j`. Conversely the carries are forced by the recurrence
`c_j = (s_j + c_{j-1} - d_j)/M_j` and the recursion ends at `c_K = 0`.

**Theorem 2.** `c_j = (s_j + c_{j-1} - d_j)/M_j` with `d_j >= 0` and
`s_j <= Sigma_j`, so `c_j <= (Sigma_j + c_{j-1})/M_j`, which is monotone in
`c_{j-1}`; induction gives the recursion.

**Theorem 3.** The elimination tree has one node per (level, reachable carry)
pair, and level `j` reaches at most `prod_{i<=j}(kappa_i + 1)` carries by
Theorem 2.

**Theorem 4.** See the note, Section 5: base-`r` uniqueness when `r > c`, the
complete-sequence interval criterion, and table lookup.

**Theorem 5.** Every satisfying carry vector is generated because the digit at
level `j` is determined up to its residue class modulo `M_j`, and every
generated state is realised by a genuine digit, so the frontier is exactly the
set of reachable carries.

**Theorem 6.** A chain node covers every admissible carry by construction and a
local node is one membership test, so acceptance means every branch of the exact
search is a genuine dead end.

All proofs are written out in
[`notes/carry-ideal-multipliers.md`](notes/carry-ideal-multipliers.md).

## Worst-case bit complexity

- **Chain construction:** `K` levels, one division per level on `L`-bit
  integers, so `O(K * M(L))` bit operations.
- **Carry decision:** at most `prod_j (kappa_j + 1)` states, each one division
  and one membership test, so `O(prod_j (kappa_j + 1) * M(L))` bit operations;
  `O(K * M(L))` when every `kappa_j = 0`.
- **Composed multiplier:** `O(K * prod(kappa_j + 1))` nodes, each storing two
  indices below the input bounds, so `O(K * prod(kappa_j + 1) * L)` bits.
- **Certificate checking:** linear in the certificate size by recomputation.
- **Level construction:** one sorted scan plus, at each boundary, the gcd of
  the remainder, with a bounded split search, so `O(n^2 log C)` bit operations
  and linear in practice on structured families.
- **Terminal oracle storage:** an enumerated block of `B` units stores `2^B`
  sums, so `B` is a declared constant of the construction.

## Computational checks and limitations

Commands, all run inside the session worktree:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 -B research/sessions/20261129T160902Z-compositional-block-certificates/verify_compose.py
```

Results:

- Combinatorial suite: 277 tests, `OK`, 4 skipped because SciPy is absent,
  including 35 new tests for this session.
- Top-level suite: 13 tests, `OK`.
- Algebraic verifier: 105,840 exhaustive tiny signed BIP cases and 600 random
  instances passed.
- Session verifier: exit 0, reporting 1,286 terminal kinds with 28,312
  membership and 46,296 residue-class checks, 77,519 level structures with
  3,178,318 carry decisions, 47,022 certificates with maximum realised size
  equal to the product bound, 72 tamper rejections, 4,959 overlapping families
  with 104,869 decisions, and 99 witness reconstructions.
- Carry-ideal checks: 3,178,318 chain decisions and 1,024,933 verified
  multipliers, `size/bound <= 1` throughout.
- The separated `n = 64` instance: 53 levels, carry product 1, 53-node
  multiplier against a `2^64` dense normal form.

Defects found in my own work during the session, recorded because each was
caught only by the checks:

- The carry bound ignored accumulation and under-counted by 2 on the family
  `(1,[1,6]) (2,[1,6]) (4,[1])` at `sum = 20`, reporting false infeasibility.
  Corrected to the recursive bound of Theorem 2.
- The level builder searched prefixes longest-first, which was exponential and
  hung the verifier for over 20 minutes; shortest-first makes it linear.
- The rejection checker treated a legitimate non-divisible residual at a
  non-terminal level as an error.
- Several test families were fully reachable intervals, so their assertions
  passed vacuously; they were replaced with families having genuine holes.
- The candidate's select step initially scanned candidate by candidate; the
  session note records the carry-product bound as the honest cost, and the
  scan is only used to convert an interval query into the one-dimensional case.

Limitations. The checks are finite and falsify code and examples only; the
universal statements rest on the proofs. The candidate returns `unknown`
outside its class and above its declared budgets. The trusted evaluator,
verifier, reference solver, and verdict criteria were not modified: the diff
against the session base touches zero of those files. No agent or provider
process was launched; the session record carries no provider budget.

## Literature and provenance

No external citation is load-bearing. Tseitin projection, carry-save
decomposition, mixed-radix digits, and the complete-sequence criterion are
classical and are stated with their hypotheses in the note. Theorem 1 is proved
here by an explicit telescoping sum. The two prior branches are cited as the
comparison points for the size bound, and both of their reports are on their own
branches, unmodified.

## Review of concurrent branches

- `20261129T160446Z-constructive-f2-ideal-multipliers`: gatewise division by one
  Boolean generator, `O(6^n (s+1))` repeated construction, `coNP`-completeness of
  `CUBE-ZERO` over `F_2`, and a correct refutation of circuit-output idempotence
  as a zero test. Consistent with this repository's earlier findings.
- `20261129T164431Z-simultaneous-boolean-elimination`: simultaneous
  interpolation, `O((s+1)2^n)` gates, the `coNP` boundary for quotient-zero
  testing, and refutations of dense ANF tables and fixed-order cofactor DAGs as
  universal polynomial strategies. Also consistent.
- `20261129T152232Z-symbolic-bip-circuits-beyond-types`: concluded `restricted`.
- `20261129T162015Z-symbolic-ideal-multipliers` and
  `20261129T163911Z-boolean-ideal-multipliers`: session records only, with no
  research content: only `objective.md`, `progress.md`, and an unreported `report.md`.
  They are incomplete rather than wrong, and nothing is claimed from them.

Neither substantive branch is contradicted by this session. Both bound the
multiplier by a function of `n`; this session replaces that with a function of
the carry overlap, which is a different and smaller parameter when the
coefficient multiset has a divisibility chain.

## Remaining questions

- Bound `prod_j (kappa_j + 1)` structurally. It is the exact cost parameter, and
  characterising the instances where it is polynomial is the concrete remaining
  question.
- Compose with the bounded-distinct-value count: a level whose units have few
  distinct values has a polynomial local multiplier even when its sum is large,
  which would decouple the carry product from the block size.
- Replace the greedy level search with an exact search minimising
  `prod(kappa_j + 1)`; the objective is computable in polynomial time from a
  candidate structure.

## Integrate before trusting

Re-run the session verifier and the three suites, check Theorems 1 to 6 against
`PROTOCOL.md`, and compare the size bound against the two cited branches on
their own commits. Then record in `research/KNOWN-BARRIERS.md` that
Boolean-ideal multiplier size is bounded by the carry product rather than by
`2^n` when the coefficient multiset admits a divisibility chain, and that the
carry bound accumulates. Record in `research/OPEN-PROBLEMS.md` that the open
question is now the structure of `prod_j (kappa_j + 1)`. The candidate is
registered as `composed_block_certifier`; review `compose.py` and `ideal.py`
independently before integration. Nothing here should be merged into a base
branch without that review, and nothing here should be described as progress on
`P = NP`.
