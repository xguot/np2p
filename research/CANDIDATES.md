# Candidate algorithm index

The executable candidate interface and registry live in
`combinatorial/code/iplp/candidates.py`. List the current registry with:

```sh
python3 tools/np2p_research.py candidates
```

The trusted evaluator treats candidates as opaque objects. It checks results
against the independent verifier and exact reference path; candidate names do
not grant trusted status. Add algorithm implementations only to the candidate
side of the boundary and connect them through `CandidateAlgorithm`.

## Current research status

No registered candidate solves unrestricted BIP with a proved polynomial
worst-case bit bound.

- `brute_force` is an exact exponential baseline.
- `zero_point` and `lp_relax_round` are deliberately weak controls; the latter
  is heuristic.
- `joint_residue_certifier` and `residue_no_certifier` are sound,
  polynomial-time one-sided certificates, but incomplete.
- `dft_knapsack_solver` is exact on accepted instances and pseudo-polynomial.
- `superincreasing_greedy` is exact on a restricted structured class.
- `boolean_ideal_certifier` is exact on its guarded LP/Farkas, bounded-treewidth,
  explicit modular-equality, and carry-filter cases; it returns `unknown` outside
  those procedures. Its Boolean-ideal traces are candidate-side and do not
  change the trusted evaluator. The independent implementation audit is in
  [`boolean-ideal-baseline.md`](algebraic/investigations/boolean-ideal-baseline.md).
- `stage4_cced_certifier` extends `boolean_ideal_certifier` with the Stage 4
  Certified Compositional Elimination-DAG (CCED) compiler (XOR-merged shared
  state wires, monotonic `SAT`-clamping, opposing-row overlap window pruning,
  completeness-radius ordering, power-of-2 carry pruning), Certified
  Split-and-Reduce for affine-shifted equalities, and local `<=4`-variable
  symbolic `F_2` extraction + Gaussian elimination compiled into verified
  `IdealProofTrace` certificates. Strictly one-sided exact when answering
  `optimal` or `infeasible`, returning `unknown` outside declared state and
  treewidth budgets (`MAX_CCED_STATES=4096`, `MAX_TW=7`). See
  [`stage4-constructive-synthesis.md`](algebraic/investigations/stage4-constructive-synthesis.md).
- `stage5_non_order_certifier` prepends global non-order-based carry-free
  radix / mixed-base unpacking (power-of-2 bit-block & arbitrary integer radix)
  and exact `O(k^3)` Birkhoff/Hungarian primal-dual & Hall-violator compilation
  (plus unpacked LP/Farkas, unpacked Mod-`q`, and unpacked local `F_2`
  extraction) directly into verified `IdealProofTrace` certificates before the
  bounded Stage-4 fallback. Clears `J_k` (canonical, weighted, and infeasible
  Hall relatives across arbitrary bases `B > k`), `F_k`, and `H_r` in
  polynomial time; strictly one-sided exact, returning `unknown` outside
  declared budgets. Stalls on the non-bipartite matching / Edmonds blossom
  boundary inside `P` (`T_r` and weighted/odd-set-constrained `M_k`; see
  [`mk_filter.py`](algebraic/experiments/mk_filter.py)) and on carry-entangled
  / non-affine hard BIPs. See
  [`stage5-non-order-certified-reductions.md`](algebraic/investigations/stage5-non-order-certified-reductions.md)
  and [`stage6-blossom-gate.md`](algebraic/investigations/stage6-blossom-gate.md).
- `cg_closure_solver`, `gomory_cut_solver`, `triangle_lp_certifier`, and
  `triangle_transversal_solver` are bounded or restricted methods whose
  hypotheses and failure modes are recorded in the combinatorial and
  geometric notes.

This status list is an index. The cited proofs, conditions, counterexamples,
and evaluation receipts in the direction archives determine the claim scope.
Update this page when candidate families or their status change.

Do not register a Subset Sum candidate whose only instance-derived input is
a fixed finite set of modular residues or exact symmetric moments through
degree `k <= floor(log2 n)`: the audited collision witnesses in
`algebraic/investigations/moment-and-residue-barriers.md` refute these views
for every item count `n`. This exclusion also covers residue-adaptive moduli
(`algebraic/investigations/adaptive-moduli-barrier.md`), whereas raw-value-dependent
moduli, target-aware raw-value queries, and non-residue encodings lie outside
those restricted views.

That exclusion has a narrower reach than it first appears, and the boundary is
worth recording precisely. `residue_no_certifier` and `joint_residue_certifier`
use fixed primes (2..47 and 2..13), but both also compute a weight span from
the raw coefficients, `lo = sum(min(0,a_i))` and `hi = sum(max(0,a_i))`.
That aggregate is not a function of the residues and is not a symmetric
polynomial, so it lies outside both restricted views. The barriers therefore
do **not** prove those two candidates incomplete. What the barriers prove is
narrower and exact: a procedure whose input is *only* residues modulo a fixed
finite set, together with `n` and `t`, cannot decide, and the same holds if
bounded-degree symmetric moments are added up to degree `floor(log2 n)`.

A single raw aggregate escapes the *modular-only* collision — for
`(1,0,...)` versus `(1+L,0,...)` the spans are `(0,1)` and `(0,1+L)` — which
is why these barriers are statements about views, not about algorithms. It
does not escape the combined one: the scaled Prouhet–Thue–Morse pair in the
algebraic note has equal `s_1` on both sides for every `k >= 1`, and when all
entries are nonnegative the weight span is exactly `(0, s_1)`. Checked
numerically for `k=0..5` with moduli `{2,3,5,7}`: spans agree at every
`k >= 1`. So residues plus moments plus the weight span is still defeated for
every item count `n >= 2`. Only the degenerate `n=1, k=0` pair is separated
by the span, and that case is trivially decidable anyway.

Do not reason from these barriers as if they bounded what a raw-input
algorithm can do, in either direction.
