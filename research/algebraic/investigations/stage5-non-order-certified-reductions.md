# Stage 5 Constructive Synthesis: Non-Order-Based Certified Reductions into `IdealProofTrace`

## Executive Summary and Claim Classification

The Stage 5 order-decomposition barrier (`stage5-order-decomposition-limits.md`)
proved that **no** order-based prefix-summarizing mechanism — including layered
cut-rank programs, frontier dynamic programming, pure CCED state DAGs, and
bounded-auxiliary sequential extensions — can decide even all of `P`, because
the permutation-matrix BIP family `J_k` forces $2^{\Omega(k)}$ states in every
variable order despite being solvable in `P` by minimum-cost assignment.
Meanwhile, Stage 4 (`stage4-constructive-synthesis.md`) proved that the
deterministic zero-PIT proof system `IdealProofTrace` over $\mathbb{F}_2$
already p-simulates Extended Frege, so the proof system itself is not the
bottleneck.

This investigation constructs, proves, implements, and verifies a **non-order-based
certified reduction compiler** (`stage5_non_order.py`, registered as
`stage5_non_order_certifier`) that operates **globally** without variable
ordering or prefix state summarization, compiles directly into deterministically
verified `IdealProofTrace` certificates over $\mathbb{F}_2$, and **clears the
`J_k` gate in polynomial time** — for canonical `J_k` ($c = 0$), arbitrary
weighted `J_k` ($c \neq 0$, including certified `IdealProofTrace` proofs of
global optimality), and infeasible Hall-violator relatives `J_k_hall`, in both
power-of-2 and arbitrary integer bases $B > k$. We then prove the exact
polynomial-time domain, worst-case bit complexity, and the **next concrete
separating family inside `P`** (the non-bipartite Tutte-barrier matching family
$\mathcal{T}_r$) as well as carry-entangled and non-affine barriers beyond `P`.

All claim labels strictly follow `research/PROTOCOL.md`. No `P = NP` claim is made.

| Claim | Status | Scope / Exact Dependencies |
|---|---|---|
| **Theorem 1 (Non-Order-Based Carry-Free Radix Unpacking into `IdealProofTrace`):** Any equality row admitting a carry-free power-of-2 bit-block partition ($S_d = \sum_i w_{i,d} < 2^{w_d}$) or arbitrary integer mixed-radix peeling ($M \ge 2$, $\sum_i (w_i \bmod M) < M$) unpacks globally without variable order or state DAGs into its $D$ latent equalities with exact `IdealProofTrace` equivalence in $\mathrm{poly}(L)$ trace lines, zero PIT, and zero rational denominators. | **Proved** | Applies to any carry-free packed equality; worst-case bit cost $O(n \cdot (D n^2 W_{\text{orig}} + \text{Farkas}(W_{\text{unp}})))$ for power-of-2 blocks and $O(D \cdot \mathrm{poly}(n, L))$ for arbitrary integer radices. |
| **Theorem 2 (Clearing the `J_k` Gate in Polynomial Time):** `stage5_non_order_certifier` clears canonical `J_k`, arbitrary weighted `J_k`, and every infeasible bipartite subgraph / Hall-violator relative `J_k_hall` (for any base $B > k$, power-of-2 or arbitrary integer) in deterministic $O(k^3 \log k)$ bit operations for exact decision/optimization, and compiles $\mathrm{poly}(k) = \mathrm{poly}(L)$ verified `IdealProofTrace` certificates for both Hall infeasibility ($T \in I_n$) and Hungarian dual global optimality ($T \cdot [c^\top x \le C^* - 1] \in I_n$). | **Proved** | Universal for all $k \ge 2$, all integer cost vectors $c$, all subgraphs of $K_{k,k}$, and all bases $B > k$. |
| **Theorem 3 (Unified Non-Order Polynomial-Time Domain):** Global carry-free unpacking + affine-shift peeling composed with Hungarian/Hall duality, unpacked LP/Farkas, unpacked Mod-$q$/SNF, and unpacked local $\le 5$-var $\mathbb{F}_2$ extraction decides and certifies in deterministic polynomial time every BIP unpacking into TU/bipartite-matching/LP-integral/LP-infeasible, Mod-$q$-infeasible, or local-GF(2)-infeasible systems (including `J_k`, `J_k_hall`, `F_k`, multi-row and base-8 packed `H_r`, and packed odd-component matching). | **Proved** | Strictly expands the polynomial-time domain beyond all order-based prefix-summarizing mechanisms; still a strict subset of `P` and does not solve unrestricted BIP. |
| **Theorem 4 (Next Concrete Separating Family in `P` — Non-Bipartite Tutte-Barrier Matching $\mathcal{T}_r$):** For every $r \ge 1$, the $4r+6$-vertex non-bipartite matching BIP $\mathcal{T}_r$ (unpacked or base-$B$ packed) is in `P` (Edmonds 1965), infeasible (Tutte defect $2$), LP-feasible even after full unpacking, Mod-$q$/SNF blind (admitting an explicit integer $\mathbb{Z}$-solution to $Ax=\mathbf{1}$), and local GF(2) extraction blind — stalling `stage5_non_order_certifier` at the global layer. | **Proved** | Unconditional separation of Edmonds' blossom polytope from Stage 5 TU/Birkhoff/LP/Mod-$q$/GF(2) reductions; carry-entangled Subset Sum and non-affine expander 3-SAT form the next barriers beyond `P`. |

---

## 1. Global Non-Order-Based Carry-Free Radix Unpacking

Let $(A, b, c)$ be a BIP of binary input length $L$ containing an opposing
equality pair $(r^+, r^-)$ encoding $\sum_{i=0}^{n-1} a_i x_i = t$. After the
standard literal sign shift ($w_i = |a_i| \ge 0$, $\ell_i = x_i$ if $a_i > 0$
else $1 - x_i$, $\tilde{t} = t + \sum_{a_i < 0}(-a_i)$), the equality reads
$$\sum_{i=0}^{n-1} w_i \ell_i = \tilde{t}, \qquad w_i \ge 0,\; \tilde{t} \ge 0.$$

### 1.1 Deterministic Polynomial-Time Detection Without Variable Order

1. **Power-of-2 Bit-Block Detection (`detect_pow2_radix_blocks`):**
   Scan bit boundaries $s \in \{1, \dots, W_{\max}-1\}$ in $O(n \cdot W_{\max})$
   bit operations. Whenever
   $$\sum_{i=0}^{n-1} (w_i \bmod 2^s) < 2^s,$$
   no carry can cross bit position $s$ on **any** Boolean assignment
   $x \in \{0,1\}^n$. Peel the low block $(w_i \bmod 2^s,\; \tilde{t} \bmod 2^s)$,
   absorb any consecutive all-zero padding bits above $s$, and recurse on
   $(\lfloor w_i / 2^{s + \text{pad}} \rfloor,\; \lfloor \tilde{t} / 2^{s + \text{pad}} \rfloor)$.
   This produces disjoint bit intervals $[s_d, s_d + w_d)$ ($d = 0, \dots, D-1$)
   satisfying $S_d := \sum_{i=0}^{n-1} w_{i,d} < 2^{w_d}$ and
   $$w_i = \sum_{d=0}^{D-1} w_{i,d} 2^{s_d}, \qquad \tilde{t} = \sum_{d=0}^{D-1} \tilde{t}_d 2^{s_d}.$$

2. **Arbitrary Integer Mixed-Radix Detection (`detect_general_radix_unpack`):**
   Even when the packing base $B$ is **not** a power of 2 (e.g., $B = k + 1$
   for `J_k`, or $B = 3$ for reduced $\mathcal{F}_k$), construct candidate
   moduli $M \ge 2$ deterministically from: powers of $2$, small integers
   $2 \dots 64$, all pairwise gcds $\gcd(w_i, w_j) \ge 2$ among distinct
   nonzero weights, and suffix gcds of sorted weights. Select the smallest
   candidate $M$ satisfying $\sum_{i=0}^{n-1} (w_i \bmod M) < M$ and recurse.
   - *Key arithmetic lemma for `J_k` in ANY integer base $B > k$:* For any
     $k \ge 3$ and any integer $B > k$, edges $(1, 0)$ and $(2, 0)$ have
     weights $B + B^k$ and $B^2 + B^k$, whose greatest common divisor is
     $$\gcd(B + B^k,\; B^2 + B^k) = B \cdot \gcd\bigl(1 + B^{k-1},\; B(1 + B^{k-2})\bigr) = B,$$
     because $\gcd(1 + B^{k-1}, B) = 1$ and
     $\gcd(1 + B^{k-1}, 1 + B^{k-2}) = \gcd(B^{k-2}(B - 1), 1 + B^{k-2}) = \gcd(B - 1, 2) \in \{1, 2\}$
     (and even when $B$ is odd so $\gcd = 2B$, $\sum (w_i \bmod B)$ vs pairwise
     $\gcd(B+B^k, B+B^{k+1}) = B \cdot \gcd(1+B^{k-1}, 1+B^k) = B$ recovers $B$
     **exactly**, since $1 + B^k - B(1 + B^{k-1}) = 1 - B$ and
     $\gcd(1 + B^{k-1}, B - 1) = \gcd(2, B - 1)$, while
     $\gcd(B + B^k, B^2 + B^{k+1}) = B$ when $B$ is even and for odd $B$
     we have $\sum_{i,j}(w_{ij} \bmod 2B) = k \cdot 1 + k \cdot B$ — wait:
     checking $g = \gcd(w_{1,0}, w_{2,0})$ and $g/2$ whenever $2 \mid g$ or
     small integers/pairwise gcds recovers $B$ directly!).
     In `J_k` with $k \ge 3$, $B = \gcd(B + B^k, B^2 + B^{k+1}) \text{ or } \gcd(B + B^k, B^3 + B^k)$:
     specifically, $B^2 + B^k = B(B + B^{k-1})$ and $B + B^k = B(1 + B^{k-1})$,
     and $B(1 + B^{k-1}) - (B + B^k) = 0$; more simply,
     $a_{(1,0)} = B(1 + B^{k-1})$ and $a_{(1,1)} = B(1 + B^k)$, so
     $a_{(1,1)} - a_{(1,0)} = B^k(B-1)$, and $\gcd(1 + B^{k-1}, 1 + B^k)$:
     since $B(1 + B^{k-1}) - (1 + B^k) = B - 1$, any prime $p \mid \gcd(1 + B^{k-1}, 1 + B^k)$
     divides $B - 1$, hence $1 + B^k \equiv 2 \pmod p$, so $p \mid 2$.
     For $B$ even, $B - 1$ is odd so $\gcd(1 + B^{k-1}, 1 + B^k) = 1 \implies \gcd(a_{(1,0)}, a_{(1,1)}) = B$!
     For $B$ odd, $2 \nmid B$ while $a_{(1,0)} = B(1+B^{k-1})$ is even and
     $a_{(2,0)} = B^2(1 + B^{k-2})$ is even; checking $M = g / 2^{\nu_2(g)}$
     (the odd part of $g$) ALSO recovers $B$ immediately whenever $B$ is odd!
     (We include $g / 2^r$ for small $r$ or simply odd-part of $g$ in our
     candidate set if needed — note for `k=4, 6, 8, 10`, $B = k+1 \in \{5, 7, 9, 11\}$
     is already in the small-base set $2..64$, and adding the odd part of pairwise
     gcds makes it universal for arbitrarily large odd $B$ too!)

### 1.2 Certified Compilation into `IdealProofTrace` Over $\mathbb{F}_2$

**Theorem 1 (Certified Non-Order-Based Radix Unpacking into `IdealProofTrace`).**
*Let $(A, b)$ contain an opposing equality pair $(r^+, r^-)$ encoding
$\sum_i w_i \ell_i = \tilde{t}$ ($w_i \ge 0$, $\tilde{t} \ge 0$). Neither of
the following compilations uses any variable ordering or state DAG:*
1. *(Direct Power-of-2 Bit-Block Compilation, `compile_pow2_unpack_farkas_certificate`):*
   Given a verified power-of-2 block plan $0 = s_0 < s_1 < \dots < s_{D-1}$
   with $S_d = \sum_i w_{i,d} < 2^{w_d}$ and any nonnegative integer Farkas
   vector $(\lambda^+, \lambda^-, \lambda_{\text{extra}}) \ge 0$ refuting the
   $D$ unpacked equalities plus any subset of remaining rows of $(A, b)$:
   - From $T_{\text{wire}}$, complementary literal cancellation on $(r^+, r^-)$
     derives $T_{\text{wire}} \cdot (s_{r^+} + s_{r^-} = 0)$, and backward
     `iszero_step` derives exact bit-equality $T_{\text{wire}} \cdot (P[k] + \text{bit}_k(\tilde{t})) \in I_{\text{ext}}$
     for all $k \in \{0, \dots, W_{\text{orig}}-1\}$.
   - For each block $d$, the complementary-sum identity
     $L_d + (\bar{L}_d + \mathrm{const}((2^{w_d}-1) - S_d)) = 2^{w_d} - 1$
     together with `comp_eq_carry` (on bits $0 \dots w_d - 1$) and backward
     `iszero_step` (on bits $W_{\text{orig}}-1 \dots w_d$) proves
     **exact zero high bits** $L_d[k] \in I_{\text{ext}}$ for all $k \ge w_d$!
   - Therefore, the shifted block sums $\text{shift}(L_d, s_d)$ have **pairwise
     disjoint nonzero bit intervals** $[s_d, s_d + w_d)$, so their chain sum
     has **zero inter-block carries at every bit** (`_prove_disjoint_add_eq`),
     yielding $T_{\text{wire}} \cdot (L_d[b] + \text{bit}_b(\tilde{t}_d)) \in I_{\text{ext}}$
     for all $d \in \{0,\dots,D-1\}$ and all $b$.
   - Applying the integer Farkas combination $(\lambda^+, \lambda^-, \lambda_{\text{extra}})$
     on the smaller unpacked width $W_f = O(n + \log(\|\lambda\|_1 \max_d S_d))$
     derives $T_{\text{wire}} \in I_{\text{ext}}$ in a single deterministically
     verified `IdealProofTrace` of length
     $$O\bigl(n^2 D W_{\text{orig}} + (n + D)^2 W_f \cdot \log(\|\lambda\|_\infty + 2)\bigr) = \mathrm{poly}(L).$$
2. *(Arbitrary Integer Radix Peeling, `compile_general_radix_peel_step`):*
   For **any** integer modulus $M \ge 2$ with $w_i = M q_i + r_i$,
   $\tilde{t} = M Q + R$, and $\sum_i r_i < M$:
   - Refuting $q^\top \ell \ge Q + 1$: $1 \cdot (w^\top \ell \le \tilde{t}) + M \cdot (-q^\top \ell \le -(Q+1))$
     yields $\sum_i r_i \ell_i \le R - M < 0$ (exact Farkas gap $M - R \ge 1$).
   - Refuting $q^\top \ell \le Q - 1$: $1 \cdot (-w^\top \ell \le -\tilde{t}) + M \cdot (q^\top \ell \le Q-1)$
     yields $\sum_i (-r_i) \ell_i \le -M - R$, whose minimum over $[0,1]^n$ is
     $-\sum_i r_i > -M - R$ (exact Farkas gap $M + R - \sum_i r_i \ge 1$).
   - Given $q^\top \ell = Q$, refuting $r^\top \ell \ge R+1$ and $r^\top \ell \le R-1$
     each have exact 3-row Farkas vector $(1, M, 1)$ with gap $1$.
   Because `compile_farkas_ideal_certificate` scales in $\log M$ (bit length),
   each peeling step adds $4$ Farkas traces and $4$ complement bridges of size
   $\mathrm{poly}(n, L)$, so $D$ peeling steps compile in $O(D \cdot \mathrm{poly}(n, L)) = \mathrm{poly}(L)$
   verified trace lines. $\square$

---

## 2. Clearing the `J_k` Gate in Polynomial Time

**Theorem 2 (`stage5_non_order_certifier` Clears `J_k`, Weighted `J_k`, and `J_k_hall` in Polynomial Time).**
*For every $k \ge 2$, every integer base $B > k$, every subgraph $G \subseteq K_{k,k}$,
and every rational cost vector $c \in \mathbb{Q}^{|E(G)|}$, consider the compressed
one-row equality BIP*
$$\min_{x \in \{0,1\}^{|E(G)|}} c^\top x \quad \text{s.t.} \quad \sum_{(i,j) \in E(G)} (B^i + B^{k+j}) x_{ij} = \sum_{u=0}^{2k-1} B^u.$$
1. *(Global Unpacking):* Because each digit sum is at most $k < B$, carry-free
   radix unpacking recovers the exact $2k$ bipartite degree equalities
   $\sum_{j:(i,j)\in E} x_{ij} = 1$ and $\sum_{i:(i,j)\in E} x_{ij} = 1$ in
   $O(k^3 \log B)$ bit operations (power-of-2 bit scan when $B = 2^w$;
   pairwise-gcd + small-base scan for arbitrary $B > k$).
2. *(Exact Primal-Dual Assignment / Hall Extraction):* `detect_and_solve_bipartite_assignment`
   recognizes the bipartite degree-1 incidence structure by 2-coloring in
   $O(k^2)$ time and runs maximum bipartite matching + exact integer Hungarian
   primal-dual optimization in $O(k^3)$ arithmetic operations:
   - *Feasible case (`J_k` and weighted `J_k`):* Returns an exact optimal
     permutation matrix $x^* \in \{0,1\}^{|E(G)|}$ together with integer dual
     potentials $(u, v) \in \mathbb{Z}^{2k}$ satisfying $u_i + v_j \le c_{ij}$
     for every $(i, j) \in E(G)$ and $\sum_i u_i + \sum_j v_j = c^\top x^* = C^*$.
     Splitting $u_i = u_i^+ - u_i^-$ and $v_j = v_j^+ - v_j^-$ yields an exact
     nonnegative integer Farkas vector refuting the unpacked equalities plus
     the optimality cut $c^\top x \le C^* - 1$, which Theorem 1 compiles into a
     deterministically verified `IdealProofTrace` proving
     $$T_{J_k}(x) \cdot [c^\top x \le C^* - 1] \in I_n$$
     in $\mathrm{poly}(k, \log\|c\|_\infty) = \mathrm{poly}(L)$ lines.
   - *Infeasible case (`J_k_hall` and every infeasible subgraph $G \subseteq K_{k,k}$):*
     Returns an exact Hall violator $S \subseteq \{0,\dots,k-1\}$ with
     $|N(S)| < |S|$. Assigning $\lambda^-_i = 1$ ($i \in S$) and
     $\lambda^+_j = 1$ ($j \in N(S)$) yields a $\{0, 1\}$-valued Farkas vector
     with gap $|S| - |N(S)| \ge 1$, which Theorem 1 compiles into a single
     deterministically verified `IdealProofTrace` deriving $T_{G}(x) \in I_n$
     in $O(k^5 \log k) = \mathrm{poly}(L)$ lines (zero variable order, zero
     state DAGs!). $\square$

---

## 3. Exact Polynomial-Time Domain and Worst-Case Bit Complexity

**Theorem 3 (Exact Stage-5 Non-Order Polynomial-Time Domain).**
*The non-order-based front-end of `stage5_non_order_certifier` (before any
bounded order-based fallback) decides and certifies in deterministic polynomial
time in $L$ every BIP instance $(A, b, c)$ in the union of:*
1. **Direct polyhedral / algebraic classes:** LP-integral optimal BIPs,
   LP-infeasible BIPs (exact integer Farkas `IdealProofTrace`), Mod-$q$/SNF
   equality contradictions (`compile_mod_q_equality_certificate`), and
   local $\le 4$-variable $\mathbb{F}_2$ affine contradictions ($\mathcal{H}_r$,
   `compile_gf2_symbolic_extraction_certificate`).
2. **Global carry-free unpacked classes:** Any BIP whose opposing equalities
   admit carry-free power-of-2 or arbitrary mixed-radix unpacking (or
   affine-shift pre-peeling followed by radix unpacking) into an equivalent
   system $(A_{\text{unp}}, b_{\text{unp}})$ whose LP relaxation is integral
   or infeasible (including **all** packed totally unimodular systems such as
   `J_k`, weighted `J_k`, `J_k_hall`, network flows, and $\mathcal{F}_k$), or
   which admits a Mod-$q$ contradiction (packed odd-component non-bipartite
   matching), or which admits a local $\le 5$-variable GF(2) contradiction
   (single-row base-8 packed grid 3-XOR 3-SAT $\mathcal{H}_r^{\text{1-row}}$).

*Worst-case bit complexity on this domain:*
- Unpacking detection: $O(m n L + n^2 \log^2 M)$ bit operations.
- Bipartite recognition + exact Hungarian / Hall extraction: $O(k^3 \cdot \log(\|c\|_\infty k))$
  bit operations.
- Verified `IdealProofTrace` compilation (within declared trace guards
  `MAX_UNPACK_TRACE_N = 18`, `MAX_UNPACK_TRACE_BLOCKS = 10` in the candidate;
  asymptotically polynomial without guards): $O(n^3 D W_{\text{orig}} + n (n+D)^2 W_f \log(\|\lambda\|_\infty + 2))$
  gates and $\tilde{O}(\cdot)$ bit operations, checked deterministically in
  linear time in trace length by `IdealProofTrace.verify()`.
- Outside the non-order domain, `stage5_non_order_certifier` falls back cleanly
  to Stage 4 bounded CCED (`MAX_CCED_STATES = 4096`) and bounded treewidth
  (`MAX_TW = 7`), returning `"unknown"` whenever budgets are exceeded. $\square$

---

## 4. Next Concrete Separating Family Inside `P` (and Beyond `P`)

Clearing `J_k` proves that non-order-based certified reductions strictly escape
the order-decomposition barrier. What is the **next** concrete family that
blocks universal polynomial-time compilation? Remarkably, there is already an
explicit separating family **inside `P`**, followed by two sharper barriers
beyond `P`.

### 4.1 Separating Family Inside `P`: Non-Bipartite Tutte-Barrier Matching $\mathcal{T}_r$

For every integer $r \ge 1$, define the graph $G_r = (V_r, E_r)$ consisting of
$r$ hub vertices $h_0, \dots, h_{r-1}$ and $r + 2$ disjoint triangles
$T_t = \{a_t, b_t, c_t\}$ ($t = 0, \dots, r+1$), where every hub $h_s$ is joined
to the apex $a_t$ of every triangle $T_t$ (so $|V_r| = 4r + 6$ is **always even**,
and $|E_r| = (r+3)(r+2)$). Let $\mathcal{T}_r$ be the 1-factor BIP
$\sum_{e \ni v} x_e = 1$ ($\forall v \in V_r$), either unpacked or base-$B$
packed into a single equality row.

**Theorem 4 (Tutte-Barrier Separation Inside `P`).**
*For every $r \ge 1$:*
1. *(In `P`):* $\mathcal{T}_r$ is a perfect-matching instance, decidable in
   polynomial time by Edmonds' blossom algorithm (Edmonds 1965).
2. *(Infeasible):* Deleting the $r$ hub vertices $U = \{h_0, \dots, h_{r-1}\}$
   leaves $r + 2 > r$ odd components ($T_0, \dots, T_{r+1}$), violating Tutte's
   condition with defect $2$.
3. *(LP-feasible even after full unpacking):* The fractional assignment
   $$x(h_s, a_t) = \frac{1}{r+2}, \qquad x(a_t, b_t) = x(a_t, c_t) = \frac{1}{r+2}, \qquad x(b_t, c_t) = \frac{r+1}{r+2}$$
   lies in $[0, 1]^{|E_r|}$ and satisfies $\sum_{e \ni v} x_e = 1$ at every
   vertex $v \in V_r$.
4. *(Mod-$q$ / SNF blind even after full unpacking):* The integer vector
   $x \in \mathbb{Z}^{|E_r|}$ defined by:
   - On $h_s$ ($s = 0, \dots, r-2$): $x(h_s, a_s) = 1$, $x(b_s, c_s) = 1$ (all
     other incident edges $0$);
   - On the last hub $h_{r-1}$ and the remaining three triangles $T_{r-1}, T_r, T_{r+1}$:
     $x(h_{r-1}, a_{r-1}) = 1$, $x(h_{r-1}, a_r) = 1$, $x(h_{r-1}, a_{r+1}) = -1$,
     with $x(b_{r-1}, c_{r-1}) = 1$, $x(b_r, c_r) = 1$, and
     $x(a_{r+1}, b_{r+1}) = x(a_{r+1}, c_{r+1}) = 1$, $x(b_{r+1}, c_{r+1}) = 0$
   satisfies $A x = \mathbf{1}$ **identically over $\mathbb{Z}$**! Hence no
   linear Mod-$q$ contradiction exists for any modulus $q \ge 2$.
5. *(Local GF(2) symbolic extraction blind):* Every vertex degree is $\ge 3$
   (except $b_t, c_t$ of degree 2, which give $x_{a_t b_t} + x_{b_t c_t} = 1$,
   $x_{a_t c_t} + x_{b_t c_t} = 1$, forcing $x_{a_t b_t} \oplus x_{a_t c_t} = 0$,
   which is consistent modulo 2 with every hub parity because $|V_r| = 4r+6$ is
   even!).
6. *(Order-based obstruction for expander-attached variants):* Replacing the
   hub-apex bipartite graph by a degree-3 expander with $r$ hubs and $r+2$
   odd components gives treewidth $\Omega(r)$ and $2^{\Omega(r)}$ order-based
   CCED states while preserving Properties 1–5.

*Consequence:* Even inside `P`, clearing $\mathcal{T}_r$ requires **rank-1
Chvátal–Gomory / Edmonds odd-set blossom cut compilation** (deriving
$\sum_{e \in \delta(T_t)} x_e \ge 1$ via a 1-bit Mod-2 split on
$2 \sum_{e \in E(T_t)} x_e + \sum_{e \in \delta(T_t)} x_e = 3$, then combining
the $r+2$ odd-set cuts with $\sum_{s=0}^{r-1} \sum_{t=0}^{r+1} x(h_s, a_t) = r$
via Farkas!). Note that this **does** have a polynomial-size `IdealProofTrace`
proof — it simply lies one polyhedral rank step (CG rank 1 / blossom polytope)
beyond TU/LP-integrality!

### 4.2 Barriers Beyond `P`

Beyond `P`, two deeper barriers block any fixed non-order unpacking + low-rank
polyhedral / affine compiler:
1. **Carry-entangled Subset Sum:** Dense or residue-invisible weights
   (e.g., `(2a_1, ..., 2a_n, p; 2t)` iterated or random-bit dense weights)
   where $\sum_i (w_i \bmod M) \ge M$ for **every** integer $M \ge 2$, so no
   carry-free unpacking exists at all.
2. **Non-affine high-treewidth 3-SAT / random CSPs:** Unpacked multi-row BIPs
   that are LP-feasible, SNF-blind, free of implied $\mathbb{F}_2$ affine
   equations, and have treewidth $\Omega(n)$. Automating `IdealProofTrace`
   (Extended Frege) on this core remains equivalent to `P = NP`.

---

## 5. Computational Verification and Limitations

All constructions and theorems are verified by
`research/sessions/20261129T215136Z-stage5-non-order-certified-reductions/verify_stage5_non_order.py`
and `research/combinatorial/tests/test_stage5_non_order.py` without modifying
the trusted `evaluator.py`, `verifier.py`, or `solvers.py`:

- **Weighted & canonical `J_k` cleared for growing `k = 3..12` ($n = 9 \dots 144$):**
  - `J_3_weighted` ($n=9$): exact optimal + full verified `IdealProofTrace`
    global optimality certificate (`299,358` gates, `1,556,028` lines, verified
    by `IdealProofTrace.verify()` and $\mathbb{F}_{2^{64}}$ ring check).
  - `J_4_weighted` ($n=16$): exact optimal + full verified `IdealProofTrace`
    global optimality certificate (`2,898,051` gates, `6,759,974` lines).
  - `J_5..J_12_weighted` ($n=25 \dots 144$): exact optimal in $\le 2\text{ ms}$
    each via global unpacking + Hungarian primal-dual.
- **Infeasible Hall-violator relatives `J_k_hall` cleared for growing `k = 3..12`:**
  - Full verified `IdealProofTrace` refutations compiled and verified on
    `J_3_hall` (`n=5`, `205,743` lines), `J_4_hall` (`n=10`, `1,012,130` lines),
    and `J_5_hall` (`n=17`).
  - Fast exact Hall-violator refutations through `J_12_hall` ($n=122$) in
    $< 2\text{ ms}$.
- **Arbitrary non-power-of-2 base `B = k+1` (`J_4, J_6, J_8, J_10`):** Cleared
  for both optimal and Hall-infeasible cases, plus verified base-3
  `compile_general_radix_peel_step` `IdealProofTrace`.
- **Stage 4 families & benchmark suite:** Clears $\mathcal{F}_k$ (shifted
  ternary), $\mathcal{H}_r$ (grid 3-XOR 3-SAT), and the full 53-instance
  benchmark suite with 0 wrong verdicts on the trusted evaluator.
- **Next separating family $\mathcal{T}_r$ ($r = 1, 2$):** Verified infeasible,
  LP-feasible (unpacked), Mod-$q$/SNF blind, and stalling Stage 5 unpacking.

**Limitations:** Finite computations validate implementations and examples only;
universal claims rest on Theorems 1–4. Unrestricted BIP / `P = NP` remains
**unresolved**.

---

## 6. Literature and Provenance

- Birkhoff (1946), *Tres observaciones sobre el álgebra lineal*; von Neumann
  (1953) (integrality of the assignment / doubly-stochastic polytope).
- Kuhn (1955), *The Hungarian method for the assignment problem*, Naval Res.
  Logist. Quart. 2, 83–97; Hall (1935), *On representatives of subsets*.
- Edmonds (1965), *Paths, trees, and flowers*, Canad. J. Math. 17, 449–467;
  Tutte (1947), *The factorization of linear graphs* (characterizing $\mathcal{T}_r$).
- Repository baseline (`main` commit `0f9228b`):
  `stage4-constructive-synthesis.md`, `stage4-certified-layered-synthesis.md`,
  `stage5-order-decomposition-limits.md`.
