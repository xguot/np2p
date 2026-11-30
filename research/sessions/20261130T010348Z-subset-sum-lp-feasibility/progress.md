# Session log

- 2026-11-30T01:03:48+00:00: session created from `a60b9aeddec1a2d2d3fd3fbf4ff43b85446cd6c9` on `main`.
- Read `PROTOCOL.md`, `ESTABLISHED-RESULTS.md`, `KNOWN-BARRIERS.md`, `OPEN-PROBLEMS.md`, `CANDIDATES.md`, geometric note 16, `coset-dual-collapse.md`, `completeness-radius.md`, `boolean-ideal-baseline.md`, Stage 5/6 notes, and `00-program.md`.
- Proved separation between classical coordinate-projecting extended formulations (`M_k` requires `2^{Omega(k)}` facets by Rothvoss 2017) and target-dependent answer-only rational LP reductions (`O(1)` non-uniform size; uniform `poly(L)` equivalence to `P = NP`).
- Constructed Candidate A (`L_flow(a, t)`): sign-normalized, gcd-normalized, completeness-radius pruned residual network-flow LP. Proved universal two-way correctness (`Theorem 3.1`), `poly(L)` size when `|C| = O(log L)` or `sum(C) = poly(L)`, and explicit `>= C(k, k/2) = 2^{Theta(sqrt(L))}` live-state blowup on sorted gcd-1 family `a_exp^(k)` (`Proposition 3.2`).
- Constructed Candidate B (`L_{hybrid, r}(a, t)`): uniform `poly(L)` coupled LP combining completeness-radius preprocessing, pre-gcd and post-gcd carry-free radix unpacking, target-pinned full-adder `0/1`-hull LP (`Lemma 4.1`), and level-`r` Sherali–Adams pseudo-expectations.
- Caught and resolved two arithmetic interaction defects during exact verification: (1) on `J_k` with odd base `B > k` (`B = 3, 5`), every weight `B^i + B^{k+j}` is even (`gcd = 2`), and dividing by `2` maps `1 + B^k -> (B+1)/2 (mod B)`, creating carries across base-`B` digits unless `(g C, g t')` is also unpacked; (2) on sparse subgraphs `J_k_hall` in base `B = 5`, greedy mixed-radix with `M = 3 < 5` can satisfy `sum(w_j mod 3) < 3` at an intermediate step and merge two degree rows into a non-TU row unless uniform all-digit base-`M` carry-freeness is tested first. Both fixes restore exact `2k`-row TU unpacking across all even and odd bases `B > k`.
- Proved and computationally verified three explicit soundness counterexamples (`Theorem 4.3`):
  1. `a = (1, 3), t = 2` refutes `L_carry` alone at `u = (1/2, 1/2), c_0 = 1/2` (intersection of the two half-adder diagonals in `[0,1]^2`).
  2. `a = (2, 3, 4, 7), t = 8` (carry-entangled across all `2 <= M <= 7`, Bezout solution `(-1, 2, 1, 0)`, `R = 0`) refutes full coupled `L_{hybrid, 1}` at exact denominator-10 rationals `u = (2/5, 3/5, 3/10, 3/5)`.
  3. Generalized Tutte-barrier Subset Sum family `T_{1, 2r+2}` (`1` hub joined to apexes of `3` disjoint `K_{4r+5}` cliques) refutes full coupled `L_{hybrid, r}` (and SNF/Mod-`q` for all `q >= 2`) for every fixed `r >= 1` via closed-form moments `beta_m = prod_{u=0}^{m-1} 1/(2(d-u))` and `1 - sinh(1/2) > 2/5 > 0`.
- Formulated and proved Farkas equivalence (`Theorem 5.1`) isolating uniform polynomial-basis Positivstellensatz completeness (`Missing Lemma 5.2`) as the exact necessary and sufficient missing lemma.

- 2026-11-30T03:07:56+00:00: checkpoint: Proved L_flow two-way exactness + exponential blowup, L_{hybrid,r} completeness + poly(L) bounds + structured soundness, three explicit counterexamples ((1,3;2), (2,3,4,7;8), and T_{1,2r+2}), and Farkas Missing Lemma 5.2; all exact verifiers and test suites pass.

- 2026-11-30T03:07:56+00:00: session concluded with outcome `restricted`
