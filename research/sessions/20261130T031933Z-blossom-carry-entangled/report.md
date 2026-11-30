# Final report: blossom-style inequalities on carry-entangled Subset Sum

Session `20261130T031933Z-blossom-carry-entangled` on isolated branch `research/session/20261130T031933Z-blossom-carry-entangled` (branched from `20261130T010348Z-subset-sum-lp-feasibility`; `main` untouched). All claim labels follow `research/PROTOCOL.md`. No proof of `P = NP` is claimed.

## Question and claim

Continuing from `20261130T010348Z-subset-sum-lp-feasibility`, what global constraint did `L_{hybrid, 1}` miss on the carry-entangled counterexample `w = (2, 3, 4, 7), t = 8`, and can blossom-style inequalities recover exact rational LP feasibility in polynomial time on a precisely defined, growing class of carry-entangled Subset Sum instances?

Full derivations, algorithms, bit-length bounds, and counterexamples are in [`notes/blossom-carry-entangled.md`](notes/blossom-carry-entangled.md):

1. **Missed global constraint on `(2, 3, 4, 7), t = 8`:** Under the Cut-Polytope isomorphism `e_{*,i} = u_i`, `e_{i,j} = u_i + u_j - 2 y_{ij}` on `K_{q+1}`, `SA_1` enforces only the `4 C(q, 2)` apex-rooted triangle inequalities and omits the `4 C(q, 3)` unrooted `{0, 1/2}`-Chvátal–Gomory triangle blossom cuts (violated at `u_1+u_2+u_3-y_{12}-y_{13}-y_{23} = 11/10 > 1` and `y_{01}+y_{02}-y_{12}-u_0 = 1/10 > 0`) as well as pairwise capacity conflict zeroing (`w_1 + w_3 = 10 > 8`, `y_{13} = 1/5 > 0`).
2. **Proved exactness on the growing carry-entangled class `K_{EC-1}` (`Theorem 3.3`):** Augmenting `L_{hybrid, 1}` with unary/pairwise conflict fixing (B1), all `4 C(q, 3)` Cut-Polytope odd-cycle blossom cuts (B2, which generate all `2^{Theta(q log q)}` odd-cycle cuts of `CUT(K_{q+1})` by `Lemma 2.1`), global cardinality hypermetrics (B3), and bit-0 carry-parity blossom cuts (B4) produces `L_blossom(a, t)`. On the `O(L^3)`-bit recognizable sub-doubling parity-conflict carry-entangled class `K_{EC-1}` (`Definition 3.1`), `L_blossom(a, t)` is **universally sound and complete** (`(a,t) in SUBSET-SUM <=> L_blossom(a,t) != empty`), strictly outperforming `L_{hybrid, 1}` across the stationary infinite family `w^(k) = (2, 3, 4, 8, ..., 2^{k+1}, 2^{k+2}-1), t^(k) = 2^{k+2}` (`k >= 1`, `Lemma 3.2`).
3. **Refuted unrestricted carry-entangled extensions (`Proposition 4.1` & `Theorem 4.2`):** Dropping the odd-threshold condition `o_0 + o_1 > t'`, odd-cycle blossom cuts alone fail at `n = 4` on `w = (4, 5, 6, 7), t = 8` (`u = (1/2, 1/4, 1/2, 1/4)`), and full `L_blossom` fails at `n = 6` on the certified carry-entangled mod-4 contradiction `w = (3, 4, 7, 8, 11, 12), t = 17` (`u = (92/127, 363/508, 60/127, 45/127, 25/127, 155/508)`).

## Classification

- **Proved:** `Lemma 2.1` (chord decomposition of all `CUT(K_{q+1})` odd-cycle blossom cuts into `4 C(q+1, 3)` triangles); `Proposition 2.2` (`O(q^3)` Barahona–Mahjoub signed-2-lift separator); `Theorem 2.3` (3-cut refutation of `(2,3,4,7), t=8` and Quadratic Kernel Lemma `E[(c^T x - t')^2] = 0`); `Proposition 2.4` (completeness and `poly(L)` bounds of `L_blossom`); `Lemma 3.1` (`O(L^3)`-bit sub-doubling certificate for carry-entanglement across all `2 <= M <= max C`); `Lemma 3.2` (stationary closed-form failure of `L_{hybrid, 1}` on `w^(k), t^(k)` for all `k >= 1`); `Theorem 3.3` (exact two-way recovery of `L_blossom` on `K_{EC-1}`).
- **Refuted (explicit exact rational counterexamples):**
  - `Proposition 4.1`: exactness of `L_{hybrid, 1}` + all Cut-Polytope odd-cycle blossom cuts on sub-doubling carry-entangled instances, refuted at `n = 4` by `w = (4, 5, 6, 7), t = 8`.
  - `Theorem 4.2`: exactness of full `L_blossom(a, t)` on general sub-doubling carry-entangled instances, refuted at `n = 6` by `w = (3, 4, 7, 8, 11, 12), t = 17`.

## Correctness argument or counterexample

- **Exactness on `K_{EC-1}` (`Theorem 3.3`):** On `K_{EC-1}`, `o_0 + o_1 > t'` triggers (B1) to force `y_{ij} = 0` for all `{i, j} subseteq O`. When `t'` is even, bit-0 parity-blossom cut (B4) at `a_0 = 0` gives `sum_{j in O} u_j - 2 sum_{i<j in O} y_{ij} <= 0`, forcing `u_O = 0` and `t' <= sum(E) = 2 R_E`, so `t' in {0, 2, ..., 2 R_E} = sum(E)`. When `t'` is odd, (B4) gives `sum_{j in O} u_j >= 1`, so some `j* in O` has `u_{j*} > 0`; (B1) enforces `o_{j*} <= t'` and the `SA_1` equation for `{j*}` enforces `t' u_{j*} <= (o_{j*} + 2 R_E) u_{j*}`, giving `t' - o_{j*} in [0, 2 R_E]` even, hence in `sum(E)`.
- **Counterexample to full `L_blossom` (`Theorem 4.2`):** For `w = (3, 4, 7, 8, 11, 12), t = 17`, every weight is `0` or `3 (mod 4)` while `17 == 1 (mod 4)`, forcing all three odd items `{3, 7, 11}` (`3 + 7 + 11 = 21 > 17`). Because `3 + 7 = 10 <= 17` and `3 + 11 = 14 <= 17`, pairwise conflict fixing zeroes `y_{24}` but leaves `y_{02} = 55/127, y_{04} = 20/127` positive; the denominator-508 witness satisfies `3(u_0+u_2+u_4) - 2(y_{02}+y_{04}+y_{24}) = 381/127 = 3` tightly while hiding the 3-body `mod 4` carry overflow.

## Worst-case bit complexity

- **Recognition of `K_{EC-1}` (`Definition 3.1` & `Lemma 3.1`):** Deterministic `O(L^2 + n log n * L + q^2 L) = O(L^3)` bit operations.
- **Explicit construction of `L_blossom(a, t)` (`Proposition 2.4`):** `d = O(q^2 + q L) = O(L^2)` variables, `m = O(q^3 + q L) = O(L^3)` rows, sparse encoding `O(L^3 log L)` bits, dense `LPInstance` encoding `O(L^5)` bits, deterministic construction `O(L^5)` bit operations.
- **Odd-cycle blossom separation (`Proposition 2.2`):** `O(q^3)` exact rational operations (`O(q^3 B_q)` bit operations on `B_q`-bit query vectors) via `q + 1` Dijkstra runs on the `2(q + 1)`-vertex signed 2-lift graph.

## Computational checks and limitations

`verify_blossom_carry_entangled.py` and `tests/test_blossom_carry_entangled.py` (exact `int` and `Fraction` arithmetic, zero float):
- Verifies the Barahona–Mahjoub signed-2-lift separator (`dist = 4/5 < 1` on `(2,3,4,7), t=8`), minimal 3-cut refutation, and Quadratic Kernel Lemma.
- Verifies stationary `L_{hybrid, 1}` feasibility + `L_blossom` refutation (via both exact simplex and explicit Farkas dual certificates on full `L_blossom`) on `w^(k), t^(k)` for `k = 1..10`, and exact agreement of `L_blossom` with `BruteForceSolver` across 61 YES and NO instances in `K_{EC-1}` (46 YES, 15 NO, including signed inputs).
- Verifies and archives both exact rational counterexample witnesses (`counterexamples/ce_tier1_odd_cycle_4_5_6_7_t8.json` and `counterexamples/ce_tier2_full_blossom_3_4_7_8_11_12_t17.json`).
- Trusted `evaluator.py`, `verifier.py`, and `solvers.py` were not modified.

## Literature and provenance

- F. Barahona and A. R. Mahjoub (1986), M. W. Padberg (1989), and M. M. Deza and M. Laurent (1997) for Cut-Polytope / Boolean-quadric odd-cycle and `K_5` hypermetric facets and signed-2-lift separation.
- J. Edmonds (1965), M. W. Padberg and M. R. Rao (1982), and A. Caprara and M. Fischetti (1996) for odd-set blossom and `{0, 1/2}`-Chvátal–Gomory cuts.
- Builds directly on session `20261130T010348Z-subset-sum-lp-feasibility` (`subset-sum-lp-feasibility.md`) and `completeness-radius.md`.

## Remaining questions

1. Can higher-modulus carry-step cuts (e.g., bit-1 `mod 4` quadratic inequalities coupling `c_{j, 0}` with `u`) clear bounded-odd-multiplicity carry-entangled instances such as `w = (3, 4, 7, 8, 11, 12), t = 17` while remaining inside degree-2 `O(L^3)` LP size, or does a `mod 8` 4-body parity family restore the barrier at every fixed degree?
2. Does replacing the threshold condition `o_0 + o_1 > t'` in `K_{EC-1}` by a general claw-free or matching-representable pairwise conflict graph on `O` preserve exactness under Padberg–Rao odd-set separation?
