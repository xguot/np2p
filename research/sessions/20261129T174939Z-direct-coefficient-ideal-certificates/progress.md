# Session log

- 2026-11-29T17:49:39+00:00: session created from `d6a6ad40086fc6d675483282425c338c1f344279` on `research/20261129-0125-overnight`.
- Read the required protocol, result/barrier/open-problem/candidate registers,
  and algebraic audit. Reviewed the simultaneous interpolation session
  (`O((s+1)2^n)` exact multipliers), the prior one-variable compiler
  (`O(6^n(s+1))`), block/range restrictions, the gate-auxiliary p-simulation
  result, and the active symbolic compiler's linear-bit/range interfaces.
  No active-branch WIP is treated as an established result.
- Initial candidate: bit-sliced binary carries have only `O(n)` values per
  row, so a polynomial transfer matrix might construct a coefficient-specific
  feasibility circuit without a supplied state graph. Falsification test:
  check whether carry-only paths preserve each original item bit across all
  bit positions; the smallest test is `3x=1` with `x` reused in both bits.
- Secondary candidate: use a symbolic generating-function/cyclotomic
  evaluation to turn a compact subset-sum product directly into ideal
  multipliers. Falsification test: account for exact coefficient extraction,
  root-of-unity count, and the full bit length of positional encodings.
- Direct baseline under investigation: construct the exact partial-sum DAG
  from the input columns, then compile its no-terminal-state proof without
  accepting any supplied graph. The target is a deterministic total
  constructor; test its worst-case state count on a binary-encoded
  superincreasing infeasible equality.
- Proved a coefficient-specific `O(K*n^3)`-gate carry-transfer circuit for
  positive Subset Sum. The carry-only support DP is unsound (`3x=1` allows
  inconsistent per-bit choices); symbolic popcount indicators repair
  correctness, but cube-zero testing of this circuit family is coNP-complete.
- Proved an exact direct generator: construct bounded binary slack, enumerate
  and merge all reachable equality partial sums from the raw columns, and
  propagate state indicators plus row-error ideal multipliers. It returns a
  feasible assignment or a rational unit-ideal refutation with a deterministic
  local derivation. The gate/bit bound is `O(2^N*poly(L))`, `N=poly(L)`.
- Proved the explicit-state construction is superpolynomial on the ternary
  two-row equality family: `2^{Omega(sqrt(L))}` distinct states occur before
  slack bits. This is a lower bound for that graph representation only.
- Falsified the fraction-field reciprocal as a no-certificate: `1/(x-1)` is a
  one-division-gate inverse even for the feasible equation `x=1`; verifying
  that the denominator is nonzero on the Boolean cube is the original problem.
- The root-of-unity and positional filters for the subset-sum generating
  circuit retain exponential evaluation count or exponential numeric
  bitlength. No deterministic polynomial-time multiplier constructor or
  unrestricted BIP decision procedure was obtained.

- 2026-11-29T18:16:24+00:00: checkpoint: Proved a coefficient-built O(K n^3) carry-transfer circuit for subset-sum feasibility; cube-zero remains coNP-complete. Built direct Boolean-ideal refutations from exact partial-sum graphs after binary slack, with local derivations and O(2^N poly(L)) cost; ternary instances force 2^Omega(sqrt(L)) graph states. Refuted carry-only per-bit choices, fraction-field inverse, and naive Fourier/positional extraction as polynomial certificate mechanisms. Unrestricted polynomial construction and BIP decision remain unresolved.

- 2026-11-29T18:16:37+00:00: checkpoint: Proved a coefficient-built O(K n^3) carry-transfer circuit for subset-sum feasibility; cube-zero remains coNP-complete. Built direct Boolean-ideal refutations from exact partial-sum graphs after binary slack, with local derivations and O(2^N poly(L)) cost; ternary instances force 2^Omega(sqrt(L)) graph states. Refuted carry-only per-bit choices, fraction-field inverse, and naive Fourier/positional extraction as polynomial certificate mechanisms. Unrestricted polynomial construction and BIP decision remain unresolved.

- 2026-11-29T18:16:52+00:00: session concluded with outcome `restricted`
