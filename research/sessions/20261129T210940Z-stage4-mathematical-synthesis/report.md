# Final report: Stage 4 Mathematical Synthesis

Session `20261129T210940Z-stage4-mathematical-synthesis`, branch
`research/session/20261129T210940Z-stage4-mathematical-synthesis` (branched cleanly
from `main` at `3e7e43e`). All claim labels follow `research/PROTOCOL.md`.
No `P = NP` claim is made.

## Question and claim

Can symbolic elimination over $\mathbb{F}_2[x]/I_n$, compositional state DAGs,
and deterministic Boolean-ideal proof traces (`IdealProofTrace`) be synthesized
into a single general constructive mechanism for binary integer programming, and
can exponential complexity and structural restrictions be eliminated with universal
correctness and polynomial worst-case bit complexity?

**Answer (`restricted` — unified constructive mechanism + sharp barriers proved; unrestricted BIP `unresolved`):**

1. **Unified Constructive Mechanism (`CCED -> IdealProofTrace`, Theorem 1 — Proved):**
   We construct the **Certified Compositional Elimination-DAG (CCED)** compiler
   (`research/combinatorial/code/iplp/stage4_synthesis.py`), combining:
   - XOR-merged shared state wires $I_{j,v} = \bigoplus_{(u,\beta)\to v} e_{u,\beta}$
     with linearly propagated bit-vector state invariants (requiring **no pairwise
     orthogonality lemmas**, **no tree unfolding**, and **zero new ripple-carry
     adder gates** per edge);
   - Balanced binary XOR segment-tree Partition-of-Unity propagation
     ($O(|E|\log(|V|+2))$ lines, $\le 7$ atoms per `RING_REWRITE`);
   - Exact opposing-row overflow pruning (`row_overflow`), monotonic inequality
     `SAT`-clamping, completeness-radius absorption ordering ($C$ before $B$),
     and power-of-2 carry pruning (`pow2_mod`);
   - Deterministic compilation into verified `IdealProofTrace` certificates over
     $\mathbb{F}_2$ (zero PIT, zero rational denominators) projected via
     `project_f2_to_input_multipliers` to input-only multipliers
     $T(x) = \sum_{i=0}^{n-1} Q_i(x)(x_i^2 + x_i)$.
   CCED is universally exact (min-cost DP witness reconstruction when feasible;
   verified `IdealProofTrace` when infeasible) and unifies LP-Farkas, Mod-$q$,
   divisibility-chain carries (`160902Z`), divisibility-free value-ordered
   overlap DAGs (`175453Z`, permanently resolving the archived `overlap.py`
   verifier defect via formal `IdealProofTrace.verify()`), completeness-radius
   absorption (`140645Z`), and bounded-pathwidth BIPs.

2. **Proof-System Power (`IdealProofTrace` p-simulates Extended Frege, Theorem 2 — Proved):**
   Using Tseitin extension gates and falsification indicator wires $F_C$,
   `IdealProofTrace` over $\mathbb{F}_2$ p-simulates Extended Resolution and
   hence Extended Frege (Cook–Reckhow 1979). It therefore unconditionally
   escapes Pudlák's sequential Cutting Planes lower bound, Polynomial Calculus
   degree bounds, the $\Omega(2^{\sqrt{L}})$ rational $\mathbb{Q}$-denominator
   lower bound, and fixed-$\Delta$ limits. By Cook–Reckhow, universal
   polynomial-size proof existence is equivalent to `NP = coNP`, and universal
   deterministic polynomial-time compilation is equivalent to `P = NP`.

3. **Unconditional Order-Independent Partial-Sum Barrier & Certified Split-and-Reduce Separation (Theorem 3 — Proved):**
   On the explicit shifted-ternary family $\mathcal{F}_k$ ($k \ge 3$, $n=2k$,
   $L = \Theta(k^2)$):
   $$a_i = (3^{2k+1}+1) + 3^{i-1} \quad (i=1,\dots,2k), \qquad t = k(3^{2k+1}+1) + 2\cdot 3^k,$$
   $\mathcal{F}_k$ is infeasible, LP-feasible, and satisfies
   $\gcd_{i \in V} a_i = 1$ for every subset $V$ of size $\ge k$. Under
   **every** variable permutation $\pi \in S_{2k}$ and every block partition
   with block size $\le \lfloor k/2 \rfloor$, any exact partial-sum or overlap
   state DAG — even with exact LP/Farkas window pruning and exact Mod-$q$/SNF
   pruning — has at least $2^{\lceil k/2 \rceil} - 2 = 2^{\Omega(\sqrt{L})}$
   live states. Yet 1-step **Certified Split-and-Reduce** on cardinality
   $\sum x_i = k$ (two complement bridges + Farkas outer branches + certified
   row-reduction to $\sum 3^{i-1} x_i = 2 \cdot 3^k$) collapses $\mathcal{F}_k$
   to **$k - 1 = O(\sqrt{L})$ live CCED states** and $\mathrm{poly}(L)$
   verified `IdealProofTrace` lines.

4. **Grid 3-XOR 3-SAT Barrier & Local Symbolic $\mathbb{F}_2$ Extraction Separation (Theorem 4 — Proved):**
   On the $r \times r$ 3-regular toroidal grid 3-XOR 3-SAT family $\mathcal{H}_r$
   ($n = 3r^2$, $m = 8r^2$), LP is feasible at $x=1/2$, zero equality rows exist
   (SNF/Mod-$q$ blind), treewidth is $\Omega(r)$, and exact partial-sum DAGs
   force $2^{\Omega(r)}$ states under every variable ordering. Yet **Local
   $\le 4$-Variable Symbolic $\mathbb{F}_2$ Extraction + GF(2) Gaussian
   Elimination** compiles a verified `IdealProofTrace` in $O(r^4) = \mathrm{poly}(L)$
   lines.

5. **Exact Explicit-vs-Implicit Compression Dichotomy (Theorem 5 — Proved / Conditional):**
   Explicit state-DAG compilation achieves deterministic polynomial bit
   complexity iff the certified abstraction has polynomial width $|V|$. Implicit
   symbolic state circuits (such as the $O(K n^3)$ bit-sliced carry-transfer
   circuit of `174939Z`) eliminate state enumeration completely, but compiling
   refutations from implicit circuits reduces to `CUBE-ZERO` / automating
   Extended Frege (`P = NP`; conditionally non-automatable under
   Krajíček–Pudlák 1998).

## Classification

- **Proved:** Theorems 1, 2 (using externally established $\mathrm{ER}\equiv_p\mathrm{EF}$), 3, 4, Corollary 1.1, and the unconditional equivalence parts of Theorem 5.
- **Conditional:** Non-automatability of `IdealProofTrace` / Extended Frege (Krajíček–Pudlák 1998, conditional on hardness of factoring/RSA).
- **Empirical:** Finite verification of exact polynomial identities, verified `IdealProofTrace` compilations up to $4.2\times 10^6$ lines, exhaustive half-cut lower-bound scans, and trusted-evaluator benchmarks (`stage4_cced_certifier`).
- **Unresolved:** Unrestricted deterministic polynomial-time BIP solver / `P = NP`.
- **Session outcome label:** `restricted`.

## Correctness argument or counterexample

Complete formal proofs of Theorems 1–5 and Corollary 1.1 are recorded in
[`stage4-constructive-synthesis.md`](../../algebraic/investigations/stage4-constructive-synthesis.md).
The trusted evaluator, exact verifier, reference solver, and verdict criteria
were not modified (`git diff main -- research/combinatorial/code/iplp/{evaluator,verifier,solvers}.py` is empty).

## Worst-case bit complexity

- **CCED trace compilation & deterministic verification (`IdealProofTrace.verify()`):**
  $O\bigl((|V|+|E|)(mW + \log(|V|+2)) + m n^2 W\bigr)$ trace lines,
  $O(n \cdot \text{trace length})$ projected input-multiplier gates, and
  $\tilde{O}(n \cdot \text{trace length})$ bit operations, where $W = O(L)$.
  Polynomial in $L$ whenever $|V|, |E| = \mathrm{poly}(L)$; exponential in $n$
  in the unrestricted worst case (capped by explicit `MAX_CCED_STATES=4096` in
  `stage4_cced_certifier`, returning `unknown` beyond budget).
- **Certified Split-and-Reduce on $\mathcal{F}_k$:** $O(k)$ CCED states and
  $\mathrm{poly}(k) = \mathrm{poly}(L)$ trace lines and bit operations (since
  `compile_farkas_ideal_certificate` scales by the $O(k)$ binary bits of $M'$).
- **Local Symbolic $\mathbb{F}_2$ Extraction on $\mathcal{H}_r$:** $O(r^6)$ bit
  operations for GF(2) elimination and $O(r^2 \log r \cdot W_{\text{clause}}) = \mathrm{poly}(L)$
  verified trace lines.

## Computational checks and limitations

Commands executed inside the session worktree:

```sh
python3 -B research/sessions/20261129T210940Z-stage4-mathematical-synthesis/verify_stage4_synthesis.py
PYTHONPATH=research/combinatorial/code python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 tools/np2p_research.py experiment run \
  research/sessions/20261129T210940Z-stage4-mathematical-synthesis/experiments/stage4-synthesis.json \
  --output research/sessions/20261129T210940Z-stage4-mathematical-synthesis/experiments/runs/stage4-synthesis
```

Results:

- **Stage 4 verification harness (`verify_stage4_synthesis.py`):** exit 0.
  - Exact formal polynomial expansion (`expand_poly`) verified $T(x)=\sum_i Q_i(x)(x_i^2+x_i)$ on `3x=1` (`711` gates, `7,489` lines).
  - Verified `IdealProofTrace` + Boolean cube + $\mathbb{F}_{2^{64}}$ ring identity on `2x1+3x2=1`, `xor-merge-3var`, `completeness-radius-6var` (terminating at layer `2/6` without expanding $B$), `prime-overlap-5var`, and `sat-clamping-ineq`. Tampered trace rejected.
  - $\mathcal{F}_k$ half-cut checks: all $\binom{6}{3}=20$ cuts at $k=3$ ($\ge 6 = 2^3-2$ live states, Split+CCED = `2`), all $\binom{8}{4}=70$ cuts at $k=4$ ($\ge 14 = 2^4-2$, Split+CCED = `3`), sampled cuts at $k=5,6$ ($\ge 31, 63$, Split+CCED = `4, 5`), full verified Split+CCED `IdealProofTrace` on $\mathcal{F}_2$ (`544,313` gates, `2,113,439` lines) and $\mathcal{F}_3$ (`1,507,677` gates, `4,236,087` lines), and fast Split+CCED refutation of $\mathcal{F}_{16}$ ($n=32$, $65,534$ unsplit states) in `15` states (`0.0003s`).
  - $\mathcal{H}_r$ GF(2) symbolic extraction verified `IdealProofTrace`: $\mathcal{H}_2$ (`n=12, m=32`, `40,116` lines, `0.36s`), $\mathcal{H}_3$ (`n=27, m=72`, `167,127` lines, `1.40s`), $\mathcal{H}_4$ (`n=48, m=128`, `488,341` lines, `4.35s`), all confirmed LP-feasible at $x=1/2$ with 0 equality rows.
  - Trusted-evaluator fuzzing of `stage4_cced_certifier`: `66` instances, **`66 correct`, `0 wrong verdicts`**.
- **Combinatorial regression suite:** `Ran 218 tests in 273.645s — OK (skipped=4; SciPy absent)`, including 6 new Stage 4 unit tests in `test_stage4_synthesis.py`.
- **Top-level control-plane suite:** `Ran 15 tests in 2.655s — OK`.
- **Algebraic verifier (`verify_bip_algebra.py`):** passed (`105,840` exhaustive + `300+300` random cases).
- **Reproducible JSON experiment (`stage4-synthesis.json`, config SHA-256 `a149e96f9fdbf625e1c7cdbabfc2ee2953b912b0e382c775cf4e5a73e1ac7c1d`, 53 instances, 265 total runs, 0 counterexamples):**
  - `stage4_cced_certifier`: **`53 correct`, `0 unresolved`** (within `MAX_CCED_STATES=4096` on these $n \le 14$ benchmark instances)
  - `gomory_cut_solver`: `52 correct`, `1 unresolved`
  - `boolean_ideal_certifier`: `47 correct`, `6 unresolved`
  - `cg_closure_solver`: `25 correct`, `28 unresolved`
  - `joint_residue_certifier`: `3 correct`, `50 unresolved`

Limitations: Finite checks validate code and examples only; universal claims
rest strictly on the proofs in `stage4-constructive-synthesis.md`.

## Literature and provenance

- Cook & Reckhow (1979), *The relative efficiency of propositional proof systems*, J. Symbolic Logic 44(1), 36–50.
- Tseitin (1968), *On the complexity of derivation in propositional calculus*.
- Krajíček & Pudlák (1998), *Some consequences of cryptographical conjectures for $S^1_2$ and $EF$*, Information and Computation 140(1), 82–94.
- Pudlák (1997), *Lower bounds for resolution and cutting plane proofs and monotone computations*, J. Symbolic Logic 62(3), 981–998.
- Consolidated repository baseline (`main` at `3e7e43e`), specifically `boolean-ideal-baseline.md`, `completeness-radius.md`, `certificate-limits.md`, and sessions `160446Z`, `160902Z`, `163911Z`, `164431Z`, `171913Z`, `174939Z`, `175453Z`.

## Remaining questions

1. Can adaptive certified state abstractions (beyond fixed Split-and-Reduce and
   $\le 4$-variable GF(2) extraction) be synthesized deterministically in
   polynomial time for non-affine high-treewidth 3-SAT / dense Subset Sum families?
2. Can deterministic local proof traces be compiled directly from polynomial-size
   bit-sliced carry-transfer circuits without explicit state enumeration or
   hitting the Extended Frege automatability obstruction?
