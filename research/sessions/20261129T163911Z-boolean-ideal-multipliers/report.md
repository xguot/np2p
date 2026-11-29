# Final report

## Question and claim

Can deterministic, polynomial-time symbolic circuit transformations, compositional proofs,
and algebraic elimination construct compact Boolean-ideal multipliers (`T(x) = sum_i Q_i(x)(x_i^2 - x_i)`)
for unrestricted Binary Integer Programming (`min c^T x s.t. Ax <= b, x in {0,1}^n`)
without exponential expansion?

**Answer (restricted / mixed):**
- **Constructive (`proved` for named subclasses):** We design and verify a deterministic
  zero-PIT local-trace proof system (`IdealProofTrace`) over $\mathbb{F}_2$, exact
  $\mathbb{Z}$/$\mathbb{F}_2$ gatewise Tseitin-to-input projection, cone-gated symbolic
  division, and compositional $\mathbb{F}_2$ Boolean-ideal multiplier compilers for:
  1. LP-infeasible BIPs via exact integer Farkas certificates (`compile_farkas_ideal_certificate`),
  2. Arbitrary-modulus ($\mathrm{Mod}\text{-}q$, $q \ge 2$) linear equality contradictions
     on **LP-feasible** systems via a 1-bit comparator dichotomy with verified complement
     bridge (`compile_mod_q_equality_certificate`),
  3. Bounded-treewidth feasible and infeasible BIPs (`compile_treewidth_bip`), plus
  4. A deterministic tiny-prime carry-ideal reduction over $\mathbb{F}_p$ for prime
     $p \in (2(n+1), 4(n+1))$ (`TinyPrimeCarryIdeal`) deciding arbitrary-$L$-bit equality
     systems via $\mathbb{F}_p$ Gaussian elimination and low-arity carry filtering.
- **Impossibility & complexity barriers (`proved`):**
  1. **Unconditional $\Omega(2^n) = \Omega(2^{\sqrt{L}})$ $\mathbb{Q}$-denominator lower bound:**
     Any division-free $\mathbb{Q}$-polynomial Nullstellensatz circuit refuting
     $a = (2, 4, \dots, 2^n, 2^{n+1}+1), t = 2^{n+1} - 1$ (including the balanced two-row
     `coset-gap` slack formulation) requires constant denominators divisible by every odd
     prime $p < 2^{n+1}$, totaling $\Omega(2^n)$ denominator bits.
  2. **Conditional normal-form barriers:** Poly-size circuits for formal multilinear
     normal forms $M_T$ over $\mathbb{Q}$ imply $\#\mathrm{P} \subseteq \mathrm{P}/\mathrm{poly}$
     (or $\mathrm{FP} = \#\mathrm{P}$ if poly-time constructible) via $M_T(1/2,\dots,1/2)$; over
     $\mathbb{F}_2$ they imply $\mathrm{coNP} \subseteq \mathrm{BPP}/\mathrm{poly}$ (or
     $\mathrm{coRP}$) via Schwartz–Zippel over $\mathbb{F}_{2^k}$.
  3. **Carry-vanishing `3-SAT` barrier:** On disjoint-digit base-8 `3-SAT -> Subset-Sum`,
     carries identically vanish across digit boundaries on valid solutions, decoupling
     carry ideals into $\le 5$-variable clause equations mod $p$ and inheriting
     $\Omega(n)$ Polynomial Calculus degree lower bounds.
- **Unrestricted BIP (`P = NP`):** `unresolved`.

## Classification

- Core algorithmic results (Tseitin projection, `IdealProofTrace`, cone-gated division,
  Farkas bit-slice compiler, `Mod-q` dichotomy compiler, bounded-treewidth DP/ideal
  compiler, tiny-prime carry equivalence): **`proved`** (for the stated structural
  classes/hypotheses).
- Lower bounds ($\Omega(2^n)$ $\mathbb{Q}$-denominators; conditional `#P` / `coNP`
  normal-form barriers; base-8 `3-SAT -> Subset-Sum` carry decoupling): **`proved`**
  (with `#P`/`coNP` separation **`conditional`** on standard assumptions).
- Unrestricted polynomial-time solver / `P = NP`: **`unresolved`**.

## Correctness argument or counterexample

Full proofs appear in
[compositional-boolean-ideal-multipliers.md](../../algebraic/investigations/compositional-boolean-ideal-multipliers.md).
Key structural mechanisms:

1. **Zero-PIT local trace & Tseitin projection:** `F2Circuit` and `ZCircuit` certify
   $t_g(x)^2 - t_g(x) \in I_n$ gatewise over both rings (`XOR` over $\mathbb{Z}$ via
   $(a^2-a)(1-2b)^2 + (b^2-b)$). `IdealProofTrace.verify()` deterministically checks every
   axiom, bilinear combination, pre-verified constant-arity lemma (`iszero_step`,
   `comp_eq_bit`, `comp_eq_carry`, `assoc_ds`, `assoc_dt`), and bounded `RING_REWRITE` step
   ($\le 16$ local leaves/opaque atoms, $\le 512$ nodes, $\le 1024$ 16-bit-packed
   monomials) in $O(1)$ per step, extracting input-only multipliers `(Q_0(x), ..., Q_{n-1}(x))`.
2. **LP-Farkas & Mod-$q$ compilers:** Integer Farkas multipliers compile to ripple-carry
   contradictions $\mathrm{IsZero}(U + \mathrm{gap}) = 1 \text{ vs } 0$. For LP-feasible
   equalities with $y^\top E = q w, y^\top d = q Q^* + r$ ($1 \le r < q$), splitting on
   $C_\le = [w^\top x \le Q^*]$ vs $C_\ge = [-w^\top x \le -(Q^*+1)]$ produces two
   Farkas-refutable branches unified by a certified complement trace proving
   $1 + C_\le + C_\ge \in I_n$.
3. **Treewidth & tiny-prime carries:** Greedy min-fill nice elimination trees decide
   feasible bounded-treewidth BIPs by exact DP and compile infeasible instances bottom-up
   by separator indicators. For binary equalities $E x = d$, $p \in (2(n+1), 4(n+1))$ ensures
   $-2n \le 2c_{k+1} - (\mathrm{bit\_sum}_k + c_k) \le 2n+1$ lies inside $(-p, p)$, giving
   exact $\mathbb{Z}$-equivalence modulo $p$.

## Worst-case bit complexity

- `compile_f2_idempotence`, `compile_z_idempotence`, `project_f2_to_input_multipliers`:
  $O(|C| + n s)$ arithmetic/DAG operations where $s$ is gate count.
- `compile_farkas_ideal_certificate`: polynomial in $n$, $m$, chain item count $K$, and
  bit width $W$ ($\log\|\lambda\|_\infty + \log\|A, b\|_\infty$); chain reordering uses an
  $O(K^2)$ split-and-commute schedule.
- `compile_mod_q_equality_certificate`: two Farkas compilations plus $O((n+W)W)$ bridge
  trace when modulus $q$ and multiplier vector $w$ are given (GF($p$) + bounded-bit SNF
  with coefficient bound guard `max_entry_bits = 4096`).
- `compile_treewidth_bip`: $O((n+m) 2^{\mathrm{tw}} \cdot \mathrm{poly}(L))$ for treewidth
  $\le \mathrm{max\_tw}$.
- `TinyPrimeCarryIdeal`: deterministic trial division $O(n^{3/2})$ for $p < 4(n+1)$ plus
  polynomial-time $\mathbb{F}_p$ elimination over $O(n L)$ affine carry forms.
- **No polynomial worst-case bound holds across unrestricted BIP** (hard dense
  instances outside these classes return `"unknown"` in `BooleanIdealCertifier`).

## Computational checks and limitations

All checks ran against the trusted evaluator/verifier (`evaluator.py`, `verifier.py`,
`solvers.py` unmodified; `scipy` not installed):

- **Unit tests (`research/combinatorial/tests`):**
  `PYTHONPATH=research/combinatorial/code python3 -m unittest discover -s research/combinatorial/tests -v`
  -> **`Ran 210 tests in 205.417s — OK (skipped=4)`** (includes 8 new tests in
  `test_boolean_ideal_multipliers.py` covering $\mathbb{F}_2$/$\mathbb{Z}$ idempotence,
  cone-gated elimination, tampered trace rejection, Farkas + `PHP(2)` (`203,963` gates,
  `404,796` trace lines), $\mathrm{Mod}\text{-}2$/`3`/`17` equality certificates,
  treewidth feasible/5-cycle certificates, `TinyPrimeCarryIdeal`, and candidate soundness).
- **Control-plane & algebraic regression suites:**
  - `python3 -m unittest discover -s tests -v` -> **`Ran 15 tests in 2.793s — OK`**
  - `python3 -B research/algebraic/experiments/verify_bip_algebra.py` -> **passed**
    (`105,840` exhaustive + `300+300` random cases)
- **Research verification & falsification harness (`verify_ideal_multipliers.py`):**
  - Exact Boolean Möbius inversion on $a=(2,\dots,2^n,2^{n+1}+1), t=2^{n+1}-1$ (`n=2,3,4`)
    confirmed every odd prime $< 2^{n+1}$ divides denominators of $1/F_1$ and $1/(2F_1^2)$,
    plus binomial primorial bounds (`n=4..10`).
  - $M_T(1/2,\dots,1/2) = \#\mathrm{SAT}(T)/2^n$ checked on random 3-SAT (`n=4,5,6`).
  - Cone-gated division (`109` gates at $n=18$) vs $6^{18}$ baseline; Farkas exp-weight
    scaling (`n=4`: `5,688` gates in `0.345s`; `n=8`: `12,054` gates in `0.615s`);
    `TinyPrimeCarryIdeal` refutes $a\cdot x = t$ up to `n=17, p=37`; textbook base-8
    `3-SAT -> Subset-Sum` (`n_vars=4, m=5`) confirmed zero inter-digit carries across all 7
    SAT solutions and $\le 5$-variable decoupled clause forms; treewidth `7`-cycle (`603` gates).
  - Adversarial evaluator fuzzing across 10 families + synthetic instances:
    **`74 correct`, `3 unresolved`, `0 wrong verdicts`**.
- **Reproducible experiment (`experiments/boolean-ideal.json` -> `experiments/runs/boolean-ideal`):**
  `53` instances across 13 families (`212` total runs):
  - `boolean_ideal_certifier`: **`47 correct`, `6 unresolved`** (`0` counterexamples; unresolved cases are $n=14$ dense `3sat`, `random`, `subset_sum_equality`)
  - `gomory_cut_solver`: `52 correct`, `1 unresolved`
  - `cg_closure_solver`: `25 correct`, `28 unresolved`
  - `joint_residue_certifier`: `3 correct`, `50 unresolved`

## Literature and provenance

- Prior session notes in this repository (`141710Z`, `152232Z`, `152900Z`, `155455Z`,
  `160446Z`) and `main` audits (`certificate-limits.md`, `coset-gap.md`,
  `coset-dual-collapse.md`, `completeness-radius.md`).
- Alekhnovich & Razborov (2003), *Lower bounds for polynomial calculus: non-binomial
  case*, Proc. Steklov Inst. Math. (and Ben-Sasson & Wigderson 2001) for PC degree bounds
  on random `3-SAT` and $\mathrm{Mod}\text{-}p$ Tseitin.
- Karp–Lipton (1980) / Yap (1983) polynomial hierarchy collapse for $\mathrm{coNP} \subseteq \mathrm{BPP}/\mathrm{poly}$;
  Schwartz–Zippel polynomial identity testing over $\mathbb{F}_{2^k}$.
- Robertson & Seymour graph minors / treewidth dynamic programming; Smith (1861) Hermite/Smith
  normal form for linear Diophantine infeasibility.

## Remaining questions

1. Can extended-variable `IdealProofTrace` compilation scale beyond bounded treewidth,
   linear equalities, and LP-Farkas without implicitly computing normal forms $M_T$?
2. Can an adaptive algebraic elimination avoid BOTH the $\Omega(2^{\sqrt{L}})$ $\mathbb{Q}$-denominator
   explosion and the carry-vanishing `3-SAT` barrier simultaneously?
