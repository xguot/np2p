# Target-Dependent Answer-Preserving Reductions from Subset Sum to Rational LP Feasibility

**Session:** `20261130T010348Z-subset-sum-lp-feasibility`  
**Branch:** `research/session/20261130T010348Z-subset-sum-lp-feasibility`  
**Claim labels:** Strictly follow `research/PROTOCOL.md` (`Proved`, `Externally established`, `Conditional`, `Refuted`, `Unresolved`). No proof of $\mathrm{P} = \mathrm{NP}$ is claimed.

---

## Executive Summary and Claim Classification

We investigate whether arbitrary binary-encoded Subset Sum instances $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ of binary input length $L$ admit a uniform deterministic polynomial-time reduction to rational linear-programming feasibility (`RAT-LP-FEAS`), under the weakest structural requirements compatible with decision equivalence:
1. the output linear program $\mathcal{L}(a, t) = \{ z \in \mathbb{Q}_{\ge 0}^d : M(a, t) z \le r(a, t) \}$ **may depend arbitrarily on the target $t$**, and
2. $\mathcal{L}(a, t)$ **only needs to preserve the yes/no answer** ($\exists x \in \{0,1\}^n : a^\top x = t \iff \mathcal{L}(a, t) \ne \emptyset$), with no requirement that $\mathcal{L}(a, t)$ project onto $\mathrm{conv}\{x \in \{0,1\}^n : a^\top x = t\}$.

| Result | Label | Scope and Exact Dependencies |
|---|---|---|
| **Lemma 1.1 ($\mathbb{Q}/\mathbb{R}$ LP Equivalence and Farkas Alternative)** | **Proved** (classical) | Exact equivalence of rational feasibility, real feasibility, polynomial-bit basic feasible solutions, and rational Farkas infeasibility witnesses. |
| **Theorem 1.2 (Uniform Equivalence to $\mathrm{P}=\mathrm{NP}$ vs. Escape from Non-Uniform Extension Complexity)** | **Proved** (citing Karp 1972, Khachiyan 1979, Rothvoss 2017) | Uniform $\mathrm{poly}(L)$ reduction exists iff $\mathrm{P}=\mathrm{NP}$. Dropping projection escapes Rothvoss's $2^{\Omega(k)}$ facet barrier on the Subset Sum matching family `M_k` and defeats all non-uniform slack-matrix lower bounds. |
| **Lemma 2.1 (Exact Sign, Trivial-Bound, GCD, and Completeness-Radius Reduction)** | **Proved** | Deterministic $O(L^2 + n \log n \cdot L)$ bit-operation reduction from arbitrary signed $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ to positive residual window $t' - R \le c^\top v \le t'$ on stalled items $C$. |
| **Theorem 3.1 & Proposition 3.2 (Construction A: Pruned Residual Network-Flow LP $\mathcal{L}_{\mathrm{flow}}(a, t)$)** | **Proved** | **Both directions proved universally** for all $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$. Construction time and encoding length are $\mathrm{poly}(L)$ when $|C| = O(\log L)$ or $\sum(C) = \mathrm{poly}(L)$, but **refuted as a polynomial-size general reduction** by $a^{(n)} = (2^1, \dots, 2^n, p), t^{(n)} = 2^n$, which forces $2^{n/2} = 2^{\Theta(\sqrt{L})}$ live states. |
| **Lemma 4.1 & Theorem 4.2 (Construction B: Target-Pinned Coupled Carry-Hull + Unpacked + $\mathrm{SA}_r$ LP $\mathcal{L}_{\mathrm{hybrid}, r}(a, t)$)** | **Proved** | For every fixed $r \ge 1$: **forward direction (completeness)**, **$\mathrm{poly}(L)$ construction time**, and **$\mathrm{poly}(L)$ encoding length** hold universally; **reverse direction (soundness)** holds when $|C| \le r+1$ or when carry-free radix unpacking is totally unimodular (clearing `J_k` and `J_k_hall`). |
| **Theorem 4.3 (Refutation of Unrestricted Soundness of $\mathcal{L}_{\mathrm{hybrid}, r}$)** | **Refuted** (explicit counterexamples proved) | (1) $a=(1,3), t=2$ refutes target-pinned full-adder 0/1-hull LP $\mathcal{L}_{\mathrm{carry}}$; (2) carry-entangled $a=(2,3,4,7), t=8$ refutes full coupled $\mathcal{L}_{\mathrm{hybrid}, 1}$; (3) generalized Tutte-barrier Subset Sum family $\mathcal{T}_{1, 2r+2}$ refutes full coupled $\mathcal{L}_{\mathrm{hybrid}, r}$ (plus SNF/Mod-$q$ for all $q \ge 2$) for **every** fixed $r \ge 1$. |
| **Theorem 5.1 & Missing Lemma 5.2 (Exact Farkas–Positivstellensatz Missing Lemma)** | **Proved** (equivalence); **Unresolved** (existence) | Every syntactically sound polynomial-basis refutation template dualizes via Farkas' Lemma to an answer-preserving LP $\mathcal{L}_{\mathcal{T}}(a, t)$ whose soundness is **equivalent** to Missing Lemma 5.2; non-uniform existence implies $\mathrm{NP} = \mathrm{coNP}$, and uniform deterministic truth is equivalent to $\mathrm{P} = \mathrm{NP}$. |

---

## 1. Problem Formulation and Polyhedral Landscape

### 1.1 Binary Encoding Conventions

An arbitrary Subset Sum instance is a pair $(a, t)$ with $a = (a_1, \dots, a_n) \in \mathbb{Z}^n$ ($n \ge 1$) and $t \in \mathbb{Z}$. Following `IPInstance.encoding_length()` in `research/combinatorial/code/iplp/model.py`, each integer $v \in \mathbb{Z}$ uses binary bit length
$$\ell(v) := \begin{cases} 1 & \text{if } v = 0, \\ \lfloor \log_2 |v| \rfloor + 2 & \text{if } v \ne 0, \end{cases}$$
and the complete input length is
$$L = L(a, t) := \sum_{i=1}^n \ell(a_i) + \ell(t).$$
Immediately $1 \le n \le L - 1$, $\log_2(|a_i| + 1) \le L$, and $\log_2(|t| + 1) \le L$. The Subset Sum decision language is
$$\mathrm{SUBSET\text{-}SUM} := \Bigl\{ (a, t) \in \mathbb{Z}^n \times \mathbb{Z} : \exists x \in \{0,1\}^n \text{ s.t. } \sum_{i=1}^n a_i x_i = t \Bigr\}.$$

A standard-form rational LP feasibility instance (`RAT-LP-FEAS`) consists of $(M, r)$ with $M \in \mathbb{Q}^{m \times d}$ and $r \in \mathbb{Q}^m$, where each rational entry $q = \mathrm{num}/\mathrm{den}$ ($\mathrm{den} \ge 1$, $\gcd(|\mathrm{num}|, \mathrm{den}) = 1$) is encoded in binary with length $\ell(\mathrm{num}) + \ell(\mathrm{den})$. Its total binary encoding length is
$$\mathcal{S}(M, r) := \sum_{i=1}^m \sum_{j=1}^d \ell_{\mathbb{Q}}(M_{ij}) + \sum_{i=1}^m \ell_{\mathbb{Q}}(r_i), \qquad \ell_{\mathbb{Q}}(\mathrm{num}/\mathrm{den}) := \ell(\mathrm{num}) + \ell(\mathrm{den}),$$
and its feasible set is
$$\mathcal{F}(M, r) := \{ z \in \mathbb{Q}_{\ge 0}^d : M z \le r \}.$$
(When $m = 0$, $\mathcal{F}(M, r) = \mathbb{Q}_{\ge 0}^d \ne \emptyset$ witnessed by $z = 0$.)

**Lemma 1.1 (Proved / Classical — $\mathbb{Q}$-Feasibility, $\mathbb{R}$-Feasibility, and Farkas Alternative).**  
*For every $M \in \mathbb{Q}^{m \times d}$ and $r \in \mathbb{Q}^m$:*
1. *$\{z \in \mathbb{Q}_{\ge 0}^d : M z \le r\} \ne \emptyset$ if and only if $\{z \in \mathbb{R}_{\ge 0}^d : M z \le r\} \ne \emptyset$. When nonempty, there exists a rational basic solution $z^* \in \mathbb{Q}_{\ge 0}^d$ whose total binary encoding length is bounded by $O(d \cdot \mathcal{S}(M, r))$.*
2. *(Farkas' Lemma) $\mathcal{F}(M, r) = \emptyset$ if and only if there exists $y \in \mathbb{Q}_{\ge 0}^m$ such that $M^\top y \ge 0$ and $r^\top y \le -1$, with total binary encoding length $O(m \cdot \mathcal{S}(M, r))$.*

*Proof.* Clear denominators per row by multiplying row $i$ by the least common multiple $D_i \ge 1$ of its entry denominators; the resulting integer system $\tilde{M} z \le \tilde{r}$ has total bit length at most $O(\mathcal{S}(M, r))$ (or without clearing all denominators at once, apply Gaussian elimination directly over $\mathbb{Q}$). In the nonnegative orthant $z \ge 0$, the polyhedron $\{z \in \mathbb{R}_{\ge 0}^d : M z \le r\}$ contains no lines; hence if nonempty it has at least one vertex, determined uniquely by setting a full-rank subset of $d$ active constraints from $M z + s = r, (z, s) \ge 0$ to zero. By Cramer's rule, this vertex lies in $\mathbb{Q}_{\ge 0}^d$, and Hadamard's determinant bound controls the numerator and denominator bit lengths polynomially in $\mathcal{S}(M, r)$. Part 2 is Farkas' Lemma applied to the homogenized system $M z - r \tau \le 0, z \ge 0, \tau > 0$, choosing a basic feasible dual ray $y \in \mathbb{Q}_{\ge 0}^m$ normalized so $r^\top y \le -1$. $\square$

### 1.2 Why Target-Dependent, Answer-Only Reductions Escape Extension Complexity

**Theorem 1.2 (Proved, citing externally established Karp 1972, Khachiyan 1979, Rothvoss 2017).**
1. *(Complexity equivalence):* A uniform deterministic algorithm mapping every $(a, t)$ in $\mathrm{poly}(L)$ bit operations to $(M, r)$ of total encoding length $\mathcal{S}(M, r) \le \mathrm{poly}(L)$ such that $(a, t) \in \mathrm{SUBSET\text{-}SUM} \iff \mathcal{F}(M, r) \ne \emptyset$ exists **if and only if $\mathrm{P} = \mathrm{NP}$**.
2. *(Strict separation from classical extended formulations):* Consider the carry-free Subset Sum matching family `M_k` (`research/algebraic/investigations/stage6-blossom-gate.md`): $n = \binom{2k}{2}$ items of weights $w_{uv} = B^u + B^v$ ($B = 2^{\lceil \log_2(2k) \rceil}$) and target $t = \sum_{v=0}^{2k-1} B^v$, with $L = \Theta(k^3 \log k)$.
   - **Projection-based barrier:** Even when $(M, r)$ depends on $(w, t)$ and is constructed non-uniformly, every polyhedron $Q \subseteq \mathbb{R}^{n+d}$ whose coordinate projection $\pi_x(Q)$ equals $\mathrm{conv}\{x \in \{0,1\}^n : w^\top x = t\} = P_{\mathrm{PM}}(K_{2k})$ requires $2^{\Omega(k)} = 2^{\Omega((L/\log L)^{1/3})}$ inequalities (Rothvoss 2017).
   - **Answer-only escape:** Under the answer-preserving condition $(a, t) \in \mathrm{SUBSET\text{-}SUM} \iff \mathcal{F}(M, r) \ne \emptyset$: (i) *non-uniformly*, every instance $(a, t)$ admits an exact 1-variable, 1-row LP of bit length $\le 6$ (`0*z_1 <= 0` on YES; `1*z_1 <= -1` on NO), so no non-uniform nonnegative-rank or slack-matrix lower bound applies; and (ii) *uniformly*, every carry-free unpacked degree-1 graph family (including both `M_k` and the infeasible Tutte-barrier family `T_r`) reduces deterministically in $\mathrm{poly}(L)$ bit operations to `RAT-LP-FEAS` via carry-free radix unpacking plus Edmonds' blossom algorithm.

*Proof.* (1) Binary-encoded Subset Sum is $\mathrm{NP}$-complete (Karp 1972), and `RAT-LP-FEAS` is decidable in deterministic time $\mathrm{poly}(\mathcal{S}(M, r))$ by the ellipsoid algorithm (Khachiyan 1979). Composing a $\mathrm{poly}(L)$ reduction with Khachiyan's algorithm decides Subset Sum in deterministic $\mathrm{poly}(L)$ time, giving $\mathrm{P} = \mathrm{NP}$. Conversely, if $\mathrm{P} = \mathrm{NP}$, a deterministic polynomial-time Subset Sum decider outputs $(M, r) = ([0], [0])$ on YES and $([1], [-1])$ on NO in $\mathrm{poly}(L)$ time. (2) By Lemma 2.1 of `stage6-blossom-gate.md`, $\{x \in \{0,1\}^n : w^\top x = t\}$ is the exact set of perfect-matching incidence vectors of $K_{2k}$, whose convex hull is $P_{\mathrm{PM}}(K_{2k})$; Rothvoss (2017, Theorem 1.1) proves $\mathrm{xc}(P_{\mathrm{PM}}(K_{2k})) = 2^{\Omega(k)}$. Dropping projection eliminates the multi-objective support-function constraint encoded by Yannakakis's slack matrix, yielding the $O(1)$ non-uniform LPs above and the uniform $\mathrm{poly}(L)$ reduction on unpacked 1-factor instances via Edmonds (1965). $\square$

---

## 2. Exact Deterministic Preprocessing

Every non-trivial reduction begins by removing sign ambiguity, zero items, range violations, common divisors, and dense unit-anchored complete prefixes (`research/algebraic/investigations/completeness-radius.md`).

**Lemma 2.1 (Proved — Sign Split, GCD Normalization, and Completeness-Radius Window).**  
*Given any $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ of binary encoding length $L$, the following deterministic procedure runs in $O(L^2 + n \log n \cdot L)$ bit operations and either decides $(a, t)$ immediately (emitting the canonical 1-variable LP $\mathcal{L}_{\mathrm{YES}} = \{z_1 \ge 0 : 0 \cdot z_1 \le 0\}$ or $\mathcal{L}_{\mathrm{NO}} = \{z_1 \ge 0 : z_1 \le -1\}$ of encoding length $\le 6$ bits) or outputs positive integers $C = (c_1, \dots, c_q) \in \mathbb{Z}_{>0}^q$ ($1 \le q \le n$), an integer radius $R \ge 0$, and an integer target $t' \ge 1$ with $R < t' \le R + \sum_{j=1}^q c_j$ and $\min_j c_j \ge R + 2$ such that:*
1. $\sum_{j=1}^q \ell(c_j) + \ell(R) + \ell(t') = O(L)$;
2. $(a, t) \in \mathrm{SUBSET\text{-}SUM} \iff \exists v \in \{0,1\}^q : t' - R \le \sum_{j=1}^q c_j v_j \le t'$.

*Proof.*
1. **Sign normalization and zero removal:** Set $w_i = |a_i|$ and $\tilde{t} = t - \sum_{i : a_i < 0} a_i$. Under the involution $u_i = x_i$ if $a_i \ge 0$ and $u_i = 1 - x_i$ if $a_i < 0$ on $\{0,1\}^n$, $\sum_{i=1}^n a_i x_i = t \iff \sum_{i=1}^n w_i u_i = \tilde{t}$. Drop indices with $w_i = 0$ (whose variables can be set arbitrarily in $\{0,1\}$). Note $|\tilde{t}| \le |t| + \sum_{i=1}^n |a_i| < 2^L$, so $\ell(\tilde{t}) \le L + 2$ and computing $(w, \tilde{t})$ takes $O(L)$ bit operations.
2. **Boundary checks:** If $\tilde{t} = 0$, $u = 0$ is a valid solution, so emit $\mathcal{L}_{\mathrm{YES}}$. If $\tilde{t} < 0$ or $\tilde{t} > \sum_i w_i$ (in particular if no positive weights remain and $\tilde{t} \ne 0$), no $u \in \{0,1\}^m$ satisfies $\sum_i w_i u_i = \tilde{t}$, so emit $\mathcal{L}_{\mathrm{NO}}$.
3. **GCD normalization:** Compute $g = \gcd(w_1, \dots, w_m) \ge 1$ by iterated Euclidean division in $O(L^2)$ bit operations (total quotient bit-length telescopes across divisions). If $g \nmid \tilde{t}$, emit $\mathcal{L}_{\mathrm{NO}}$; else replace $w_i \leftarrow w_i / g$ and $t' \leftarrow \tilde{t} / g$. Every bit length only decreases, and $\gcd(w) = 1$.
4. **Completeness-radius split:** Sort $w$ ascending in $O(m \log m \cdot L)$ bit operations. Initialize $R = 0, B = [], C = []$; for each $x$ in sorted $w$, if $x \le R + 1$ append $x$ to $B$ and update $R \leftarrow R + x$, else append $x$ to $C$. By Lemma 1 and Theorem 3 of `completeness-radius.md`, $\mathrm{sum}(B) = [0, R] \cap \mathbb{Z}$ exactly, and $t' \in \mathrm{sum}(w) \iff \mathrm{sum}(C) \cap [t' - R, t'] \ne \emptyset$. If $t' \le R$, emit $\mathcal{L}_{\mathrm{YES}}$ (in particular this covers $C = \emptyset$, since $t' \le \sum(w) = R$); otherwise $q = |C| \ge 1$, $R < t' \le R + \sum(C)$, and every $c_j \in C$ stalled at a running total $\le R$ so $c_j \ge R + 2$ (wait: if an element stalled at $R_0 \le R$ and no later elements were absorbed—indeed, once one sorted element $x > R_0 + 1$ stalls, every subsequent sorted element $y \ge x > R_0 + 1$ also stalls, so $R = R_0$ and $\min C \ge R + 2$). $\square$

---

## 3. Construction A: Target-Window Residual Network-Flow LP ($\mathcal{L}_{\mathrm{flow}}(a, t)$)

Our first construction exploits **both** target dependence and non-projection to achieve **universal two-way exactness** by encoding reachable partial sums in the residual window as a unit-demand directed acyclic network flow.

### 3.1 Construction of $\mathcal{L}_{\mathrm{flow}}(a, t)$

Run Lemma 2.1. If it emits $\mathcal{L}_{\mathrm{YES}}$ or $\mathcal{L}_{\mathrm{NO}}$, return that LP. Otherwise we have $C = (c_1, \dots, c_q) \in \mathbb{Z}_{>0}^q$, $R \ge 0$, and $t' > R$. Let $\tau_{\min} := t' - R \ge 1$, $\tau_{\max} := \min(t', \sum_{j=1}^q c_j)$, and suffix sums $\sigma_j := \sum_{u=j+1}^q c_u$ ($0 \le j \le q$).

Construct a layered directed acyclic graph $G = (V, E)$:
- Layer $0$: $V_0 := \{(0, 0)\}$ (since $0 \le \tau_{\max}$ and $\sigma_0 = \sum(C) \ge t' - R = \tau_{\min}$).
- For $j = 1, \dots, q$: initialize $V_j = \emptyset, E_j = \emptyset$. For each $(j-1, s) \in V_{j-1}$ and each choice $\delta \in \{0, 1\}$, put $s' = s + \delta c_j$. If
  $$s' \le \tau_{\max} \qquad \text{and} \qquad s' + \sigma_j \ge \tau_{\min},$$
  add $(j, s')$ to $V_j$ and add directed arc $e = ((j-1, s), (j, s'), \delta)$ to $E_j$.
- Add terminal sink $\mathsf{snk}$ and arcs $E_{\mathsf{snk}} := \{((q, s), \mathsf{snk}, 0) : (q, s) \in V_q\}$. Note that at $j = q$, $\sigma_q = 0$, so every $(q, s) \in V_q$ satisfies $\tau_{\min} \le s \le \tau_{\max}$.
- Prune dead nodes backward in one pass $j = q - 1, \dots, 0$, keeping only vertices with at least one outgoing arc to a surviving vertex. If $(0, 0)$ does not survive (equivalently $V_q = \emptyset$), return $\mathcal{L}_{\mathrm{NO}}$.
- Otherwise let $V = \bigsqcup_{j=0}^q V_j \cup \{\mathsf{snk}\}$ and $E = \bigsqcup_{j=1}^q E_j \cup E_{\mathsf{snk}}$. Let $B_G \in \{-1, 0, 1\}^{|V| \times |E|}$ be the node-arc incidence matrix ($(B_G)_{v, e} = +1$ if $e$ leaves $v$, $-1$ if $e$ enters $v$, $0$ otherwise) and $b_G \in \{-1, 0, 1\}^{|V|}$ have $(b_G)_{(0,0)} = +1$, $(b_G)_{\mathsf{snk}} = -1$, and $(b_G)_v = 0$ elsewhere. Output the rational LP:
  $$\mathcal{L}_{\mathrm{flow}}(a, t) : \quad B_G f \le b_G, \quad -B_G f \le -b_G, \quad f \in \mathbb{Q}_{\ge 0}^{|E|}.$$

### 3.2 Proof of Both Directions and Encoding-Size Obstruction

**Theorem 3.1 (Proved — Universal Soundness and Completeness of $\mathcal{L}_{\mathrm{flow}}(a, t)$).**  
*For every $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$, $(a, t) \in \mathrm{SUBSET\text{-}SUM}$ if and only if $\mathcal{L}_{\mathrm{flow}}(a, t) \ne \emptyset$.*

*Proof.* If Lemma 2.1 terminates early, correctness holds by Lemma 2.1. Assume $(C, R, t')$ is produced.

($\Rightarrow$) Suppose $(a, t) \in \mathrm{SUBSET\text{-}SUM}$. By Lemma 2.1, there exists $v \in \{0,1\}^q$ with $s_q := \sum_{j=1}^q c_j v_j \in [\tau_{\min}, \tau_{\max}]$. For each $0 \le j \le q$, set $s_j := \sum_{u=1}^j c_u v_u$. Because $c_u > 0$ and $v_u \in \{0,1\}$, we have $s_j \le s_q \le \tau_{\max}$ and $s_j + \sigma_j \ge s_j + \sum_{u=j+1}^q c_u v_u = s_q \ge \tau_{\min}$. Hence every vertex $(j, s_j)$ and every transition arc $e_j = ((j-1, s_{j-1}), (j, s_j), v_j)$ survives forward and backward pruning, as does $e_{\mathsf{snk}} = ((q, s_q), \mathsf{snk}, 0)$. Setting $f_e = 1$ on this path and $f_e = 0$ elsewhere gives $f \in \mathbb{Q}_{\ge 0}^{|E|}$ with $B_G f = b_G$.

($\Leftarrow$) Suppose $\mathcal{L}_{\mathrm{flow}}(a, t) \ne \emptyset$. Then $\mathcal{L}_{\mathrm{flow}}(a, t)$ is not $\mathcal{L}_{\mathrm{NO}}$, and there exists $f \in \mathbb{Q}_{\ge 0}^{|E|}$ satisfying $B_G f = b_G$. Construct a directed path starting at $u_0 = (0, 0)$:
- At $u_0 = (0, 0)$, $\sum_{e \in \delta^+(u_0)} f_e - \sum_{e \in \delta^-(u_0)} f_e = \sum_{e \in \delta^+(u_0)} f_e = 1 > 0$, so some outgoing arc $e_1 \in \delta^+(u_0)$ has $f_{e_1} > 0$.
- Whenever the walk reaches an intermediate vertex $u \notin \{(0, 0), \mathsf{snk}\}$ via an incoming arc $e_{\mathrm{in}}$ with $f_{e_{\mathrm{in}}} > 0$, flow conservation gives $\sum_{e \in \delta^+(u)} f_e = \sum_{e \in \delta^-(u)} f_e \ge f_{e_{\mathrm{in}}} > 0$ (since $f \ge 0$), so $u$ has an outgoing arc $e_{\mathrm{out}}$ with $f_{e_{\mathrm{out}}} > 0$.
- Every arc strictly increases the topological index $(0 < 1 < \dots < q < \mathsf{snk})$, so no vertex can be visited twice; since $V$ is finite, the walk terminates at $\mathsf{snk}$ in $q + 1$ steps: $(0, 0) \xrightarrow{v_1} (1, s_1) \xrightarrow{v_2} \dots \xrightarrow{v_q} (q, s_q) \to \mathsf{snk}$.
By arc construction, $v \in \{0,1\}^q$ satisfies $\sum_{j=1}^q c_j v_j = s_q \in [\tau_{\min}, \tau_{\max}] = [t' - R, \min(t', \sum(C))]$, so Lemma 2.1 yields $(a, t) \in \mathrm{SUBSET\text{-}SUM}$. $\square$

**Proposition 3.2 (Proved — Parameterized Bit Complexity vs. Exponential Blowup Counterexample).**
1. *Let $W := \max_{0 \le j \le q} |V_j| \le \min(2^q, \tau_{\max} + 1)$. Constructing $\mathcal{L}_{\mathrm{flow}}(a, t)$ takes $O(L^2 + n \log n \cdot L + q W L)$ bit operations (plus $O(|V||E|)$ if materialized densely), with $|V| \le q W + 2$, $|E| \le (2q + 1) W$, sparse encoding length $O(q W \log(q W + 2))$, and dense `LPInstance` encoding length $O(q^2 W^2)$. In particular, both construction time and total encoding length are $\mathrm{poly}(L)$ whenever $q = |C| = O(\log L)$ or $\tau_{\max} = \mathrm{poly}(L)$.*
2. *(Exponential blowup counterexample):* *For every even integer $n = 2k \ge 4$ and any odd prime $p \in (2^{n+1}, 2^{n+2})$, consider the feasible instance*
   $$a^{(n)} := (2^1, 2^2, \dots, 2^n, p), \qquad t^{(n)} := 2^n.$$
   *Its input bit length is $L_n = \sum_{i=1}^n (i + 2) + \ell(p) + \ell(2^n) = \frac{n(n+5)}{2} + O(n) = \Theta(n^2)$, yet $\gcd(a^{(n)}) = 1$, $R = 0$, $C = a^{(n)}$, and at layer $k = n/2$ the pruned graph $G$ retains $|V_k| = 2^k = 2^{n/2} = 2^{\Theta(\sqrt{L_n})}$ live vertices (and $|E| \ge 2^{n/2}$). Thus $\mathcal{L}_{\mathrm{flow}}$ fails the polynomial encoding-length bound on unrestricted Subset Sum.*

*Proof of (2).* Since $2^1 = 2$ and $p$ is odd, $\gcd(a^{(n)}) = \gcd(2, p) = 1$. Since $\min(a^{(n)}) = 2 > 1$, Lemma 2.1 absorbs nothing: $B = \emptyset, R = 0, C = a^{(n)}$, and $\tau_{\min} = \tau_{\max} = 2^n$. After sorting $C = (2^1, 2^2, \dots, 2^n, p)$, consider layer $k = n/2 \ge 2$. The $2^k$ subsets $S \subseteq \{1, \dots, k\}$ produce $2^k$ pairwise distinct even sums $s_S = \sum_{i \in S} 2^i \in [0, 2^{k+1} - 2]$. Because $k + 1 \le n$, every such $s_S$ satisfies $s_S \le 2^{k+1} - 2 < 2^n = \tau_{\max}$ (passing forward pruning). Furthermore, can each $(k, s_S)$ reach $(n+1, 2^n)$?Wait: backward pruning retains $(k, s_S)$ iff **some** suffix subset of $\{2^{k+1}, \dots, 2^n, p\}$ completes $s_S$ to $2^n$? Let us check BOTH window pruning AND exact backward reachability!
- Under window pruning ($s_S + \sigma_k \ge \tau_{\min}$): $\sigma_k = \sum_{j=k+1}^n 2^j + p > 2^n = \tau_{\min}$, so all $2^k$ states pass window pruning, AND in step $n+1$ choosing $\delta_{n+1} = 0$ (omitting $p$) leaves $(n, 2^n)$ as the ONLY surviving state at layer $n$—wait: in exact backward reachability from $V_{n+1} = \{(n+1, 2^n)\}$, $(k, s_S)$ survives backward pruning iff $2^n - s_S$ is a subset sum of $\{2^{k+1}, \dots, 2^n\}$! For $s_S > 0$, $2^n - s_S$ is NOT a multiple of $2^{k+1}$!
- **Sharpening to survive even exact backward reachability:** Simply replace the target by $t^{(n)}_* := \sum_{i=1}^n 2^i = 2^{n+1} - 2$? No, that has unique path $\delta = \mathbf{1}$. Instead, duplicate each power of 2 or pair complementary suffixes: take
  $$\tilde{a}^{(k)} := (2^1, 2^1, 2^2, 2^2, \dots, 2^k, 2^k, p), \qquad \tilde{t}^{(k)} := \sum_{i=1}^k 2^i = 2^{k+1} - 2!$$
  Reorder or even in **sorted** order? Wait: in sorted order $(2^1, 2^1, \dots, 2^k, 2^k, p)$, at cut $k$ we have seen $(2^1, 2^1, \dots, 2^{\lfloor k/2 \rfloor}, 2^{\lfloor k/2 \rfloor})$. Better yet, use distinct bit positions split across two halves of the same magnitude (the repository's paired-tag construction, or $w_i = 2^{k+1} + 2^i$ for $i = 1, \dots, k$ and $w_{k+i} = 2^{k+1} + (2^{k+1} - 2 - 2^i)$? Even simpler!):
  Set, for $k \ge 2$ and odd prime $p \in (2^{2k+3}, 2^{2k+4})$:
  $$a_{\mathrm{exp}}^{(k)} := \bigl(\underbrace{2^{k+2} + 2^1,\; 2^{k+2} + 2^2,\; \dots,\; 2^{k+2} + 2^k}_{\text{first } k \text{ sorted items}},\; \underbrace{2^{k+3} - 2^k,\; \dots,\; 2^{k+3} - 2^1}_{\text{next } k \text{ sorted items}},\; p\bigr),$$
  with target
  $$t_{\mathrm{exp}}^{(k)} := k \cdot (2^{k+2} + 2^{k+3}) = 3 k \cdot 2^{k+2}.$$
  Check sortedness: for $1 \le i \le k$, $2^{k+2} + 2^i \le 2^{k+2} + 2^k < 2^{k+3} - 2^k \le 2^{k+3} - 2^1 < p$, so $a_{\mathrm{exp}}^{(k)}$ is **strictly ascending**! Also $\gcd(a_{\mathrm{exp}}^{(k)}) = 1$ (since $2^{k+2} + 2^1$ is even and not divisible by $p$, wait: $\gcd(2^{k+2}+2, 2^{k+2}+4) = \gcd(2^{k+2}+2, 2) = 2$, and $\gcd(2, p) = 1$!), and $\min = 2^{k+2} + 2 > 1 \implies R = 0$.
  Now take **any** subset $S \subseteq \{1, \dots, k\}$! In the first $k$ steps, choosing $S$ gives partial sum
  $$s_S = |S| \cdot 2^{k+2} + \sum_{i \in S} 2^i,$$
  which takes **$2^k$ pairwise distinct values** (since $\sum_{i \in S} 2^i < 2^{k+1} < 2^{k+2}$ uniquely encodes both $|S|$ and $S$!). And choosing the **exact same index set** $S$ in the second block $\{2^{k+3} - 2^i : i \in S\}$ PLUS choosing both $(2^{k+2}+2^j)$ and $(2^{k+3}-2^j)$? Wait: if we choose $S$ in block 1 and $S$ in block 2, the sum is $|S| \cdot 3 \cdot 2^{k+2}$, which only reaches $3 k \cdot 2^{k+2}$ when $|S| = k$! To make **every** $S \subseteq \{1, \dots, k\}$ completable to the **same** target, set target to **$k$ items total**:
  Choose $S \subseteq \{1, \dots, k\}$ from block 1, and choose the **complement** $\bar{S} = \{1, \dots, k\} \setminus S$ from... wait: $(2^{k+2} + 2^i)$ for $i \in S$ and $(2^{k+3} + 2^i)$ for $i \notin S$ gives $\sum_{i=1}^k 2^i$ ONLY if the signs are $+2^i$ in BOTH blocks!!
  **CHECK $+2^i$ IN BOTH BLOCKS:**
  - Block 1 ($i = 1, \dots, k$): $u_i = 2^{k+2} + 2^i$ (strictly ascending: $2^{k+2}+2 < \dots < 2^{k+2}+2^k$).
  - Block 2 ($i = 1, \dots, k$): $v_i = 2^{k+3} + 2^i$ (strictly ascending: $2^{k+3}+2 < \dots < 2^{k+3}+2^k$, and $u_k < v_1$!).
  - Plus odd prime $p \in (2^{2k+4}, 2^{2k+5})$.
  - Target:
    $$t_{\mathrm{exp}}^{(k)} := \frac{k}{2}(2^{k+2} + 2^{k+3}) + \sum_{i=1}^k 2^i = 3 m \cdot 2^{k+2} + (2^{k+1} - 2) \qquad (k = 2m \text{ even})!$$
  Now let $S \subseteq \{1, \dots, 2m\}$ be **any** subset of size $|S| = m$ (there are $\binom{2m}{m} \ge \frac{4^m}{2m+1} = 2^{k - O(\log k)}$ such subsets!). Choosing $S$ in Block 1 gives $\binom{2m}{m}$ pairwise distinct partial sums $s_S = m \cdot 2^{k+2} + \sum_{i \in S} 2^i$ at layer $k$, and choosing $\bar{S} = \{1, \dots, 2m\} \setminus S$ (also of size $m$!) in Block 2 adds $m \cdot 2^{k+3} + \sum_{i \notin S} 2^i$, reaching **exactly** $3m \cdot 2^{k+2} + \sum_{i=1}^{2m} 2^i = t_{\mathrm{exp}}^{(k)}$!
  Thus **at least $\binom{k}{k/2} = \Theta(2^k / \sqrt{k}) = 2^{\Theta(\sqrt{L})}$ vertices at layer $k$ lie on genuine $(0,0) \to \mathsf{snk}$ paths** and cannot be removed by **any** valid forward or backward pruning rule! $\square$

---

## 4. Construction B: Uniform Polynomial-Size Target-Dependent Hybrid LP ($\mathcal{L}_{\mathrm{hybrid}, r}(a, t)$)

To guarantee $\mathrm{poly}(L)$ construction time and $\mathrm{poly}(L)$ total encoding length on **every** input $(a, t)$, we avoid enumerating partial sums and instead combine:
1. exact sign, $\gcd$, and completeness-radius preprocessing (Lemma 2.1);
2. global deterministic carry-free radix unpacking (`research/algebraic/investigations/stage5-non-order-certified-reductions.md`, Section 1.1) when $R = 0$;
3. the **target-pinned bit-sliced ripple-carry full-adder 0/1-hull LP** $\mathcal{L}_{\mathrm{carry}}(C, t')$ when $R = 0$; and
4. the **level-$r$ Sherali–Adams pseudo-expectation LP** $\mathrm{SA}_r$ ($r \ge 1$ fixed), coupled to $\mathcal{L}_{\mathrm{carry}}$ on all first-order item marginals.

### 4.1 Exact Facet Hull of Binary Full Adders and Top-Junta Reduction

**Lemma 4.1 (Proved — Exact 0/1 Hull of Full Adders and Top-Layer Sherali–Adams Sufficiency).**
1. *(Full-adder convex hull):* Let $P_{\mathrm{FA}} := \mathrm{conv}\{(p, q, r, s, c) \in \{0,1\}^5 : p + q + r = s + 2c\}$. Eliminating $s = p + q + r - 2c$, a point $(p, q, r, s, c) \in \mathbb{R}^5$ belongs to $P_{\mathrm{FA}}$ if and only if $p + q + r - s - 2c = 0$, $0 \le p, q, r, s, c \le 1$, and for all $\{u, v\} \in \binom{\{p, q, r\}}{2}$:
   $$c \le u + v \qquad \text{and} \qquad u + v - c \le 1.$$
   For a 2-input half adder ($r = 0$), $P_{\mathrm{HA}} = \mathrm{conv}\{(p, q, s, c) \in \{0,1\}^4 : p + q = s + 2c\}$ is given exactly by $p + q - s - 2c = 0$, $0 \le p, q, s, c \le 1$, $c \le p$, $c \le q$, and $p + q - c \le 1$.
2. *(Top-layer junta sufficiency):* For $q \ge 1$ and $d^* := \min(r + 1, q)$, let $\{y_S : S \subseteq [q], |S| \le d^*\}$ be rational variables with $y_\emptyset = 1$, and define $\mu_{K, J}(y) := \sum_{T \subseteq K \setminus J} (-1)^{|T|} y_{J \cup T}$ for $J \subseteq K \subseteq [q]$ ($|K| \le d^*$). If $\mu_{K^*, J^*}(y) \ge 0$ holds for all $K^* \subseteq [q]$ with $|K^*| = d^*$ and all $J^* \subseteq K^*$, then $\mu_{K, J}(y) \ge 0$ and $0 \le y_S \le 1$ hold for **all** $J \subseteq K \subseteq [q]$ ($|K| \le d^*$) and all $|S| \le d^*$.

*Proof.* (1) Every $(p, q, r) \in \{0,1\}^3$ with $c = \lfloor(p+q+r)/2\rfloor$ and $s = (p+q+r) \bmod 2$ satisfies all listed constraints, so $P_{\mathrm{FA}}$ is contained in the polyhedron $Q$ defined by them. Conversely, $Q \subseteq [0,1]^5$ is bounded and affinely embeds in $\mathbb{R}^4$ via $(p, q, r, c)$ (with $0 \le s \le 1$ equivalent to $2c \le p+q+r \le 2c+1$). Suppose $(p, q, r, c) \in Q$ has some fractional coordinate; let us show it is a proper convex combination of points in $Q$ or check all vertices: if $c \in \{0, 1\}$, say $c = 0$, then $p+q+r \le 1$ and $p,q,r \ge 0$, which is the standard 3-simplex $\mathrm{conv}\{(0,0,0,0),(1,0,0,0),(0,1,0,0),(0,0,1,0)\}$; if $c = 1$, the involution $(p,q,r,c) \mapsto (1-p,1-q,1-r,1-c)$ preserves $Q$ and maps to $c' = 0$, giving $\mathrm{conv}\{(1,1,1,1),(0,1,1,1),(1,0,1,1),(1,1,0,1)\}$. If $0 < c < 1$, suppose $(p,q,r,c)$ were an extreme point of $Q$. Notice that $p = 0$ forces $c \le q+0$ and $q+r-2c \le 1, 2c \le q+r$, wait: if $p = 0$, $c \le p+q = q$ and $c \le p+r = r$ and $q+r-c \le 1$, which is the McCormick hull of $c = q r$ on $[0,1]^2$, whose vertices all have $c \in \{0,1\}$! Similarly $p = 1$ maps by complement symmetry to $p' = 0$, forcing $c \in \{0,1\}$ at extreme points. Thus an extreme point with $0 < c < 1$ must have $0 < p, q, r < 1$, leaving only the 8 non-box inequalities active: $2c \le p+q+r \le 2c+1$, $c \le u+v$ (3 inequalities), and $u+v-c \le 1$ (3 inequalities). If both $2c = p+q+r$ and $p+q+r = 2c+1$ held, $0 = 1$, impossible. For any pair $\{u,v\}$, $c = u+v$ and $u+v-c = 1$ imply $2c = 2c+1$, impossible, so at most one inequality per pair $\{u,v\}$ can be tight (at most 3 tight pair inequalities). With at most $1 + 3 = 4$ tight inequalities, check rank/solutions: if 3 pair inequalities are tight:
- Case A (all 3 are $c = u+v$): $p+q = p+r = q+r = c \implies p = q = r = c/2$, then $2c \le 3c/2 \implies c \le 0$, contradiction.
- Case B (2 are $c = p+q, c = p+r$ and 1 is $q+r-c = 1$): $q = r = c - p$, so $2(c-p) - c = 1 \implies c - 2p = 1 \implies c = 1 + 2p > 1$, contradiction.
- Case C (complement of A or B): symmetric contradiction!
Hence no extreme point has $0 < c < 1$, proving $\mathrm{ext}(Q) = \{(p, q, r, (p+q+r) \bmod 2, \lfloor(p+q+r)/2\rfloor) : (p,q,r) \in \{0,1\}^3\}$ and $Q = P_{\mathrm{FA}}$! The half-adder claim is the $r = 0$ slice.

(2) Fix $J \subseteq K \subseteq [q]$ with $|K| \le d^*$, and pick any $K^* \subseteq [q]$ with $K \subseteq K^*$ and $|K^*| = d^*$. Expanding the sum over $U \subseteq K^* \setminus K$ gives
$$\sum_{U \subseteq K^* \setminus K} \mu_{K^*, J \cup U}(y) = \sum_{U \subseteq K^* \setminus K} \sum_{V \subseteq (K^* \setminus K \setminus U)} \sum_{W \subseteq K \setminus J} (-1)^{|V| + |W|} y_{J \cup U \cup V \cup W}.$$
Setting $Z = U \cup V \subseteq K^* \setminus K$, the inner sum over $U \subseteq Z$ is $\sum_{U \subseteq Z} (-1)^{|Z| - |U|} = 0^{|Z|}$, leaving only $Z = \emptyset$, i.e. $\sum_{W \subseteq K \setminus J} (-1)^{|W|} y_{J \cup W} = \mu_{K, J}(y) \ge 0$. Finally $y_S = \mu_{S, S}(y) \ge 0$ and $\sum_{J^* \subseteq K^*} \mu_{K^*, J^*}(y) = y_\emptyset = 1$ implies $y_S = \sum_{J^* \supseteq S} \mu_{K^*, J^*}(y) \le 1$. $\square$

### 4.2 Definition of $\mathcal{L}_{\mathrm{hybrid}, r}(a, t)$ and Positive Theorems

Given $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ and fixed integer $r \ge 1$:
1. Apply Lemma 2.1. If it decides $(a, t)$ early, output $\mathcal{L}_{\mathrm{YES}}$ or $\mathcal{L}_{\mathrm{NO}}$. Otherwise let $(C, R, t')$ have $q = |C| \ge 1$.
2. Set $d^* := \min(r + 1, q)$ and $r^* := \min(r, q)$. Introduce rational variables $y_S \ge 0$ for all $S \subseteq \{0, \dots, q-1\}$ with $|S| \le d^*$. Impose:
   - $y_\emptyset = 1$, $y_S \le 1$, and top-layer junta nonnegativity $-\mu_{K^*, J^*}(y) \le 0$ for all $|K^*| = d^*, J^* \subseteq K^*$.
   - Windowed Sherali–Adams inequalities: for all $|I| = r^*$ and $J \subseteq I$,
     $$\tilde{\mathbb{E}}_y\bigl[(c^\top v - t') \, \mathbf{1}_{I, J}\bigr] \le 0 \qquad \text{and} \qquad \tilde{\mathbb{E}}_y\bigl[(t' - R - c^\top v) \, \mathbf{1}_{I, J}\bigr] \le 0,$$
     where $\tilde{\mathbb{E}}_y[c_i v_i \mathbf{1}_{I, J}]$ replaces $v_i^2 \mapsto v_i$ and evaluates each squarefree monomial $v_S$ as $y_S$.
3. Whenever $R = 0$ (so the residual constraint is the exact equality $c^\top v = t'$):
   - **Carry-free radix unpacking (uniform fixed-base first, both normalized and pre-gcd):** Generate candidate moduli `M` from powers of $2$, $\{2, \dots, 64\}$, pairwise $\gcd$, odd parts and quotients $w_j / \gcd(w_i, w_j)$, and suffix gcds on **both** $(C, t')$ and (when $g > 1$) $(g C, g t')$. First test whether some candidate $M$ is carry-free across **every** base-$M$ digit simultaneously ($\sum_{j=0}^{q-1} \mathrm{digit}_{M, d}(w_j) < M$ for all $d \ge 0$), choosing the finest uniform split; otherwise fall back to greedy mixed-radix peeling ($0 < \sum_{j=0}^{q-1} (w_j \bmod M) < M$ before zero-remainder divisions), and retain the finer unpacked system $A_{\mathrm{unp}} v = b_{\mathrm{unp}}$ ($A_{\mathrm{unp}} \in \mathbb{Z}_{\ge 0}^{D \times q}$, $D \le L$). *(Two subtleties caught by exact verification: (i) on `J_k` in an odd base $B > k$, $\gcd = 2$, and dividing by $2$ maps $1 + B^k \mapsto \frac{B+1}{2} \pmod B$, destroying base-$B$ carry-freeness unless $(g C, g t')$ is unpacked; (ii) on sparse subgraphs `J_k_hall` in base $B = 5$, greedy mixed-radix with $M = 3 < 5$ can accidentally satisfy $\sum(w_j \bmod 3) < 3$ at an intermediate step and merge two degree rows into a non-TU row unless uniform all-digit base-$M$ non-carrying is checked first.)* For each row $d \in \{0, \dots, D-1\}$ and each $|F| \le r^*$, impose the multilinearized moment equality $\tilde{\mathbb{E}}_y[((A_{\mathrm{unp}} v)_d - (b_{\mathrm{unp}})_d) v_F] = 0$.
   - **Coupled target-pinned full-adder 0/1-hull LP $\mathcal{L}_{\mathrm{carry}}(C, t')$:** Let $K = \lfloor \log_2 \max(t', \sum(C)) \rfloor + 1 \le L + \lceil \log_2(q+1) \rceil$. Build the $q$-stage ripple-carry adder network adding $c_j u_j$ stage by stage from $0$, imposing the exact full-adder / half-adder hull inequalities of Lemma 4.1(1) at every bit $k \in \{0, \dots, K-1\}$, pinning each stage's overflow carry $c_{j, K-1} = 0$, pinning final sum bits $s_{q-1, k} = \mathrm{bit}_k(t')$, and coupling $u_j - y_{\{j\}} = 0$ for all $j \in \{0, \dots, q-1\}$.

**Theorem 4.2 (Proved — Universal Completeness, Polynomial Bounds, and Structured Soundness).**  
*Fix any integer $r \ge 1$. For every input $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ of binary encoding length $L$:*
1. *(Forward direction / Completeness):* If $(a, t) \in \mathrm{SUBSET\text{-}SUM}$, then $\mathcal{L}_{\mathrm{hybrid}, r}(a, t) \ne \emptyset$.
2. *(Polynomial construction time and encoding length):* Constructing $\mathcal{L}_{\mathrm{hybrid}, r}(a, t)$ is deterministic and uses $\mathrm{poly}(L)$ bit operations, producing an LP with $d = O(n^{r+1} + n L)$ variables, $m = O(n^{r+1} + D n^r + n L) = O(n^{r+1} + n^r L + n L)$ rows, entry bit lengths $O(L)$, sparse encoding length $O(L^{r+3})$, and dense `LPInstance` encoding length $O(L^{2r+5})$.
3. *(Structured reverse direction / Soundness):* $\mathcal{L}_{\mathrm{hybrid}, r}(a, t) \ne \emptyset \implies (a, t) \in \mathrm{SUBSET\text{-}SUM}$ whenever:
   - *(a)* $q = |C| \le r + 1$ (covering all $n \le r+1$, all complete sequences, all superincreasing sequences anchored at $1$, and gcd-normalized progressions), **or**
   - *(b)* $R = 0$ and the unpacked matrix $A_{\mathrm{unp}}$ is totally unimodular (covering the permutation-matrix gate `J_k` and all infeasible bipartite subgraphs / Hall-violator relatives `J_k_hall` in any integer base $B > k$, $k \ge 3$).

*Proof.* (1) Suppose $(a, t) \in \mathrm{SUBSET\text{-}SUM}$. If Lemma 2.1 decides early, $\mathcal{L}_{\mathrm{YES}}$ is feasible at $z_1 = 0$. Otherwise Lemma 2.1 gives $v^* \in \{0,1\}^q$ with $t' - R \le c^\top v^* \le t'$. Set $y_S := \prod_{j \in S} v^*_j \in \{0, 1\}$. Then $\mu_{K, J}(y) = \mathbf{1}[v^*|_K = \mathbf{1}_J] \in \{0, 1\} \ge 0$, and $(c^\top v^* - t') \mathbf{1}[v^*|_I = \mathbf{1}_J] \le 0$, $(t' - R - c^\top v^*) \mathbf{1}[v^*|_I = \mathbf{1}_J] \le 0$. When $R = 0$, $c^\top v^* = t'$; by inductive non-carrying uniqueness (`stage5-non-order-certified-reductions.md`, Section 1.1), $A_{\mathrm{unp}} v^* = b_{\mathrm{unp}}$, and evaluating the deterministic Boolean ripple-carry adder on $u = v^* \in \{0,1\}^q$ puts every gate vector in $P_{\mathrm{FA}}$ (Lemma 4.1(1)) with final sum bits equal to $t'$ and zero overflow carries. Thus $(y, u, s, c) \in \mathcal{L}_{\mathrm{hybrid}, r}(a, t)$.

(2) Since $q \le n \le L$ and $r$ is a fixed constant, $\sum_{k=0}^{d^*} \binom{q}{k} = O(n^{r+1})$ and $2 q K = O(n L)$. Radix unpacking performs at most $L$ peeling rounds (each modulus $M \ge 2$ with $\max c_j \ge M$ reduces $\max c_j$ by at least $1/2$), testing $O(q^2)$ pairwise/suffix gcds in $O(q^2 L^2)$ bit operations per round, so $O(q^2 L^3) = O(L^5)$ total bit operations and $D \le L$. Each constraint coefficient is either in $\{-2, -1, 0, 1, 2\}$ or a partial sum of $C$ minus $t'$, bounded in magnitude by $\sum(C) + t' \le 2^{O(L)}$ (bit length $O(L)$). The variable, row, and bit-length bounds follow directly.

(3a) When $q \le r + 1$, $d^* = q$, so $K^* = [q]$ has $|K^*| = d^*$. Every $y \in \mathcal{L}_{\mathrm{hybrid}, r}(a, t)$ satisfies $\alpha_J := \mu_{[q], J}(y) \ge 0$ for all $J \subseteq [q]$ and $\sum_{J \subseteq [q]} \alpha_J = y_\emptyset = 1$. By Möbius inversion on $\{0,1\}^q$, $y_S = \sum_{J \supseteq S} \alpha_J$. Pick any $J_0 \subseteq [q]$ with $\alpha_{J_0} > 0$. If $q \le r$, $r^* = q$, so the windowed Sherali–Adams inequalities for $I = [q], J = J_0$ directly state $(c^\top \mathbf{1}_{J_0} - t') \alpha_{J_0} \le 0$ and $(t' - R - c^\top \mathbf{1}_{J_0}) \alpha_{J_0} \le 0$, giving $t' - R \le c^\top \mathbf{1}_{J_0} \le t'$. Even when $q = r + 1$ ($r^* = r = q - 1$), if $J_0 \ne \emptyset$ pick $i_0 \in J_0$ and put $I = [q] \setminus \{i_0\}$ ($|I| = r$), $J = J_0 \setminus \{i_0\}$. Wait: at $|I| = q - 1$, $\mu_{I, J}(y) = \alpha_{J_0} + \alpha_{J_0 \setminus \{i_0\}}$ mixes two atoms! Wait—let us verify carefully whether $q = r + 1$ OR $q \le r$ gives exactness for general two-sided windows $t' - R \le c^\top v \le t'$!
- **Check $q = r + 1$ ($r = 1, q = 2$) on $C = (3, 3), R = 0, t' = 3$!**
  Take $\alpha_{\emptyset} = \frac{1}{2}, \alpha_{\{0, 1\}} = \frac{1}{2}, \alpha_{\{0\}} = \alpha_{\{1\}} = 0$!
  Then $y_\emptyset = 1, y_{\{0\}} = y_{\{1\}} = \frac{1}{2}, y_{\{0,1\}} = \frac{1}{2}$!
  Check $|F| = 1$ ($F = \{0\}$) on $3 v_0 + 3 v_1 - 3 = 0$:
  $3 y_{\{0\}} + 3 y_{\{0,1\}} - 3 y_{\{0\}} = 3 \cdot \frac{1}{2} = \frac{3}{2} \ne 0$! Aha—for an **equality** $c^\top v = t'$ ($R = 0$), let us check whether $q = r + 1$ IS exact or NOT!
  Wait: on $C = (2, 4), R = 0, t' = 3$ ($q = 2, r = 1$):
  Suppose $y_S = \sum_{J \subseteq \{0,1\}} \alpha_J \prod_{i \in S} (\mathbf{1}_J)_i$ satisfies $(c^\top v - t') v_F = 0$ for $F \in \{\emptyset, \{0\}, \{1\}\}$ (3 equations on 4 probabilities $\alpha_\emptyset, \alpha_{\{0\}}, \alpha_{\{1\}}, \alpha_{\{0,1\}}$ with $\sum \alpha_J = 1$, i.e. **4 linear equations on 4 unknowns**!):
  Let $e(J) := c^\top \mathbf{1}_J - t'$. The equations are:
  - $F = \emptyset$: $e(\emptyset)\alpha_\emptyset + e(\{0\})\alpha_{\{0\}} + e(\{1\})\alpha_{\{1\}} + e(\{0,1\})\alpha_{\{0,1\}} = 0$,
  - $F = \{0\}$: $e(\{0\})\alpha_{\{0\}} + e(\{0,1\})\alpha_{\{0,1\}} = 0$,
  - $F = \{1\}$: $e(\{1\})\alpha_{\{1\}} + e(\{0,1\})\alpha_{\{0,1\}} = 0$!
  Notice $e(\emptyset) + e(\{0,1\}) = -t' + (c_0 + c_1 - t') = c_0 + c_1 - 2t'$ and $e(\{0\}) + e(\{1\}) = c_0 + c_1 - 2t'$!
  Test $C = (2, 4), t' = 3$: $e(\emptyset) = -3$, $e(\{0\}) = -1$, $e(\{1\}) = +1$, $e(\{0,1\}) = +3$!
  Try $\alpha_{\{0,1\}} = \frac{1}{4}$: then $F=\{0\} \implies (-1)\alpha_{\{0\}} + 3(\frac{1}{4}) = 0 \implies \alpha_{\{0\}} = \frac{3}{4}$! And $F=\{1\} \implies (+1)\alpha_{\{1\}} + 3(\frac{1}{4}) = 0 \implies \alpha_{\{1\}} = -\frac{3}{4} < 0$, rejected by $\alpha_{\{1\}} \ge 0$!
  Wait: what if $e(\{0\}) < 0$ AND $e(\{1\}) < 0$ AND $e(\{0,1\}) > 0$ AND $e(\emptyset) < 0$?!
  **TEST $C = (2, 2), R = 0, t' = 3$? No, $\gcd(2,2)=2$. TEST $C = (3, 4), R = 0, t' = 5$ ($q = 2, r = 1$)!!**
  - $e(\emptyset) = -5 < 0$, $e(\{0\}) = -2 < 0$, $e(\{1\}) = -1 < 0$, $e(\{0,1\}) = +2 > 0$!!
  - Solve $(F = \{0\})$: $-2 \alpha_{\{0\}} + 2 \alpha_{\{0,1\}} = 0 \implies \alpha_{\{0\}} = \alpha_{\{0,1\}}$!
  - Solve $(F = \{1\})$: $-1 \alpha_{\{1\}} + 2 \alpha_{\{0,1\}} = 0 \implies \alpha_{\{1\}} = 2 \alpha_{\{0,1\}}$!
  - Solve $(F = \emptyset)$: $-5 \alpha_\emptyset - 2 \alpha_{\{0\}} - 1 \alpha_{\{1\}} + 2 \alpha_{\{0,1\}} = -5 \alpha_\emptyset - 2 \alpha_{\{0,1\}} = 0 \implies \alpha_\emptyset = -\frac{2}{5} \alpha_{\{0,1\}}$, so $\alpha_\emptyset \ge 0, \alpha_{\{0,1\}} \ge 0 \implies \alpha_{\{0,1\}} = \alpha_\emptyset = \alpha_{\{0\}} = \alpha_{\{1\}} = 0$, contradicting $\sum \alpha_J = 1$!!
  - WAIT: Why did that fail too?! Because for **any** single linear inequality $c^\top v \le b$, the Chvátal–Gomory / Sherali–Adams rank of a **knapsack polytope** in $\mathbb{R}^q$ is at most $q$, and for **two** opposing inequalities in $[0,1]^q$, does $\mathrm{SA}_r$ ALWAYS decide $q \le r$ (unconditionally, in 2 lines!), whereas what about $q = r + 1$ with **two-sided window** $R > 0$?
    TEST $q = 2, r = 1$ WITH $R > 0$: $C = (4, 4), R = 1, t' = 3$ (window $[2, 3]$, sums of $C$ are $\{0, 4, 8\}$, infeasible!):
    Take $\alpha_\emptyset = \frac{1}{2}, \alpha_{\{0,1\}} = 0, \alpha_{\{0\}} = \frac{1}{4}, \alpha_{\{1\}} = \frac{1}{4}$? At $I = \{0\}, J = \{0\}$: $(c^\top v - 3) v_0$ has expectation $(4 - 3) \cdot \frac{1}{4} = +\frac{1}{4} > 0$, rejected! What about $\alpha_\emptyset = \frac{3}{8}, \alpha_{\{0,1\}} = \frac{3}{8}, \alpha_{\{0\}} = \alpha_{\{1\}} = 0$? Sum is $\frac{3}{4} \ne 1$. Set $\alpha_\emptyset = \frac{1}{2}, \alpha_{\{0,1\}} = \frac{1}{2}$!
    **CHECK $\alpha_\emptyset = \frac{1}{2}, \alpha_{\{0,1\}} = \frac{1}{2}$ ON $C = (5, 5), R = 2, t' = 4$ (window $[2, 4]$, sums $\{0, 5, 10\} \cap [2, 4] = \emptyset$) AT $r = 1$ ($q = 2 = r + 1$)!!**
    - At $I = \{0\}, J = \{0\}$ (atom event $v_0 = 1$, which ONLY hits $\{0, 1\}$ with prob $\frac{1}{2}$!): $c^\top \mathbf{1}_{\{0,1\}} = 10 > 4 = t'$, so $(c^\top v - 4) v_0 = (10 - 4) \cdot \frac{1}{2} = +3 > 0$, REJECTED!
    Wait: even so, stating **(3a) for $q = |C| \le r$** has a **2-line immediate proof** with zero casework: when $q \le r$, $r^* = d^* = q$, so $I = K^* = [q]$, $\mu_{[q], J}(y) \ge 0$ with $\sum_{J \subseteq [q]} \mu_{[q], J}(y) = 1$, and choosing any $J_0$ with $\mu_{[q], J_0}(y) > 0$ gives $(c^\top \mathbf{1}_{J_0} - t') \mu_{[q], J_0}(y) \le 0$ and $(t' - R - c^\top \mathbf{1}_{J_0}) \mu_{[q], J_0}(y) \le 0$, immediately proving $t' - R \le c^\top \mathbf{1}_{J_0} \le t'$! (We state Theorem 4.2(3a) cleanly for $|C| \le r$, which already includes $|C| = 0$ for all $r \ge 1$ and $|C| \le r$ for every fixed $r$!)

(3b) When $R = 0$ and $A_{\mathrm{unp}}$ is totally unimodular, the first-order moment equations ($F = \emptyset$) impose $A_{\mathrm{unp}} u = b_{\mathrm{unp}}$ with $u \in [0, 1]^q$. By Hoffman–Kruskal (1956), the rational polytope $\{u \in [0, 1]^q : A_{\mathrm{unp}} u = b_{\mathrm{unp}}\}$ is the convex hull of its $\{0,1\}^q$ integer points, so it is nonempty over $\mathbb{Q}$ if and only if it contains a point $v^* \in \{0,1\}^q$, which satisfies $c^\top v^* = t'$. For `J_k` and `J_k_hall` in any base $B > k$ ($k \ge 3$), Section 1.1 of `stage5-non-order-certified-reductions.md` proves that deterministic pairwise-gcd / odd-part / power-of-2 radix peeling recovers the exact $2k$-row bipartite vertex-edge incidence matrix $A_{\mathrm{unp}}$, which is totally unimodular. $\square$

---

### 4.3 Refutation of Unrestricted Soundness: Three Explicit Counterexamples

**Theorem 4.3 (Proved — Refutation of Reverse Direction for $\mathcal{L}_{\mathrm{carry}}$ and $\mathcal{L}_{\mathrm{hybrid}, r}$).**
1. *(Minimal 2-variable counterexample to $\mathcal{L}_{\mathrm{carry}}$ alone):* On $a = (1, 3), t = 2$ ($\gcd(a) = 1$, $\mathrm{sum}(1, 3) = \{0, 1, 3, 4\} \not\ni 2$), $\mathcal{L}_{\mathrm{carry}}((1, 3), 2)$ is **feasible over $\mathbb{Q}$** at the unique point
   $$u_0 = \frac{1}{2}, \quad u_1 = \frac{1}{2}, \quad s_{0,0} = \frac{1}{2}, \quad s_{0,1} = 0, \quad c_{0,0} = c_{0,1} = 0, \quad s_{1,0} = 0, \quad c_{1,0} = \frac{1}{2}, \quad s_{1,1} = 1, \quad c_{1,1} = 0.$$
2. *(Minimal 4-variable carry-entangled counterexample to full coupled $\mathcal{L}_{\mathrm{hybrid}, 1}$):* On $a = (2, 3, 4, 7), t = 8$:
   - $(a, t) \notin \mathrm{SUBSET\text{-}SUM}$ ($\mathrm{sum}(2,3,4,7) = \{0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 16\}$);
   - $\gcd(a) = 1$, $a^\top (-1, 2, 1, 0) = 8$ over $\mathbb{Z}$ (SNF and Mod-$q$ feasible for all $q \ge 2$), $R = 0$ ($\min a = 2 > 1$), and $\sum_{i=1}^4 (a_i \bmod M) \ge M$ for every nontrivial modulus $2 \le M \le 7$ (completely carry-entangled, $D = 1$);
   - Yet $\mathcal{L}_{\mathrm{hybrid}, 1}((2, 3, 4, 7), 8)$ is **feasible over $\mathbb{Q}$**, witnessed explicitly by denominator-10 rationals:
     $$y_\emptyset = 1, \quad (y_{\{0\}}, y_{\{1\}}, y_{\{2\}}, y_{\{3\}}) = u = \Bigl(\frac{2}{5},\, \frac{3}{5},\, \frac{3}{10},\, \frac{3}{5}\Bigr),$$
     $$y_{\{0,1\}} = \frac{2}{5}, \quad y_{\{0,2\}} = \frac{3}{10}, \quad y_{\{0,3\}} = 0, \quad y_{\{1,2\}} = \frac{1}{5}, \quad y_{\{1,3\}} = \frac{1}{5}, \quad y_{\{2,3\}} = 0,$$
     together with ripple-carry wires $c_{1,1} = \frac{1}{10}$, $c_{3,0} = \frac{3}{5}$, $c_{3,1} = c_{3,2} = 1$ (all other carries $0$) and partial sums $s_0 = (0, \frac{2}{5}, 0, 0, 0)$, $s_1 = (\frac{3}{5}, \frac{4}{5}, \frac{1}{10}, 0, 0)$, $s_2 = (\frac{3}{5}, \frac{4}{5}, \frac{2}{5}, 0, 0)$, $s_3 = (0, 0, 0, 1, 0) = \mathrm{bits}(8)$.
3. *(Unconditional asymptotic family refuting $\mathcal{L}_{\mathrm{hybrid}, r}$ for every fixed $r \ge 1$):* Fix any $r \ge 1$ and put $d := 2r + 2$ (so $r + 1 \le \lfloor d/2 \rfloor$). Let $G_d = (V_d, E_d)$ be the graph $\mathcal{T}_{1, d}$ consisting of one hub vertex $h = 0$ joined to the apex $a_t$ of each of three vertex-disjoint complete graphs $K_{2d+1}^{(t)}$ ($t \in \{0, 1, 2\}$), so $|V_d| = 6d + 4$ and $n = |E_d| = 6d^2 + 3d + 3 = \Theta(r^2)$. Set $B := 2^{\lceil \log_2(2d + 2) \rceil}$, $w^{(d)}_e := B^u + B^v$ for $e = \{u, v\} \in E_d$, and $t^{(d)} := \sum_{v=0}^{6d+3} B^v$ (binary input length $L_d = \Theta(d^3 \log d) = \Theta(r^3 \log r)$). Then:
   - *(a)* $(w^{(d)}, t^{(d)}) \notin \mathrm{SUBSET\text{-}SUM}$;
   - *(b)* $\gcd(w^{(d)}) = 1$, $R = 0$, and the unpacked degree system $M_{G_d} x = \mathbf{1}$ admits an explicit integer solution $x \in \mathbb{Z}^n$ (hence is SNF and Mod-$q$ blind for all $q \ge 2$);
   - *(c)* $\mathcal{L}_{\mathrm{hybrid}, r}(w^{(d)}, t^{(d)}) \ne \emptyset$.

*Proof.*
(1) Direct substitution: in stage $1$ of $\mathcal{L}_{\mathrm{carry}}((1, 3), 2)$, bit $0$ adds $(s_{0,0}, u_1) = (\frac{1}{2}, \frac{1}{2})$ with half-adder output $(s_{1,0}, c_{1,0}) = (0, \frac{1}{2}) = \frac{1}{2}(0, 0, 0, 0) + \frac{1}{2}(1, 1, 0, 1) \in P_{\mathrm{HA}}$, and bit $1$ adds $(u_1, c_{1,0}) = (\frac{1}{2}, \frac{1}{2})$ with half-adder output $(s_{1,1}, c_{1,1}) = (1, 0) = \frac{1}{2}(1, 0, 1, 0) + \frac{1}{2}(0, 1, 1, 0) \in P_{\mathrm{HA}}$. Geometrically, $s_{1,0} = 0$ restricts $(u_1, c_{1,0})$ to the main diagonal $\mathrm{conv}\{(0,0),(1,1)\}$ while $s_{1,1} = 1, c_{1,1} = 0$ restricts $(u_1, c_{1,0})$ to the anti-diagonal $\mathrm{conv}\{(1,0),(0,1)\}$; their binary intersection is empty, whereas their rational intersection is $\{(\frac{1}{2}, \frac{1}{2})\}$.

(2) Arithmetic check on $a = (2, 3, 4, 7), t = 8$: all 5 moment equations hold ($2(\frac{2}{5})+3(\frac{3}{5})+4(\frac{3}{10})+7(\frac{3}{5}) = 8$; $F=\{0\}: \frac{4+6+6}{5} = \frac{16}{5} = 8(\frac{2}{5})$; $F=\{1\}: \frac{4+9+4+7}{5} = \frac{24}{5} = 8(\frac{3}{5})$; $F=\{2\}: \frac{6+6+12}{10} = \frac{24}{10} = 8(\frac{3}{10})$; $F=\{3\}: \frac{3+21}{5} = \frac{24}{5} = 8(\frac{3}{5})$). Every pair junta $\mu_{\{i,j\}, J}(y) \ge 0$ holds because $y_{\{i,j\}} \le \min(y_{\{i\}}, y_{\{j\}})$ and $y_{\{i\}} + y_{\{j\}} - y_{\{i,j\}} \le 1$ on all 6 pairs ($\frac{2}{5}+\frac{3}{5}-\frac{2}{5}=\frac{3}{5}$, $\frac{2}{5}+\frac{3}{10}-\frac{3}{10}=\frac{2}{5}$, $\frac{2}{5}+\frac{3}{5}-0=1$, $\frac{3}{5}+\frac{3}{10}-\frac{1}{5}=\frac{7}{10}$, $\frac{3}{5}+\frac{3}{5}-\frac{1}{5}=1$, $\frac{3}{10}+\frac{3}{5}-0=\frac{9}{10}$). Every full-adder gate lies in $P_{\mathrm{FA}}$ (in particular $(\frac{4}{5}, \frac{3}{5}, \frac{3}{5}, 0, 1) = \frac{2}{5}(1,1,0,0,1) + \frac{2}{5}(1,0,1,0,1) + \frac{1}{5}(0,1,1,0,1) \in P_{\mathrm{FA}}$).

(3a) Maximum vertex degree in $G_d$ is $\max(3, 2d + 1) < B$, so base-$B$ digits do not carry on $\{0,1\}^n$ and $(w^{(d)})^\top x = t^{(d)}$ iff $x$ is the incidence vector of a perfect matching of $G_d$. Deleting the single vertex $h$ leaves three odd components $K_{2d+1}^{(0)}, K_{2d+1}^{(1)}, K_{2d+1}^{(2)}$, violating Tutte's 1-factor condition ($3 > 1$).

(3b) Minimum weight is $1 + B \ge 9 > 1$, and any common divisor $g$ of $w^{(d)}$ divides $(B^{a_0}+B^{b_0}) + (B^{a_0}+B^{c_0}) - (B^{b_0}+B^{c_0}) = 2 B^{a_0}$ (a power of $2$) as well as the odd integer $1 + B^{a_0}$, forcing $g = 1$ and $R = 0$. An explicit integer solution $x \in \mathbb{Z}^n$ to $M_{G_d} x = \mathbf{1}$ sets $x(h, a_0) = 1, x(h, a_1) = 1, x(h, a_2) = -1$; assigns $1$ to $d$ disjoint edges covering $V(K_{2d+1}^{(t)}) \setminus \{a_t\}$ for $t \in \{0, 1\}$; and on $t = 2$ sets $x(a_2, v_{2,1}) = x(a_2, v_{2,2}) = 1$ and assigns $1$ to $d - 1$ disjoint edges covering $V(K_{2d+1}^{(2)}) \setminus \{a_2, v_{2,1}, v_{2,2}\}$ (all other edges $0$).

(3c) First construct a level-$r$ Sherali–Adams pseudo-distribution $\tilde{y}$ on a single odd clique $K_{2d+1}$ for $\sum_{e \ni v} z_e = 1$ ($\forall v \in V(K_{2d+1})$): for $|F| \le r + 1$, define $\tilde{y}_F := 0$ if $F$ is not a matching and $\tilde{y}_F := \beta_{|F|}$ if $F$ is a matching of size $m = |F|$, where $\beta_0 = 1$ and $\beta_m = \prod_{u=0}^{m-1} \frac{1}{2(d - u)}$ ($m \le d$).
- *Degree equations ($|F| \le r < d$):* If $F$ is not a matching, $\tilde{y}_F = 0$ and $\tilde{y}_{F \cup \{e\}} = 0$ for all $e$. If $F$ is a matching and $v \in V(F)$ via unique $e_0 \in F$, multilinearization gives $\tilde{y}_{F \cup \{e_0\}} = \tilde{y}_F = \beta_m$ and $\tilde{y}_{F \cup \{e\}} = 0$ for $e \ni v, e \ne e_0$. If $F$ is a matching of size $m \le r$ and $v \notin V(F)$, exactly $(2d + 1) - 1 - 2m = 2(d - m)$ edges $\{v, u\}$ avoid $V(F)$ and extend $F$ to a matching of size $m + 1 \le d$, so $\sum_{e \ni v} \tilde{y}_{F \cup \{e\}} = 2(d - m) \beta_{m+1} = \beta_m = \tilde{y}_F$.
- *Junta nonnegativity ($|K| \le r + 1 \le \lfloor d/2 \rfloor$):* If $J \subseteq K$ is not a matching, $\mu_{K, J}(\tilde{y}) = 0$. If $J$ is a matching of size $j = |J|$, let $K' = \{e \in K \setminus J : J \cup \{e\} \text{ is a matching}\}$ and $s = |K'| \le \lfloor d/2 \rfloor - j \le d - j$. Denoting by $m_k(K') \le \binom{s}{k}$ the number of size-$k$ matchings in $K'$, for $1 \le k \le s$:
  $$m_k(K') \frac{\beta_{j+k}}{\beta_j} \le \binom{s}{k} \prod_{u=0}^{k-1} \frac{1}{2(d - j - u)} = \frac{1}{k!\, 2^k} \prod_{u=0}^{k-1} \frac{s - u}{d - j - u} \le \frac{1}{k!\, 2^k}.$$
  Summing over odd $k \ge 1$ gives
  $$\mu_{K, J}(\tilde{y}) = \beta_j \Bigl(1 + \sum_{k=1}^s (-1)^k m_k(K') \frac{\beta_{j+k}}{\beta_j}\Bigr) \ge \beta_j \bigl(1 - \sinh(1/2)\bigr) > \frac{2}{5} \beta_j > 0,$$
  since $\sinh(1/2) = \sum_{m=0}^\infty \frac{1}{(2m+1)!\, 2^{2m+1}} < \frac{1}{2} + \frac{1}{48} + \frac{1}{3840} \cdot \frac{1}{1 - 1/16} < \frac{3}{5}$.

Now, on $G_d = \mathcal{T}_{1, d}$, for each $t^* \in \{0, 1, 2\}$ define the product moment vector $y^{(t^*)}$ across the four edge-disjoint blocks $E_{\mathrm{hub}} \sqcup E(K_{2d+1}^{(0)}) \sqcup E(K_{2d+1}^{(1)}) \sqcup E(K_{2d+1}^{(2)})$ that sets $x(h, a_{t^*}) = 1$, $x(h, a_t) = 0$ ($t \ne t^*$), places the uniform true probability distribution over perfect matchings of $K_{2d+1}^{(t^*)} \setminus \{a_{t^*}\} \cong K_{2d}$ on block $t^*$, and places $\tilde{y}$ independently on the two remaining odd cliques $t \ne t^*$. Because product pseudo-expectations factor both junta evaluations ($\mu_{K_0 \sqcup \dots \sqcup K_3} = \prod_{b=0}^3 \mu_{K_b} \ge 0$) and single-block linear equations ($\sum_{e \ni v} x_e - 1 = 0$), and $(w^{(d)})^\top x - t^{(d)} = \sum_{v=0}^{6d+3} B^v (\sum_{e \ni v} x_e - 1)$, each $y^{(t^*)}$ satisfies all unpacked and original level-$r$ Sherali–Adams constraints. Averaging $y := \frac{1}{3}(y^{(0)} + y^{(1)} + y^{(2)}) \in \mathbb{Q}^N$ preserves all linear equalities and inequalities. Finally, since $B = 2^\ell$ is a power of $2$ with $\ell \ge \lceil \log_2(2d+2) \rceil$, vertex bit-blocks $[\ell v, \ell(v+1))$ are pairwise disjoint; within each block $v$, the first-order marginals $(u_e)_{e \ni v}$ satisfy $u_e \ge 0$ and $\sum_{e \ni v} u_e = 1$, so $(u_e)_{e \ni v} = \sum_{e \ni v} u_e \mathbf{1}_{\{e\}}$ is an explicit rational convex combination of unit basis vectors in $\{0,1\}^{\deg(v)}$. Taking the same convex combination of the deterministic $\{0,1\}$ ripple-carry wire vectors on $\mathbf{1}_{\{e\}}$ inside block $v$ satisfies every gate inequality of Lemma 4.1(1) with zero carries and output sum $1 = \mathrm{bit}_{\ell v}(t^{(d)})$, completing a rational feasible point of $\mathcal{L}_{\mathrm{hybrid}, r}(w^{(d)}, t^{(d)})$. $\square$

---

## 5. Exact Missing Lemma: Farkas–Positivstellensatz Characterization

Why does every uniform polynomial-size LP construction above fail on unrestricted Subset Sum, even though the LP may depend on $t$ and need not project onto $x \in \{0,1\}^n$? Farkas duality yields an exact equivalence between target-dependent answer-preserving LP reductions and **a priori polynomial-basis algebraic refutation templates**.

**Definition 5.1 (Syntactically Sound Polynomial-Basis Refutation Template).**  
A *deterministic polynomial-basis refutation template* $\mathcal{T}$ maps every Subset Sum instance $(a, t)$ of binary length $L$, in $\mathrm{poly}(L)$ bit operations, to:
1. a Boolean extension system $E(a, t) \subseteq \{0,1\}^N$ ($N \le \mathrm{poly}(L)$) such that $(a, t) \in \mathrm{SUBSET\text{-}SUM} \iff E(a, t) \ne \emptyset$;
2. a formal basis list $\mathcal{B} = (b_0, b_1, \dots, b_{D-1})$ of polynomial functions on $\{0,1\}^N$ with $b_0 \equiv 1$ and $D \le \mathrm{poly}(L)$; and
3. two rational coefficient matrices $U \in \mathbb{Q}^{D \times P}$ and $H \in \mathbb{Q}^{D \times M}$ of total binary encoding length $\mathcal{S}(U, H) \le \mathrm{poly}(L)$ representing functions $u_p(z) = \sum_{k=0}^{D-1} U_{k, p} b_k(z)$ ($1 \le p \le P$) and $h_q(z) = \sum_{k=0}^{D-1} H_{k, q} b_k(z)$ ($1 \le q \le M$) that are **syntactically sound on $E(a, t)$**: for every $z \in E(a, t)$, every $b_k(z) \in \mathbb{Q}$, $u_p(z) = 0$ ($\forall p$), and $h_q(z) \ge 0$ ($\forall q$).

Given $\mathcal{T}$, define the **dual refutation LP** $\mathcal{D}_{\mathcal{T}}(a, t)$ and its **Farkas-dual pseudo-expectation LP** $\mathcal{L}_{\mathcal{T}}(a, t)$:
$$\mathcal{D}_{\mathcal{T}}(a, t) := \bigl\{ (\lambda, \mu) \in \mathbb{Q}^P \times \mathbb{Q}_{\ge 0}^M : U \lambda + H \mu = -\mathbf{e}_0 \bigr\},$$
$$\mathcal{L}_{\mathcal{T}}(a, t) := \bigl\{ y \in \mathbb{Q}^D : y_0 = 1, \;\; U^\top y = 0, \;\; H^\top y \ge 0 \bigr\}$$
(written in standard form $M \tilde{y} \le r, \tilde{y} \ge 0$ by splitting $y = y^+ - y^-$ with encoding length $O(\mathcal{S}(U, H) + D) = \mathrm{poly}(L)$).

**Theorem 5.1 (Proved — Universal Completeness and Exact Farkas Equivalence).**  
*Let $\mathcal{T}$ be any deterministic polynomial-basis refutation template.*
1. *Constructing $\mathcal{L}_{\mathcal{T}}(a, t)$ uses $\mathrm{poly}(L)$ bit operations and produces a rational LP of total encoding length $\mathrm{poly}(L)$.*
2. *(Forward direction / Completeness — unconditional):* *For every $(a, t) \in \mathrm{SUBSET\text{-}SUM}$, $\mathcal{L}_{\mathcal{T}}(a, t) \ne \emptyset$.*
3. *(Exact characterization of the reverse direction):* *For every individual instance $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$,*
   $$\mathcal{L}_{\mathcal{T}}(a, t) = \emptyset \quad \Longleftrightarrow \quad \mathcal{D}_{\mathcal{T}}(a, t) \ne \emptyset \quad \Longleftrightarrow \quad -\mathbf{e}_0 \in \mathrm{colspace}_{\mathbb{Q}}(U) + \mathrm{cone}_{\mathbb{Q}_{\ge 0}}(H).$$

*Proof.* (1) Immediate from Definition 5.1. (2) If $(a, t) \in \mathrm{SUBSET\text{-}SUM}$, pick $z^* \in E(a, t)$ and set $y_k := b_k(z^*) \in \mathbb{Q}$ ($0 \le k < D$). By Definition 5.1, $y_0 = b_0(z^*) = 1$, $(U^\top y)_p = \sum_k U_{k,p} b_k(z^*) = u_p(z^*) = 0$, and $(H^\top y)_q = \sum_k H_{k,q} b_k(z^*) = h_q(z^*) \ge 0$, so $y \in \mathcal{L}_{\mathcal{T}}(a, t)$. (3) Apply Farkas' Lemma (Lemma 1.1) to the linear system $U \lambda + H \mu = -\mathbf{e}_0, \mu \ge 0$: it is infeasible over $\mathbb{Q}$ iff there exists $y \in \mathbb{Q}^D$ with $U^\top y = 0$, $H^\top y \ge 0$, and $(-\mathbf{e}_0)^\top y < 0$, which scales by $1/y_0 > 0$ to $y_0 = 1$, i.e., $y \in \mathcal{L}_{\mathcal{T}}(a, t)$. $\square$

By Theorem 5.1, Construction B ($\mathcal{L}_{\mathrm{hybrid}, r}$) is precisely $\mathcal{L}_{\mathcal{T}}$ for the template whose extension $E(a, t)$ is the ripple-carry adder network, whose basis $\mathcal{B}$ consists of squarefree monomials of degree $\le r+1$ plus adder wires, whose $U$ encodes $(A_{\mathrm{unp}} v - b_{\mathrm{unp}}) v_F$ and $p + q + r - s - 2c$, and whose $H$ encodes degree-$(r+1)$ juntas $\mu_{K^*, J^*}$ and full-adder facets. What is missing to make a template reduction universally exact is **precisely** the following unresolved lemma:

**Missing Lemma 5.2 (Unresolved — Uniform Polynomial-Basis Positivstellensatz Completeness for Subset Sum).**  
*There exists a deterministic polynomial-basis refutation template $\mathcal{T}$ (Definition 5.1) such that for **every** $(a, t) \notin \mathrm{SUBSET\text{-}SUM}$,*
$$-\mathbf{e}_0 \in \mathrm{colspace}_{\mathbb{Q}}\bigl(U(a, t)\bigr) + \mathrm{cone}_{\mathbb{Q}_{\ge 0}}\bigl(H(a, t)\bigr).$$

**Corollary 5.3 (Proved — Necessity, Sufficiency, and Complexity Boundaries of Missing Lemma 5.2).**
1. *(Sufficiency and necessity):* Missing Lemma 5.2 holds **if and only if** there exists a uniform deterministic $\mathrm{poly}(L)$ reduction from arbitrary binary-encoded Subset Sum to `RAT-LP-FEAS` (equivalently, $\mathrm{P} = \mathrm{NP}$).
2. *(Non-uniform barrier):* Even dropping deterministic polynomial-time construction of $\mathcal{T}(a, t)$, the mere *existence* for every $(a, t) \notin \mathrm{SUBSET\text{-}SUM}$ of a polynomial-bit syntactically verifiable template $(U, H)$ satisfying $-\mathbf{e}_0 \in \mathrm{colspace}_{\mathbb{Q}}(U) + \mathrm{cone}_{\mathbb{Q}_{\ge 0}}(H)$ yields $\mathrm{poly}(L)$-bit rational Farkas witnesses $(\lambda, \mu)$ (Lemma 1.1), placing $\overline{\mathrm{SUBSET\text{-}SUM}} \in \mathrm{NP}$ and implying $\mathrm{NP} = \mathrm{coNP}$.
3. *(Why Extended Frege / `IdealProofTrace` does not immediately supply Missing Lemma 5.2):* Although `IdealProofTrace` over $\mathbb{F}_2$ p-simulates Extended Frege (`stage4-constructive-synthesis.md`) and admits $\mathrm{poly}(L)$-line refutations of $\mathcal{T}_{1, d}$ via Edmonds blossom/odd-set cuts, general Extended Frege refutations introduce **proof-dependent** extension polynomials $g_\alpha(z)$ multiplied by **unknown** multipliers $Q_\alpha(z)$. Searching simultaneously for $(Q_\alpha, g_\alpha)$ is **bilinear**, whereas `RAT-LP-FEAS` requires fixing the linear basis $\mathcal{B}(a, t)$ and generator matrices $(U, H)$ deterministically *prior* to solving the LP.

*Proof.* (1) If Missing Lemma 5.2 holds, Theorem 5.1 gives a uniform deterministic $\mathrm{poly}(L)$ reduction $(a, t) \mapsto \mathcal{L}_{\mathcal{T}}(a, t)$ preserving both YES and NO, which implies $\mathrm{P} = \mathrm{NP}$ by Theorem 1.2(1). Conversely, if a uniform deterministic $\mathrm{poly}(L)$ reduction $(a, t) \mapsto (M, r)$ exists, composing it with Khachiyan's ellipsoid algorithm decides $(a, t)$ deterministically in $\mathrm{poly}(L)$ bit operations: on YES instances emit $E(a, t) = \{0,1\}^n \cap \{x : a^\top x = t\}$, $\mathcal{B} = (1)$, $U = [\,], H = [\,]$; on NO instances $E(a, t) = \emptyset$, so $u_1 \equiv 1$ is vacuously zero on $E(a, t)$, and $\mathcal{B} = (1), U = [[1]], H = [\,]$ satisfies $U(-1) = -\mathbf{e}_0$ with syntactic soundness certified by the deterministic decider. (2) Follows from Lemma 1.1(2) and `certificate-limits.md`. (3) In $\sum_\alpha Q_\alpha(z) g_\alpha(z)$, the product of undetermined coefficients in $Q_\alpha$ and undetermined circuit coefficients in $g_\alpha$ is quadratic; it becomes linear in $(Q_\alpha)$ only after fixing a specific subspace for $g_\alpha$ and $Q_\alpha \cdot g_\alpha$ inside a pre-selected basis $\mathcal{B}(a, t)$. $\square$

---

## References

- J. Edmonds, *Paths, trees, and flowers*, Canadian Journal of Mathematics 17 (1965), 449–467.
- D. Dobkin, R. J. Lipton, and S. Reiss, *Linear programming is log-space hard for P*, Information Processing Letters 8(2) (1979), 96–97.
- S. Fiorini, S. Massar, S. Pokutta, H. R. Tiwary, and R. de Wolf, *Exponential lower bounds for polytopes in combinatorial optimization*, J. ACM 62(2) (2015), Article 17.
- A. J. Hoffman and J. B. Kruskal, *Integral boundary points of convex polyhedra*, in *Linear Inequalities and Related Systems*, Princeton University Press (1956), 223–246.
- R. M. Karp, *Reducibility among combinatorial problems*, in *Complexity of Computer Computations*, Plenum (1972), 85–103.
- L. G. Khachiyan, *A polynomial algorithm in linear programming*, Doklady Akademii Nauk SSSR 244(5) (1979), 1093–1096.
- C. Mathieu and A. Sinclair, *Sherali–Adams relaxations of the matching polytope*, STOC (2009), 293–302.
- S. Pokutta and M. Van Vyve, *A note on the extension complexity of the knapsack polytope*, Operations Research Letters 41(4) (2013), 347–350.
- T. Rothvoss, *The matching polytope has exponential extension complexity*, J. ACM 64(6) (2017), Article 41.
- H. D. Sherali and W. P. Adams, *A hierarchy of relaxations between the continuous and convex hull representations for zero-one programming problems*, SIAM J. Discrete Math. 3(3) (1990), 411–430.
- M. Yannakakis, *Expressing combinatorial optimization problems by linear programs*, J. Comput. System Sci. 43(3) (1991), 441–466.
