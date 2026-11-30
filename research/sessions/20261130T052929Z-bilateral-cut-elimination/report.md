# Final report: bilateral cut-grouping and elimination for Subset Sum

Session `20261130T052929Z-bilateral-cut-elimination` on isolated branch `research/session/20261130T052929Z-bilateral-cut-elimination` (branched from `20261130T031933Z-blossom-carry-entangled`, commit `21ab382`; `main` untouched). All claim labels follow `research/PROTOCOL.md`. No proof of `P = NP` is established.

## Question and claim

Starting from the pruned-flow blowup family `(a_exp^(k), t_exp^(k))` (`subset-sum-lp-feasibility.md`, Proposition 3.2(2)), can an explicit deterministic Subset Sum algorithm that groups and eliminates variables using information from both sides of the cut:
1. collapse that family without enumerating its `C(k, k/2)`-wide middle layer,
2. preserve the exact YES/NO answer (with witness reconstruction) on arbitrary signed inputs `(a, t) in Z^n x Z` via a proved invariant, and
3. maintain a polynomial worst-case bound in binary input length `L` on total work and all intermediate states—or if not, what scalable counterexample refutes that bound?

Full proofs, algorithm specification, bit-complexity derivations, and counterexamples are in [`notes/bilateral-cut-elimination.md`](notes/bilateral-cut-elimination.md):
- **Middle-layer-free collapse (`Lemma 1.1`, `Theorem 2.2`, `Proposition 2.3`):** Although the sorted middle cut of `(a_exp^(k), t_exp^(k))` and its live-prime variant `(a_live^(k), t_exp^(k))` (`p_live < t_exp^(k)`) contains an explicit `C(k, k/2) x C(k, k/2)` identity submatrix, **Bilateral Cut-Grouping and Elimination (`BCGE`)** eliminates `p` in Round 1 via singleton external-GCD `g_{-p} = 2` and merges each cross-cut pair `(u_r, v_r)` via pair external-GCD `g_{-{r, k+r}} >= 2`, deciding YES and NO targets in `<= 4k + 2 = O(sqrt(L))` live state entries without entering Phase-5 frontier enumeration (and similarly collapsing Stage 4's `F_k`).
- **Universal invariant & engine bound (`Theorem 3.2`, `Theorem 4.1`):** Every rule of `BCGE` preserves the Partitioned-Sumset Window Invariant `P(S)` bi-implicationally on all `(a, t) in Z^n x Z`, and `BCGE-Reduce` (Phases 1–4) terminates in `O(n^5 L^2) subseteq O(L^7)` deterministic bit operations with `sum_r |S_r| <= 2n < 2L` entries and integer bit lengths `<= L + 2`.
- **Scalable refutation of polynomial total work (`Conjecture 4.2` — Refuted; `Theorem 4.3` — Proved):** On the shifted-binary dissociated family `D_k` (`w_i^(k) = 2^{2k-1} + 2^{i-1} - 1` for `1 <= i <= 2k`, `t_no^(k) = k * 2^{2k-1} + 1`, `k >= 4`, `L_k = Theta(k^2)`), `BCGE-Reduce` stalls completely at Round 1 (`m = 2k`) and Phase-5 bilateral frontier join materializes `|A_L|, |A_R| >= 2^k - 2k - 2 = 2^{Theta(sqrt(L_k))}` states across **every** balanced cut.

## Classification

- **Proved:** `Lemma 1.1` (middle-cut `C(k, k/2)` identity minor on `a_exp^(k)` and `a_live^(k)`); `Theorem 2.2` & `Proposition 2.3` (middle-layer-free collapse of `a_exp^(k)`, `a_live^(k)`, and `F_k` inside `BCGE-Reduce`); `Theorem 3.2` (universal soundness, completeness, and LIFO witness reconstruction of `BCGE` via `P(S)`); `Theorem 4.1` (`O(L^7)` bit-operation and `2n`-state bound for `BCGE-Reduce`); `Theorem 4.3` (scalable dissociated counterexample family `D_k` across all `k >= 4` and all balanced cuts); `Proposition 4.4` (universal `>= 2^{2k-2} - 1` band separation of `D_k^(2)` against any single affine shift `B in Z`).
- **Refuted:** `Conjecture 4.2` (both Version 4.2A claiming polynomial Phase-5 frontier size `|A_L| + |A_R| <= poly(L)` for exact `BCGE` on all inputs, and Version 4.2B claiming universal completeness of any polynomial-budget truncation `BCGE-Poly`).
- **Empirical:** Exhaustive all-modulus carry-entanglement verification of the two-band variant `D_k^(2)` on `k = 4, 5, 6`.
- **Unresolved:** Unrestricted deterministic polynomial-time Subset Sum / BIP (`P = NP`).

## Correctness argument or counterexample

- **Universal invariant `P(S)` (`Theorem 3.2`):** At every state `S = (G, [tau_min, tau_max], x_fixed, F)`, `(a, t)` is feasible iff `exists (v_0..v_{m-1}) in prod S_r` with `tau_min <= sum v_r <= tau_max`. Capacity-window bounds, baseline shifts, exact `ceil/floor` GCD scaling, greedy descending completeness-radius absorption (`s_B = max(0, tau_min_old - s_cur)`), external-GCD interval congruence `((tau_max - w) mod g_{-P}) <= tau_max - tau_min` when `g_{-P} > tau_max - tau_min`, linear-size sumset coalescing, non-carrying quotient-remainder equations, and sorted two-pointer frontier scanning are each proved bidirectional.
- **Scalable counterexample `D_k` (`Theorem 4.3`):** For `w_i^(k) = 2^{2k-1} + 2^{i-1} - 1` (`1 <= i <= 2k`, `k >= 4`), binary popcount rules out `t_no^(k) = k * 2^{2k-1} + 1` at all candidate cardinalities `c in {k-1, k, k+1}`, while `(-t_no^(k), +t_no^(k), 0, ..., 0)` solves `w^T z = t_no^(k)` over `Z`. All `2^{2k}` subset sums are distinct, `gcd_{u notin P} w_u^(k) = 1` for every `|P| <= k - 1`, and `sum_{i=1}^{2k} (w_i^(k) mod M) >= M` holds for every `2 <= M <= sum w_i^(k)`. Hence `BCGE-Reduce` leaves all `2k` binary groups untouched at Round 1, and every balanced cut `K_L | K_R` (`|K_L| = |K_R| = k`) retains all `2^k - 2k - 2` subsets of sizes `2 <= s <= k - 2` in both `A_L` and `A_R`.

## Worst-case bit complexity

- **`BCGE-Reduce` (Phases 1–4, `Theorem 4.1`):** At most `O(n^2 + L) = O(L^2)` rounds (since `M_tot < 2^L` is non-increasing across all rounds, bounding `g >= 2` divisions to `<= L + 1`), `sum_r |S_r| <= n + m <= 2n < 2L` live state entries, bit lengths `<= L + 2`, Cauchy pair-scan work `sum_{i<j} |S_i||S_j| <= 2n^2` per round, and `O(n^5 L^2) subseteq O(L^7)` total deterministic bit operations.
- **Full `BCGE` including Phase 5 (`Theorem 4.3`):** Worst-case `O(L^7 + 2^{n/2} n L)` bit operations and `O(2^{n/2})` frontier states; lower-bounded by `>= 2^k - 2k - 2 = 2^{Theta(sqrt(L_k))}` states on `D_k`.

## Computational checks and limitations

`verify_bilateral_cut_elimination.py` and `tests/test_bilateral_cut_elimination.py` (pure Python `int` arithmetic, zero floating point):
- Verifies the `C(k, k/2)` middle-cut identity minor (`k = 2..8`) and middle-layer-free `BCGE-Reduce` collapse on `a_exp^(k)` and `a_live^(k)` through `k = 20` (`C(20, 10) = 184,756` middle-layer states reduced to `<= 82` group entries, zero Phase-5 entry) and on Stage 4's `F_k` (`k = 2..6`).
- Verifies exact agreement with `BruteForceSolver`, `verify_feasible` witness checks, and step-by-step `P(S)` invariance across 411 structured and fixed-seed signed random instances (`196 YES, 215 NO`).
- Verifies `D_k` (`k = 4..9`, canonical frontier `511` at `k = 9`, plus all `C(2k, k)` balanced cuts exhaustively checked through `k = 6`) and `D_k^(2)` (`k = 4..6`), archiving `counterexamples/ce_dk_shifted_binary_scalable.json` and `counterexamples/ce_dk2_two_band_affine_resistant.json`.
- Trusted `evaluator.py`, `verifier.py`, and `solvers.py` were not modified.

## Literature and provenance

- R. M. Karp (1972), E. Horowitz and S. Sahni (1974), R. Schroeppel and A. Shamir (1981), P. Erdős (1956), and T. Bohman (1998).
- Builds directly on `20261130T010348Z-subset-sum-lp-feasibility`, `20261130T031933Z-blossom-carry-entangled`, `completeness-radius.md`, `stage4-constructive-synthesis.md`, and `stage5-order-decomposition-limits.md`.

## Remaining questions

1. Can a non-additive algebraic or lattice-basis representation compress simultaneously dissociated, carry-entangled, and locally coprime weight sets such as `D_k` and `D_k^(2)` below `2^{Omega(n)}` states without presupposing `CUBE-ZERO`?
2. Does extending `BCGE-Join` from 2-way Horowitz–Sahni splitting (`O(2^{n/2})` space) to 4-way Schroeppel–Shamir priority-queue joining (`O(2^{n/4})` space, `O(2^{n/2})` time) admit additional cross-quarter modular pruning on structured subclasses?
