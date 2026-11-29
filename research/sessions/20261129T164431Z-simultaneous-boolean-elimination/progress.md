# Session log

- 2026-11-29T16:44:31+00:00: session created from `d6a6ad40086fc6d675483282425c338c1f344279` on `research/20261129-0125-overnight`.
- Read `PROTOCOL.md`, the established-result/barrier/open-problem/candidate
  registers, the algebraic audit and theory archive, and the relevant reports
  from the compact-certificate, symbolic-circuit, and Boolean-ideal sessions.
  The latest concluded sequential Boolean-ideal session proves an
  `O(6^n(s+1))` quotient/remainder construction and leaves Boolean-cube
  zero-testing as the residual decision problem. The active block-certificate
  and symbolic-multiplier worktrees are separate and unmerged; their code was
  reviewed as work in progress, not treated as an established result.
- Initial candidate: simultaneous Shannon interpolation plus shared cofactors
  might turn the sequential exponential recurrence into a polynomial-size
  normalizer. Falsification probes: dense ANF coefficients of the O(n)-gate OR
  circuit, and the O(n)-gate inner-product circuit with exponentially many
  distinct cofactors after its x-prefix. These separate coefficient tables,
  cofactor DAGs, and ordinary arithmetic circuits.
- New exact construction derived: for every F2 circuit C, construct its
  multilinear interpolation R and explicit Q_i with
  `C = R + sum_i Q_i(x_i^2+x_i)`. A telescoping path through restrictions,
  followed by summing away all earlier assignment indicators, uses only
  `2^(n+1)-2` quotient subcircuits. The resulting deterministic upper bound is
  `O((s+1)2^n)` gates, with a local exact division trace. This improves the
  generic explicit bound from the prior sequential compiler but is still
  exponential in n.
- Proved the global identity: interpolate `R` over all cube points, telescope
  each `C(x)+C(a)` along a coordinate path, divide each adjacent restriction
  difference by `x_i+a_i`, and sum out the earlier assignment indicators.
  This leaves exactly `2^(n+1)-2` quotient subcircuits and gives the
  `O((s+1)2^n)` gate bound plus the explicit gate-index bit bound.
- Audited the shared-representation candidates: quotient circuits and an
  `ML_n` macro are compact descriptions but do not provide zero testing;
  coefficient arrays and fixed-order cofactor DAGs have explicit exponential
  examples. Formal PIT, quotient-zero testing, local-trace verification, and
  construction have separate costs.
- Updated the algebraic investigation and the established-result,
  known-barrier, open-problem, and audit indexes. No executable code, trusted
  component, or candidate registry changed. `git diff --check` and the local
  Markdown-link check pass; no code tests were run because no executable or
  candidate changed. The final report records the exact proof, adversarial
  families, complexity distinctions, and unresolved unrestricted objective.

- 2026-11-29T17:07:05+00:00: checkpoint: Proved simultaneous Shannon interpolation with exact shared-remainder division traces; O((s+1)2^n) gates and explicit exponential bit bound. Audited quotient macros, cofactor DAGs, ANF coefficient tables, and separated formal PIT from coNP-complete Boolean-quotient zero testing. Whitespace/link checks pass; no executable code changed.

- 2026-11-29T17:07:10+00:00: session concluded with outcome `restricted`
