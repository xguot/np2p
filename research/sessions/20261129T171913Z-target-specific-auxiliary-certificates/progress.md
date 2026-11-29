# Session log

- 2026-11-29T17:19:13+00:00: session created from `d6a6ad40086fc6d675483282425c338c1f344279` on `research/20261129-0125-overnight`.
- Read the required research registers, algebraic audit, and prior compact,
  simultaneous-elimination, symbolic-ideal, and block-certificate work. The
  simultaneous session gives an exact `O(s 2^n)` interpolator; the active
  symbolic branch supplies gate/state-DAG prototypes, but its report is
  unfinished and its code is unmerged.
- Initial hypothesis: replacing input bits by auxiliary gate/carry variables
  and sharing state-DAG subcircuits might yield polynomial target-specific
  refutations even where input-only multilinearization is large. The
  falsification test is whether a proof in the definitional gate extension
  converts back to an input Boolean-ideal identity with polynomial overhead.
- Proved the conversion in both directions for a Boolean-circuit predicate
  `T`: gate equations give a polynomial-size identity for `y_out+T`; an
  extended unit identity substitutes back to `1=Q+h(T+1)`, and multiplying
  by `T` plus the universal local identity `T^2+T in I_n` yields an explicit
  input-ideal certificate for `T`. Auxiliary gate variables therefore do
  not change polynomial circuit-size refutability, up to polynomial
  overhead.
- Audited the supplied state-DAG route: finite block digit sets and a complete
  polynomial-size transition/terminal graph admit a shared Lagrange-indicator
  certificate; its cost depends on the graph and digit-set sizes. An exact
  adversarial run on the active WIP prototype found a duplicate-edge bug:
  its trace checker accepted a duplicate transition for the BIP equality
  `x=2`, while the generated formal identity failed exact expansion. No code
  in that separate branch was changed.
- Re-ran a control with one copy of each transition on the same `x=2` input:
  trace check and exact expansion both accept. The duplicate case is therefore
  an isolated verifier/compiler mismatch, not a failing state-DAG identity.
- Falsified a proposed `O(j)` range-product circuit argument: the recurrence
  `R_(j+1)(Y)=R_j(Y)R_j(Y-w_j)` invokes one polynomial at two different inputs;
  ordinary arithmetic DAGs must clone the recursive circuit, yielding the
  direct exponential recurrence. This does not rule out other compression.
- Added a full proof of the gate-variable p-simulation theorem, a conditional
  shared state-DAG certificate theorem with explicit hypotheses and bit
  bounds, and the ternary superincreasing prefix-width counterexample to the
  current session's algebraic investigation note.
- Remaining: no deterministic polynomial construction of complete graphs or
  arbitrary-block range traces, no deterministic PIT-based verification of
  arbitrary final circuits, and no unrestricted polynomial-time BIP
  decision algorithm has been obtained.

- 2026-11-29T17:41:38+00:00: checkpoint: Proved polynomial-overhead equivalence between input Boolean-ideal certificates and definitional gate-extension unit certificates. Proved a conditional shared state-DAG construction from polynomial explicit range supersets, local range traces, and complete graphs; no unrestricted deterministic constructor or verifier. Exact check confirmed an unmerged WIP duplicate-edge soundness bug. Recorded failed shifted-range-product sharing argument and bit bounds; registers and final report updated.

- 2026-11-29T17:42:03+00:00: checkpoint: Proved polynomial-overhead equivalence between input Boolean-ideal certificates and definitional gate-extension unit certificates. Proved a conditional shared state-DAG construction from polynomial explicit range supersets, local range traces, and complete graphs; no unrestricted deterministic constructor or verifier. Exact check confirmed an unmerged WIP duplicate-edge soundness bug. Recorded failed shifted-range-product sharing argument and bit bounds; registers and final report updated.

- 2026-11-29T17:42:35+00:00: session concluded with outcome `restricted`
