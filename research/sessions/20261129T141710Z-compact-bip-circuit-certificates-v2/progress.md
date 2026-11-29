# Session log

- 2026-11-29T14:17:10+00:00: session created from `d6a6ad40086fc6d675483282425c338c1f344279` on `research/20261129-0125-overnight`.
- Read the shared result, barrier, and open-problem registers before choosing the circuit direction; recorded the initial hypothesis and falsification test.

- Reviewed the algebraic certificate limits, affine-coset notes, the prior
  dense-inverse session `20261129T133305Z`, and the bounded-Delta and
  adaptive-moduli session reports. Initial hypothesis: the prior `2^n`
  monomial-support result does not rule out a small arithmetic circuit, and
  the symmetric family `(2,3,2,...,2), t=1` may permit a constructive full
  identity. Falsification test: generate the `h,q_i` DAG from exact
  interpolation/recurrences and expand it over `Q` to check the formal
  identity for adversarial small sizes; a mismatch would refute the proposed
  recurrence/compiler.
- Proved and documented the exact Boolean-quotient inverse criterion and
  exponential truth-table construction. Derived a full polynomial-size
  certificate for the symmetric family; both `h` and all Boolean-ideal
  multipliers are included. Exact circuit expansion passed for `m=1,...,7`.
- Reproduced an adversarial feasible instance for the Fermat h-only candidate:
  for `x+y=1`, `G=(x+y-1)^2`, `p=3`, the witness has
  `G^(p-1)-1=-1 mod p`. The small multiplier therefore does not by itself
  define a sound infeasibility certificate. The missing compact `q_i`
  construction remains unresolved.
- Ran the combinatorial suite (202 passed, 4 SciPy-dependent skips), top-level suite (14 passed), and separate algebraic verifier (105,840 exhaustive tiny cases plus 600 random cases). The exact circuit checker also passed after strengthening the Fermat counterexample to supplied prime p=11>B=9.
- Reviewed all seven other session branches, including the later residue-invisibility and summary-compression sessions; neither changes the algebraic certificate conclusions. Updated the report to state that the generic fixed-q construction is proved by the coefficient algorithm but the exact script implements only the symmetric example.
- Final exact checker passed for m=1,...,7; git diff --check and Markdown link-target checks passed. Remaining action: checkpoint and commit this branch, then mark the research session restricted.

- 2026-11-29T14:20:06+00:00: inherited checkpoint summarized earlier work. Its phrase that `1/f` was “the only compact description” was later identified as an overclaim and is retracted below; the inverse criterion proves answer-dependent validity of that division expression, not uniqueness of circuit descriptions.

- Final review: the fixed-column-type theorem is a proved restricted algorithm with full formal certificates, not evidence for unrestricted BIP. Generic circuit identity verification remains PIT; the fixed-q certificate can be checked by replaying its canonical exact construction. No trusted evaluator or reference component changed.

- 2026-11-29T15:14:28+00:00: checkpoint: Proved a constructive fixed-column-type BIP feasibility algorithm with exact circuit identities for an input-derived violation polynomial and a replayable input link. The bound is polynomial only for fixed q. The symmetric dense-inverse family has a full O(n^3)-gate identity; the Fermat h-only approach is refuted as a standalone certificate. Exact checks and required regression suites passed; all seven other session branches were reviewed. Unrestricted certificate size, deterministic verification, and construction remain open. Finish the session as restricted; do not merge.

- 2026-11-29T15:15:06+00:00: checkpoint: Proved a constructive fixed-column-type BIP feasibility algorithm with exact circuit identities for an input-derived violation polynomial and a replayable input link. The bound is polynomial only for fixed q. The symmetric dense-inverse family has a full O(n^3)-gate identity; the Fermat h-only approach is refuted as a standalone certificate. Exact checks and required regression suites passed; all seven other session branches were reviewed. Unrestricted certificate size, deterministic verification, and construction remain open. Finish the session as restricted; do not merge.

- 2026-11-29T15:15:18+00:00: session concluded with outcome `restricted`
