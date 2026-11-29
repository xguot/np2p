# Final report: target-specific Boolean-ideal certificates

## Question and claim

Can simultaneous elimination, shared arithmetic circuits, gate auxiliaries,
and state-DAG certificates give a deterministic polynomial-time construction
and decision procedure for unrestricted BIP without expanding the full
Boolean cube?

**No unrestricted algorithm was obtained.** Two restricted results were
proved:

1. Definitional gate-variable unit-ideal certificates and input Boolean-ideal
   certificates simulate each other with polynomial arithmetic-circuit-size
   overhead.
2. A complete polynomial-size state DAG, explicit block digit lists, and
   supplied exact local range traces yield a shared target-specific
   infeasibility certificate in time polynomial in those objects.

The missing step is deterministically constructing complete graphs and local
range traces of polynomial size for arbitrary binary coefficients. The final
arithmetic-circuit identity also needs a deterministic checker or a
locally-checkable derivation; generic circuit identity testing gives a
randomized verifier, not the required deterministic one. Hence this work does
not establish `P=NP`.

## Classification

- **Proved:** `T` is zero on the Boolean cube iff it belongs to
  `<x_i^2+x_i>` over `F_2`; definitional gate auxiliaries p-simulate that
  certificate presentation in both directions with polynomial circuit-size
  overhead.
- **Proved, conditional on explicit data:** the complete state-DAG/Lagrange
  construction produces exact rational Boolean-ideal multipliers, provided
  each listed range set has a supplied exact local range trace and the graph
  covers every reachable state/digit pair exactly once.
- **Refuted:** the naïve `O(j)`-size sharing argument for the recurrence
  `R_(j+1)(Y)=R_j(Y)R_j(Y-w_j)`; standard arithmetic DAGs cannot reuse a
  parameterized subcircuit at two distinct inputs, and direct substitution
  doubles the circuit.
- **Empirically falsified by exact finite checking:** an unmerged symbolic
  prototype's state-trace verifier accepts duplicate transition keys even
  though its compiler double-counts them and emits an identity that fails
  exact expansion. This is a bug in that prototype only.
- **Unresolved:** polynomial deterministic construction and deterministic
  verification for all unrestricted BIP no-instances; unrestricted
  deterministic polynomial-time BIP decision.

## Correctness arguments

The proof of the gate-variable theorem and the conditional state-DAG theorem,
including all algebraic recurrences, is recorded in
[`target-specific-boolean-ideal-circuits.md`](../../algebraic/investigations/target-specific-boolean-ideal-circuits.md).
The key auxiliary-variable result is a two-way conversion, not a claim that
short certificates always exist: substituting the unique semantic wire values
converts an extended unit identity to `1=Q+h(T+1)`, while the local defect
identity `T^2+T in I_n` converts it back to `T in I_n`.

The state-DAG construction composes Lagrange digit indicators with shared
state indicators and maintains an ideal identity for each partial row error.
At every terminal state a violated equality row converts that state indicator
into a multiple of the row equation modulo the Boolean ideal. Summing terminal
indicators gives one. This proof relies on exact local range traces and
complete graph hypotheses; it does not construct them for arbitrary BIP.

## Worst-case bit complexity and verification boundary

Let `L` be complete input length. BIP's feasibility indicator has an
arithmetic-circuit representation over `F_2` of size `s=poly(L)`. Given an
input-ideal certificate, forward conversion to a gate-extension certificate
uses polynomially many gates; reverse conversion from an extended certificate
of size `C` uses `poly(n,s,C)` gates and no monomial expansion.

For the state-DAG theorem, let `N` include binary slack bits, `m` be the row
count, `E` the number of explicit graph edges, and `K_j` the listed digit
count at layer `j`. The shared construction uses `O(sum_j K_j^2)` gates for
Lagrange indicators and `O((E+V)*m*N)` multiplier-vector updates, plus the supplied
local trace circuits. State and digit coordinates have `O(L+log N)` bits;
interpolation denominators use `O(K_j*(L+log N))` bits. Thus circuit
construction on the supplied objects is deterministic polynomial-time when
their lengths and local trace lengths are polynomial. The graph, digit lists,
and traces themselves may be exponential or hard to find.

Checking a final general arithmetic-circuit identity is PIT. Randomized
Schwartz-Zippel verification over a sufficiently large extension field is
polynomial-time with a chosen error bound; no deterministic polynomial-time
identity test or complete local proof-trace generator is supplied here.
Therefore polynomial circuit size, deterministic circuit construction, and
deterministic certificate verification remain separate requirements.

## Exact adversarial check

Inspected the separate, unmerged worktree for
`research/session/20261129T162015Z-symbolic-ideal-multipliers`. For the
one-row equality `x=2`, one block `(variable 0, weight 1, column 1)`, initial
state `0`, transitions `(0,0,0)` twice and `(0,1,1)` once, and terminal
failure values `0` and `1`, the WIP trace verifier returned true. Its compiler
returned `g=[-1]`, `q=[0]`; exact expansion gives `-1*(x-2)=2-x`, which is not
the constant one (`x=0` is a counterexample). Removing the duplicate `(0,0,0)`
made both trace verification and exact expansion succeed. The verifier
overwrites duplicate keys in a dictionary, while the compiler iterates every
listed edge. No code in that worktree, the trusted evaluator, or the trusted
verifier was changed.

No full project test suites were run because this session changed no
executable project code. The exact adversarial expansion check above was run
as a one-off against the unmerged WIP prototype.

## Literature and provenance

No new external literature hypothesis is used. The BIP/coNP-completeness
scope and existing finite-range reference limits are inherited from the
project's candidate and verifier documentation. The algebraic equivalences
and conditional graph theorem are proved directly in the investigation note.
Previous direct simultaneous elimination constructs certificates with
`O((s+1)2^n)` gates; that restricted result is recorded in prior session
`20261129T164431Z-simultaneous-boolean-elimination` and is not improved here
for arbitrary instances.

## Remaining questions

1. Can a target-specific complete state representation and local range trace
   be found deterministically in polynomial bit complexity for arbitrary
   signed binary coefficients, without implicitly solving BIP?
2. Can a proof trace be generated compositionally with polynomial size and
   checked deterministically, while avoiding generic PIT?
3. Can simultaneous elimination be compressed by a representation more
   expressive than exact-sum prefix states, without hidden exponential
   parameter substitution or identity testing?

These remain open. The established work is a certificate-system comparison
and a conditional construction, not an unrestricted decision algorithm.
