# Session log

- 2026-11-29T16:39:11Z: session created from `f70b77d84d16df8951400c0865c11445b452f406` on `main`.
- Reviewed `main` research registers and unmerged Boolean-ideal session branches (`141710Z`, `152232Z`, `152900Z`, `155455Z`, `160446Z`).
- Implemented `research/combinatorial/code/iplp/ideal_circuits.py`: `F2Circuit` (hash-consed, lazy cones/multilinearity, shared-cache `substitute`), `ZCircuit`, gatewise `F_2` and `Z` idempotence compilers (`compile_f2_idempotence`, `compile_z_idempotence`), `project_f2_to_input_multipliers`, `cone_gated_eliminate_one`/`cone_gated_eliminate_all`, deterministic zero-PIT `IdealProofTrace` (with 16-bit-packed bounded `RING_REWRITE` and precomputed `LOCAL_ADDER_LEMMAS`), `BitSliceBuilder`, `CertifiedBitAlgebra`, `build_bip_predicate_circuit`, `find_exact_farkas_multipliers`, and `compile_farkas_ideal_certificate`.
- Fixed bugs exposed by smoke testing: `local_lemma` degree-4 constant terms, shift-carry boundary conditions (`k < r` sum lines and `carry_gids[r - 1]`) in `prove_const_mult_of_sum`, `diff_i == 0` alignment in Farkas literal cancellation, canonical flat-sum sorting matching `_eval_template_poly`, $O(s)$ DFS pruning in `compile_f2_idempotence`, and $O(K^2)$ chain reordering.
- Implemented `research/combinatorial/code/iplp/ideal_solvers.py`: `extract_equality_system`, `find_mod_q_equality_contradiction` (GF($p$) + bounded SNF), `compile_mod_q_equality_certificate` (with verified complement bridge `_compile_complement_bridge`), `compile_treewidth_bip` (greedy min-fill DP + compositional separator `IdealProofTrace`), and `TinyPrimeCarryIdeal` over $\mathbb{F}_p$ ($2(n+1) < p < 4(n+1)$).
- Registered `boolean_ideal_certifier` (`BooleanIdealCertifier`) in `research/combinatorial/code/iplp/candidates.py`.
- Added unit tests `research/combinatorial/tests/test_boolean_ideal_multipliers.py` and standalone verifier `verify_ideal_multipliers.py`.
- Executed reproducible experiment config `experiments/boolean-ideal.json` (`experiments/runs/boolean-ideal`): 53 instances, 212 candidate runs, `boolean_ideal_certifier` achieved `47 correct`, `6 unresolved` ($n=14$ hard cases), `0` wrong verdicts / `0` counterexamples.
- Recorded theorems, proofs, barriers, and limitations in `research/algebraic/investigations/compositional-boolean-ideal-multipliers.md` and updated the shared registers cleanly on the session branch.

- 2026-11-29T18:08:57+00:00: session concluded with outcome `restricted`
