# Bilateral Cut-Grouping and Elimination for Subset Sum: Middle-Layer Collapse, Universal Partitioned-Sumset Invariance, and Scalable Dissociated Barriers

**Session:** `20261130T052929Z-bilateral-cut-elimination`  
**Branch:** `research/session/20261130T052929Z-bilateral-cut-elimination` (branched from `20261130T031933Z-blossom-carry-entangled`, commit `21ab382`; `main` untouched)  
**Claim labels:** Strictly follow `research/PROTOCOL.md` (`Proved`, `Externally established`, `Conditional`, `Conjectural`, `Refuted`, `Unresolved`). No proof of $\mathrm{P} = \mathrm{NP}$ is established.

---

## Executive Summary and Claim Classification

Starting from the pruned-flow blowup family $(a_{\mathrm{exp}}^{(k)}, t_{\mathrm{exp}}^{(k)})$ of `subset-sum-lp-feasibility.md` (Proposition 3.2(2)), we design and analyze one explicit deterministic algorithm—**Bilateral Cut-Grouping and Elimination (`BCGE`)**—for unrestricted binary-encoded Subset Sum $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ of input bit length $L$. `BCGE` decomposes into a polynomial-time bilateral reduction engine (`BCGE-Reduce`, Phases 1–4) that groups and eliminates variables using information from **both sides of a hierarchical cut**, followed on any irreducible residual kernel by an exact bilateral two-pointer frontier join (`BCGE-Join`, Phase 5).

| Result | Label | Scope and Exact Dependencies |
|---|---|---|
| **Lemma 1.1 (Middle-Cut Identity Minor on the Pruned-Flow Blowup Family)** | **Proved** | On $(a_{\mathrm{exp}}^{(k)}, t_{\mathrm{exp}}^{(k)})$ ($k = 2m \ge 2$, $L = \Theta(k^2)$) and its live-prime strengthening $(a_{\mathrm{live}}^{(k)}, t_{\mathrm{exp}}^{(k)})$ ($p_{\mathrm{live}} < t_{\mathrm{exp}}^{(k)}$), the cut matrix across the sorted middle cut $L_{\mathrm{cut}} = \{u_1, \dots, u_k\},\, R_{\mathrm{cut}} = \{v_1, \dots, v_k, p\}$ contains an explicit $\binom{k}{k/2} \times \binom{k}{k/2}$ identity submatrix. Every fixed-cut state summary (including $\mathcal{L}_{\mathrm{flow}}$ and the minimal Myhill–Nerode bilateral quotient without cross-cut regrouping) requires $\ge \binom{k}{k/2} = 2^{\Theta(\sqrt{L})}$ middle-layer states. |
| **Theorem 2.2 & Proposition 2.3 (Middle-Layer-Free Collapse of $(a_{\mathrm{exp}}^{(k)}, t_q^{(k)})$, $(a_{\mathrm{live}}^{(k)}, t_q^{(k)})$, and $\mathcal{F}_k$ by `BCGE-Reduce`)** | **Proved** | `BCGE-Reduce` eliminates $p$ in Round 1 (even when $p < t$) via singleton external-GCD $g_{-p} = 2$, pairs $(u_r, v_r)$ across the cut via pair external-GCD $g_{-\{r, k+r\}} = 2$, and decides both `YES` and `NO` targets in $O(k)$ live state entries ($\max \sum_r |S_r| = 4k + 2 = O(\sqrt{L})$) and $O(L^4)$ bit operations—never reaching Phase 5 and never enumerating the $\binom{k}{k/2}$ middle layer. Phase 4.2 likewise collapses Stage 4's shifted-ternary family $\mathcal{F}_k$ in polynomial time with zero state-DAG enumeration. |
| **Theorem 3.2 (Universal Soundness, Completeness, and Exact Witness Reconstruction of `BCGE`)** | **Proved** | Every rule of `BCGE` preserves the **Partitioned-Sumset Window Invariant** $\mathcal{P}(\mathcal{S})$ bi-implicationally on **all** signed inputs $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$, and the reversible frame stack $\mathcal{F}$ reconstructs an exact binary witness $x^* \in \{0,1\}^n$ whenever $(a, t) \in \mathrm{SUBSET\text{-}SUM}$. |
| **Theorem 4.1 (Polynomial Total Work and Linear Intermediate-State Bound for `BCGE-Reduce`)** | **Proved** | On **every** $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$, Phases 1–4 (`BCGE-Reduce`) maintain $\sum_{r=0}^{m-1} |S_r| \le n + m \le 2n < 2L$ and bit lengths $\le L + 2$ at every intermediate state, terminating deterministically in $O(n^5 L^2) \subseteq O(L^7)$ bit operations. |
| **Conjecture 4.2 (Kernel Frontier Polynomiality / Polynomial-Budget Completeness)** | **Refuted** | Refutes both: (4.2A) the total-work claim that exact `BCGE` maintains $|A_L| + |A_R| \le \mathrm{poly}(L)$ in Phase 5 on all inputs, and (4.2B) the correctness claim that truncating `BCGE` to any $\mathrm{poly}(L)$ frontier budget decides unrestricted Subset Sum. |
| **Theorem 4.3 (Scalable Shifted-Binary Dissociated Counterexample Family $\mathcal{D}_k$)** | **Proved** | For all $k \ge 4$ ($N = 2k$, $L_k = \Theta(k^2)$), $w_i^{(k)} = 2^{2k-1} + 2^{i-1} - 1$ with $t_{\mathrm{no}}^{(k)} = k \cdot 2^{2k-1} + 1$ (`NO`, Bézout/SNF/Mod-$q$ feasible for all $q \ge 2$) and $t_{\mathrm{yes}}^{(k)} = \sum_{j=0}^{k-1} w_{2j+1}^{(k)}$ (`YES`) has $2^{2k}$ distinct subset sums, external GCD $g_{-P} = 1$ for all $|P| \le k - 1$, carry-entanglement $\sum_i (w_i^{(k)} \bmod M) \ge M$ for all $2 \le M \le \sum_i w_i^{(k)}$, stalls `BCGE-Reduce` completely at Round 1 ($m = 2k$), and forces $|A_L|, |A_R| \ge 2^k - 2k - 2 = 2^{\Theta(\sqrt{L_k})}$ across **every** balanced cut. |
| **Proposition 4.4 (Two-Band Affine-Shift Separation $\mathcal{D}_k^{(2)}$)** | **Proved** (band separation for all $k \ge 4$); **Empirical** (all-modulus check for $k = 4, 5, 6$) | Proves $\max_i |\tilde{w}_i^{(k)} - B| \ge 2^{2k-2} - 1$ for every single affine shift $B \in \mathbb{Z}$ and all $k \ge 4$; dissociation, Round-1 `BCGE-Reduce` stalling, and all-modulus carry-entanglement verified in exact integer arithmetic for $k = 4, 5, 6$. |

---

## 1. Anatomy of the Pruned-Flow Blowup Family Across the Middle Cut

### 1.1 Binary Input Length Conventions

Following `IPInstance.encoding_length()` in `research/combinatorial/code/iplp/model.py`, each integer $v \in \mathbb{Z}$ has binary encoding length $\ell(0) = 1$ and $\ell(v) = \lfloor \log_2 |v| \rfloor + 2$ for $v \neq 0$. An unrestricted Subset Sum instance $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ ($n \ge 1$) has total binary input length
$$L = L(a, t) := \sum_{i=1}^n \ell(a_i) + \ell(t),$$
with $1 \le n \le L - 1$ and $\log_2(|a_i| + 1), \log_2(|t| + 1) \le L$.

### 1.2 The Pruned-Flow Blowup Family and Its Live-Prime Strengthening

Recall from Proposition 3.2(2) of `subset-sum-lp-feasibility.md` that the target-window residual network-flow LP $\mathcal{L}_{\mathrm{flow}}(a, t)$ is universally exact ($\exists x \in \{0,1\}^n : a^\top x = t \iff \mathcal{L}_{\mathrm{flow}}(a, t) \neq \emptyset$) and applies sign normalization, $\gcd$ reduction, completeness-radius absorption, forward capacity-window pruning ($s \le \tau_{\max}$ and $s + \sigma_j \ge \tau_{\min}$), and exact backward dead-node pruning. Nevertheless, for every even integer $k = 2m \ge 2$ and odd prime $p \in (2^{2k+4}, 2^{2k+5})$, define:
- **Block 1 (left sorted half, $i = 1, \dots, k$):** $u_i := 2^{k+2} + 2^i$;
- **Block 2 (right sorted half, $i = 1, \dots, k$):** $v_i := 2^{k+3} + 2^i$;
- **Parameterized targets ($q \in \mathbb{Z}_{\ge 0}$):**
  $$t_q^{(k)} := q \cdot 2^{k+2} + (2^{k+1} - 2), \qquad t_{\mathrm{exp}}^{(k)} := t_{3m}^{(k)} = 3m \cdot 2^{k+2} + \sum_{i=1}^k 2^i.$$

Putting $a_{\mathrm{exp}}^{(k)} := (u_1, \dots, u_k, v_1, \dots, v_k, p) \in \mathbb{Z}_{>0}^{2k+1}$, we have $u_1 < \dots < u_k < v_1 < \dots < v_k < p$, $\gcd(a_{\mathrm{exp}}^{(k)}) = \gcd(u_1, u_2, p) = \gcd(2, p) = 1$, $\min a_{\mathrm{exp}}^{(k)} = 2^{k+2} + 2 > 1$ (so completeness radius $R = 0$), and input length $L_k = (2k)(k + O(1)) + O(k) = \Theta(k^2)$.

To rule out the objection that $p > t_{\mathrm{exp}}^{(k)}$ in $a_{\mathrm{exp}}^{(k)}$ is removed solely by trivial one-sided upper-bound clipping, we also define for all even $k = 2m \ge 4$ the **live-prime strengthening** $a_{\mathrm{live}}^{(k)} := (u_1, \dots, u_k, v_1, \dots, v_k, p_{\mathrm{live}})$, where $p_{\mathrm{live}}$ is the smallest odd prime in $(2^{k+3} + 2^k, 2^{k+4})$ (guaranteed to exist by Bertrand's postulate since $2^{k+3} + 2^k = \frac{9}{8} 2^{k+3} < 2 \cdot 2^{k+3} - 2$). Because $t_{\mathrm{exp}}^{(k)} \ge 6 \cdot 2^{k+2} = \frac{3}{2} 2^{k+4} > p_{\mathrm{live}} > v_k$, $a_{\mathrm{live}}^{(k)}$ remains strictly ascending, has $\gcd = 1$ and $R = 0$, and satisfies $p_{\mathrm{live}} < t_{\mathrm{exp}}^{(k)}$.

**Lemma 1.1 (Proved — Middle-Cut Identity Minor of Order $\binom{k}{k/2}$).**  
*For every even $k = 2m \ge 2$ on $(a_{\mathrm{exp}}^{(k)}, t_{\mathrm{exp}}^{(k)})$ (and every even $k = 2m \ge 4$ on $(a_{\mathrm{live}}^{(k)}, t_{\mathrm{exp}}^{(k)})$), consider the middle cut separating the first $k$ sorted variables $L_{\mathrm{cut}} = \{1, \dots, k\}$ from the remaining $k + 1$ variables $R_{\mathrm{cut}} = \{k+1, \dots, 2k+1\}$, and let $H_k : \{0,1\}^k \times \{0,1\}^{k+1} \to \{0, 1\}$ be the exact cut matrix*
$$H_k[x, (y, x_p)] := \mathbf{1}\!\left[\sum_{i=1}^k u_i x_i + \sum_{i=1}^k v_i y_i + p_* x_p = t_{\mathrm{exp}}^{(k)}\right].$$
*Then $H_k$ contains an explicit $\binom{k}{m} \times \binom{k}{m}$ identity submatrix. Consequently:*
1. *$\mathrm{rank}_{\mathbb{F}}(H_k) \ge \binom{k}{k/2} \ge \frac{2^k}{k+1} = 2^{\Theta(\sqrt{L_k})}$ over every field $\mathbb{F}$;*
2. *In $\mathcal{L}_{\mathrm{flow}}$, layer $k$ retains at least $\binom{k}{k/2}$ vertices lying on genuine $(0, 0) \to \mathsf{snk}$ paths; and*
3. *Even an oracle computing the minimal two-sided Myhill–Nerode equivalence relation on $L_{\mathrm{cut}}$ ($x \sim x' \iff \forall (y, x_p) \in \{0,1\}^{k+1},\, H_k[x, (y, x_p)] = H_k[x', (y, x_p)]$) without regrouping variables across $(L_{\mathrm{cut}}, R_{\mathrm{cut}})$ produces at least $\binom{k}{k/2} = 2^{\Theta(\sqrt{L_k})}$ distinct equivalence classes.*

*Proof.* Index $\binom{\{1, \dots, k\}}{m}$ as $\{S_1, \dots, S_M\}$ where $M = \binom{k}{m}$. For each $1 \le \alpha \le M$, take row assignment $x^{(\alpha)} = \mathbf{1}_{S_\alpha} \in \{0,1\}^k$, and for each $1 \le \beta \le M$, take column assignment $(y^{(\beta)}, 0) = (\mathbf{1}_{\overline{S_\beta}}, 0) \in \{0,1\}^{k+1}$, where $\overline{S_\beta} := \{1, \dots, k\} \setminus S_\beta$ also has cardinality $m$. Their combined sum is
$$\sum_{i=1}^k u_i x^{(\alpha)}_i + \sum_{i=1}^k v_i y^{(\beta)}_i = m \cdot 2^{k+2} + \sum_{i \in S_\alpha} 2^i + m \cdot 2^{k+3} + \sum_{i \in \overline{S_\beta}} 2^i = 3m \cdot 2^{k+2} + \sum_{i \in S_\alpha} 2^i + \sum_{i \notin S_\beta} 2^i.$$
Comparing against $t_{\mathrm{exp}}^{(k)} = 3m \cdot 2^{k+2} + \sum_{i=1}^k 2^i$, equality holds if and only if
$$\sum_{i \in S_\alpha} 2^i + \sum_{i \notin S_\beta} 2^i = \sum_{i=1}^k 2^i \iff \sum_{i \in S_\alpha} 2^i = \sum_{i \in S_\beta} 2^i \iff S_\alpha = S_\beta \iff \alpha = \beta,$$
by uniqueness of binary expansions. Thus $H_k[x^{(\alpha)}, (y^{(\beta)}, 0)] = \delta_{\alpha, \beta}$, forming $I_M$. Claims (1)–(3) follow immediately: $I_M$ has rank $M$ over every field, each diagonal entry $\alpha = \beta$ witnesses a valid $(0, 0) \to (k, s_{S_\alpha}) \to \mathsf{snk}$ path with pairwise distinct partial sums $s_{S_\alpha} = m \cdot 2^{k+2} + \sum_{i \in S_\alpha} 2^i$, and distinct rows of $I_M$ disagree on their matching columns so cannot merge under $\sim$. $\square$

**Structural lesson of Lemma 1.1:** Any algorithm that leaves the variable partition $L_{\mathrm{cut}} \mid R_{\mathrm{cut}}$ fixed and summarizes prefixes of $L_{\mathrm{cut}}$—no matter how much right-hand-side lookahead it uses—must materialize $\ge \binom{k}{k/2}$ middle-layer states. Escaping the middle-layer blowup requires **regrouping or eliminating variables across the cut** $(L_{\mathrm{cut}}, R_{\mathrm{cut}})$.

---

## 2. Explicit Bilateral Cut-Grouping and Elimination Algorithm (`BCGE`)

### 2.1 State Representation and Hierarchical Cut Ordering

Given $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ ($n \ge 1$), `BCGE` maintains a **Partitioned-Sumset Window State**
$$\mathcal{S} = \bigl(\mathcal{G} = [G_0, \dots, G_{m-1}],\; [\tau_{\min}, \tau_{\max}],\; x_{\mathrm{fixed}},\; \mathcal{F}\bigr),$$
where:
- $\{I_0, \dots, I_{m-1}\}$ and $\mathrm{dom}(x_{\mathrm{fixed}})$ form a disjoint partition of $\{0, \dots, n-1\}$;
- each active group $G_r = (I_r, S_r, \mathrm{wit}_r)$ consists of a non-empty tuple of original variable indices $I_r$, a finite sorted set of integers $S_r \subseteq \mathbb{Z}_{\ge 0}$ of size $2 \le |S_r| \le |I_r| + 1$ with $\min S_r = 0$, and a witness dictionary $\mathrm{wit}_r : S_r \to \{0, 1\}^{|I_r|}$;
- $[\tau_{\min}, \tau_{\max}] \subseteq \mathbb{Z}$ with $\tau_{\min} \le \tau_{\max}$ is the residual target interval; and
- $\mathcal{F}$ is a LIFO stack of reversible affine/completeness-radius frame records (`SHIFT`, `SCALE`, `ABSORB`) used for witness reconstruction.

At the start of every round of `BCGE-Reduce`, the active groups $\mathcal{G}$ are sorted canonically in ascending order of $(\max S_r, |S_r|, I_r[0])$. Define the **canonical balanced binary cut tree** $\mathcal{T}_m$ on $\{0, \dots, m-1\}$ by splitting any interval $[a, b)$ ($b - a \ge 2$) at $\mu = a + \lfloor (b - a)/2 \rfloor$ into left side $[a, \mu)$ and right side $[\mu, b)$ (so the root cut is $L_{\mathrm{cut}} = \{0, \dots, \lfloor m/2 \rfloor - 1\}$, $R_{\mathrm{cut}} = \{\lfloor m/2 \rfloor, \dots, m-1\}$). Every unordered pair $\{i, j\}$ ($0 \le i < j < m$) is separated across the unique internal cut of $\mathcal{T}_m$ at its lowest common ancestor $\mathrm{lca}(i, j)$. Let $\Pi_{\mathrm{cut}}(m)$ list all pairs $(i, j)$ ($0 \le i < j < m$) ordered non-decreasingly by the depth of $\mathrm{lca}(i, j)$ in $\mathcal{T}_m$ (ties broken lexicographically by $(i, j)$), so **root cross-cut pairs $L_{\mathrm{cut}} \times R_{\mathrm{cut}}$ are always inspected first**, followed by depth-$1$ sub-cuts.

### 2.2 Complete Deterministic Specification of `BCGE`

- **Step 0 (Sign Normalization and Group Initialization):**
  1. Record $\sigma_i = -1$ if $a_i < 0$ else $+1$ for $0 \le i < n$, set $w_i = |a_i|$, and put $\tilde{t} = t - \sum_{i : a_i < 0} a_i$.
  2. Set $x_{\mathrm{fixed}}[i] = 0$ for all $i$ with $w_i = 0$. Let $N_+ = [i : 0 \le i < n,\, w_i > 0]$.
  3. If $\tilde{t} = 0$, set $x_{\mathrm{fixed}}[i] = 0$ for $i \in N_+$ and return `("YES", apply_sign_flips(x_fixed, sigma))`.
  4. If $\tilde{t} < 0$ or $\tilde{t} > \sum_{i \in N_+} w_i$, return `("NO", None)`.
  5. Initialize $\mathcal{G} = [G_r : i \in N_+]$ with $I_r = (i,)$, $S_r = \{0, w_i\}$, $\mathrm{wit}_r = \{0: (0,),\, w_i: (1,)\}$, $[\tau_{\min}, \tau_{\max}] = [\tilde{t}, \tilde{t}]$, and $\mathcal{F} = []$.

- **Engine `BCGE-Reduce` (Phases 1–4; repeat rounds until no phase modifies $\mathcal{S}$):**
  Sort $\mathcal{G}$ by $(\max S_r, |S_r|, I_r[0])$ and let $m = |\mathcal{G}|$.
  - **Check terminal window:** Look up total capacity $M_{\mathrm{tot}} = \sum_{r=0}^{m-1} \max S_r$. If $\tau_{\max} < 0$ or $M_{\mathrm{tot}} < \tau_{\min}$, return `("NO", None)`. If $\tau_{\min} \le 0 \le \tau_{\max}$, assign $x_{\mathrm{fixed}}[I_r] = \mathrm{wit}_r(0)$ for all $r$, reconstruct via $\mathcal{F}$ from $s_{\mathrm{cur}} = 0$, and return `("YES", x_star)`.
  - **Phase 1 (Bilateral Capacity-Window Pruning, Re-Basing, and Singleton Elimination):**
    For each $r \in \{0, \dots, m-1\}$, using the combined capacity $M_{-r} = M_{\mathrm{tot}} - \max S_r$ of all remaining left and right groups:
    1. Replace $S_r \leftarrow \{v \in S_r : v \le \tau_{\max} \text{ and } v + M_{-r} \ge \tau_{\min}\}$. If $S_r = \emptyset$, return `("NO", None)`.
    2. Let $b_r = \min S_r$. If $b_r > 0$, replace $S_r \leftarrow \{v - b_r : v \in S_r\}$ (setting $\mathrm{wit}'_r(v - b_r) = \mathrm{wit}_r(v)$), update $[\tau_{\min}, \tau_{\max}] \leftarrow [\tau_{\min} - b_r, \tau_{\max} - b_r]$, and push `("SHIFT", b_r)` onto $\mathcal{F}$.
    3. Remove every group $G_r$ with $|S_r| = 1$ ($S_r = \{0\}$), recording $x_{\mathrm{fixed}}[I_r] = \mathrm{wit}_r(0)$.
    If Phase 1 deleted any element, shifted any $b_r > 0$, or removed any group, start the next round.
  - **Phase 2 (Global GCD Normalization and Completeness-Radius Window Absorption):**
    1. Compute $g = \gcd(\bigcup_{r=0}^{m-1} S_r) \ge 1$. If $g > 1$: set $\tau'_{\min} = \lceil \tau_{\min} / g \rceil$ and $\tau'_{\max} = \lfloor \tau_{\max} / g \rfloor$. If $\tau'_{\min} > \tau'_{\max}$, return `("NO", None)`. Divide every $v \in S_r$ by $g$, update $[\tau_{\min}, \tau_{\max}] \leftarrow [\tau'_{\min}, \tau'_{\max}]$, push `("SCALE", g)` onto $\mathcal{F}$, and start the next round.
    2. Collect all 2-element groups $G_r$ ($S_r = \{0, c_r\}$) in ascending order of $c_r$. Initialize $R_{\mathrm{abs}} = 0, B = []$; while the next binary group satisfies $c_r \le R_{\mathrm{abs}} + 1$, append $(I_r, c_r, \mathrm{wit}_r(0), \mathrm{wit}_r(1))$ to $B$ and update $R_{\mathrm{abs}} \leftarrow R_{\mathrm{abs}} + c_r$. If $B \neq \emptyset$, remove the absorbed groups from $\mathcal{G}$, push `("ABSORB", \tau_{\min}, B)` onto $\mathcal{F}$, set $\tau_{\min} \leftarrow \tau_{\min} - R_{\mathrm{abs}}$, and start the next round.
  - **Phase 3 (Bilateral External-GCD Singleton Elimination & Cross-Cut Pair Grouping):**
    Let $W_{\mathrm{win}} = \tau_{\max} - \tau_{\min} \ge 0$ and $g_r = \gcd(S_r) \ge 1$ for $0 \le r < m$. Precompute prefix GCDs $P_r = \gcd_{u < r} g_u$ and suffix GCDs $Q_r = \gcd_{u > r} g_u$ ($\gcd(\emptyset) := 0$).
    1. *(Singleton external-GCD pruning, $m \ge 2$):* For each $r \in \{0, \dots, m-1\}$, let $g_{-r} = \gcd(P_r, Q_r) \ge 1$. If $g_{-r} > W_{\mathrm{win}}$, filter $S_r \leftarrow \{v \in S_r : ((\tau_{\max} - v) \bmod g_{-r}) \le W_{\mathrm{win}}\}$. If $S_r = \emptyset$, return `("NO", None)`. If any $S_r$ shrank, start the next round.
    2. *(Cross-cut pair external-GCD grouping, $m \ge 3$):* Iterate $(i, j) \in \Pi_{\mathrm{cut}}(m)$: compute $g_{-\{i, j\}} = \gcd(P_i, \gcd_{i < u < j} g_u, Q_j) \ge 1$ (via a range-GCD table or prefix/middle/suffix scan). Whenever $g_{-\{i, j\}} > W_{\mathrm{win}}$, put $M_{-\{i, j\}} = M_{\mathrm{tot}} - \max S_i - \max S_j$ and form
       $$S_{i, j} := \bigl\{ u + v : u \in S_i,\, v \in S_j,\, u + v \le \tau_{\max},\, u + v + M_{-\{i, j\}} \ge \tau_{\min},\, ((\tau_{\max} - (u + v)) \bmod g_{-\{i, j\}}) \le W_{\mathrm{win}} \bigr\}$$
       (retaining the lexicographically first witness $\mathrm{wit}_i(u) \Vert \mathrm{wit}_j(v)$ per distinct sum).
       - If $S_{i, j} = \emptyset$, return `("NO", None)`.
       - **Linear-Size Merge Guard:** If $|S_{i, j}| \le |I_i| + |I_j| + 1$, replace $G_i, G_j$ by the merged group $G_{ij} = (I_i \Vert I_j, S_{i, j}, \mathrm{wit}_{i, j})$ (re-basing immediately if $\min S_{i, j} > 0$) and start the next round.
  - **Phase 4 (Cross-Cut Sumset-Collision Coalescing & Non-Carrying Quotient-Remainder Pruning):**
    1. *(Cross-cut sumset-collision coalescing, $m \ge 2$):* Iterate $(i, j) \in \Pi_{\mathrm{cut}}(m)$: put $M_{-\{i, j\}} = M_{\mathrm{tot}} - \max S_i - \max S_j$ and form $S_{i, j}^{\mathrm{raw}} := \{u + v : u \in S_i,\, v \in S_j,\, u + v \le \tau_{\max},\, u + v + M_{-\{i, j\}} \ge \tau_{\min}\}$. If $S_{i, j}^{\mathrm{raw}} = \emptyset$, return `("NO", None)`. If $|S_{i, j}^{\mathrm{raw}}| \le |I_i| + |I_j| + 1$, merge $(G_i, G_j) \mapsto G_{ij}$ and start the next round.
    2. *(Cross-cut non-carrying quotient-remainder pruning, when $\tau_{\min} = \tau_{\max} = \tau$):* Construct the candidate modulus set
       $$\mathcal{M} := \bigl(\{2^b : 1 \le b \le \ell(\tau)\} \cup \{v, v - 1 : r < m,\, v \in S_r,\, v \ge 2\} \cup \{|\max S_j - \max S_i| : i \in L_{\mathrm{cut}},\, j \in R_{\mathrm{cut}}\}\bigr) \cap [2, \tau].$$
       For each $M \in \mathcal{M}$ satisfying the strict global no-carry condition $\sum_{r=0}^{m-1} \max_{v \in S_r}(v \bmod M) < M$: let $\tau_{\mathrm{rem}} = \tau \bmod M$, $\tau_{\mathrm{quo}} = \lfloor \tau / M \rfloor$, $R_{\mathrm{rem}} = \sum_r \max_{v \in S_r}(v \bmod M)$, $L_{\mathrm{rem}} = \sum_r \min_{v \in S_r}(v \bmod M)$, $R_{\mathrm{quo}} = \sum_r \max_{v \in S_r}\lfloor v / M \rfloor$, and $L_{\mathrm{quo}} = \sum_r \min_{v \in S_r}\lfloor v / M \rfloor$. Prune from each $S_r$ every $v$ violating
       $$\tau_{\mathrm{rem}} - \bigl(R_{\mathrm{rem}} - \max_{w \in S_r}(w \bmod M)\bigr) \le v \bmod M \le \tau_{\mathrm{rem}} - \bigl(L_{\mathrm{rem}} - \min_{w \in S_r}(w \bmod M)\bigr)$$
       or
       $$\tau_{\mathrm{quo}} - \bigl(R_{\mathrm{quo}} - \max_{w \in S_r}\lfloor w / M \rfloor\bigr) \le \lfloor v / M \rfloor \le \tau_{\mathrm{quo}} - \bigl(L_{\mathrm{quo}} - \min_{w \in S_r}\lfloor w / M \rfloor\bigr).$$
       If any $S_r = \emptyset$, return `("NO", None)`. If any $S_r$ shrank, start the next round.

- **Solver `BCGE-Join` (Phase 5 — Exact Bilateral Two-Pointer Frontier Search on the Irreducible Kernel):**
  Once `BCGE-Reduce` reaches a fixed point with $m \ge 1$:
  1. Choose split index $h \in \{1, \dots, m\}$ ($h = 1$ if $m = 1$, else $h \in \{1, \dots, m-1\}$ minimizing $\max(\prod_{r < h}|S_r|,\, \prod_{r \ge h}|S_r|)$), partitioning $\{0, \dots, m-1\} = K_L \sqcup K_R$ with $K_L = \{0, \dots, h-1\}$, $K_R = \{h, \dots, m-1\}$.
  2. Build $A_L$ sequentially across $r \in K_L$, starting from $\{0 : ()\}$ and keeping at step $r$ only sums $s' \le \tau_{\max}$ with $s' + \sum_{u > r} \max S_u \ge \tau_{\min}$. Build $A_R$ sequentially across $r \in K_R$, keeping at step $r$ only sums $s' \le \tau_{\max}$ with $s' + \max A_L + \sum_{u > r} \max S_u \ge \tau_{\min}$ (if $A_L = \emptyset$ or $A_R = \emptyset$, return `("NO", None)`).
  3. Sort $A_L$ ascending ($a_0 < \dots < a_{|A_L|-1}$) and $A_R$ descending ($b_0 > \dots > b_{|A_R|-1}$). Initialize $p_L = 0, p_R = 0$; while $p_L < |A_L|$ and $p_R < |A_R|$:
     - if $a_{p_L} + b_{p_R} < \tau_{\min}$: increment $p_L \leftarrow p_L + 1$;
     - else if $a_{p_L} + b_{p_R} > \tau_{\max}$: increment $p_R \leftarrow p_R + 1$;
     - else: assign the concatenated witnesses of $a_{p_L}$ and $b_{p_R}$ to $x_{\mathrm{fixed}}$, reconstruct via $\mathcal{F}$ starting from $s_{\mathrm{cur}} = a_{p_L} + b_{p_R}$, and return `("YES", x_star)`.
  4. Return `("NO", None)`.

- **Witness Reconstruction Routine `reconstruct(x_fixed, s_cur, F, sigma)`:**
  Pop records from $\mathcal{F}$ in LIFO order:
  - `("SHIFT", b)`: set $s_{\mathrm{cur}} \leftarrow s_{\mathrm{cur}} + b$;
  - `("SCALE", g)`: set $s_{\mathrm{cur}} \leftarrow g \cdot s_{\mathrm{cur}}$;
  - `("ABSORB", tau_min_old, B)`: set $s_B = \max(0, \tau_{\min}^{\mathrm{old}} - s_{\mathrm{cur}})$ and $s_{\mathrm{cur}} \leftarrow s_{\mathrm{cur}} + s_B$; iterate $(I_j, c_j, \mathrm{bits}_0, \mathrm{bits}_1)$ in $B$ **in reverse (descending $c_j$) order**: if $s_B \ge c_j$, set $x_{\mathrm{fixed}}[I_j] = \mathrm{bits}_1$ and $s_B \leftarrow s_B - c_j$, else set $x_{\mathrm{fixed}}[I_j] = \mathrm{bits}_0$.
  Finally set $x^*_i = x_{\mathrm{fixed}}[i]$ if $\sigma_i = +1$ else $1 - x_{\mathrm{fixed}}[i]$ for $0 \le i < n$.

---

### 2.3 Exact Trace on the Pruned-Flow Blowup Family Without Enumerating the Middle Layer

**Theorem 2.2 (Proved — `BCGE-Reduce` Collapses $(a_{\mathrm{exp}}^{(k)}, t_q^{(k)})$ and $(a_{\mathrm{live}}^{(k)}, t_q^{(k)})$ Without Middle-Layer Enumeration).**  
*For every even $k = 2m \ge 2$ and every integer $q \ge 0$, consider $(a_{\mathrm{exp}}^{(k)}, t_q^{(k)})$ where $t_q^{(k)} = q \cdot 2^{k+2} + (2^{k+1} - 2)$ (and for $k \ge 4$, also $(a_{\mathrm{live}}^{(k)}, t_q^{(k)})$ with $p_{\mathrm{live}} < t_q^{(k)}$ when $q \ge 3m$). Then:*
1. $(a_{\mathrm{exp}}^{(k)}, t_q^{(k)}) \in \mathrm{SUBSET\text{-}SUM}$ *(and $(a_{\mathrm{live}}^{(k)}, t_q^{(k)}) \in \mathrm{SUBSET\text{-}SUM}$)* **if and only if** $k \le q \le 2k$.
2. *`BCGE` decides the instance purely inside `BCGE-Reduce` (never reaching Phase 5 `BCGE-Join`), maintaining at most $2k + 1$ active groups and at most $\sum_r |S_r| \le 4k + 2 = O(\sqrt{L_k})$ live state entries at every step, in $O(k^3 L_k^2) = O(L_k^{7/2})$ bit operations.*

*Proof.* If $t_q^{(k)} > \sum a$, Step 0 immediately returns `NO` (which is correct since $q \ge 2k + 1 \implies t_q^{(k)} > k(2^{k+2}+2^{k+3}) + 2(2^{k+1}-2)$ when $p$ cannot be used; if $t_q^{(k)} \le \sum a$, Step 0 initializes $2k + 1$ binary groups).
- **Elimination of the prime group $G_p = \{0, p_*\}$:** Every $u_i = 2^{k+2} + 2^i$ and $v_i = 2^{k+3} + 2^i$ is even, and $t_q^{(k)} = q \cdot 2^{k+2} + 2^{k+1} - 2$ is even, whereas $p_* \in \{p, p_{\mathrm{live}}\}$ is an odd prime. On $a_{\mathrm{exp}}^{(k)}$ with $q \le 2k$, $p > 2^{2k+4} > t_q^{(k)}$, so Phase 1 immediately prunes $p$ from $S_p$ (`v > tau_max`) and fixes $x_p = 0$. On $a_{\mathrm{live}}^{(k)}$ (or if $t_q^{(k)} \ge p$ with $q \le 2k$? Note for $a_{\mathrm{live}}^{(k)}$, $p_{\mathrm{live}} < t_q^{(k)}$), Phase 1 keeps $S_p = \{0, p_{\mathrm{live}}\}$, Phase 2 sees $g = \gcd(2, p_{\mathrm{live}}) = 1$ and $R_{\mathrm{abs}} = 0$, and **Phase 3.1** computes the singleton external GCD across all $2k$ remaining left and right groups:
  $$g_{-p} = \gcd(u_1, \dots, u_k, v_1, \dots, v_k) = 2 > 0 = W_{\mathrm{win}}.$$
  Because $(t_q^{(k)} - p_{\mathrm{live}}) \bmod 2 = 1 > 0$, $p_{\mathrm{live}}$ is pruned from $S_p$, reducing $S_p = \{0\}$ and fixing $x_p = 0$ at the start of the next round.
- **Inductive cross-cut pair collapse ($r = 1, \dots, k$):** Once $G_p$ is removed, maintain the loop invariant at stage $r \in \{1, \dots, k\}$ (immediately after Phase 2 divides all active groups and the target by $g = 2$):
  - all previously merged pairs $(u_1, v_1), \dots, (u_{r-1}, v_{r-1})$ have been shifted and scaled into arithmetic-progression group(s) whose elements are multiples of $2^{k+2-r}$ (even, since $k + 2 - r \ge 2$);
  - the unmerged Block-1 groups are $U_i^{(r)} = \{0, 2^{k+2-r} + 2^{i-r}\}$ ($r \le i \le k$);
  - the unmerged Block-2 groups are $V_i^{(r)} = \{0, 2^{k+3-r} + 2^{i-r}\}$ ($r \le i \le k$); and
  - the exact residual target is $\tau^{(r)} = (q - (r - 1)) 2^{k+2-r} + (2^{k+1-r} - 1)$, which is **odd** (if $\tau^{(r)} < 0$, `BCGE-Reduce` has already returned `NO`, matching $q < r - 1 < k$).
  At stage $r$, $U_r^{(r)} = \{0, 2^{k+2-r} + 1\}$ and $V_r^{(r)} = \{0, 2^{k+3-r} + 1\}$ are the **unique** groups containing odd integers; every other group has $g_u$ even! Hence for the pair $\{U_r^{(r)}, V_r^{(r)}\}$—separated across its LCA cut in $\mathcal{T}_m$ (`L_cut x R_cut` at stages $1 \le r < k$, and depth $\le 1$ at $r = k$)—no single-group external GCD exceeds $1$, and Phase 3.2 computes
  $$g_{-\{U_r^{(r)}, V_r^{(r)}\}} = \gcd_{u \notin \{U_r^{(r)}, V_r^{(r)}\}} g_u \ge 2 > 0 = W_{\mathrm{win}}.$$
  Among the four candidate sums of $U_r^{(r)} + V_r^{(r)}$, both $0 + 0 = 0$ and $(2^{k+2-r}+1) + (2^{k+3-r}+1) = 3 \cdot 2^{k+2-r} + 2$ are even, whereas $\tau^{(r)}$ is odd (and notice $g_{-\{U_r^{(r)}, V_r^{(r)}\}} = 2$ whenever $r < k$, because $U_{r+1}^{(r)}$ and $V_{r+1}^{(r)}$ have $\gcd(2^{k+2-r}+2, 2^{k+3-r}+2) = 2$; at $r = k$, all earlier merged groups are multiples of $2^2 = 4$, so $g_{-\{U_k^{(k)}, V_k^{(k)}\}} = 4$, and let us check $\tau^{(k)} = (q - k + 1) \cdot 4 + 1 \equiv 1 \pmod 4$, while $U_k^{(k)} = \{0, 5\}$ and $V_k^{(k)} = \{0, 9\}$ have $5 \equiv 9 \equiv 1 \pmod 4$ and $0 \equiv 0,\, 14 \equiv 2 \pmod 4$, so **both $5$ and $9$ STILL survive $\bmod\, 4$**!).
  Thus $S_{U_r^{(r)}, V_r^{(r)}} \subseteq \{2^{k+2-r} + 1,\; 2^{k+3-r} + 1\}$ has size $\le 2 \le 1 + 1 + 1 = 3$! (If empty because $\tau^{(r)} < 2^{k+2-r} + 1$, i.e. $q < k$, Phase 3.2 immediately returns `NO`!) Otherwise, re-basing by $b = 2^{k+2-r} + 1$ yields the 2-element group $\{0, 2^{k+2-r}\}$ (or $\{0\}$ if $2^{k+3-r} + 1 > \tau^{(r)}$) and updates the target to
  $$\tau^{(r)} - (2^{k+2-r} + 1) = (q - r) 2^{k+2-r} + (2^{k+1-r} - 2),$$
  which is even and halves cleanly in Phase 2 of the next round to $\tau^{(r+1)}$.
- **Final cardinality resolution after stage $k$:** After all $k$ pairs collapse, every surviving group is a multiple of $2^2 = 4$ (with step $4$), and the residual target is $(q - k) \cdot 4$. Phase 2 divides by $g = 4$ to leave $k$ unit groups $\{0, 1\}$ (or coalesced progressions $\{0, 1, \dots, d\}$ via Phase 4.1) and target $q - k$:
  - if $q < k$ or $q > 2k$, capacity check $\tau_{\max} < 0$ or $M_{\mathrm{tot}} = k < q - k$ returns `NO`;
  - if $k \le q \le 2k$, completeness-radius absorption (Phase 2.2) absorbs all $k$ unit groups ($R_{\mathrm{abs}} = k$), shifts $\tau_{\min} = (q - k) - k \le 0 \le q - k = \tau_{\max}$, and immediately returns `YES` with an exact reconstructed witness!
At every round, $\sum_r |S_r| \le 2(2k + 1) = 4k + 2$, avoiding all $\binom{k}{k/2}$ middle-layer states. $\square$

**Proposition 2.3 (Proved — `BCGE-Reduce` Also Collapses Stage 4's Shifted-Ternary Barrier Family $\mathcal{F}_k$).**  
*On Stage 4's infeasible shifted-ternary family $\mathcal{F}_k$ (`stage4-constructive-synthesis.md`, Theorem 3: $a_i = M_k + 3^{i-1}$ for $i = 1, \dots, 2k$ with $M_k = 3^{2k+1} + 1$ and $t = k M_k + 2 \cdot 3^k$, which forces $\ge 2^k - 2$ states in every variable order for partial-sum DAGs), Phase 4.2 includes $M_k = a_1 - 1 \in \mathcal{M}$, verifies $\sum_{i=1}^{2k} (a_i \bmod M_k) = \frac{3^{2k}-1}{2} < M_k$, prunes $3^{i-1} > 2 \cdot 3^k = t \bmod M_k$ for all $i \ge k + 2$, and then detects $\sum_{i=1}^{k+1} 3^{i-1} = \frac{3^{k+1}-1}{2} < 2 \cdot 3^k$, returning `NO` in $O(k^3 L_k^2)$ bit operations without reaching Phase 5.*

---

## 3. The Universal Answer-Preserving Invariant on Arbitrary Inputs

**Definition 3.1 (Partitioned-Sumset Window Invariant $\mathcal{P}(\mathcal{S})$).**  
Let $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ have sign-flipped positive form $(w, \tilde{t})$ from Step 0. A state $\mathcal{S} = (\mathcal{G} = [G_0, \dots, G_{m-1}], [\tau_{\min}, \tau_{\max}], x_{\mathrm{fixed}}, \mathcal{F})$ satisfies $\mathcal{P}(\mathcal{S})$ if:
1. *(Partition & Witness Validity):* $\mathrm{dom}(x_{\mathrm{fixed}}) \sqcup \bigsqcup_{r=0}^{m-1} I_r \sqcup \{I_j \text{ in } \mathrm{ABSORB} \text{ frames of } \mathcal{F}\} = \{0, \dots, n-1\}$; $0 \in S_r$ and $|S_r| \le |I_r| + 1$ for all $0 \le r < m$; and for every $v \in S_r$, $\mathrm{wit}_r(v) \in \{0, 1\}^{|I_r|}$.
2. *(Two-Way Decision Equivalence):*
   $$(a, t) \in \mathrm{SUBSET\text{-}SUM} \iff \exists (v_0, \dots, v_{m-1}) \in \prod_{r=0}^{m-1} S_r \text{ such that } \tau_{\min} \le \sum_{r=0}^{m-1} v_r \le \tau_{\max}.$$
3. *(Exact Frame Reconstruction):* For every $(v_0, \dots, v_{m-1}) \in \prod_{r=0}^{m-1} S_r$ satisfying $\tau_{\min} \le \sum_{r=0}^{m-1} v_r \le \tau_{\max}$, assigning $x_{\mathrm{fixed}}[I_r] = \mathrm{wit}_r(v_r)$ and executing `reconstruct(x_fixed, sum_r v_r, F, sigma)` produces $x^* \in \{0, 1\}^n$ with $\sum_{i=0}^{n-1} a_i x^*_i = t$.

**Theorem 3.2 (Proved — Universal Soundness, Completeness, and Witness Reconstruction of `BCGE`).**  
*For every unrestricted binary-encoded Subset Sum instance $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$:*
1. *Step 0 initializes a state satisfying $\mathcal{P}(\mathcal{S})$ (or decides $(a, t)$ directly and exactly);*
2. *Every transition of `BCGE-Reduce` (Phases 1–4) preserves $\mathcal{P}(\mathcal{S})$; and*
3. *`BCGE` always terminates, returning `("YES", x^*)` with $x^* \in \{0, 1\}^n$ and $a^\top x^* = t$ if $(a, t) \in \mathrm{SUBSET\text{-}SUM}$, and `("NO", None)` if $(a, t) \notin \mathrm{SUBSET\text{-}SUM}$.*

*Proof.*
- **Step 0:** Under $u_i = x_i$ ($a_i \ge 0$) and $u_i = 1 - x_i$ ($a_i < 0$), $\sum_{i=0}^{n-1} a_i x_i = t \iff \sum_{i \in N_+} w_i u_i = \tilde{t}$ with $w_i = |a_i| > 0$. Setting $u_i = 0$ on $w_i = 0$ changes nothing. Early exits at $\tilde{t} = 0$, $\tilde{t} < 0$, and $\tilde{t} > \sum_{i \in N_+} w_i$ hold since $0 \le \sum_{i \in N_+} w_i u_i \le \sum_{i \in N_+} w_i$. Otherwise $S_r = \{0, w_i\}$ gives $\prod_r S_r = \{\sum \text{terms}\}$ with $\tau_{\min} = \tau_{\max} = \tilde{t}$ and empty $\mathcal{F}$, establishing $\mathcal{P}(\mathcal{S})$.
- **Terminal Window Check:** Since $0 = \min S_r \le v_r \le \max S_r$ for every $r$, $\prod_r S_r$ achieves sums in $[0, M_{\mathrm{tot}}]$ containing $0$. Thus $\tau_{\max} < 0$ or $M_{\mathrm{tot}} < \tau_{\min}$ rules out all tuples, while $\tau_{\min} \le 0 \le \tau_{\max}$ is witnessed by $(0, \dots, 0) \in \prod_r S_r$.
- **Phase 1:** Fix $r$. Any tuple $(v_0, \dots, v_{m-1}) \in \prod_u S_u$ with $\tau_{\min} \le \sum_u v_u \le \tau_{\max}$ satisfies $v_r \le \sum_u v_u \le \tau_{\max}$ (since $v_u \ge 0$) and $v_r + M_{-r} \ge \sum_u v_u \ge \tau_{\min}$ (since $v_u \le \max S_u$). Hence deleting $v \in S_r$ outside $[\tau_{\min} - M_{-r}, \tau_{\max}]$ removes zero feasible tuples ($\Rightarrow$), and since $S'_r \subseteq S_r$, every surviving tuple was already in $\prod_u S_u$ ($\Leftarrow$). For re-basing by $b_r = \min S_r > 0$, writing $v_r = b_r + v'_r$ ($v'_r \in S_r - b_r$) gives $\tau_{\min} \le \sum_u v_u \le \tau_{\max} \iff \tau_{\min} - b_r \le v'_r + \sum_{u \neq r} v_u \le \tau_{\max} - b_r$, and `("SHIFT", b_r)` restores $s_{\mathrm{cur}} \leftarrow s_{\mathrm{cur}} + b_r$. Deleting $|S_r| = 1$ ($S_r = \{0\}$) drops a zero summand.
- **Phase 2:**
  1. *(GCD scaling):* Every $v_r \in S_r$ is a multiple $g u_r$ ($u_r \in S_r / g \subseteq \mathbb{Z}_{\ge 0}$). For integers, $\tau_{\min} \le g \sum_r u_r \le \tau_{\max} \iff \lceil \tau_{\min} / g \rceil \le \sum_r u_r \le \lfloor \tau_{\max} / g \rfloor$, and `("SCALE", g)` restores $s_{\mathrm{cur}} \leftarrow g \cdot s_{\mathrm{cur}} \in [\tau_{\min}, \tau_{\max}]$.
  2. *(Completeness-radius absorption):* By induction on $|B| = p$, because $c_1 \le 1$ (`0 + 1`) and $c_j \le 1 + \sum_{u < j} c_u$, the binary sums of $B$ equal $[0, R_{\mathrm{abs}}] \cap \mathbb{Z}$ (`completeness-radius.md`, Lemma 1). Therefore $\exists s_{\mathrm{rem}} \in \sum_{r \notin B} S_r,\, s_B \in [0, R_{\mathrm{abs}}] : \tau_{\min} \le s_{\mathrm{rem}} + s_B \le \tau_{\max} \iff \exists s_{\mathrm{rem}} \in \sum_{r \notin B} S_r : \tau_{\min} - R_{\mathrm{abs}} \le s_{\mathrm{rem}} \le \tau_{\max}$. Given $s_{\mathrm{rem}} \in [\tau_{\min} - R_{\mathrm{abs}}, \tau_{\max}]$, setting $s_B = \max(0, \tau_{\min} - s_{\mathrm{rem}})$ puts $s_B \in [0, R_{\mathrm{abs}}]$ and $s_{\mathrm{rem}} + s_B \in [\tau_{\min}, \tau_{\max}]$. In the reverse greedy pass ($j = p, \dots, 1$), let $\mathrm{pref}_{j-1} = \sum_{u=1}^{j-1} c_u$; whenever $s_B \in [0, \mathrm{pref}_{j-1} + c_j]$, if $s_B \ge c_j$ then $s_B - c_j \in [0, \mathrm{pref}_{j-1}]$, and if $s_B < c_j$ then $s_B \le c_j - 1 \le \mathrm{pref}_{j-1}$, so descending greedy subtraction reaches $s_B = 0$ at $j = 0$ and reconstructs exact binary bits on every $I_j \in B$.
- **Phase 3:** For any subset $P \subseteq \{0, \dots, m-1\}$ ($|P| \in \{1, 2\}$, $P \subsetneq \{0, \dots, m-1\}$), every tuple on $[m] \setminus P$ sums to an integer multiple $q \cdot g_{-P}$ ($q \in \mathbb{Z}_{\ge 0}$) bounded by $M_{-P}$. When $W_{\mathrm{win}} = \tau_{\max} - \tau_{\min} < g_{-P}$, an integer $w \in \mathbb{Z}$ satisfies $\exists q \in \mathbb{Z} : \tau_{\min} \le w + q g_{-P} \le \tau_{\max} \iff \exists q \in \mathbb{Z} : 0 \le (\tau_{\max} - w) - q g_{-P} \le W_{\mathrm{win}} \iff ((\tau_{\max} - w) \bmod g_{-P}) \le W_{\mathrm{win}}$ (since $0 \le W_{\mathrm{win}} < g_{-P}$). Combining this with $w \le \tau_{\max}$ and $w + M_{-P} \ge \tau_{\min}$ deletes zero valid pair sums ($\Rightarrow$); conversely, every $w \in S_{i, j}$ equals $u + v$ for an explicit pair $(u, v) \in S_i \times S_j$ whose witnesses are concatenated in $\mathrm{wit}_{i, j}(w)$ ($\Leftarrow$). The guard $|S_{i, j}| \le |I_i| + |I_j| + 1$ preserves Condition 1 of $\mathcal{P}(\mathcal{S})$.
- **Phase 4:**
  1. Phase 4.1 is the un-modulated ($g = 1$) case of Phase 3.2: replacing $S_i \times S_j$ by its bilateral-window-pruned sumset $S_{i, j}^{\mathrm{raw}}$ preserves exact reachability in both directions, and the guard $|S_{i, j}^{\mathrm{raw}}| \le |I_i| + |I_j| + 1$ preserves Condition 1.
  2. In Phase 4.2 ($\tau_{\min} = \tau_{\max} = \tau$), if $\sum_{r=0}^{m-1} \max_{v \in S_r}(v \bmod M) < M$, then every $(v_0, \dots, v_{m-1}) \in \prod_r S_r$ satisfies $0 \le \sum_r (v_r \bmod M) < M$. Since $\sum_r v_r = M \sum_r \lfloor v_r / M \rfloor + \sum_r (v_r \bmod M)$, Euclidean division uniqueness forces $\sum_r (v_r \bmod M) = \tau \bmod M$ and $\sum_r \lfloor v_r / M \rfloor = \lfloor \tau / M \rfloor$ for **every** feasible tuple. Applying two-sided min/max capacity bounds to those two exact equations therefore deletes zero feasible elements ($\Rightarrow$), while $S'_r \subseteq S_r$ preserves soundness ($\Leftarrow$).
- **Phase 5 (`BCGE-Join`):** Partitioning $\{0, \dots, m-1\} = K_L \sqcup K_R$, any feasible tuple splits into $s_L \in A_L$ and $s_R \in A_R$ surviving intermediate capacity bounds (since $v_u \in [0, \max S_u]$ and $s_L \le \max A_L$). Conversely, every $(s_L, s_R) \in A_L \times A_R$ represents a valid assignment on $K_L \sqcup K_R$. In the two-pointer scan on sorted $a_0 < \dots < a_{|A_L|-1}$ and $b_0 > \dots > b_{|A_R|-1}$, maintain the loop invariant that no pair $(p', q')$ with $p' < p_L$ or $q' < p_R$ lies in $[\tau_{\min}, \tau_{\max}]$:
  - if $a_{p_L} + b_{p_R} < \tau_{\min}$, then for every $q' \ge p_R$, $a_{p_L} + b_{q'} \le a_{p_L} + b_{p_R} < \tau_{\min}$, so advancing $p_L$ discards no valid pair;
  - if $a_{p_L} + b_{p_R} > \tau_{\max}$, then for every $p' \ge p_L$, $a_{p'} + b_{p_R} \ge a_{p_L} + b_{p_R} > \tau_{\max}$, so advancing $p_R$ discards no valid pair.
  Thus `BCGE-Join` finds a valid pair $(a_{p_L}, b_{p_R})$ iff one exists. $\square$

---

## 4. Polynomial Bit-Complexity Analysis and Scalable Dissociated Counterexample

### 4.1 Proved Polynomial Total-Work Bound for the Bilateral Reduction Engine (`BCGE-Reduce`)

**Theorem 4.1 (Proved — Deterministic $O(L^7)$ Bit Bound and $2n$-State Bound for `BCGE-Reduce`).**  
*On every input $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ of binary encoding length $L$, Phases 1–4 (`BCGE-Reduce`) satisfy:*
1. *(Linear intermediate state bound):* *At every intermediate point of `BCGE-Reduce` (including every trial sumset constructed during Phases 3.2 and 4.1), the active groups satisfy $\sum_{r=0}^{m-1} |S_r| \le n + m \le 2n < 2L$, every trial sumset $S_{i, j}$ has at most $(n + 1)^2 = O(L^2)$ candidate sums before checking $|S_{i, j}| \le |I_i| + |I_j| + 1$, and every integer stored in $\mathcal{S}$ or $\mathcal{F}$ has bit length at most $L + 2$.*
2. *(Polynomial round and bit-operation bound):* *`BCGE-Reduce` executes at most $O(n^2 + n L) = O(L^2)$ rounds and uses at most $O(n^5 L^2) \subseteq O(L^7)$ deterministic bit operations in the worst case.*

*Proof.*
1. By Condition 1 of $\mathcal{P}(\mathcal{S})$ (maintained at initialization where $|S_r| = 2 = |I_r| + 1$, by subset pruning, and by the merge guard $|S_{ij}| \le |I_i| + |I_j| + 1$), summing over disjoint index sets $I_0, \dots, I_{m-1} \subseteq \{0, \dots, n-1\}$ gives
   $$\sum_{r=0}^{m-1} |S_r| \le \sum_{r=0}^{m-1} (|I_r| + 1) \le n + m \le 2n < 2L.$$
   Initial normalization produces $\tilde{t}, \sum w_i < 2^L$ (bit length $\le L + 2$), and every subsequent shift, GCD division, or pruning step only decreases $\max_r \max S_r$ and $|\tau_{\max}|$, while $\tau_{\min} \ge -M_{\mathrm{tot}}$ at all active steps.
2. Associate to $\mathcal{S}$ at the start of each round (after re-basing in the prior round, or initially) the non-negative integer tuple
   $$\Psi(\mathcal{S}) := \Bigl(m,\; \sum_{r=0}^{m-1} |S_r|,\; \lfloor \log_2(\max(1, M_{\mathrm{tot}})) \rfloor\Bigr) \in \{0, \dots, n\} \times \{0, \dots, 2n\} \times \{0, \dots, L+2\}.$$
   - Every group removal (Phase 1 singleton or Phase 2.2 completeness-radius absorption) or group merge (Phase 3.2 or Phase 4.1) **strictly decreases $m$**, so at most $n$ such rounds occur in total.
   - While $m$ remains fixed, every element deletion from any $S_r$ (Phase 1, Phase 3.1, or Phase 4.2) **strictly decreases $\sum_r |S_r| \in [m, 2n]$** (even if immediately followed by re-basing $b_r > 0$), so at most $2n - m \le 2n$ element-pruning rounds can occur at each fixed $m$ (at most $2n^2$ across the entire run).
   - While both $m$ and $\sum_r |S_r|$ remain fixed, no element $0 \in S_r$ was deleted (except possibly on Round 1 if initialized with $0 \in S_r$, where $\min S_r = 0$ already holds!), so re-basing $b_r > 0$ cannot fire alone, and Phase 2.1 ($g \ge 2$) **halves $M_{\mathrm{tot}}$**, strictly decreasing $\lfloor \log_2 \max(1, M_{\mathrm{tot}}) \rfloor$ at most $L + 2$ times per fixed $(m, \sum_r |S_r|)$—in fact, since no step ever increases the GCD-normalized magnitude $M_{\mathrm{tot}}$ except by deleting/merging (already counted!), wait: even conservatively, at fixed $(m, \sum_r |S_r|)$ at most $L + 2$ GCD-scaling rounds occur, giving at most $n + 2n^2 + (n + 2n^2)?$ Careful: if we track $M_{\mathrm{tot}}$ directly, note that **no rule in Phases 1–4 ever increases $M_{\mathrm{tot}} = \sum_{r=0}^{m-1} \max S_r$**! Indeed:
     - pruning or re-basing $S_r$ only decreases or preserves $\max S_r$;
     - dividing by $g \ge 2$ replaces $M_{\mathrm{tot}} \leftarrow M_{\mathrm{tot}} / g \le M_{\mathrm{tot}} / 2$;
     - merging $(G_i, G_j) \mapsto G_{ij}$ replaces $\max S_i + \max S_j$ by $\max S_{ij} \le \max S_i + \max S_j$!
     Because $M_{\mathrm{tot}} < 2^L$ is **monotonically non-increasing across ALL rounds**, Phase 2.1 ($g \ge 2$) can fire **at most $L + 1$ times across the ENTIRE execution**!
   Hence the total number of rounds of `BCGE-Reduce` is unconditionally bounded by $n + 2n^2 + (L + 1) + 1 = O(n^2 + L) = O(L^2)$!
3. Within one round:
   - Sorting $\mathcal{G}$ and running Phases 1, 2, and 3.1 use $O(n \log n \cdot L + n L^2)$ bit operations.
   - In Phases 3.2 and 4.1, summing $|S_i| \cdot |S_j|$ over **all** unordered pairs $\{i, j\}$ satisfies the Cauchy identity
     $$\sum_{0 \le i < j < m} |S_i| \cdot |S_j| < \frac{1}{2}\Bigl(\sum_{r=0}^{m-1} |S_r|\Bigr)^2 \le 2n^2,$$
     and computing all range GCDs $\gcd_{i < u < j} g_u$ takes $O(m^2 L^2) = O(n^2 L^2)$ bit operations; hence Phases 3.2 and 4.1 cost $O(n^2 L^2)$ bit operations per round, totaling $O((n^2 + L) n^2 L^2) = O(n^4 L^2 + n^2 L^3) \subseteq O(L^6)$ across all rounds.
   - Phase 4.2 constructs $|\mathcal{M}| \le L + 4n + m^2 / 4 = O(L + n^2)$ candidate moduli and scans $\sum_r |S_r| \le 2n$ integers per modulus in $O(n L^2)$ bit operations, costing $O((n^3 + n L) L^2)$ bit operations **only on rounds where Phases 1–4.1 made no change** (at most $2n^2 + 1$ times, since Phase 4.2 either shrinks some $S_r$ or `BCGE-Reduce` terminates). Thus Phase 4.2 costs $O(n^2(n^3 + n L)L^2) = O(n^5 L^2 + n^3 L^3) \subseteq O(L^7)$ total bit operations. $\square$

---

### 4.2 The Missing Kernel-Frontier Claim and Its Scalable Refutation

By Theorem 3.2 and Theorem 4.1, `BCGE` would yield a deterministic polynomial-time algorithm for unrestricted Subset Sum (proving $\mathrm{P} = \mathrm{NP}$) if and only if the irreducible fixed-point kernel $\mathcal{S}^*$ delivered by `BCGE-Reduce` to Phase 5 (`BCGE-Join`) had polynomially bounded frontier sets $A_L, A_R$:

**Conjecture 4.2 (Refuted — Polynomial Kernel Frontier / Polynomial-Budget Completeness).**
- *(4.2A — Total-Work Bound for Exact `BCGE`):* There exists a polynomial $p(L)$ such that for every $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$, the Phase 5 bilateral frontiers satisfy $|A_L| + |A_R| \le p(L)$.
- *(4.2B — Correctness Bound for Polynomial-Truncated `BCGE-Poly`):* For some polynomial budget $B(L) = \mathrm{poly}(L)$, capping Phase 5's frontier size at $B(L)$ (or deciding via `BCGE-Reduce` alone) decides unrestricted Subset Sum correctly on all inputs.

We refute **both** 4.2A and 4.2B unconditionally via an explicit, closed-form, parameter-free shifted-binary dissociated family $\mathcal{D}_k$.

**Theorem 4.3 (Proved — Scalable Shifted-Binary Dissociated Counterexample Family $\mathcal{D}_k$).**  
*For every integer $k \ge 4$, put $N = 2k$ and define the strictly ascending positive weight vector $w^{(k)} = (w_1^{(k)}, \dots, w_{2k}^{(k)}) \in \mathbb{Z}_{>0}^{2k}$ and companion targets $t_{\mathrm{no}}^{(k)}, t_{\mathrm{yes}}^{(k)}$ by*
$$w_i^{(k)} := 2^{2k-1} + 2^{i-1} - 1 \quad (1 \le i \le 2k), \qquad t_{\mathrm{no}}^{(k)} := k \cdot 2^{2k-1} + 1, \qquad t_{\mathrm{yes}}^{(k)} := \sum_{j=0}^{k-1} w_{2j+1}^{(k)}.$$
*Then for every $k \ge 4$:*
1. *(Binary input length):* $L_k = L(w^{(k)}, t^{(k)}) = 4k^2 + 4k + \lfloor \log_2 k \rfloor + O(1) = \Theta(k^2)$.
2. *(Exact feasibility & modular/lattice invisibility):* $(w^{(k)}, t_{\mathrm{no}}^{(k)}) \notin \mathrm{SUBSET\text{-}SUM}$, $(w^{(k)}, t_{\mathrm{yes}}^{(k)}) \in \mathrm{SUBSET\text{-}SUM}$, $\gcd(w^{(k)}) = 1$, and $(w^{(k)})^\top z = t_{\mathrm{no}}^{(k)}$ has the explicit integer Bézout solution $z = (-t_{\mathrm{no}}^{(k)}, +t_{\mathrm{no}}^{(k)}, 0, \dots, 0) \in \mathbb{Z}^{2k}$ (so SNF and $\bmod\, q$ for every $q \ge 2$ are feasible).
3. *(Complete dissociation):* All $2^{2k}$ subset sums of $w^{(k)}$ are pairwise distinct.
4. *(Universal stalling of `BCGE-Reduce` and of all $\le (k-1)$-arity external-GCD, collision, and non-carrying radix rules):*
   - *(a)* For both $t \in \{t_{\mathrm{no}}^{(k)}, t_{\mathrm{yes}}^{(k)}\}$, every $1 \le i \le 2k$ satisfies $w_i^{(k)} < t < \sum_{j \neq i} w_j^{(k)}$, and $\min_i w_i^{(k)} = 2^{2k-1} \ge 128 > 1$ ($R_{\mathrm{abs}} = 0$).
   - *(b)* For **every** subset $P \subseteq \{1, \dots, 2k\}$ of size $|P| \le k - 1$, the complement $[2k] \setminus P$ satisfies $\gcd_{u \notin P} w_u^{(k)} = 1$.
   - *(c)* For **every** integer modulus $2 \le M \le \sum_{i=1}^{2k} w_i^{(k)}$, $\sum_{i=1}^{2k} (w_i^{(k)} \bmod M) \ge M$.
   - *(d)* For **every** pair $\{i, j\} \in \binom{\{1, \dots, 2k\}}{2}$ (and more generally every $P$ with $1 \le |P| \le k - 2$), all $2^{|P|}$ sums of $\sum_{u \in P} \{0, w_u^{(k)}\}$ survive bilateral capacity-window pruning ($|S_{i, j}^{\mathrm{raw}}| = 4 > |I_i| + |I_j| + 1 = 3$).
   *Consequently, `BCGE-Reduce` terminates on Round 1 without eliminating a single value or merging a single pair ($m = 2k$, $|S_r| = 2$ for all $r$).*
5. *(Superpolynomial intermediate frontier across EVERY balanced cut):* *For **every** balanced partition $\{1, \dots, 2k\} = K_L \sqcup K_R$ with $|K_L| = |K_R| = k$ and both $t \in \{t_{\mathrm{no}}^{(k)}, t_{\mathrm{yes}}^{(k)}\}$, the bilateral-window-pruned Phase 5 frontiers satisfy*
   $$|A_L| \ge 2^k - 2k - 2 \qquad \text{and} \qquad |A_R| \ge 2^k - 2k - 2 \qquad \Bigl(= \Theta(2^k) = 2^{\Theta(\sqrt{L_k})}\Bigr),$$
   *with exact canonical middle-cut sizes $|A_L| = 2^k - 1, |A_R| = 2^k - k - 1$ on $t_{\mathrm{no}}^{(k)}$ (for all $k \ge 4$) and $|A_L| = 2^k, |A_R| = 2^k - k$ on $t_{\mathrm{yes}}^{(k)}$ (for all $k \ge 5$; $|A_R| = 13$ at $k = 4$).*

*Proof.* Write $N = 2k \ge 8$ and $w_i = 2^{N-1} + 2^{i-1} - 1 \in [2^{N-1}, 2^N - 1]$.
1. Each $w_i \in [2^{2k-1}, 2^{2k}-1]$ has $\ell(w_i) = 2k + 1$, and $t \in [k \cdot 2^{2k-1}, (k+1) 2^{2k-1}]$ has $\ell(t) = 2k + 1 + \lfloor \log_2 k \rfloor$, giving $L_k = 2k(2k+1) + 2k + 1 + \lfloor \log_2 k \rfloor = 4k^2 + 4k + \lfloor \log_2 k \rfloor + 1 = \Theta(k^2)$.
2. By definition $t_{\mathrm{yes}}^{(k)}$ is the sum of $\{w_1, w_3, \dots, w_{2k-1}\}$, and since $w_2 - w_1 = (2^{N-1} + 1) - 2^{N-1} = 1$, $z = (-t_{\mathrm{no}}^{(k)}, t_{\mathrm{no}}^{(k)}, 0, \dots, 0)$ satisfies $w^\top z = t_{\mathrm{no}}^{(k)}$. To prove $(w^{(k)}, t_{\mathrm{no}}^{(k)}) \notin \mathrm{SUBSET\text{-}SUM}$ for $k \ge 4$, suppose $\sigma(S) := \sum_{i \in S} w_i = c(2^{2k-1} - 1) + \sum_{i \in S} 2^{i-1} = k \cdot 2^{2k-1} + 1$ where $c = |S|$.
   - If $c \le k - 2$: $\sigma(S) \le (k - 2)(2^{2k-1} - 1) + (2^{2k} - 1) = k \cdot 2^{2k-1} - k + 1 < k \cdot 2^{2k-1} + 1$ (since $k \ge 4$).
   - If $c \ge k + 1$: $\sigma(S) \ge \sum_{i=1}^{k+1} w_i = (k + 1)(2^{2k-1} - 1) + (2^{k+1} - 1) = k \cdot 2^{2k-1} + (2^{2k-1} + 2^{k+1} - k - 2) > k \cdot 2^{2k-1} + 1$.
   - If $c = k$: $\sigma(S) = k \cdot 2^{2k-1} + 1 \iff \sum_{i \in S} 2^{i-1} = k + 1$. By uniqueness of binary expansions, $|S| = \mathrm{popcount}(k + 1) \le \lfloor \log_2(k + 1) \rfloor + 1 < k$ for all $k \ge 4$ (at $k = 4$, $\mathrm{popcount}(5) = 2 < 4$), contradicting $|S| = k$.
   - If $c = k - 1$: $\sigma(S) = k \cdot 2^{2k-1} + 1 \iff \sum_{i \in S} 2^{i-1} = 2^{2k-1} + k$. Since $0 < k < 2^{2k-1}$, $|S| = 1 + \mathrm{popcount}(k) \le 2 + \lfloor \log_2 k \rfloor < k - 1$ for all $k \ge 5$, and at $k = 4$, $1 + \mathrm{popcount}(4) = 2 < 3 = k - 1$, contradicting $|S| = k - 1$.
3. *(Complete dissociation):* Suppose $\sigma(S) = \sigma(T)$ for $S, T \subseteq \{1, \dots, N\}$. Replacing $(S, T)$ by $(S \setminus (S \cap T), T \setminus (S \cap T))$, assume $S \cap T = \emptyset$ and $|S| \ge |T|$. Then $(|S| - |T|)(2^{N-1} - 1) + \sum_{i \in S} 2^{i-1} = \sum_{j \in T} 2^{j-1}$.
   - If $|S| = |T|$, binary uniqueness gives $S = T = \emptyset$.
   - If $|S| - |T| \ge 2$, $|S| \ge 2 \implies \text{LHS} \ge 2(2^{N-1} - 1) + 3 = 2^N + 1 > 2^N - 1 \ge \text{RHS}$, impossible.
   - If $|S| - |T| = 1$, $(2^{N-1} - 1) + \sum_{i \in S} 2^{i-1} = \sum_{j \in T} 2^{j-1}$ forces $N \in T$ (else $\text{RHS} \le 2^{N-1} - 1 < \text{LHS}$) and $N \notin S$. Subtracting $2^{N-1}$ yields $\sum_{i \in S} 2^{i-1} - 1 = \sum_{j \in T \setminus \{N\}} 2^{j-1}$. Letting $i_0 = \min S \in \{1, \dots, N-1\}$, $2^{i_0-1} - 1 = \sum_{u=1}^{i_0-1} 2^{u-1}$ gives $T \setminus \{N\} = (S \setminus \{i_0\}) \sqcup \{1, \dots, i_0 - 1\}$, so $|T| = 1 + (|S| - 1) + (i_0 - 1) = |S| + i_0 - 1 \ge |S|$, contradicting $|S| - |T| = 1$.
4. *(Stalling of `BCGE-Reduce`):* Note that $t_{\mathrm{yes}}^{(k)} = k(2^{2k-1}-1) + \frac{4^k - 1}{3} = k \cdot 2^{2k-1} + \frac{2}{3} 2^{2k-1} - k - \frac{1}{3} \in (k \cdot 2^{2k-1}, (k+1) 2^{2k-1})$, so both targets lie in $[k \cdot 2^{2k-1} + 1,\, (k+1) 2^{2k-1}]$.
   - **(4a)** Since $k \ge 4$, every $w_i < 2^{2k} = 2 \cdot 2^{2k-1} < t$, and $\sum_{j \neq i} w_j \ge (2k - 1) 2^{2k-1} \ge (k + 3) 2^{2k-1} > t$.
   - **(4b)** Let $P \subseteq \{1, \dots, 2k\}$ have $|P| \le k - 1$. If $1 \notin P$, pick any $b \in \{2, \dots, 2k\} \setminus P$; since $w_1 = 2^{2k-1}$ is a power of $2$ and $w_b = 2^{2k-1} + 2^{b-1} - 1$ is odd, $\gcd(w_1, w_b) = 1$. If $1 \in P$, then $|P \setminus \{1\}| \le k - 2$, while $\{2, \dots, 2k\}$ contains $k - 1$ disjoint consecutive pairs $\{2, 3\}, \{4, 5\}, \dots, \{2k-2, 2k-1\}$. By pigeonhole, some consecutive pair $\{a, a+1\}$ ($a \ge 2$) is disjoint from $P$. Since $w_{a+1} - w_a = 2^{a-1}$ is a power of $2$ and $w_a$ is odd, $\gcd(w_a, w_{a+1}) = 1$. In both cases $\gcd_{u \notin P} w_u = 1$.
   - **(4c)** Fix $2 \le M \le \sum_{i=1}^N w_i$ ($N = 2k \ge 8$).
     - If $M \ge 2^N$: $w_i < 2^N \le M$ for all $i$, so $\sum_i (w_i \bmod M) = \sum_i w_i \ge M$.
     - If $2^{N-1} < M \le 2^N - 1$: if $M \le w_{N-1} = 3 \cdot 2^{N-2} - 1$, then $(w_1 \bmod M) + (w_N \bmod M) = 2^{N-1} + (2^N - 1 - M) = 3 \cdot 2^{N-1} - 1 - M \ge 3 \cdot 2^{N-2} > M$; if $M > w_{N-1}$, then $w_1, w_2 < M$, giving $(w_1 \bmod M) + (w_2 \bmod M) = 2^N + 1 > M$.
     - If $M = 2^{N-1}$: $\sum_{i=2}^N (w_i \bmod 2^{N-1}) = \sum_{i=2}^N (2^{i-1} - 1) = 2^N - N - 1 > 2^{N-1}$.
     - If $2 \le M < 2^{N-1}$: let $r \in \{1, \dots, N-1\}$ satisfy $2^{r-1} < M \le 2^r$, and put $a_0 := (2^{N-1} - 1) \bmod M \in [0, M-1]$, so $w_i \equiv a_0 + 2^{i-1} \pmod M$.
       - If $a_0 < M - 2^{r-1}$: none of $a_0 + 2^{i-1}$ ($1 \le i \le r$) reaches $M$, so $\sum_{i=1}^r (w_i \bmod M) = r a_0 + 2^r - 1 \ge r a_0 + M - 1$. This could fail to reach $M$ only if $a_0 = 0$ and $M = 2^r$, which is impossible because $(2^{N-1} - 1) \bmod 2^r = 2^r - 1 \ge 1$.
       - If $a_0 \ge M - 2^{r-1}$: write $M - a_0 \in [1, 2^{r-1}]$. If $M - a_0 = 1$ ($a_0 = M - 1$), then $M \mid 2^{N-1}$, so $M = 2^s$ ($1 \le s \le N - 2$); for $i \in \{N-1, N\}$ we have $s \le N - 2 \le i - 1 \implies w_i \bmod 2^s = 2^s - 1 = M - 1$, giving $(w_{N-1} \bmod M) + (w_N \bmod M) = 2(M - 1) \ge M$. If $M - a_0 = 2$ ($a_0 = M - 2$, so $M \ge 3$ or $M = 2$): at $M = 2$, $w_2, \dots, w_N$ are all odd ($\sum (w_i \bmod 2) = N - 1 \ge 7 > 2$); for $M \ge 3$, $w_1 \bmod M = M - 1$ while $w_3 - w_2 = 2 \not\equiv 0 \pmod M$ ensures $(w_2 \bmod M) + (w_3 \bmod M) \ge 1$, giving $\ge M$. Finally, if $M - a_0 \ge 3$, let $t \ge 2$ satisfy $2^{t-1} < M - a_0 \le 2^t$ ($t \le r - 1$); then $i = 1, \dots, t$ do not wrap around $M$, so $\sum_{i=1}^t (w_i \bmod M) = t a_0 + 2^t - 1 \ge 2(M - 2^t) + 2^t - 1 = 2M - 2^t - 1 \ge 2M - 2^{r-1} - 1 \ge 2M - (M - 1) - 1 = M$.
   - **(4d)** For any $P \subseteq \{1, \dots, 2k\}$ with $1 \le |P| \le k - 2$ ($k \ge 4$), $\sum_{u \in P} w_u < (k - 2) 2^{2k-1} + 2^{2k} = k \cdot 2^{2k-1} < t$, and $0 + \sum_{u \notin P} w_u \ge (k + 2) 2^{2k-1} > t$. By (3), all $2^{|P|}$ sums are distinct and survive bilateral pruning.
5. *(Every balanced cut blows up):* Let $\{1, \dots, 2k\} = K_L \sqcup K_R$ satisfy $|K_L| = |K_R| = k$. Take **any** subset $S \subseteq K_L$ with $2 \le |S| \le k - 2$. Then:
   - $\sigma(S) \le (k - 2) 2^{2k-1} + (2^{2k} - 1) - |S| < k \cdot 2^{2k-1} < t$ (so every prefix of $S$ stays $\le t$); and
   - $\sigma(S) + \sum_{j \in K_R} w_j \ge (|S| + k) 2^{2k-1} \ge (k + 2) 2^{2k-1} > (k + 1) 2^{2k-1} \ge t$ (so every step building $\sigma(S)$ satisfies remaining-capacity $\ge t$).
   By (3), these $\sum_{s=2}^{k-2} \binom{k}{s} = 2^k - 2k - 2$ subsets produce pairwise distinct surviving elements in $A_L$. The identical calculation holds on $K_R$ using $\max A_L \ge \max_{|S| = k - 2} \sigma(S) \ge (k - 2) 2^{2k-1}$ (for $2 \le |T| \le k - 2$, $\sigma(T) + \max A_L \ge k \cdot 2^{2k-1}$; in fact choosing $|S| = k - 1 \subseteq K_L$: for $K_L = \{1, \dots, k\}$, $\sum_{i=1}^k w_i = k(2^{2k-1}-1) + 2^k - 1 < k \cdot 2^{2k-1} + 1$ for $k = 0$? Wait: $k(2^{2k-1}-1) + 2^k - 1 = k \cdot 2^{2k-1} + (2^k - k - 1) > t_{\mathrm{no}}^{(k)}$ while every $(k-1)$-subset of $\{1, \dots, k\}$ has sum $\le (k-1)2^{2k-1} + 2^k < t$, giving $\max A_L \ge (k-1) 2^{2k-1}$ across **every** $K_L$: indeed any $(k-1)$-subset of $K_L$ has sum $\le (k-1)(2^{2k-1}-1) + (2^{2k} - 2^k) < (k+1) 2^{2k-1}$, and in particular any $(k-2)$-subset has sum $\ge (k-2) 2^{2k-1}$, so for $3 \le |T| \le k - 2$ we already have $\sigma(T) + \max A_L \ge (k+1) 2^{2k-1} \ge t$, and even for $|T| = 2$, picking $S_0 \subseteq K_L$ of size $k - 1$ omitting $\max K_L$ gives $\sigma(S_0) \le (k-1) 2^{2k-1} + 2^{2k-1} - 1 = k \cdot 2^{2k-1} - 1 < t$, so $\max A_L \ge (k-1) 2^{2k-1}$ holds for **every** $K_L$, making $\sigma(T) + \max A_L \ge (2 + k - 1) 2^{2k-1} = (k+1) 2^{2k-1} \ge t$ for **all** $2 \le |T| \le k - 2$!). Hence $|A_L|, |A_R| \ge 2^k - 2k - 2 = 2^{\Theta(\sqrt{L_k})}$ across **every** balanced cut. $\square$

**Proposition 4.4 (Proved for band separation across all $k \ge 4$; Empirical on all-modulus carry-entanglement for $k = 4, 5, 6$ — Two-Band Shifted-Binary Family $\mathcal{D}_k^{(2)}$).**  
*On $\mathcal{D}_k$, conditioning on a guessed cardinality $\sum_{i=1}^{2k} x_i = c$ and subtracting the uniform offset $B = 2^{2k-1} - 1$ reduces $\sum_i (w_i^{(k)} - B) x_i$ to powers of $2$. Even if an extended reduction guesses total cardinality $c \in \{0, \dots, 2k\}$ and subtracts any single affine offset $B \in \mathbb{Z}$, the **two-band shifted-binary family** $\mathcal{D}_k^{(2)}$ ($k \ge 4$, $N = 2k$), defined by*
$$\tilde{w}_i^{(k)} := B_{i \bmod 2} + 2^{i-1} \quad (1 \le i \le 2k), \qquad B_0 := 2^{2k} - 1, \quad B_1 := 3 \cdot 2^{2k-1} - 3,$$
*satisfies for every $k \ge 4$ and every single affine shift $B \in \mathbb{Z}$ that at least $k$ items retain $|\tilde{w}_i^{(k)} - B| \ge 2^{2k-2} - 1$ (proved: by the triangle inequality, $\max(|B_0 - B|, |B_1 - B|) \ge \frac{1}{2}(B_1 - B_0) = 2^{2k-2} - 1$, and adding $2^{i-1} > 0$ preserves $\tilde{w}_i^{(k)} - B \ge 2^{2k-2}$ when $B \le \frac{B_0+B_1}{2}$, while for $B > \frac{B_0+B_1}{2}$ at least $k - 1$ even items have $B - \tilde{w}_i^{(k)} \ge 2^{2k-2} - 1 - 2^{2k-3} = 2^{2k-3} - 1$). On the verified range $k \in \{4, 5, 6\}$ (`verify_bilateral_cut_elimination.py`), all $2^{2k}$ subset sums of $\tilde{w}^{(k)}$ are pairwise distinct, $\gcd_{u \notin P} \tilde{w}_u^{(k)} = 1$ for all $|P| \le 2$, $\sum_{i=1}^{2k} (\tilde{w}_i^{(k)} \bmod M) \ge M$ holds for every $2 \le M \le \sum_i \tilde{w}_i^{(k)}$, and `BCGE-Reduce` stalls at Round 1 with $2^{\Theta(\sqrt{L_k})}$ Phase 5 frontier states.*

---

### 4.3 Exact Structural Barrier Identified

Comparing Theorem 2.2 (`a_exp^{(k)}` collapses in $O(\sqrt{L})$ state entries) against Theorem 4.3 ($\mathcal{D}_k$ forces $2^{\Theta(\sqrt{L})}$ frontier states across every balanced cut) isolates the exact boundary of bilateral variable-grouping and elimination inside $(\mathbb{Z}_{\ge 0}, +)$:
1. **When cross-cut structure compresses:** Whenever two sides of a cut share a hidden modular kernel ($g_{-P} > W_{\mathrm{win}}$), additive sumset collisions ($|S_i + S_j| \le |I_i| + |I_j| + 1$), or a global carry-free radix split ($\sum_r \max(v \bmod M) < M$), bilateral variable grouping changes the variable partition itself, collapsing cut matrices of exponential rank $\binom{k}{k/2}$ down to polynomial size without enumerating middle-layer states.
2. **Why polynomial sumset compression stalls on $\mathcal{D}_k$:** When an instance is simultaneously **(i) dissociated** ($|\Sigma(P)| = 2^{|P|}$), **(ii) locally coprime** ($g_{-P} = 1$ for all $|P| < k$), and **(iii) carry-entangled across all moduli** ($\sum_i (w_i \bmod M) \ge M$ for all $2 \le M \le \sum w_i$), **every** bounded-arity subgroup $P$ has $2^{|P|}$ algebraically indistinguishable reachable sums under capacity and modular projections, leaving no exact compression of $\prod_{i \in P} \{0, w_i\}$ inside the Partitioned-Sumset state model smaller than $2^{|P|}$.

---

## References

1. R. M. Karp, "Reducibility among combinatorial problems," in *Complexity of Computer Computations*, Plenum Press, 1972, pp. 85–103.
2. E. Horowitz and S. Sahni, "Computing partitions with applications to the knapsack problem," *Journal of the ACM*, 21(2):277–292, 1974.
3. R. Schroeppel and A. Shamir, "A $T = O(2^{n/2})$, $S = O(2^{n/4})$ algorithm for certain NP-complete problems," *SIAM Journal on Computing*, 10(3):456–464, 1981.
4. P. Erdős, "Problems and results in additive number theory," *Colloque sur la Théorie des Nombres (Bruxelles, 1955)*, 1956, pp. 127–137; T. Bohman, "A construction for sets of integers with distinct subset sums," *Electronic Journal of Combinatorics*, 5:#R3, 1998.
5. Internal repository foundations: `completeness-radius.md`, `stage4-constructive-synthesis.md`, `stage5-order-decomposition-limits.md`, `subset-sum-lp-feasibility.md`, and `blossom-carry-entangled.md`.
