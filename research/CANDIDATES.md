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
for every item count `n`. This exclusion does not cover input-adaptive
moduli, target-aware raw-value queries, or other encodings.
