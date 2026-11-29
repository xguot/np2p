# Final report — Stage 5: Non-Order-Based Certified Reductions into `IdealProofTrace`

## Question and claim

**Research question:** Given the Stage 5 order-decomposition barrier (no order-based prefix-summarizing mechanism can decide even all of `P`, separated by the permutation-matrix BIP family `J_k`) and the Stage 4 theorem that `IdealProofTrace` over `F_2` already p-simulates Extended Frege, can a **non-order-based certified reduction** compile directly into verified `IdealProofTrace` over `F_2`, clear `J_k` (canonical, weighted, Hall-infeasible, and non-power-of-2 bases) in deterministic polynomial time, and expose the next concrete mathematical barrier?

**Summary of established claims:**
1. **Non-order carry-free radix unpacking into `IdealProofTrace` (proved):** Any single equality row `sum_i a_i x_i = b` admitting carry-free power-of-2 bit blocks (`sum_i w_{i,d} < 2^{w_d}` per block `d = 0..D-1`) or carry-free arbitrary integer radices `M >= 2` (`sum_i (w_i mod M) < M`) unpacks globally — with zero variable ordering and zero state-DAG enumeration — into `D` equivalent block equalities inside a single deterministically verifiable `IdealProofTrace` over `F_2`. Combined with global unpacked Farkas multipliers (including Hall violators `(S, N(S))` and Hungarian dual potentials `(u, v)`), infeasible and optimality-refutation instances compile into polynomial-size verified `IdealProofTrace` certificates.
2. **Polynomial-time clearance of `J_k` (proved):** The Stage 5 compiler (`stage5_non_order_certifier`) clears the entire `J_k` family — canonical (`c = 0`), arbitrary integer-weighted (`c != 0`), infeasible Hall-violator relatives (`J_k_hall`), and arbitrary non-power-of-2 bases `B > k` (prime, composite, or large) — in deterministic polynomial time (`O(k^3)` optimization/refutation; `poly(k, log B, log ||c||_inf)` verified `IdealProofTrace` compilation). Thus the polynomial-time domain of `stage5_non_order_certifier` strictly exceeds every order-based prefix-summarizing mechanism.
3. **Exact polynomial-time domain and worst-case bit complexity (proved):** The new compiler's exact polynomial-time domain is the union of:
   - instances whose carry-free radix-unpacked constraint system is decidable by exact bipartite assignment / Hall violator / Hungarian duality (`O(n_unp^3)`), unpacked exact LP/Farkas integrality or infeasibility, unpacked Mod-`q`/SNF, or unpacked local `<= 5`-var `F_2` Gaussian elimination; and
   - the Stage 4 polynomial-time domain (`F_k` via 1-step Certified Split-and-Reduce, `H_r` via global `F_2` Gaussian elimination, LP-integral/Farkas, Mod-`q`/SNF, bounded treewidth).
   No claim of `P = NP` or universal polynomial-time compilation is made.
4. **Next concrete separating family inside `P` (`T_r`, proved unconditionally against Stage 5):** The non-bipartite Tutte-barrier perfect-matching family `T_r` (`r` hubs fully joined to apices of `r + 2` disjoint triangles; `|V| = 4r + 6`, `|E| = (r+3)(r+2)`) is in `P` (Edmonds 1965), infeasible (Tutte defect 2), yet remains LP-feasible, Mod-`q`/SNF-blind (admitting an explicit integer `Z`-solution), non-bipartite, and GF(2)-blind **even after exact radix unpacking**. Beyond `P`, carry-entangled Subset Sum (`sum_i (w_i mod M) >= M` for all `M >= 2`) and high-treewidth non-affine 3-SAT block universal compilation.

## Classification

- **Theorem 1 (Non-order carry-free power-of-2 and general-radix unpacking into `IdealProofTrace`):** **proved** (in `research/algebraic/investigations/stage5-non-order-certified-reductions.md`, implemented in `research/combinatorial/code/iplp/stage5_non_order.py`).
- **Theorem 2 (`stage5_non_order_certifier` clears `J_k`, weighted `J_k`, `J_k_hall`, and non-pow2 bases `B > k` in polynomial time):** **proved** (worst-case bit complexity proved; finite verification through `k = 12` and verified `IdealProofTrace` on `J_3_weighted`, `J_4_weighted`, `J_3_hall`, `J_4_hall`, `J_5_hall`, plus base-3 peeling traces).
- **Theorem 3 (Exact polynomial-time domain and bit complexity of Stage 5 compiler):** **proved**.
- **Theorem 4 (`T_r` separates Edmonds matching in `P` from Stage 5 non-order unpacking + LP/Farkas + Mod-`q`/SNF + GF(2)):** **proved** (explicit fractional LP witness and explicit integral `Z`-solution witness; verified computationally on `T_1..T_3`).
- **Unrestricted BIP (`P = NP`) / universal polynomial-time `IdealProofTrace` compilation:** **unresolved** (no universal polynomial-time algorithm is established).

## Correctness argument or counterexample

Full proofs of Theorems 1–4 are in [stage5-non-order-certified-reductions.md](../../../algebraic/investigations/stage5-non-order-certified-reductions.md). Key proof structure:

- **Soundness of power-of-2 unpacking (`compile_pow2_unpack_farkas_certificate`):**
  1. From the opposing equality rows `r1, r2`, complementary literal cancellation (`x + (1 - x) = 1`) proves `s1 + s2 == 0` under `T_wire`, and backward `iszero_step` induction proves `s1 == 0`, hence `T_wire * (P1 == orig_rhs)`.
  2. Each variable term `w_i * lit_i` splits into bitwise-disjoint shifted block terms `shift_left(w_{i,d} * lit_i, s_d)` with zero carries (`_prove_disjoint_add_eq`).
  3. Regrouping by block `d`, `_prove_chain_exact_sum_bound_zero` proves all bits `>= w_d` of `L_d = sum_i w_{i,d} * lit_i` vanish unconditionally (via exact complementary-sum identity `L_d + (bar_L_d + slack_d) == 2^{w_d} - 1`), and `_prove_shift_commutes_with_chain` proves `sum_i shift_left(u_{i,d}, s_d) == shift_left(L_d, s_d)`.
  4. Summing `shift_left(L_d, s_d)` across disjoint bit intervals `[s_d, s_d + w_d)` produces zero inter-block carries, extracting exact per-block bit identities `T_wire * (L_d == t_d)` for every block `d = 0..D-1`.
  5. Direct single-block infeasibility (`t_d > sum_i w_{i,d}`), total variable cancellation (`u_vecs_only == []`, `min_tot > farkas_rhs_tot`), and general unpacked Farkas combinations (`U + gap == 0` via `prove_iszero_product`) all derive `T_wire` in `I_ext`, verified deterministically by `IdealProofTrace.verify()`.
- **Soundness of general-radix peeling (`compile_general_radix_peel_step`):** For any integer `M >= 2` with `sum_i r_i < M` (`w_i = M q_i + r_i`, `t = M Q + R`), four Farkas traces + four complement bridges compile `T_orig <-> T_unpacked` inside `IdealProofTrace` (`Q_sum <= Q`, `-Q_sum <= -Q`, `R_sum <= R`, `-R_sum <= -R`).
- **Soundness of `T_r` separation:** On `T_r` (`r` hubs, `r + 2` disjoint triangles `(a_t, b_t, c_t)`):
  - **Infeasibility:** deleting the `r` hubs leaves `r + 2` odd components (Tutte defect 2).
  - **Unpacked LP feasibility:** `x(hub_u, a_t) = 1/(r+2)`, `x(a_t, b_t) = x(a_t, c_t) = 1/(r+2)`, `x(b_t, c_t) = (r+1)/(r+2)` satisfies every degree-1 equality strictly inside `(0, 1)`.
  - **Unpacked Mod-`q`/SNF blindness:** pairing `hub_0..hub_{r-2}` to `a_0..a_{r-2}` (`x=1`) and setting `x(hub_{r-1}, a_{r-1}) = x(hub_{r-1}, a_r) = +1`, `x(hub_{r-1}, a_{r+1}) = -1` (with `x(b_t, c_t) = 1` on matched triangles, `x(a_{r+1}, b_{r+1}) = x(a_{r+1}, c_{r+1}) = +1, x(b_{r+1}, c_{r+1}) = 0` on the `-1` triangle) gives an exact integral solution `x in Z^{|E|}` to `M x = 1`, defeating every modulus `q >= 2` and GF(2).

## Worst-case bit complexity

Let `n` be the number of variables, `m` the number of rows, `L_max = max(1, ||A||_inf, ||b||_inf).bit_length()`, `D <= L_max` the number of unpacked blocks, and `W_F` the bit width of the unpacked Farkas combination (`W_F = O(max(L_max, log ||lam||_inf + log ||c||_inf) + n)`):

- **Non-order radix detection (`detect_pow2_radix_blocks`):** `O(n * L_max)` bit operations.
- **General-radix detection (`detect_general_radix_unpack`):** `O(n^2 * L_max^2)` bit operations (gcd/modulus scoring across `<= L_max` peeling steps).
- **Bipartite recognition + Hall violator / exact integer Hungarian algorithm:** `O(k^3)` arithmetic operations (`O(k^3 * (log k + log ||c||_inf))` bit operations) on `k x k` assignment instances (`n = k^2` variables, `L = Theta(k^3 log k)` input bits for `J_k`).
- **Verified `IdealProofTrace` compilation (power-of-2 unpacking + Farkas):**
  - Gate count: `O(n * D * W_orig + (n + D) * W_F^2)` = `poly(n, m, L_max, log ||lam||_inf)`.
  - Trace line count & deterministic linear-time verification (`IdealProofTrace.verify()`): `O(n * D * W_orig + (n + D) * W_F^2)` = `poly(L)`.
  - On `J_k` (`n = k^2`, `D = 2k`, `W_orig = O(k log k)`): total bit complexity for exact solving + verified optimality/Hall `IdealProofTrace` is `O(k^5 * (log k + log ||c||_inf)^2)` = `poly(L)`.
- **Verified general-radix peeling (`M >= 2`):** `O(D)` sequential peeling layers, each compiling 4 Farkas traces + 4 complement bridges of size `poly(n, L_max)`.

## Computational checks and limitations

All checks were executed in worktree `/Users/xguo/Projects/np2p/.worktrees/20261129T215136Z-stage5-non-order-certified-reductions` with trusted `evaluator.py`, `verifier.py`, and `solvers.py` strictly untouched (`git diff main` empty on all three files):

1. **Stage 5 standalone verification harness (`python3 -B research/sessions/20261129T215136Z-stage5-non-order-certified-reductions/verify_stage5_non_order.py`):** **PASSED**
   - Weighted `J_k` (`k = 3..12`, up to `n = 144`): exact optimal cleared in `0.4ms..8.4ms`; `J_3_weighted` optimality `IdealProofTrace` verified (`299,358` gates, `1,556,028` lines, `16.13s`); `J_4_weighted` optimality trace also verified in smoke test (`2,898,051` gates, `6,759,974` lines, `79.7s`).
   - Infeasible Hall-violator `J_k_hall` (`k = 3..12`, up to `n = 122`): exact infeasibility cleared in `0.8ms..6.3ms`; verified `IdealProofTrace` on `J_3_hall` (`20,825` gates, `205,730` lines, `2.20s`), `J_4_hall` (`130,353` gates, `1,012,074` lines, `10.16s`), and `J_5_hall` (`761,785` gates, `3,360,791` lines, `36.37s`). Tampered `J_3_hall` trace rejected (`verify() == False`).
   - Non-power-of-2 bases `(k, B) = (4, 5), (6, 7), (8, 9), (10, 11), (6, 101)`: both optimal & Hall-infeasible cleared; exact base-3 general-radix peeling `IdealProofTrace` verified on `1*x0 + 3*x1 + 9*x2 = t` for `t = 2` (`31,761` gates, `146,359` lines) and `t = 5` (`44,224` gates, `233,784` lines).
   - Tutte-barrier family `T_1, T_2, T_3` (`|V| = 10, 14, 18`): confirmed infeasible, unpacked LP-feasible, explicit integral `Z`-solution verified (SNF/Mod-`q` blind), `solve_via_non_order_unpacking(packed) == None`.
   - `stage5_non_order_certifier` on trusted evaluator fuzzing (`61` instances across `random`, `planted`, `3sat`, `pigeonhole`, `odd_cycle`, `subset_sum_equality`, `superincreasing`, `triangles`, `modular_twin`, `F_3`, `H_2`, `J_3`, `J_3_hall`): **`61/61` correct, `0` wrong verdicts**.
2. **Reproducible 53-instance JSON experiment (`experiments/stage5-non-order.json`, `config_sha256 = 7cfb8dbfdac01a66c816b3c253cb0fe3f6070c8957e6cf1e679eda4cda6d384b`, `experiments/runs/stage5-non-order/summary.json`):**
   - `stage5_non_order_certifier`: **53/53 correct** (`0` wrong, `0` errors, `0` unresolved)
   - `stage4_cced_certifier`: **53/53 correct**
   - `boolean_ideal_certifier`: 47 correct, 6 unresolved
   - `cg_closure_solver`: 25 correct, 28 unresolved
   - `gomory_cut_solver`: 52 correct, 1 unresolved
   - `0` counterexamples across `265` runs.
3. **Regression test suites:**
   - Combinatorial suite (`PYTHONPATH=research/combinatorial/code python3 -m unittest discover -s research/combinatorial/tests -v`): **Ran 224 tests in 362.677s — OK (skipped=4; SciPy optional)** (includes 6 new Stage 5 tests in `test_stage5_non_order.py` covering `J_k`, `J_k_hall`, non-pow2 bases, `T_1` barrier, evaluator fuzzing, and empty-block/over-capacity/total-cancellation trace edge cases).
   - Top-level suite (`python3 -m unittest discover -s tests -v`): **Ran 15 tests in 2.821s — OK**.
   - Algebraic verifier (`python3 -B research/algebraic/experiments/verify_bip_algebra.py`): **PASSED** (`105,840` exhaustive + `600` random).
   - Stage 5 order-decomposition verifier (`python3 -B research/sessions/20261129T211227Z-stage5-order-decomposition-limits/verify_stage5.py`): **PASSED** (`all finite checks passed`).

**Implementation bounds & caveats:**
- In `Stage5NonOrderCertifier`, explicit `IdealProofTrace` construction is capped by default at `MAX_UNPACK_TRACE_N = 18`, `MAX_UNPACK_TRACE_BLOCKS = 10` for interactive latency (the trace size is polynomial, `O(k^5 log^2 k)` on `J_k`, but Python gate-by-gate construction takes ~80s at `k = 4` / `n = 16`). Above the cap, `stage5_non_order_certifier` still computes and verifies the exact primal assignment / Hall violator / Hungarian dual witness in milliseconds.
- Finite computational tests can falsify code and verify specific instances; they do not prove universal correctness or polynomial worst-case complexity (those rest on the proofs in the monograph).

## Literature and provenance

- **Kuhn (1955) / Munkres (1957):** Hungarian algorithm for exact minimum-weight bipartite assignment (`O(k^3)`).
- **Hall (1935) / Birkhoff (1946) / von Neumann (1953):** Hall's Marriage Theorem and integrality of the Birkhoff polytope.
- **Tutte (1947) / Edmonds (1965):** Tutte's 1-factor theorem, Edmonds' blossom algorithm, and the odd-set inequalities defining the matching polytope.
- **Stage 4 consolidation (`c28ccab`, merged to `main` at `0f9228b`):** `IdealProofTrace` over `F_2` p-simulates Extended Frege; CCED + Split-and-Reduce + global GF(2).
- **Stage 5 order-decomposition barrier (`a1d30aa`, merged to `main` at `0f9228b`):** `2^{Omega(k)}` prefix-summarization barrier on `J_k` across all variable orderings.

## Remaining questions

1. **Clearing `T_r` inside `P`:** Can rank-1 Edmonds odd-set / blossom inequalities `sum_{e in delta(U)} x_e >= 1` (`|U|` odd) — and the full Edmonds blossom dual tree — be compiled directly into polynomial-size verified `IdealProofTrace` over `F_2` without variable ordering?
2. **Carry-entangled single-row Subset Sum:** What non-order certified reductions apply when `sum_i (w_i mod M) >= M` for every modulus `M >= 2` (so carry-free radix unpacking yields a single trivial block)?
3. **Global non-affine 3-SAT / proof search boundary:** Because `IdealProofTrace` already p-simulates Extended Frege, clearing unrestricted BIP reduces completely to deterministic polynomial-time proof search — blocked conditionally by Krajíček–Pudlák (1998) non-automatability under RSA/factoring hardness.
