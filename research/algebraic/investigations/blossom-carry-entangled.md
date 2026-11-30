# Blossom-Style Inequalities on Carry-Entangled Subset Sum: Exact Recovery Class and Boundary Counterexamples

**Session:** `20261130T031933Z-blossom-carry-entangled` (continuing `20261130T010348Z-subset-sum-lp-feasibility`)  
**Branch:** `research/session/20261130T031933Z-blossom-carry-entangled` (`main` untouched)  
**Claim labels:** Follow `research/PROTOCOL.md` (`Proved`, `Externally established`, `Refuted`, `Unresolved`). No proof of $\mathrm{P} = \mathrm{NP}$ is claimed.

---

## Executive Summary and Claim Classification

In session `20261130T010348Z-subset-sum-lp-feasibility`, the uniform $\mathrm{poly}(L)$-size coupled hybrid LP $\mathcal{L}_{\mathrm{hybrid}, 1}(a, t)$ (combining sign/$\gcd$/completeness-radius preprocessing, carry-free radix unpacking, target-pinned full-adder $0/1$-hull wires $\mathcal{L}_{\mathrm{carry}}$, and level-1 Sherali–Adams moments $\mathrm{SA}_1$) was refuted on its smallest carry-entangled counterexample $w = (2, 3, 4, 7),\, t = 8$.

Here we dissect the exact polyhedral obstruction on $w = (2, 3, 4, 7),\, t = 8$, formulate a blossom-augmented rational LP $\mathcal{L}_{\mathrm{blossom}}(a, t)$ (with both an explicit $O(q^3)$-row construction and an exact $O(q^3)$-operation Barahona–Mahjoub signed-2-lift odd-cycle separator), **prove** exact two-way decision recovery on a precisely defined, deterministic $O(L^3)$-bit recognizable growing class $\mathcal{K}_{\mathrm{EC-1}}$ of carry-entangled Subset Sum instances (which strictly separates $\mathcal{L}_{\mathrm{blossom}}$ from $\mathcal{L}_{\mathrm{hybrid}, 1}$ for all $k \ge 1$), and **refute** extending the same blossom LP to unrestricted sub-doubling carry-entangled instances via explicit exact rational counterexamples at $n = 4$ and $n = 6$.

| Result | Label | Scope and Exact Dependencies |
|---|---|---|
| **Lemma 2.1 (Chord Decomposition of Cut-Polytope Odd-Cycle Blossom Cuts) & Proposition 2.2 (Barahona–Mahjoub $O(q^3)$ Signed-2-Lift Separator)** | **Proved** | Every odd-cycle blossom cut of $\mathrm{CUT}(K_{q+1})$ is a nonnegative integer combination of the $4\binom{q+1}{3}$ triangle cuts; $\mathrm{SA}_1$ supplies the $4\binom{q}{2}$ apex triangles and omits the $4\binom{q}{3}$ unrooted $\{0,\tfrac{1}{2}\}$-blossom triangles. |
| **Theorem 2.3 (Anatomy of $w=(2,3,4,7),\, t=8$ and Quadratic Kernel Lemma)** | **Proved** | Identifies the exact $\mathrm{CUT}(K_5)$ odd-cycle blossom and pairwise conflict violations of $\mathcal{L}_{\mathrm{hybrid}, 1}((2,3,4,7),8)$; proves $\tilde{\mathbb{E}}[(c^\top x - t')^2] = 0$ on $\mathrm{SA}_1$ equalities, yielding universal exactness whenever $(u, y) \in \mathrm{BQP}_q$ (in particular for all $q \le 4$ under $\mathrm{CUT}(K_5)$ facets). |
| **Lemma 3.1 ($O(L^3)$-Bit Certified Universal Carry-Entanglement)** | **Proved** | Checking $c_2 \le 4q$, $\sum_{j=1}^q (c_j \bmod M) \ge M$ for $2 \le M \le c_2$, and sub-doubling $c_j \le \sum_{i<j} c_i$ ($j \ge 3$) runs in $O(L^3)$ bit operations and certifies $\sum_{j=1}^q (c_j \bmod M) \ge M$ for **every** integer $2 \le M \le \max C$ (even when $\max C = 2^{\Theta(L)}$). |
| **Lemma 3.2 (Stationary Infinite Separation inside $\mathcal{K}_{\mathrm{EC-1}}$)** | **Proved** | For all $k \ge 1$, $w^{(k)} = (2, 3, 4, 8, \dots, 2^{k+1}, 2^{k+2}-1),\, t^{(k)} = 2^{k+2}$ lies in $\mathcal{K}_{\mathrm{EC-1}}$ ($k=1$ is $(2,3,4,7), t=8$), is binary-infeasible, and **defeats $\mathcal{L}_{\mathrm{hybrid}, 1}$ for every $k \ge 1$** via an explicit stationary rational witness. |
| **Theorem 3.3 (Exact Polynomial-Time Blossom-LP Feasibility on $\mathcal{K}_{\mathrm{EC-1}}$)** | **Proved** | Recognizes $\mathcal{K}_{\mathrm{EC-1}}$ in $O(L^3)$ bit ops and constructs $\mathcal{L}_{\mathrm{blossom}}(a, t)$ in $O(L^5)$ bit ops ($O(L^3)$ sparse bits, $O(L^5)$ dense bits), proving $(a, t) \in \mathrm{SUBSET\text{-}SUM} \iff \mathcal{L}_{\mathrm{blossom}}(a, t) \ne \emptyset$ for all $(a, t) \in \mathcal{K}_{\mathrm{EC-1}}$. |
| **Proposition 4.1 & Theorem 4.2 (Boundary Counterexamples Outside $\mathcal{K}_{\mathrm{EC-1}}$)** | **Refuted** (for unrestricted sub-doubling carry-entangled class) | (1) $w=(4,5,6,7),\, t=8$ refutes $\mathcal{L}_{\mathrm{hybrid}, 1}$ + all Cut-Polytope odd-cycle blossom cuts ($u = (\tfrac{1}{2},\tfrac{1}{4},\tfrac{1}{2},\tfrac{1}{4})$); (2) $w=(3,4,7,8,11,12),\, t=17$ refutes full $\mathcal{L}_{\mathrm{blossom}}$ ($u = (\tfrac{92}{127}, \tfrac{363}{508}, \tfrac{60}{127}, \tfrac{45}{127}, \tfrac{25}{127}, \tfrac{155}{508})$) via a 3-item $\bmod 4$ carry correlation. |

---

## 1. Anatomy of the Missed Constraint on $w = (2, 3, 4, 7),\, t = 8$

Recall from Theorem 4.3(2) of `subset-sum-lp-feasibility.md` that $w = (2, 3, 4, 7),\, t = 8$ has $\mathrm{sum}(w) = \{0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 16\} \not\ni 8$, $\gcd(w) = 1$ ($w^\top(-1, 2, 1, 0) = 8$), completeness-radius $R = 0$, and $\sum_{i=0}^3 (w_i \bmod M) \ge M$ for every $2 \le M \le 7$, yet $\mathcal{L}_{\mathrm{hybrid}, 1}(w, 8)$ is feasible at:
$$u = \Bigl(\frac{2}{5},\, \frac{3}{5},\, \frac{3}{10},\, \frac{3}{5}\Bigr), \qquad (y_{01}, y_{02}, y_{03}, y_{12}, y_{13}, y_{23}) = \Bigl(\frac{2}{5},\, \frac{3}{10},\, 0,\, \frac{1}{5},\, \frac{1}{5},\, 0\Bigr).$$

### 1.1 The Cut-Polytope Blossom Isomorphism

Map any $\mathrm{SA}_1$ vector $(u_i)_{0 \le i < q}, (y_{ij})_{0 \le i < j < q}$ to edge variables $e \in \mathbb{Q}^{E(K_{q+1})}$ on vertex set $\{*, 0, 1, \dots, q-1\}$ (with apex $*$):
$$e_{*, i} := u_i \quad (0 \le i < q), \qquad e_{i, j} := u_i + u_j - 2 y_{ij} \quad (0 \le i < j < q).$$
For every binary vector $x \in \{0, 1\}^q$, $e_{*, i} = x_i$ and $e_{i, j} = x_i \oplus x_j \in \{0, 1\}$ form the incidence vector of the cut $\delta(\{i : x_i = 1\})$ in $K_{q+1}$. Because every cut intersects every cycle $C \subseteq E(K_{q+1})$ in an **even** number of edges, every odd-cardinality subset $F \subseteq C$ ($|F|$ odd) satisfies the **Cut-Polytope Odd-Cycle Blossom Inequality** (Barahona & Mahjoub 1986; Padberg 1989):
$$\sum_{f \in F} e_f - \sum_{f \in C \setminus F} e_f \le |F| - 1.$$

Substituting $e_{*,i} = u_i$ and $e_{i,j} = u_i + u_j - 2 y_{ij}$ on an **apex-rooted triangle** $\{*, i, j\}$ recovers **precisely** the four $\mathrm{SA}_1$ 2-junta inequalities:
- $F = \{\{i, j\}\}$: $e_{i,j} - e_{*,i} - e_{*,j} \le 0 \iff -2 y_{ij} \le 0 \iff y_{ij} \ge 0$;
- $F = \{\{*, i\}\}$: $e_{*,i} - e_{*,j} - e_{i,j} \le 0 \iff 2(y_{ij} - u_j) \le 0 \iff y_{ij} \le u_j$ (and symmetrically $y_{ij} \le u_i$);
- $F = \{\{*, i\}, \{*, j\}, \{i, j\}\}$: $e_{*,i} + e_{*,j} + e_{i,j} \le 2 \iff 2(u_i + u_j - y_{ij}) \le 2 \iff u_i + u_j - y_{ij} \le 1$.

What $\mathrm{SA}_1$ omits are all **unrooted** triangles $\{i, j, k\} \subseteq \{0, \dots, q-1\}$, which are exact **$\{0, \tfrac{1}{2}\}$-Chvátal–Gomory blossom cuts** (Caprara & Fischetti 1996) of the $\mathrm{SA}_1$ 2-junta system:
1. For $|F| = 3$ ($e_{ij} + e_{ik} + e_{jk} \le 2$), half-summing $(u_i+u_j-y_{ij} \le 1) + (u_i+u_k-y_{ik} \le 1) + (u_j+u_k-y_{jk} \le 1) + (-y_{ij} \le 0) + (-y_{ik} \le 0) + (-y_{jk} \le 0)$ yields $u_i + u_j + u_k - y_{ij} - y_{ik} - y_{jk} \le \lfloor \tfrac{3}{2} \rfloor = 1$.
2. For $|F| = 1$ ($e_{jk} - e_{ij} - e_{ik} \le 0$), half-summing $(y_{ij}-u_i \le 0) + (y_{ik}-u_i \le 0) + (y_{ij}-u_j \le 0) + (y_{ik}-u_k \le 0) + (u_j+u_k-y_{jk} \le 1) + (-y_{jk} \le 0)$ yields $y_{ij} + y_{ik} - y_{jk} - u_i \le \lfloor \tfrac{1}{2} \rfloor = 0$ (and its two cyclic permutations).

At the $\mathcal{L}_{\mathrm{hybrid}, 1}$ witness on $w = (2, 3, 4, 7),\, t = 8$, both unrooted blossom types are violated:
- On $\{1, 2, 3\}$: $u_1 + u_2 + u_3 - y_{12} - y_{13} - y_{23} = \frac{3}{5} + \frac{3}{10} + \frac{3}{5} - \frac{1}{5} - \frac{1}{5} - 0 = \frac{11}{10} > 1$ ($e_{12}+e_{13}+e_{23} = \frac{11}{5} > 2$).
- On $\{0, 1, 2\}$: $y_{01} + y_{02} - y_{12} - u_0 = \frac{2}{5} + \frac{3}{10} - \frac{1}{5} - \frac{2}{5} = +\frac{1}{10} > 0$.
- Simultaneously, bit-0 parity in $\mathcal{L}_{\mathrm{carry}}$ enforces $u_1 = u_3 = \frac{3}{5}$, which on $\{0, 1\}^4$ forces $x_1 = x_3 \implies y_{13} = u_1 = u_3$, whereas capacity $w_1 + w_3 = 10 > 8$ forces $x_1 x_3 = 0 \implies y_{13} = 0$; $\mathrm{SA}_1$ compromised at $y_{13} = \frac{1}{5} > 0$ because $(w^\top x - 8) x_3 = 0$ imposes only $2 y_{03} + 3 y_{13} + 4 y_{23} = u_3$.

---

## 2. Chord Decomposition, $O(q^3)$ Separation, and the Blossom LP $\mathcal{L}_{\mathrm{blossom}}(a, t)$

**Lemma 2.1 (Proved — Complete Odd-Cycle Blossom Closure via $4\binom{q}{3}$ Triangles).**  
*In the complete graph $K_{q+1}$, every odd-cycle blossom inequality $\sum_{f \in F} e_f - \sum_{f \in C \setminus F} e_f \le |F| - 1$ ($|C| \ge 3$, $|F|$ odd) is a nonnegative integer combination of the $4\binom{q+1}{3}$ triangle inequalities. Hence $\mathrm{SA}_1$ together with the $4\binom{q}{3}$ unrooted triangle blossom cuts implies all $2^{\Theta(q \log q)}$ odd-cycle blossom inequalities of $\mathrm{CUT}(K_{q+1})$.*

*Proof.* Induct on $k = |C|$. The base case $k = 3$ is immediate. For $k \ge 4$, write $C = (v_1, v_2, v_3, \dots, v_k, v_1)$ and introduce the chord $g = \{v_1, v_3\} \in E(K_{q+1})$, splitting $C$ into the triangle $T = \{\{v_1, v_2\}, \{v_2, v_3\}, g\}$ and the $(k-1)$-cycle $C' = (C \setminus \{\{v_1, v_2\}, \{v_2, v_3\}\}) \cup \{g\}$. Partition $F = F_1 \sqcup F_2$ with $F_1 = F \cap \{\{v_1, v_2\}, \{v_2, v_3\}\}$. Because $|F| = |F_1| + |F_2|$ is odd, exactly one of $|F_1|, |F_2|$ is odd:
- If $|F_1| = 1$ (odd) and $|F_2|$ is even: apply the triangle inequality on $(T, F_1)$ ($\sum_{f \in F_1} e_f - \sum_{f \in T \setminus (F_1 \cup \{g\})} e_f - e_g \le 0$) plus the inductive $(k-1)$-cycle inequality on $(C', F_2 \cup \{g\})$ ($|F_2 \cup \{g\}| = |F_2| + 1 = |F|$ odd, RHS $|F_2| = |F| - 1$). Adding them cancels $-e_g + e_g$ and gives RHS $|F| - 1$.
- If $|F_1| \in \{0, 2\}$ (even) and $|F_2|$ is odd: apply $(T, F_1 \cup \{g\})$ ($|F_1| + 1$ odd, RHS $|F_1|$) plus $(C', F_2)$ (RHS $|F_2| - 1$). Adding cancels $+e_g - e_g$ and gives RHS $|F_1| + |F_2| - 1 = |F| - 1$. $\square$

**Proposition 2.2 (Proved / Classical — Equivalence with Barahona–Mahjoub $O(q^3)$ Signed-2-Lift Separation).**  
*Given $e \in [0, 1]^{E(K_{q+1})}$, build the $2(q+1)$-vertex weighted graph $\widehat{G}(e)$ with vertices $\{v^+, v^-\}_{v \in V(K_{q+1})}$ where each edge $f = \{u, v\}$ creates parallel edges $\{u^+, v^+\}, \{u^-, v^-\}$ of weight $e_f \ge 0$ and crossed edges $\{u^+, v^-\}, \{u^-, v^+\}$ of weight $1 - e_f \ge 0$. Then $e$ satisfies all odd-cycle blossom inequalities iff $\mathrm{dist}_{\widehat{G}(e)}(v^+, v^-) \ge 1$ for all $v \in V(K_{q+1})$, checkable in $O(q^3)$ exact rational operations via Dijkstra's algorithm from each $v^+$.*

*Proof.* Every walk from $v^+$ to $v^-$ uses an odd number of crossed edges (weight $1 - e_f$) and any number of uncrossed edges (weight $e_f$), so its total weight is $|F| - \sum_{f \in F} e_f + \sum_{f \in W \setminus F} e_f \ge 1 \iff \sum_{f \in F} e_f - \sum_{f \in W \setminus F} e_f \le |F| - 1$. A shortest $v^+ \to v^-$ walk decomposes into a simple odd-crossed cycle $C$ (if it repeated a vertex $w^s$ with the same sign, deleting the even-crossed subloop cannot increase nonnegative weight; if it repeated $w^+$ and $w^-$ on a proper subwalk, that subwalk already has smaller or equal weight $< 1$). $\square$

**Theorem 2.3 (Proved — Refutation of $w = (2, 3, 4, 7),\, t = 8$ and the $\mathrm{BQP}_q$ Quadratic Kernel Lemma).**
1. *Adding the three unrooted $|F|=3$ blossom triangles on $\{0, 1, 3\}, \{0, 2, 3\}, \{1, 2, 3\}$ to $\mathrm{SA}_1((2, 3, 4, 7), 8)$ already makes the LP infeasible over $\mathbb{Q}$ (even without $\mathcal{L}_{\mathrm{carry}}$).*
2. *(Quadratic Kernel Lemma):* *For any $(c, t') \in \mathbb{Z}^q \times \mathbb{Z}$, if $(u, y)$ satisfies the $\mathrm{SA}_1$ moment equations $\sum_{i=0}^{q-1} c_i u_i = t'$ and $c_i u_i + \sum_{j \ne i} c_j y_{\{i,j\}} = t' u_i$ ($0 \le i < q$), then*
   $$\tilde{\mathbb{E}}_{(u,y)}\bigl[(c^\top x - t')^2\bigr] := \sum_{i=0}^{q-1} c_i^2 u_i + 2 \sum_{0 \le i < j < q} c_i c_j y_{\{i,j\}} - 2 t' \sum_{i=0}^{q-1} c_i u_i + (t')^2 = 0.$$
   *Consequently, if $(u, y) \in \mathrm{BQP}_q := \mathrm{conv}\{(x, (x_i x_j)_{i<j}) : x \in \{0,1\}^q\}$, every binary point $x^{(\alpha)}$ in a convex decomposition of $(u, y)$ satisfies $c^\top x^{(\alpha)} = t'$. In particular, for $q \le 3$ ($\mathrm{SA}_1$ + odd-cycle blossom cuts) and $q \le 4$ ($\mathrm{SA}_1$ + odd-cycle + 16 signed $K_5$ pentagon cuts), the relaxation is universally exact.*

*Proof.* (1) Verified directly by exact rational Farkas duality (`verify_blossom_carry_entangled.py`). (2) Sum $c_i (c_i u_i + \sum_{j \ne i} c_j y_{\{i,j\}} - t' u_i) = 0$ over $i = 0, \dots, q-1$ and subtract $t' (\sum_i c_i u_i - t') = 0$ to obtain $\tilde{\mathbb{E}}[(c^\top x - t')^2] = 0$. If $(u, y) = \sum_\alpha \lambda_\alpha (x^{(\alpha)}, x^{(\alpha)}(x^{(\alpha)})^\top)$ with $\lambda_\alpha > 0$, linearity gives $\sum_\alpha \lambda_\alpha (c^\top x^{(\alpha)} - t')^2 = 0 \implies c^\top x^{(\alpha)} = t'$. By Barahona–Mahjoub (1986) and Deza–Laurent (1997), $\mathrm{CUT}(K_4)$ is defined by triangle inequalities and $\mathrm{CUT}(K_5)$ by its 40 triangle and 16 pentagon inequalities. $\square$

### 2.1 Definition of the Uniform Blossom-Augmented LP $\mathcal{L}_{\mathrm{blossom}}(a, t)$

Given $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ of input bit length $L$, construct $\mathcal{L}_{\mathrm{hybrid}, 1}(a, t)$. If Lemma 2.1 decides $(a, t)$ or returns $R > 0$, output $\mathcal{L}_{\mathrm{hybrid}, 1}(a, t)$. When $R = 0$ (stalled positive weights $C = (c_0 \le \dots \le c_{q-1})$, target $t'$, total $\Sigma_C = \sum_{i=0}^{q-1} c_i$), augment $\mathcal{L}_{\mathrm{hybrid}, 1}(a, t)$ with four universally sound polynomial-size constraint families:
- **(B1 — Unary & Pairwise Capacity/Residual Conflict Fixing, $O(q^2)$ rows):**
  - For each $i$: if $c_i > t'$ impose $u_i = 0$; if $\Sigma_C - c_i < t'$ impose $u_i = 1$.
  - For each $i < j$: if $c_i + c_j > t'$ impose $y_{ij} = 0$; if $\Sigma_C - c_i - c_j < t'$ impose $u_i + u_j - y_{ij} = 1$; if $c_i + (\Sigma_C - c_i - c_j) < t'$ impose $u_i - y_{ij} = 0$; if $c_j + (\Sigma_C - c_i - c_j) < t'$ impose $u_j - y_{ij} = 0$.
- **(B2 — Complete Cut-Polytope Odd-Cycle Blossom Closure, $4\binom{q}{3}$ rows):**
  For all $0 \le i < j < k < q$, impose $u_i + u_j + u_k - y_{ij} - y_{ik} - y_{jk} \le 1$ and the three cyclic permutations of $y_{ij} + y_{ik} - y_{jk} - u_i \le 0$.
- **(B3 — Global Cardinality Hypermetric Blossom Cuts, $q - 1$ rows):**
  From $(\sum_{i=0}^{q-1} x_i - m)(\sum_{i=0}^{q-1} x_i - m - 1) \ge 0$ on $\mathbb{Z}$, impose for $m = 1, \dots, q - 1$:
  $$m \sum_{i=0}^{q-1} u_i - \sum_{0 \le i < j < q} y_{ij} \le \frac{m(m+1)}{2}.$$
- **(B4 — Bit-0 Carry-Parity Blossom Cuts, $O(q)$ rows):**
  Let $O := \{j \in \{0, \dots, q-1\} : c_j \text{ is odd}\}$ and $t'_0 := t' \bmod 2$. On $\{0, 1\}^q$, $K_O := \sum_{j \in O} x_j \equiv t'_0 \pmod 2$, so $K_O \in \{t'_0, t'_0 + 2, t'_0 + 4, \dots\}$ never lies in $(a_m, a_m + 2)$ for $a_m := 2m + t'_0$. Thus $(K_O - a_m)(K_O - a_m - 2) \ge 0$ holds on every feasible binary point, yielding:
  $$\sum_{j \in O} u_j \ge 1 \quad (\text{if } t'_0 = 1), \qquad (2 a_m + 1) \sum_{j \in O} u_j - 2 \sum_{\{i,j\} \subseteq O} y_{ij} \le a_m(a_m + 2) \quad (0 \le a_m \le |O|).$$

**Proposition 2.4 (Proved — Universal Completeness and Polynomial Bit Complexity of $\mathcal{L}_{\mathrm{blossom}}$).**  
*For every $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ of binary input length $L$:*
1. *(Completeness):* $(a, t) \in \mathrm{SUBSET\text{-}SUM} \implies \mathcal{L}_{\mathrm{blossom}}(a, t) \ne \emptyset$.
2. *(Construction & encoding bounds):* $\mathcal{L}_{\mathrm{blossom}}(a, t)$ has $d = O(q^2 + q L) = O(L^2)$ variables, $m = O(q^3 + q L) = O(L^3)$ rows, sparse binary encoding length $O(q^3 \log(q+2) + q^2 L) = O(L^3 \log L)$, dense `LPInstance` encoding length $O(L^5)$, and deterministic construction time $O(L^5)$ bit operations.

*Proof.* Every constraint in (B1)–(B4) is satisfied by $(u_i, y_{ij}) = (v^*_i, v^*_i v^*_j)$ for any $v^* \in \{0,1\}^q$ with $c^\top v^* = t'$, combining with Theorem 4.2(1) of `subset-sum-lp-feasibility.md` for (1). Counting variables ($1 + q + \binom{q}{2} + O(q L)$) and rows ($O(q^3 + q L)$) with $q \le n \le L$ and $O(L)$-bit coefficients yields (2). $\square$

---

## 3. Exact Recovery on a Growing Carry-Entangled Class ($\mathcal{K}_{\mathrm{EC-1}}$)

### 3.1 Polynomial-Time Certified Carry-Entanglement and Class Recognition

Testing $\sum_{j=0}^{q-1} (c_j \bmod M) \ge M$ naively across all $2 \le M \le \max C$ would require $\Omega(2^L)$ steps when weights have bit length $\Theta(L)$. The next lemma provides a deterministic $O(L^3)$-bit certificate for **all** moduli simultaneously.

**Lemma 3.1 (Proved — Sub-Doubling Universal Carry-Entanglement Certificate).**  
*Let $2 \le c_0 \le c_1 \le \dots \le c_{q-1}$ ($q \ge 3$) be integers satisfying:*
1. $\sum_{j=0}^{q-1} (c_j \bmod M) \ge M$ *for every integer $2 \le M \le c_1$, and*
2. $c_r \le \sum_{i=0}^{r-1} c_i$ *for every $2 \le r \le q - 1$.*

*Then $\sum_{j=0}^{q-1} (c_j \bmod M) \ge M$ holds for **every** integer $2 \le M \le c_{q-1}$ (so no nontrivial carry-free radix split exists at any modulus). When $c_1 \le 4 q$, Conditions (1)–(2) are decidable deterministically in $O(q^2 L) = O(L^3)$ bit operations.*

*Proof.* For $2 \le M \le c_1$, Condition (1) checks the inequality directly. For $c_1 < M \le c_{q-1}$, let $r \in \{2, \dots, q-1\}$ be the least index with $c_r \ge M$; then $c_0 \le c_1 \le \dots \le c_{r-1} < M$, so $c_i \bmod M = c_i$ for all $0 \le i < r$, and Condition (2) gives
$$\sum_{j=0}^{q-1} (c_j \bmod M) \ge \sum_{i=0}^{r-1} (c_i \bmod M) = \sum_{i=0}^{r-1} c_i \ge c_r \ge M.$$
When $c_1 \le 4q$, Condition (1) tests at most $4q$ moduli, each taking $q$ divisions of $O(L)$-bit integers by $O(\log q)$-bit moduli ($O(q L)$ bit ops per modulus, $O(q^2 L)$ total), and Condition (2) uses $q$ additions of $O(L)$-bit running sums ($O(q L)$ bit ops). $\square$

**Definition 3.1 (The Sub-Doubling Parity-Conflict Carry-Entangled Class $\mathcal{K}_{\mathrm{EC-1}}$).**  
An instance $(a, t) \in \mathbb{Z}^n \times \mathbb{Z}$ belongs to $\mathcal{K}_{\mathrm{EC-1}}$ if Lemma 2.1 preprocessing outputs a stalled residual $(C, R, t')$ with $C = (c_0 \le \dots \le c_{q-1})$, $R = 0$, $q \ge 3$, such that:
1. *(Certified carry-entanglement):* $c_1 \le 4 q$, $\sum_{j=0}^{q-1} (c_j \bmod M) \ge M$ for all $2 \le M \le c_1$, and $c_r \le \sum_{i=0}^{r-1} c_i$ for all $2 \le r < q$;
2. *(Even-core completeness):* Partitioning $C = E \sqcup O$ into even weights $E$ and odd weights $O = (o_0 \le \dots \le o_{p-1})$ ($p \ge 2$ since $M = 2$ in (1) forces at least two odd weights), either $E = \emptyset$ ($R_E := 0$) or the halved multiset $E/2$ has empty completeness-radius stalled set (so $\mathrm{sum}(E) = \{0, 2, 4, \dots, 2 R_E\}$ where $2 R_E = \sum E$);
3. *(Odd-core pairwise threshold):* $o_0 + o_1 > t'$.

*Recognition complexity:* Lemma 2.1 takes $O(L^2 + n \log n \cdot L)$ bit ops; Condition (1) takes $O(q^2 L)$ bit ops; Condition (2) scans sorted $E/2$ in $O(q L)$ bit ops; Condition (3) is one $O(L)$-bit addition and comparison. Total deterministic recognition cost: $O(L^3)$ bit operations.

### 3.2 Unconditional Separation from $\mathcal{L}_{\mathrm{hybrid}, 1}$ Across All $k \ge 1$

**Lemma 3.2 (Proved — Infinite Separating Family inside $\mathcal{K}_{\mathrm{EC-1}}$).**  
*For every integer $k \ge 1$, define*
$$w^{(k)} := \bigl(2,\; 3,\; 4,\; 8,\; \dots,\; 2^{k+1},\; 2^{k+2} - 1\bigr) \in \mathbb{Z}_{>0}^{k+3}, \qquad t^{(k)} := 2^{k+2}$$
*(with $w^{(1)} = (2, 3, 4, 7),\, t^{(1)} = 8$, input bit length $L_k = \Theta(k^2)$). For every $k \ge 1$:*
1. $(w^{(k)}, t^{(k)}) \in \mathcal{K}_{\mathrm{EC-1}}$ *and $(w^{(k)}, t^{(k)}) \notin \mathrm{SUBSET\text{-}SUM}$;*
2. $\mathcal{L}_{\mathrm{hybrid}, 1}(w^{(k)}, t^{(k)}) \ne \emptyset$ *(unaugmented hybrid LP fails on every member of the family).*

*Proof.* (1) Clearly $\min w^{(k)} = 2 > 1$, $\gcd(w^{(k)}) = \gcd(2, 3) = 1 \implies R = 0$, and $c_1 = 3 \le 4(k+3)$. Modulo $2$, $3$ and $2^{k+2}-1$ are odd ($1+1 = 2 \ge 2$); modulo $3$, $2 \bmod 3 = 2$ and $4 \bmod 3 = 1$ ($2+1 = 3 \ge 3$); for $r \ge 2$, $2^r \le 3 + (2^r - 2) = \sum_{i<r} c_i$, and $2^{k+2}-1 < 3 + (2^{k+2}-2) = \sum_{i \le k+1} c_i$. Also $E/2 = (1, 2, \dots, 2^k)$ is complete with $2 R_E = 2^{k+2} - 2$, and $O = (3, 2^{k+2}-1)$ satisfies $3 + (2^{k+2}-1) = 2^{k+2} + 2 > t^{(k)}$. Since $t^{(k)}$ is even, choosing $0$ odd items gives $\le 2^{k+2} - 2 < t^{(k)}$, choosing $1$ gives an odd sum, and choosing $2$ gives $\ge 2^{k+2} + 2 > t^{(k)}$, so $(w^{(k)}, t^{(k)}) \notin \mathrm{SUBSET\text{-}SUM}$.

(2) For $k = 1$, $u = (\frac{2}{5}, \frac{3}{5}, \frac{3}{10}, \frac{3}{5})$ is Theorem 4.3(2) of `subset-sum-lp-feasibility.md`; for $k = 2$ ($w^{(2)} = (2, 3, 4, 8, 15),\, t^{(2)} = 16$), `ExactSimplexSolver` verifies feasibility at $u = (\frac{6}{25}, \frac{3}{5}, \frac{2}{5}, \frac{39}{100}, \frac{3}{5})$. For **every $k \ge 3$**, define the stationary rational vector on $w^{(k)} = (w_0=2, w_1=3, w_2=4, w_3=8, \dots, w_{k+1}=2^{k+1}, w_{k+2}=2^{k+2}-1)$:
$$u_0 = \frac{4}{15}, \quad u_1 = \frac{3}{5}, \quad u_2 = \frac{11}{30}, \quad u_r = \frac{2}{5} \;\; (3 \le r \le k+1), \quad u_{k+2} = \frac{3}{5},$$
$$y_{0,1} = \frac{8}{45}, \quad y_{0,2} = \frac{4}{15}, \quad y_{1,2} = \frac{14}{45}, \quad y_{0,r} = \frac{4}{15}, \quad y_{1,r} = \frac{2}{5}, \quad y_{2,r} = \frac{11}{30} \;\; (3 \le r \le k+1),$$
$$y_{r, r'} = \frac{2}{5} \;\; (3 \le r < r' \le k+1), \qquad y_{1, k+2} = \frac{1}{5}, \qquad y_{i, k+2} = 0 \;\; (i \ne 1).$$
Using $\sum_{r=3}^{k+1} 2^r = 2^{k+2} - 8$, every $\mathrm{SA}_1$ equation holds identically in $k$:
- $F = \emptyset$: $\frac{8}{15} + \frac{9}{5} + \frac{44}{30} + \frac{2}{5}(2^{k+2}-8) + \frac{3}{5}(2^{k+2}-1) = \frac{16+54+44-96-18}{30} + 2^{k+2} = 2^{k+2}$;
- $F = \{0\}$: $\frac{8}{15} + \frac{24}{45} + \frac{16}{15} + \frac{4}{15}(2^{k+2}-8) = \frac{24+24+48-96}{45} + \frac{4}{15} 2^{k+2} = \frac{4}{15} t^{(k)}$;
- $F = \{1\}$: $\frac{16}{45} + \frac{9}{5} + \frac{56}{45} + \frac{2}{5}(2^{k+2}-8) + \frac{1}{5}(2^{k+2}-1) = \frac{16+81+56-144-9}{45} + \frac{3}{5} 2^{k+2} = \frac{3}{5} t^{(k)}$;
- $F = \{2\}$: $\frac{8}{15} + \frac{42}{45} + \frac{44}{30} + \frac{11}{30}(2^{k+2}-8) = \frac{48+84+132-264}{90} + \frac{11}{30} 2^{k+2} = \frac{11}{30} t^{(k)}$;
- $F = \{r\}$ ($3 \le r \le k+1$): $\frac{8}{15} + \frac{6}{5} + \frac{44}{30} + \frac{2}{5}(2^{k+2}-8) = \frac{16+36+44-96}{30} + \frac{2}{5} 2^{k+2} = \frac{2}{5} t^{(k)}$;
- $F = \{k+2\}$: $\frac{3}{5} + \frac{3}{5}(2^{k+2}-1) = \frac{3}{5} t^{(k)}$.
Every pair junta $\mu_{\{i,j\}, J} \ge 0$ holds ($0 \le y_{ij} \le \min(u_i, u_j)$ and $u_i + u_j - y_{ij} \le 1$, with max $\frac{3}{5} + \frac{3}{5} - \frac{1}{5} = 1$ on $\{1, k+2\}$). In $\mathcal{L}_{\mathrm{carry}}$, setting $c_{1,1} = \frac{1}{30}, s_{1,1} = \frac{4}{5}$, $s_{2,2} = \frac{2}{5}$, $s_{r,r} = \frac{2}{5}$ ($3 \le r \le k+1$, zero carries), and in the final stage $c_{k+2,0} = \frac{3}{5}$, $c_{k+2, b} = 1$ ($1 \le b \le k+1$), $s_{k+2, b} = 0$ ($0 \le b \le k+1$), $s_{k+2, k+2} = 1$ places bit $1$ at $(\frac{4}{5}, \frac{3}{5}, \frac{3}{5}, 0, 1) \in P_{\mathrm{FA}}$ and every bit $2 \le b \le k+1$ at $(\frac{2}{5}, \frac{3}{5}, 1, 0, 1) = \frac{2}{5}(1,0,1,0,1) + \frac{3}{5}(0,1,1,0,1) \in P_{\mathrm{FA}}$. $\square$

### 3.3 Proof of Exact Blossom-LP Feasibility on $\mathcal{K}_{\mathrm{EC-1}}$

**Theorem 3.3 (Proved — Exact Feasibility Recovery of $\mathcal{L}_{\mathrm{blossom}}$ on $\mathcal{K}_{\mathrm{EC-1}}$).**  
*For every instance $(a, t) \in \mathcal{K}_{\mathrm{EC-1}}$,*
$$(a, t) \in \mathrm{SUBSET\text{-}SUM} \quad \Longleftrightarrow \quad \mathcal{L}_{\mathrm{blossom}}(a, t) \ne \emptyset.$$

*Proof.* ($\Rightarrow$) Holds universally by Proposition 2.4(1).

($\Leftarrow$) Suppose $(a, t) \in \mathcal{K}_{\mathrm{EC-1}}$ has $\mathcal{L}_{\mathrm{blossom}}(a, t) \ne \emptyset$, witnessed by $(u, y, s, c)$. Let $C = E \sqcup O$ with $\mathrm{sum}(E) = \{0, 2, \dots, 2 R_E\}$ ($2 R_E = \sum E$) and $O = (o_0 \le \dots \le o_{p-1})$ satisfying $o_0 + o_1 > t'$.
1. Because $o_i + o_j \ge o_0 + o_1 > t'$ for every pair $\{i, j\} \subseteq O$, constraint (B1) enforces $y_{\{i, j\}} = 0$ for all $\{i, j\} \subseteq O$.
2. **Case 1: $t'$ is even ($t'_0 = 0$).**
   Constraint (B4) at $m = 0$ ($a_0 = 0$) enforces
   $$\sum_{j \in O} u_j - 2 \sum_{\{i, j\} \subseteq O} y_{\{i, j\}} \le 0.$$
   Substituting $y_{\{i,j\}} = 0$ ($\forall \{i,j\} \subseteq O$) and $u_j \ge 0$ forces $u_j = 0$ for every $j \in O$. Then the $\mathrm{SA}_1$ equation $\sum_{i=0}^{q-1} c_i u_i = t'$ with $u_e \le 1$ ($e \in E$) yields
   $$t' = \sum_{e \in E} c_e u_e \le \sum_{e \in E} c_e = 2 R_E.$$
   Since $t' \ge 1$ is even and $t' \le 2 R_E$, Condition (2) of $\mathcal{K}_{\mathrm{EC-1}}$ gives $t' \in \{0, 2, \dots, 2 R_E\} = \mathrm{sum}(E) \subseteq \mathrm{sum}(C)$, so $(a, t) \in \mathrm{SUBSET\text{-}SUM}$.
3. **Case 2: $t'$ is odd ($t'_0 = 1$).**
   Constraint (B4) enforces $\sum_{j \in O} u_j \ge 1$, so there exists at least one $j^* \in O$ with $u_{j^*} > 0$.
   - By (B1), if $o_{j^*} > t'$ then $u_{j^*} = 0$; hence $o_{j^*} \le t'$.
   - From the $\mathrm{SA}_1$ equation for $F = \{j^*\}$, together with $y_{\{j^*, j'\}} = 0$ for all $j' \in O \setminus \{j^*\}$ and the 2-junta bound $y_{\{e, j^*\}} \le u_{j^*}$ for all $e \in E$:
     $$t' u_{j^*} = o_{j^*} u_{j^*} + \sum_{e \in E} c_e y_{\{e, j^*\}} + \sum_{j' \in O \setminus \{j^*\}} o_{j'} y_{\{j^*, j'\}} \le \bigl(o_{j^*} + \sum_{e \in E} c_e\bigr) u_{j^*} = (o_{j^*} + 2 R_E) u_{j^*}.$$
     Dividing by $u_{j^*} > 0$ gives $t' \le o_{j^*} + 2 R_E \iff t' - o_{j^*} \le 2 R_E$.
   Combining $0 \le t' - o_{j^*} \le 2 R_E$ with the fact that $t' - o_{j^*}$ is **even** ($t'$ odd, $o_{j^*}$ odd) gives $t' - o_{j^*} \in \{0, 2, \dots, 2 R_E\} = \mathrm{sum}(E)$. Adding item $o_{j^*}$ yields $t' \in \mathrm{sum}(C)$, so $(a, t) \in \mathrm{SUBSET\text{-}SUM}$. $\square$

*(Note that $\mathcal{K}_{\mathrm{EC-1}}$ contains exponentially many YES and NO targets across growing $q$: for $w^{(k)}$ of Lemma 3.2, every even $t \in [2, 2^{k+2}-2]$ and odd $t \in [3, 2^{k+2}-1]$ lies in $\mathcal{K}_{\mathrm{EC-1}}$ and is YES, whereas $t^{(k)} = 2^{k+2}$ lies in $\mathcal{K}_{\mathrm{EC-1}}$ and is NO.)*

---

## 4. Boundary Beyond $\mathcal{K}_{\mathrm{EC-1}}$: Exact Rational Counterexamples

What happens if we drop the odd-threshold hypothesis $o_0 + o_1 > t'$ and conjecture that Cut-Polytope odd-cycle blossom cuts — or even full $\mathcal{L}_{\mathrm{blossom}}(a, t)$ — recover exact feasibility on **all** sub-doubling carry-entangled Subset Sum instances? Both broader conjectures are **refuted** by small exact rational counterexamples.

**Proposition 4.1 (Refuted — Odd-Cycle Blossom Alone Fails at $n = 4$ on $w = (4, 5, 6, 7),\, t = 8$).**  
*The sub-doubling carry-entangled instance $w = (4, 5, 6, 7),\, t = 8$ ($\gcd = 1$, $w^\top(-1,0,2,0)=8$, $R = 0$, $8 \notin \mathrm{sum}(w)$) is feasible for $\mathcal{L}_{\mathrm{hybrid}, 1}$ augmented with **all** Cut-Polytope odd-cycle blossom cuts of $\mathrm{CUT}(K_5)$ at the exact denominator-20 point:*
$$u = \Bigl(\frac{1}{2},\, \frac{1}{4},\, \frac{1}{2},\, \frac{1}{4}\Bigr), \quad y_{01} = \frac{1}{10},\; y_{02} = \frac{1}{4},\; y_{13} = \frac{1}{20},\; y_{03} = y_{12} = y_{23} = 0,$$
*and quarter-integral carry wires $c_{2,2}=\frac{1}{4}, c_{3,0}=\frac{1}{4}, c_{3,1}=\frac{1}{2}, c_{3,2}=\frac{3}{4}, s_{1,2}=s_{2,2}=\frac{3}{4}, s_{2,3}=\frac{1}{4}, s_{3,3}=1$. It violates the $K_5$ pentagon cardinality-blossom cut (B3) at $m = 1$ ($\sum u_i - \sum_{i<j} y_{ij} = \frac{3}{2} - \frac{2}{5} = \frac{11}{10} > 1$) and is therefore refuted by $\mathcal{L}_{\mathrm{blossom}}$.*

**Theorem 4.2 (Refuted — Full $\mathcal{L}_{\mathrm{blossom}}(a, t)$ Fails at $n = 6$ on $w = (3, 4, 7, 8, 11, 12),\, t = 17$).**  
*Consider the 6-item instance $w = (3, 4, 7, 8, 11, 12),\, t = 17$:*
1. *(Binary infeasibility):* Every weight satisfies $w_i \bmod 4 \in \{0, 3\}$, whereas $17 \equiv 1 \pmod 4$. Selecting $s \in \{0, 1, 2, 3\}$ items from $O = \{3, 7, 11\}$ yields sum $\equiv 3s \pmod 4$, which equals $1 \pmod 4$ only when $s = 3$ (all three odd items selected); however, $3 + 7 + 11 = 21 > 17$, so $(w, 17) \notin \mathrm{SUBSET\text{-}SUM}$.
2. *(Certified carry-entangled and SNF-blind):* $\gcd(w) = 1$ ($-1 \cdot 3 + 5 \cdot 4 = 17$ over $\mathbb{Z}$), $R = 0$, $c_1 = 4 \le 24$, $c_r \le \sum_{i<r} c_i$ for all $r \ge 2$, and $\sum_{i=0}^5 (w_i \bmod M) \ge M$ for every $2 \le M \le 12$. Notice $o_0 + o_1 = 3 + 7 = 10 \le 17$, so Hypothesis (3) of $\mathcal{K}_{\mathrm{EC-1}}$ does not hold.
3. *(Exact rational feasibility of full $\mathcal{L}_{\mathrm{blossom}}(w, 17)$):* $\mathcal{L}_{\mathrm{blossom}}((3, 4, 7, 8, 11, 12), 17)$ (including $\mathcal{L}_{\mathrm{carry}}$, $\mathrm{SA}_1$, (B1) conflict fixing, (B2) all Cut-Polytope odd-cycle blossom cuts, (B3) all cardinality hypermetrics, and (B4) all bit-0 carry-parity blossom cuts) is **feasible over $\mathbb{Q}$** at the exact denominator-508 witness:
   $$u = \Bigl(\frac{92}{127},\; \frac{363}{508},\; \frac{60}{127},\; \frac{45}{127},\; \frac{25}{127},\; \frac{155}{508}\Bigr),$$
   $$y_{01}=\frac{57}{127},\; y_{02}=\frac{55}{127},\; y_{03}=\frac{65}{254},\; y_{04}=\frac{20}{127},\; y_{05}=\frac{65}{508},\; y_{12}=\frac{135}{508},\; y_{13}=\frac{45}{508},\; y_{14}=\frac{45}{254},\; y_{15}=\frac{145}{508},\; y_{23}=\frac{75}{254},$$
   with $y_{24} = y_{25} = y_{34} = y_{35} = y_{45} = 0$ and denominator-508 ripple-carry wires archived in `counterexamples/ce_tier2_full_blossom_3_4_7_8_11_12_t17.json`.

*Structural reason for the $n = 6$ failure:* Because $3 + 7 = 10 \le 17$ and $3 + 11 = 14 \le 17$, pairwise conflict fixing (B1) zeroes $y_{24}$ ($7+11=18>17$) but leaves $y_{02} = \frac{55}{127}$ and $y_{04} = \frac{20}{127}$ positive. On $O = \{0, 2, 4\}$, the witness rides the bit-0 parity-blossom facet $3(u_0 + u_2 + u_4) - 2(y_{02} + y_{04} + y_{24}) = 3(\frac{177}{127}) - 2(\frac{75}{127}) = \frac{381}{127} = 3$ with exact equality, blending $|S_O| = 1$ and $|S_O| = 3$ while hiding the 3-body $\bmod 4$ contradiction ($3+7+11 = 21 > 17$) from both degree-2 moments and gatewise ripple-carry wires. $\square$

---

## References

- F. Barahona and A. R. Mahjoub, *On the cut polytope*, Mathematical Programming 36 (1986), 157–173.
- A. Caprara and M. Fischetti, *$\{0, \tfrac{1}{2}\}$-Chvátal–Gomory cuts*, Mathematical Programming 74 (1996), 221–235.
- M. M. Deza and M. Laurent, *Geometry of Cuts and Metrics*, Springer (1997).
- J. Edmonds, *Maximum matching and a polyhedron with $0,1$-vertices*, J. Res. Nat. Bur. Standards 69B (1965), 125–130.
- M. W. Padberg, *The boolean quadric polytope: some characteristics, facets and relatives*, Mathematical Programming 45 (1989), 139–172.
- M. W. Padberg and M. R. Rao, *Odd minimum cut-sets and $b$-matchings*, Mathematics of Operations Research 7(1) (1982), 67–80.
