# Final report: target-dependent answer-preserving Subset Sum to LP feasibility reductions

Session `20261130T010348Z-subset-sum-lp-feasibility` on branch `research/session/20261130T010348Z-subset-sum-lp-feasibility`. All claims follow `research/PROTOCOL.md`. No proof of `P = NP` is claimed.

## Question and claim

Does arbitrary binary-encoded Subset Sum `(a, t) in Z^n x Z` (complete input bit length `L`) admit a uniform deterministic polynomial-time reduction to rational LP feasibility `F(M, r) = {z in Q_>=0^d : M z <= r}`, when `(M, r)` may depend arbitrarily on `t` and only needs to preserve the yes/no answer (`exists x in {0,1}^n : a^T x = t <=> F(M, r) != empty`)?

**No unrestricted polynomial-time reduction was obtained** (by Karp 1972 and Khachiyan 1979, such a reduction exists if and only if `P = NP`). Full derivations, bit-length bounds, counterexamples, and the exact missing lemma are recorded in [`notes/subset-sum-lp-feasibility.md`](notes/subset-sum-lp-feasibility.md). Specifically:

1. **Escape from classical extension complexity:** Allowing target dependence and dropping coordinate projection onto `conv{x in {0,1}^n : a^T x = t}` provably escapes all non-uniform slack-matrix / nonnegative-rank barriers (including Rothvoss's `2^{Omega(k)}` facet lower bound on the Subset Sum matching family `M_k`, which admits `O(1)`-bit non-uniform answer-only LPs and a uniform `poly(L)` reduction via radix unpacking plus Edmonds' blossom algorithm).
2. **Construction A (`L_flow(a, t)` — Pruned Residual Network-Flow LP):** Universally preserves **both** YES and NO for all `(a, t) in Z^n x Z`, with `poly(L)` construction time and encoding length whenever the completeness-radius stalled count satisfies `|C| = O(log L)` or `sum(C) = poly(L)`, **but** fails the polynomial size bound on an explicit sorted gcd-1 family `a_exp^(k)` forcing `>= C(k, k/2) = 2^{Theta(sqrt(L))}` live path vertices.
3. **Construction B (`L_{hybrid, r}(a, t)` — Coupled Carry-Hull + Unpacking + Level-`r` Sherali–Adams LP):** For every fixed `r >= 1`, guarantees deterministic `poly(L)` construction time, `poly(L)` total encoding length, universal **completeness** (YES => LP feasible), and **soundness** whenever `|C| <= r` or carry-free radix unpacking yields a totally unimodular matrix (`J_k` and `J_k_hall` across both even and odd bases `B > k`), **but** fails soundness on explicit counterexamples for `r = 1` and for every fixed `r >= 1`.
4. **Exact Missing Lemma (`Missing Lemma 5.2`):** By Farkas' Lemma, any syntactically sound polynomial-basis refutation template `(E(a,t), B(a,t), U(a,t), H(a,t))` dualizes directly to a `poly(L)`-size, universally complete rational LP `L_T(a, t)` whose soundness is **equivalent** to `-e_0 in colspace_Q(U) + cone_{Q_>=0}(H)` on every no-instance.

## Classification

- **Proved (classical / cited external endpoints):** `Lemma 1.1` (`Q` vs `R` LP feasibility, polynomial-bit BFS, and Farkas duality); `Theorem 1.2` (uniform equivalence to `P = NP` via Karp 1972 + Khachiyan 1979; separation from Rothvoss 2017 projection lower bound on `M_k`).
- **Proved:** `Lemma 2.1` (exact deterministic `O(L^2 + n log n * L)` sign, zero, range, gcd, and completeness-radius preprocessing); `Theorem 3.1` (universal two-way correctness of `L_flow(a, t)`); `Proposition 3.2(1)` (`poly(L)` flow bounds for `|C| = O(log L)` or `sum(C) = poly(L)`); `Lemma 4.1` (exact 8-vertex `0/1` hull of full adders `P_FA`, 4-vertex hull of half adders `P_HA`, and top-layer junta sufficiency); `Theorem 4.2` (universal completeness, `poly(L)` construction/encoding bounds, and structured soundness of `L_{hybrid, r}` on `|C| <= r` and unpacked TU systems including `J_k`/`J_k_hall` for all integer bases `B > k`); `Theorem 5.1` and `Corollary 5.3` (Farkas template equivalence, `NP = coNP` non-uniform boundary, and `P = NP` uniform equivalence).
- **Refuted (explicit counterexamples proved):**
  - `Proposition 3.2(2)`: polynomial encoding size of `L_flow(a, t)` on unrestricted Subset Sum, refuted by `a_exp^(k)` (`>= C(k, k/2)` live vertices at input bit length `Theta(k^2)`).
  - `Theorem 4.3(1)`: unrestricted soundness of target-pinned bit-sliced full-adder `0/1`-hull LP `L_carry(a, t)`, refuted at `n = 2` by `a = (1, 3), t = 2` (`u = (1/2, 1/2), c_0 = 1/2`).
  - `Theorem 4.3(2)`: unrestricted soundness of coupled `L_{hybrid, 1}(a, t)`, refuted at `n = 4` by carry-entangled `a = (2, 3, 4, 7), t = 8` (`u = (2/5, 3/5, 3/10, 3/5)`).
  - `Theorem 4.3(3)`: unrestricted soundness of coupled `L_{hybrid, r}(a, t)` for any fixed `r >= 1`, refuted by generalized Tutte-barrier Subset Sum `T_{1, 2r+2}` (`1` hub joined to apexes of `3` disjoint `K_{4r+5}` cliques; Tutte defect `2`, `Z`-feasible unpacked, LP-feasible via `1 - sinh(1/2) > 2/5 > 0`).
- **Unresolved:** `Missing Lemma 5.2` (existence of a deterministic `poly(L)`-time, `poly(L)`-bit syntactically sound polynomial-basis refutation template complete on all Subset Sum no-instances).

## Correctness argument or counterexample

- **Universal two-way correctness of `L_flow(a, t)` (`Theorem 3.1`):** Every witness `v in {0,1}^q` with `c^T v in [t' - R, t']` induces a surviving unit path flow `(0,0) -> ... -> snk`. Conversely, because `G` is a finite layered DAG, greedy positive-arc walking from `(0,0)` under rational flow conservation `B_G f = e_snk - e_{(0,0)}, f >= 0` cannot cycle or stall at any intermediate vertex and terminates at `snk`, recovering `v in {0,1}^q`.
- **Counterexamples to `L_carry` and `L_{hybrid, r}` (`Theorem 4.3`):**
  1. `a = (1, 3), t = 2`: Stage-1 Half-Adder 0 (`s_{1,0} = 0`) restricts `(u_1, c_{1,0})` to `conv{(0,0),(1,1)}` while Half-Adder 1 (`s_{1,1} = 1, c_{1,1} = 0`) restricts `(u_1, c_{1,0})` to `conv{(1,0),(0,1)}`; the diagonals are disjoint on `{0,1}^2` but intersect at `(1/2, 1/2)` in `Q^2`.
  2. `a = (2, 3, 4, 7), t = 8`: Binary sums are `{0,2,3,4,5,6,7,9,10,11,12,13,14,16}` (`8` absent), `gcd = 1` (`(-1,2,1,0)` solves over `Z`), `R = 0`, and `sum_i (a_i mod M) >= M` for every `2 <= M <= 7`. Yet `L_{hybrid, 1}` is feasible at `y_{(0,)} = 2/5, y_{(1,)} = 3/5, y_{(2,)} = 3/10, y_{(3,)} = 3/5`, `y_{(0,1)} = 2/5, y_{(0,2)} = 3/10, y_{(1,2)} = 1/5, y_{(1,3)} = 1/5, y_{(0,3)} = y_{(2,3)} = 0`.
  3. `T_{1, d}` (`d = 2r + 2`): Averaging over `t* in {0,1,2}` the product of true uniform matchings on `K_{2d}` (`t = t*`) and odd-clique moments `beta_m = prod_{u=0}^{m-1} 1/(2(d-u))` (`t != t*`) satisfies all degree equations and `mu_{K, J} >= beta_{|J|}(1 - sinh(1/2)) > (2/5) beta_{|J|} > 0` for `|K| <= r + 1 <= floor(d/2)`, while disjoint vertex bit-blocks carry zero inter-bit carries.

## Worst-case bit complexity

- **Preprocessing (`Lemma 2.1`):** `O(L^2 + n log n * L)` bit operations; output bit length `O(L)`.
- **`L_flow(a, t)` (`Proposition 3.2`):** With max layer width `W <= min(2^q, tau_max + 1)`, `|V| <= q W + 2`, `|E| <= (2q + 1) W`, sparse encoding `O(q W log(q W + 2))`, dense `LPInstance` encoding `O(q^2 W^2)`, and `O(L^2 + n log n * L + q W L)` construction bit ops; worst-case `W >= C(k, k/2) = 2^{Theta(sqrt(L))}` on `a_exp^(k)`.
- **`L_{hybrid, r}(a, t)` (`Theorem 4.2`, fixed `r >= 1`):** Variables `d = O(n^{r+1} + n L)`, rows `m = O(n^{r+1} + n^r L + n L)`, entry bit length `O(L)`, sparse encoding `O(L^{r+3})`, dense `LPInstance` encoding `O(L^{2r+5})`, deterministic construction `O(L^{2r+5})` bit operations.

## Computational checks and limitations

`verify_subset_sum_lp_feasibility.py` (exact `int` and `Fraction` arithmetic, zero floating point, checked against `BruteForceSolver` and `ExactSimplexSolver`) and `tests/test_subset_sum_lp_feasibility.py`:
- Exhaustive rational basis vertex enumeration confirming `ext(P_FA)` has only the 8 binary vertices and `ext(P_HA)` has only the 4 binary vertices (`Lemma 4.1(1)`).
- Exact agreement of `L_flow` with `BruteForceSolver` on 211 deterministic and seeded random signed/unsigned instances, plus exact live-width check on `a_exp^(k)` through `k = 8` (`width = 70 >= C(8,4) = 70`).
- Exact agreement of `L_{hybrid, 1}` on structured `|C| <= 1` instances, `J_2`/`J_2_hall` (`B = 3, 4`), and `J_3`/`J_3_hall` (`B = 4, 5`). During verification, `J_2` at `B = 3` and sparse `J_3_hall` at `B = 5` exposed two arithmetic subtleties: odd-base `J_k` has `gcd = 2` (dividing by `2` maps `1+B^k -> (B+1)/2 mod B`, creating carries), and greedy mixed-radix with `M = 3 < 5` can preempt `B = 5` at an intermediate step on sparse subgraphs and merge two degree rows into a non-TU row. Checking uniform all-digit base-`M` carry-freeness first on both `(C, t')` and `(g C, g t')` fixed both the theorem statement and implementation.
- Exact verification and JSON counterexample archiving (`counterexamples/*.json`) for `(1,3; 2)`, `(2,3,4,7; 8)`, and `T_{1, d}` (`(d=2, r=1)` full materialized `LPInstance`; `(d=4, r=1)` and `(d=6, r=2)` clique/SNF/junta verification), plus `Theorem 5.1` primal-dual Farkas complementarity checks.
- Trusted `evaluator.py`, `verifier.py`, and `solvers.py` were not modified. Finite checks validate examples and bug-check proofs; universal claims rest on the analytic proofs in `notes/subset-sum-lp-feasibility.md`.

## Literature and provenance

- R. M. Karp (1972) for `NP`-completeness of binary-encoded Subset Sum; L. G. Khachiyan (1979) for deterministic polynomial-time rational LP feasibility; D. Dobkin, R. J. Lipton, and S. Reiss (1979) for `P`-completeness of LP feasibility.
- M. Yannakakis (1991), S. Pokutta and M. Van Vyve (2013), S. Fiorini et al. (2015), and T. Rothvoss (2017) for extended-formulation lower bounds contrasted in `Theorem 1.2`.
- H. D. Sherali and W. P. Adams (1990), A. J. Hoffman and J. B. Kruskal (1956), J. Edmonds (1965), and C. Mathieu and A. Sinclair (2009) (note: our `Theorem 4.3(3)` proves the needed `sinh(1/2) < 3/5 < 1` bound directly from scratch without invoking external theorems).
- Repository antecedents cited: `geometric/notes/16-log-delta-and-the-unrestricted-objective.md`, `algebraic/investigations/completeness-radius.md`, `coset-dual-collapse.md`, `certificate-limits.md`, `stage5-non-order-certified-reductions.md`, and `stage6-blossom-gate.md`.

## Remaining questions

1. Does any tractable structural subclass strictly beyond `|C| <= r` and carry-free unpacked TU/matching systems (for example, carry-free unpacked non-bipartite matching via odd-set blossom templates, or bounded-carry-rank adders) admit a direct polynomial-size Positivstellensatz template `T(a, t)` without running Edmonds' algorithm in preprocessing?
2. Can `Missing Lemma 5.2` be refuted unconditionally for broader restricted template families (e.g., arbitrary polynomial-size subsets of degree-`O(log n)` monomials over the ripple-carry Tseitin wires)?
