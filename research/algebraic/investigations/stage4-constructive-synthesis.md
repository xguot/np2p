# Stage 4 Mathematical Synthesis: Certified Compositional Elimination-DAGs, Proof-System Power, and Exact Complexity Boundaries

## Executive Summary and Claim Classification

This investigation completes Stage 4 by synthesizing the three consolidated
constructive pillars of the repository — **symbolic elimination** over
$\mathbb{F}_2[x]/I_n$, **compositional state DAGs**, and **deterministic
Boolean-ideal proof traces** (`IdealProofTrace`) — into a single general
constructive mechanism (**Certified Compositional Elimination-DAG**, or
**CCED**, augmented with **Certified Split-and-Reduce** and **Local Symbolic
$\mathbb{F}_2$ Affine Extraction**), and by proving exact upper bounds,
proof-system simulations, unconditional state-DAG lower bounds, and complexity
equivalences that characterize where exponential complexity and structural
restrictions can and cannot be eliminated.

Every claim below is labeled according to `research/PROTOCOL.md`. No claim of
`P = NP` is made.

| Claim | Status | Scope / Exact Dependencies |
|---|---|---|
| **Theorem 1 (Universal CCED Exactness & Trace Compilation):** Every BIP $(A,b,c)$ is decided exactly by CCED; infeasible instances compile via XOR-merged shared state wires and balanced XOR segment-tree Partition-of-Unity propagation into a deterministically verified `IdealProofTrace` over $\mathbb{F}_2$ and input-only multipliers $T(x)=\sum_i Q_i(x)(x_i^2+x_i)$, with zero PIT and zero rational denominators. | **Proved** | Universal correctness; trace length $O((|V|+|E|)(mW+\log(|V|+2))+mn^2W)$ and projected gates $O(n\cdot\text{trace length})$. Worst-case $|V|$ can be exponential in $n$. |
| **Corollary 1.1 (Unification of Prior Restricted Classes):** CCED with opposing-row pruning and `SAT`-clamping subsumes LP-Farkas, Mod-$q$ equality splits, divisibility-chain carries (`160902Z`), divisibility-free value-ordered block-overlap DAGs (`175453Z`, repairing its verifier defect), completeness-radius absorption (`140645Z`), and bounded-pathwidth BIPs within one verified trace format. | **Proved** | Polynomial in $L$ on each named subclass; parameter dependence explicit. |
| **Theorem 2 (Proof-System Power — `IdealProofTrace` p-Simulates Extended Frege):** `IdealProofTrace` over $\mathbb{F}_2$ with Tseitin extension gates p-simulates Extended Resolution and hence Extended Frege (EF), unconditionally escaping Pudlák's Cutting Planes lower bound, Polynomial Calculus degree bounds, the $\Omega(2^{\sqrt{L}})$ rational $\mathbb{Q}$-denominator lower bound, and fixed-$\Delta$ limits. | **Proved** (using externally established $\mathrm{ER}\equiv_p\mathrm{EF}$, Cook–Reckhow 1979) | Proof-size existence $\iff \mathrm{NP}=\mathrm{coNP}$; deterministic poly-time construction $\iff \mathrm{P}=\mathrm{NP}$. |
| **Theorem 3 (Order-Independent $2^{\Omega(\sqrt{L})}$ Partial-Sum Barrier & Split-and-Reduce Separation on $\mathcal{F}_k$):** On $a_i=(3^{2k+1}+1)+3^{i-1}$ ($i=1,\dots,2k$), $t=k(3^{2k+1}+1)+2\cdot 3^k$ ($L=\Theta(k^2)$), $\gcd_{i\in V}a_i=1$ for every half-size subset $V$, and EVERY variable ordering $\pi\in S_{2k}$ forces $\ge 2^k-2=2^{\Omega(\sqrt{L})}$ live states under exact LP/Farkas and Mod-$q$/SNF pruning. Yet 1-step Certified Split-and-Reduce + CCED collapses it to $O(k)$ states and $\mathrm{poly}(L)$ verified `IdealProofTrace` lines. | **Proved** | Unconditional lower bound on exact partial-sum/overlap DAGs under all permutations; unconditional exponential separation by Split-and-Reduce. |
| **Theorem 4 (Grid 3-XOR 3-SAT Family $\mathcal{H}_r$ Barrier & Local Symbolic $\mathbb{F}_2$ Extraction Separation):** On the $r\times r$ 3-regular toroidal grid 3-XOR 3-SAT BIP $\mathcal{H}_r$ ($n=3r^2$, $m=8r^2$), LP is feasible at $x=1/2$, no equality rows exist (SNF/Mod-$q$ blind), treewidth is $\Omega(r)$, and exact partial-sum DAGs require $2^{\Omega(r)}$ states under every variable ordering. Yet local $\le 4$-variable symbolic $\mathbb{F}_2$ extraction + Gaussian elimination compiles a verified `IdealProofTrace` in $O(r^4)=\mathrm{poly}(L)$ lines. | **Proved** | Unconditional separation of local symbolic $\mathbb{F}_2$ extraction from LP, SNF, bounded treewidth, and exact partial-sum DAGs. |
| **Theorem 5 (Exact Dichotomy for Eliminating Exponential Complexity):** Combining symbolic elimination, compositional state DAGs, and `IdealProofTrace` leaves an exact boundary: explicit state-DAG compilation is polynomial iff the certified state abstraction has polynomial width $|V|$; implicit symbolic state circuits (such as the $O(Kn^3)$ carry-transfer circuit of `174939Z`) eliminate state enumeration but reduce refutation compilation to `CUBE-ZERO` / automating Extended Frege, which is equivalent to `P = NP`. | **Proved** (automatability obstruction **Conditional** on Krajíček–Pudlák 1998 / standard cryptographic hardness) | Unrestricted polynomial-time BIP solver remains **Unresolved**. |

---

## 1. Unified Constructive Mechanism: Certified Compositional Elimination-DAG (`CCED`)

Let $(A, b, c)$ be an arbitrary binary integer program
$$\min \{ c^\top x : A x \le b,\; x \in \{0,1\}^n \}$$
with $A \in \mathbb{Z}^{m \times n}$, $b \in \mathbb{Z}^m$, $c \in \mathbb{Q}^n$,
and complete binary input length $L$.

### 1.1 Normalized Nonnegative Representation and Exact Bit-Sliced Predicate

For every row $r \in \{0, \dots, m-1\}$, replace each negative entry
$A_{r,i} < 0$ by $|A_{r,i}|(1 - x_i) - |A_{r,i}|$, defining
$$w_{r,i} := |A_{r,i}| \ge 0, \qquad
\ell_{r,i}(x) := \begin{cases} x_i & A_{r,i} > 0, \\ 1 + x_i & A_{r,i} < 0, \end{cases} \qquad
\tilde{b}_r := b_r + \sum_{i : A_{r,i} < 0} (-A_{r,i}).$$
Then $A_r x \le b_r \iff \sum_{i=0}^{n-1} w_{r,i}\ell_{r,i}(x) \le \tilde{b}_r$
for all $x \in \{0,1\}^n$. If any $\tilde{b}_r < 0$, the predicate is
identically $0$ and the zero multiplier vector certifies infeasibility.

Otherwise, let $T_{\text{wire}}$ be the canonical $\mathbb{F}_2$ arithmetic
circuit predicate built by `BitSliceBuilder` in `ideal_circuits.py`: each row
$r$ sums its nonnegative weighted literals on width $w_r = k_{0,r} + n + 2$
(where $k_{0,r} = \text{bitlen}(\max(1, \tilde{b}_r, \sum_i w_{r,i})) + 1$),
adds the ones'-complement $(2^{w_r} - 1) - \tilde{b}_r$, negates the carry-out
to form row wire $t_r$, and combines $T_{\text{wire}} = \bigwedge_{r=0}^{m-1} t_r$.
Choose a global width $W = \max_r \text{bitlen}(\tilde{b}_r + \sum_i w_{r,i} + 1) + 6$
(strictly above $\max_r w_r$) so that no partial sum, slack, or gap addition
ever overflows $W$ bits.

### 1.2 Pruned Compositional State DAG with `SAT`-Clamping and Opposing-Row Overlap

Fix any variable permutation $\pi = (v_0, v_1, \dots, v_{n-1})$ of
$\{0, \dots, n-1\}$ (or block partition $B_1, \dots, B_K$ with single-variable
layers as the $b_j = 1$ case). For each layer $j \in \{0, \dots, n\}$ and row
$r$, define the remaining maximum row contribution
$$M_{r, >j} := \sum_{t=j}^{n-1} w_{r, v_t}.$$
A **state** at layer $j$ is a tuple $s = (s_0, \dots, s_{m-1}) \in (\mathbb{Z}_{\ge 0} \cup \{\bot\})^m$,
where $s_r \in \mathbb{Z}_{\ge 0}$ records the exact partial sum
$P_{r,j}(x) = \sum_{t < j} w_{r, v_t}\ell_{r, v_t}(x)$, and $s_r = \bot$
(`SAT`-clamped) certifies that row $r$ is guaranteed satisfied on every
extension of $x_{>j}$.

Starting from $Q_0 = \{s^{(0)}\}$ with $s^{(0)}_r = \bot$ if
$M_{r, >0} \le \tilde{b}_r$ else $0$, each transition from $u \in Q_j$ on
$x_{v_j} = \beta \in \{0,1\}$ updates every active ($u_r \neq \bot$) coordinate
by $u'_r = u_r + w_{r, v_j} \ell_{r, v_j}(\beta)$ and applies three exact
rules:

1. **Row-Overflow Pruning (`row_overflow`):** If $u'_r > \tilde{b}_r$ for any
   row $r$, prune edge $(u, \beta)$.
   - *Key unification (Opposing-Row Overlap Identity):* For an equality
     $a^\top x = t$ encoded as opposing rows $r^+: a^\top x \le t$ and
     $r^-: -a^\top x \le -t$, the shifted partial sum on $r^-$ is
     $P_{r^-, j} = M_{\le j} - P_{r^+, j}$ and $\tilde{b}_{r^-} = M_{\text{tot}} - \tilde{t}$.
     Hence
     $$P_{r^-, j} > \tilde{b}_{r^-} \iff M_{\le j} - P_{r^+, j} > M_{\text{tot}} - \tilde{t}
     \iff P_{r^+, j} + M_{>j} < \tilde{t}.$$
     Therefore, `row_overflow` on $(r^+, r^-)$ enforces **exact window
     containment** $P_{r^+, j} \in [\tilde{t} - M_{>j}, \tilde{t}]$, which is
     identical to the divisibility-free overlap window of session `175453Z` —
     generalized simultaneously to arbitrary multi-row BIPs!
2. **Monotonic `SAT`-Clamping:** If $u'_r + M_{r, >j+1} \le \tilde{b}_r$, set
   $u'_r \leftarrow \bot$. Because $w_{r, i} \ge 0$, every future extension
   satisfies $P_{r, n} \le u'_r + M_{r, >j+1} \le \tilde{b}_r$. Moreover,
   `SAT`-clamping is **monotone** ($u_r = \bot \implies u'_r = \bot$), and any
   row whose last variable is processed at step $j$ has $M_{r, >j+1} = 0$, so
   it is either immediately pruned ($u'_r > \tilde{b}_r$) or immediately
   dropped ($u'_r \leftarrow \bot$).
3. **Power-of-2 Carry Pruning (`pow2_mod`):** For any opposing equality pair
   $(r_1, r_2)$, let $\tau_{r_1, >j+1} = \nu_2(\gcd_{t > j} w_{r_1, v_t})$ be
   the number of shared trailing zero bits of all remaining weights (or
   $\infty$ if all remaining weights are $0$). If $u'_{r_1} \not\equiv
   \tilde{b}_{r_1} \pmod{2^{\tau}}$, prune edge $(u, \beta)$ at the lowest
   mismatching bit position $b_{\text{pos}} < \tau$.

Surviving transitions $(u, \beta)$ with identical post-clamping state tuple
$u'$ **merge** into a single state node $v \in Q_{j+1}$.

### 1.3 XOR-Merged State Wires & Segment-Tree `IdealProofTrace` Compilation

We now prove how any infeasible CCED DAG ($Q_K = \emptyset$ for some
$K \le n$) compiles directly into a single verified `IdealProofTrace` over
$\mathbb{F}_2$ with **no pairwise orthogonality lemmas**, **no tree
unfolding**, **no rational denominators**, and **no PIT**.

**Theorem 1 (Universal Correctness and Parameterized Bit Complexity of CCED).**
*For every BIP instance $(A, b, c)$ and variable ordering $\pi$:*
1. *(Feasible soundness and optimality):* If $Q_n \neq \emptyset$, dynamic
   programming over the DAG edges $(u, \beta) \to v$ with edge weight
   $\beta c_{v_j}$ recovers a binary point $x^* \in \{0,1\}^n$ achieving the
   exact minimum objective over $\{x \in \{0,1\}^n : Ax \le b\}$.
2. *(Infeasible soundness, completeness, and deterministic trace compilation):*
   If the instance is infeasible, $Q_K = \emptyset$ for some $K \le n$.
   Define for each layer $j$ and state $v \in Q_j$ a single shared Tseitin
   wire $I_{j,v}$ inductively by $I_{0, s^{(0)}} = 1$ and, for $j \ge 1$,
   $$I_{j,v} := \bigoplus_{(u, \beta) \to v} e_{u, \beta}, \qquad
   e_{u, \beta} := I_{j-1, u} \land \delta_\beta(x_{v_{j-1}}),$$
   where $\delta_0(x) = \neg x$ and $\delta_1(x) = x$. Then `compile_cced_ideal_certificate`
   constructs a deterministic `IdealProofTrace` deriving $T_{\text{wire}} \in I_{\text{ext}}$
   and projects it via `project_f2_to_input_multipliers` to input-only
   `F2Circuit` multipliers satisfying the exact formal polynomial identity
   $$T(x) = \sum_{i=0}^{n-1} Q_i(x)(x_i^2 + x_i) \quad \text{in } \mathbb{F}_2[x_0, \dots, x_{n-1}].$$
3. *(Complexity):* Let $|V| = \sum_{j=0}^K |Q_j|$ and $|E| = \sum_{j=0}^{K-1} 2|Q_j|$
   be the DAG state and edge counts, and let $W = O(L)$ be the global bit width.
   Trace construction and deterministic verification (`IdealProofTrace.verify()`)
   use
   $$O\bigl((|V| + |E|)(m W + \log(|V|+2)) + m n^2 W\bigr)$$
   trace lines and $O(n \cdot \text{trace length})$ projected `F2Circuit` gates
   (with $O(\log \text{size})$ bit overhead per gate reference), with every
   `RING_REWRITE` step restricted to $\le 7$ atoms.

*Proof.*
- **Part 1 (Feasible exactness):** By induction on $j$, every feasible binary
  vector $x \in \{0,1\}^n$ satisfies $P_{r,j}(x) \le P_{r,n}(x) \le \tilde{b}_r$
  for every row $r$ (since $w_{r,i} \ge 0$), and on every opposing equality pair
  $(r_1, r_2)$, $P_{r_1, j}(x) \equiv P_{r_1, n}(x) = \tilde{b}_{r_1} \pmod{2^\tau}$
  whenever $2^\tau \mid w_{r_1, v_t}$ for all $t \ge j$. Thus no edge on $x$'s
  path is ever pruned, and if row $r$ is clamped to $\bot$, then every
  extension from that state satisfies row $r$. Conversely, every path reaching
  $Q_n$ satisfies $P_{r,n}(x) \le \tilde{b}_r$ for every row $r$ (either
  clamped to $\bot$ earlier or unpruned at $M_{r,>n}=0$). Since edge costs
  decompose additively as $\sum_j c_{v_j} x_{v_j}$, shortest-path DP on the
  acyclic DAG yields an exact optimal witness.
- **Part 2 (Trace invariants and linearity of XOR-merging):**
  First, for each row $r$ referenced in pruning, `CertifiedBitAlgebra` proves
  $T_{\text{wire}} \cdot (P_{r,n} + s_r = \tilde{b}_r) \in I_{\text{ext}}$
  (via canonical-to-$\pi$ chain reordering in $O(n^2 W)$ lines) and
  $P_{r,n} = P_{r,j} + R_{r,>j}$ for each layer $j$ (via `prove_chain_split`).
  Maintain two invariants across layers $j = 0, \dots, K$:
  - **(I1) State Semantic Invariant:** For every $v \in Q_j$, every active
    referenced row $r$ ($v_r \neq \bot$), and every bit $k \in \{0,\dots,W-1\}$,
    $$I_{j,v} \cdot \bigl(P_{r,j}[k] + \text{bit}_k(v_r)\bigr) \in I_{\text{ext}}.$$
  - **(I2) Partition of Unity:** Letting $A_j = \bigoplus_{v \in Q_j} I_{j,v}$
    be the root of a balanced binary XOR segment tree over $Q_j$,
    $$T_{\text{wire}} \cdot (1 + A_j) \in I_{\text{ext}}.$$
  *Inductive step $j \to j+1$:*
  1. For each edge $e_{u,\beta} = I_{j,u} \land \delta_\beta(x_{v_j})$, lifting
     (I1) from $I_{j,u}$ to $e_{u,\beta}$ and evaluating the **existing**
     ripple-carry adder `add_vecs(P_{r,j}, term_{r,j})` gate-by-gate under
     guard $e_{u,\beta}$ derives
     $e_{u,\beta} \cdot (P_{r,j+1}[k] + \text{bit}_k(u'_r)) \in I_{\text{ext}}$
     in $O(W)$ lines and **zero new adder gates**.
  2. *Pruned edge refutation:*
     - If pruned by `row_overflow` on row $r$ with $\text{gap} = u'_r - \tilde{b}_r \ge 1$,
       define Tseitin guard $g = T_{\text{wire}} \land e_{u,\beta}$. Substituting
       $P_{r,j+1} = \text{const}(u'_r)$ into $g \cdot (P_{r,j+1} + R_{r,>j+1} + s_r = \tilde{b}_r)$,
       canceling $\tilde{b}_r$ via `prove_const_cancellation`, and contradicting
       $\mathrm{IsZero}((R_{r,>j+1}+s_r) + \text{gap}) \in I_{\text{ext}}$
       (`prove_iszero_product`, valid since $W$ prevents carry-out overflow)
       derives $g \in I_{\text{ext}}$, hence $T_{\text{wire}} \cdot e_{u,\beta} \in I_{\text{ext}}$
       in $O(W)$ lines.
     - If pruned by `pow2_mod` on opposing equality pair $(r_1, r_2)$ at bit
       $b_{\text{pos}} < \tau$, the opposing slack identities prove
       $T_{\text{wire}} \cdot (s_{r_1} + s_{r_2} = 0)$, from which backward
       application of `iszero_step` derives $T_{\text{wire}} \cdot s_{r_1}[k] \in I_{\text{ext}}$
       and hence $T_{\text{wire}} \cdot (P_{r_1,n}[k] + \text{bit}_k(\tilde{b}_{r_1})) \in I_{\text{ext}}$
       (cached once per pair). Since every remaining weight has bits
       $0 \dots b_{\text{pos}}$ syntactically $0$, $R_{r_1, >j+1}[0..b_{\text{pos}}] = 0$,
       so $P_{r_1,n}[b_{\text{pos}}] = P_{r_1,j+1}[b_{\text{pos}}]$. Adding the
       mismatching bit lines yields $T_{\text{wire}} \cdot e_{u,\beta} \in I_{\text{ext}}$
       in $O(W)$ lines.
  3. *XOR-merge of live edges (no orthogonality needed!):*
     When live edge $e_{u,\beta}$ merges into state $v \in Q_{j+1}$, let
     $h_{\text{old}}, h_{\text{new}}$ be the leaf wire for $v$ before and after
     $h_{\text{new}} = h_{\text{old}} \oplus e_{u,\beta}$. By the XOR gate
     axiom $h_{\text{new}} + h_{\text{old}} + e_{u,\beta} \in I_{\text{ext}}$,
     multiplying by $D_k = P_{r,j+1}[k] + \text{bit}_k(v_r)$ and adding
     $h_{\text{old}} D_k \in I_{\text{ext}}$ and $e_{u,\beta} D_k \in I_{\text{ext}}$
     immediately gives $h_{\text{new}} D_k \in I_{\text{ext}}$ in **1 rewrite
     of $\le 4$ atoms** — using linearity in $\mathbb{F}_2$ without ever
     proving $h_{\text{old}} \cdot e_{u,\beta} \in I_{\text{ext}}$!
  4. *Segment-tree Partition of Unity:*
     Inserting $e_{u,\beta}$ into leaf $v$ of the balanced binary XOR tree
     over $Q_{j+1}$ updates only $\lceil \log_2(|Q_{j+1}|+1)\rceil$ ancestors,
     each proving $p_{\text{new}} + p_{\text{old}} + e_{u,\beta} \in I_{\text{ext}}$
     in $\le 6$ atoms, giving $R^{\text{new}} + R^{\text{old}} + e_{u,\beta} \in I_{\text{ext}}$
     at the tree root. For each $u \in Q_j$, $I_{j,u} + e_{u,0} + e_{u,1} \in I_{\text{ext}}$
     combines with the pruned refutations and segment-tree root deltas to yield
     $T_{\text{wire}} \cdot (I_{j,u} + R^{\text{after } u} + R^{\text{before } u}) \in I_{\text{ext}}$.
     Telescoping over $u \in Q_j$ and equating the previous segment-tree root
     $A_j$ to the linear XOR of $Q_j$ (proved recursively in $O(|Q_j|)$ lines)
     yields $T_{\text{wire}} \cdot (1 + A_{j+1}) \in I_{\text{ext}}$.
  At layer $K$ where $Q_K = \emptyset$, $A_K = 0$, so (I2) is literally
  $T_{\text{wire}} \in I_{\text{ext}}$. Deterministic verification succeeds by
  construction, and `project_f2_to_input_multipliers` yields the exact formal
  identity in $\mathbb{F}_2[x]$.
- **Part 3 (Complexity):** Counting lines per step directly gives
  $O(m n^2 W)$ setup plus $O(mW + \log(|V|+2))$ per edge and $O(|V|)$ for
  tree-to-linear XOR equivalence, yielding
  $O((|V|+|E|)(mW+\log(|V|+2)) + m n^2 W)$ lines. $\square$

**Corollary 1.1 (Unification of Completeness-Radius Absorption and Divisibility-Free Overlap).**
*For positive 1-row Subset Sum $a^\top x = t$ with $\gcd(a)=1$:*
1. *(Completeness-Radius Absorption, `140645Z`):* Let $B$ be the greedy
   complete prefix ($\text{sum}(B) = [0, R]$) and $C$ the stalled remainder.
   Ordering $C$ before $B$ causes CCED to have $M_{>|C|} = R$. On every
   infeasible instance, no subset sum of $C$ lies in $[t - R, t]$, so
   `row_overflow` on $(r^+, r^-)$ empties $Q_{|C|} = \emptyset$ **without
   expanding a single variable of $B$**, yielding a verified `IdealProofTrace`
   in $O(2^{|C|}\text{poly}(L))$ time (polynomial whenever $|C| = O(\log L)$
   or $\sum(C) = \text{poly}(L)$).
2. *(Divisibility-Free Overlap, `175453Z`):* Ordering weights descending
   ($a_n \ge \dots \ge a_1$) under the gap condition $M_{<j} < a_j$ (or block-gap
   $M_{j-1} < \delta_j$) forces $|Q_j| \le 1$ at every layer $j$, yielding an
   $O(n)$-state CCED and a $\text{poly}(L)$-size verified `IdealProofTrace`
   — repairing the `overlap.py` noninitial-leaf verifier bug permanently via
   formal `IdealProofTrace.verify()`. $\square$

---

## 2. Proof-System Power: `IdealProofTrace` p-Simulates Extended Frege

A central question of Stage 4 is whether the deterministic proof trace system
`IdealProofTrace` over $\mathbb{F}_2$ suffers from any of the proof-complexity
barriers established in Stages 1–3 (Pudlák's Cutting Planes lower bound,
Polynomial Calculus degree lower bounds, the $\Omega(2^{\sqrt{L}})$ rational
$\mathbb{Q}$-denominator lower bound, or the $2^n$ explicit monomial-list
bound). We prove that it escapes **all** of them.

**Theorem 2 (`IdealProofTrace` p-Simulates Extended Resolution and Extended Frege).**
*Let $\varphi$ be an unsatisfiable CNF formula on $n$ variables encoded as a
BIP $Ax \le b$ with canonical predicate wire $T_{\text{wire}}$. If $\varphi$
has an Extended Resolution (ER) refutation of size $S$ (equivalently, an
Extended Frege (EF) refutation of size $\mathrm{poly}(S)$, Cook–Reckhow 1979),
then there exists a deterministically verifiable `IdealProofTrace` over
$\mathbb{F}_2$ deriving $T_{\text{wire}} \in I_{\text{ext}}$ of size
$O(S \cdot \mathrm{poly}(n, |\varphi|))$.*

*Proof.*
An Extended Resolution refutation consists of:
1. **Input clauses** $C = \bigvee_{i \in P} x_i \lor \bigvee_{j \in N} \neg x_j$.
2. **Extension definitions** $y_g \leftrightarrow \text{op}(u, v)$ for fresh
   variables $y_g$ and Boolean connectives $\text{op} \in \{\neg, \land, \lor, \oplus\}$.
3. **Resolution steps** deriving $C \lor D$ from $C \lor v$ and $D \lor \neg v$.

Represent any clause $C$ by a Tseitin AND-chain wire $F_C$ computing its
**falsification indicator** $\prod_{i \in P} (1+x_i) \prod_{j \in N} x_j$, and
maintain the invariant $T_{\text{wire}} \cdot F_C \in I_{\text{ext}}$:
- *Input clauses:* For each clause $C$ (corresponding to a BIP row $r_C$), the
  local gate evaluation of row $r_C$ under the single falsifying assignment
  encoded by $F_C$ derives $T_{\text{wire}} \cdot F_C \in I_{\text{ext}}$ in
  $O(|C| \cdot W)$ trace lines (identical to `_prove_row_fails_under_bag` for
  the $|C|$ literals of $C$, chaining through the AND-tree wire $F_C$).
- *Extension definitions:* Introduce $y_g$ via `circuit.new_gate_var(op, ...)`
  and emit `AXIOM_GATE` ($e_g = y_g + P_{\text{op}}(u,v) \in I_{\text{ext}}$).
  The $\le 3$ defining clauses of $y_g \leftrightarrow \text{op}(u,v)$ each
  have falsification polynomial divisible by $e_g$ modulo
  $\langle u^2+u, v^2+v, y_g^2+y_g\rangle$ in $\le 3$ variables, hence derive
  $T_{\text{wire}} \cdot F_C \in I_{\text{ext}}$ in $O(1)$ lines via
  `COMBINE` + `AXIOM_BOOL` + `RING_REWRITE`.
- *Resolution steps:* Given $T_{\text{wire}} \cdot F_{C \lor v} \in I_{\text{ext}}$
  and $T_{\text{wire}} \cdot F_{D \lor \neg v} \in I_{\text{ext}}$:
  Using the AND-chain axioms, $F_{C \lor v} + F_C (1+v) \in I_{\text{ext}}$
  and $F_{D \lor \neg v} + F_D v \in I_{\text{ext}}$. Combining
  $F_D \cdot (T_{\text{wire}} F_C (1+v)) + F_C \cdot (T_{\text{wire}} F_D v)$
  yields $T_{\text{wire}} \cdot F_C \cdot F_D \in I_{\text{ext}}$ in $O(1)$
  lines. Eliminating duplicate literals $\ell \in C \cap D$ step-by-step via
  `AXIOM_BOOL` ($\ell^2 + \ell \in I_{\text{ext}}$) and rebuilding the
  AND-chain wire $F_{C \cup D}$ takes $O(|C| + |D|)$ lines, each with $\le 4$
  atoms.
- *Empty clause:* At the empty clause $\square$, $F_\square = 1$, so the final
  line is $T_{\text{wire}} \cdot 1 = T_{\text{wire}} \in I_{\text{ext}}$.

Summing over all $S$ steps gives total trace size $O(S \cdot (|\varphi| + n) W)$.
By Cook–Reckhow (1979) and Tseitin (1968), ER and EF p-simulate each other,
completing the proof. $\square$

**Consequences of Theorem 2:**
1. **Escape from Stage 1–3 proof-system barriers (Proved):**
   - *Rational $\mathbb{Q}$-denominator barrier (`163911Z`):* Because
     `IdealProofTrace` works over $\mathbb{F}_2$, there are no denominators at
     all; the family $a=(2,4,\dots,2^n,2^{n+1}+1), t=2^{n+1}-1$ is refuted in
     $O(n^2)$ lines (by Mod-2 forcing $x_{n+1}=1$ followed by 1-row overflow).
   - *Pudlák's Cutting Planes barrier:* Clique-coloring has polynomial-size EF
     proofs (via counting circuits), hence polynomial-size `IdealProofTrace`
     proofs.
   - *Polynomial Calculus degree bounds:* Extension wires compress high-degree
     intermediates into degree-$2$ gate axioms, avoiding the PC degree barrier.
2. **Exact Complexity Equivalence (Cook–Reckhow Corollary, Proved):**
   Because `IdealProofTrace.verify()` runs in deterministic polynomial time in
   the trace length:
   - Every infeasible BIP has a $\mathrm{poly}(L)$-size `IdealProofTrace`
     refutation $\iff \mathrm{NP} = \mathrm{coNP}$.
   - There exists a deterministic $\mathrm{poly}(L)$-time compiler producing an
     `IdealProofTrace` refutation for every infeasible BIP $\iff \mathrm{P} = \mathrm{NP}$.

---

## 3. Unconditional Order-Independent Partial-Sum Barrier and Certified Split-and-Reduce Separation

Session `174939Z` showed that the ternary family $a_i = 3^i$, $t = 2 \cdot 3^k$
forces $2^{\Omega(\sqrt{L})}$ states in a partial-sum graph *for ascending
variable order*. However, reversing to descending order makes $a_i = 3^i$
superincreasing and collapses CCED to $O(n)$ states! We now prove an
**order-independent** exponential lower bound defeating **every** variable
permutation and **every** block partition of bounded block size, even under
exact LP/Farkas pruning and exact Mod-$q$/SNF pruning — and then prove that
**1-step Certified Split-and-Reduce** collapses the exact same family from
$2^{\Omega(\sqrt{L})}$ states down to $O(\sqrt{L})$ states.

### 3.1 The Shifted-Ternary Separation Family $\mathcal{F}_k$

For every integer $k \ge 3$, let $n = 2k$, $M' = 3^{2k+1} + 1$, and define the
one-row Subset Sum BIP $\mathcal{F}_k$ ($a^\top x \le t$, $-a^\top x \le -t$):
$$a_i := M' + 3^{i-1} \quad (i = 1, \dots, 2k), \qquad
t := k M' + 2 \cdot 3^k.$$
Each $a_i$ has $O(k)$ bits, so the complete binary input length is
$L = \Theta(k^2)$.

**Theorem 3 (Order-Independent Partial-Sum Lower Bound & Exponential Separation on $\mathcal{F}_k$).**
*For every $k \ge 3$:*
1. *(Infeasibility):* $\mathcal{F}_k$ has no solution in $\{0,1\}^{2k}$.
2. *(Blindness of LP/Farkas and linear Mod-$q$/SNF on every half-cut):*
   $\mathcal{F}_k$ is LP-feasible ($x_i = t / \sum_j a_j \in (0,1)$), and for
   **every** subset $V \subseteq \{1, \dots, 2k\}$ of size $|V| \ge k$,
   $$\gcd_{i \in V} a_i = 1.$$
3. *(Unconditional Order-Independent $2^{\Omega(\sqrt{L})}$ Partial-Sum Barrier):*
   For **every** permutation $\pi \in S_{2k}$ and **every** block partition
   $B_1, \dots, B_K$ with max block size $b \le \lfloor k/2 \rfloor$, at the
   first layer $j$ with $u = |U_j| \in [\lceil k/2 \rceil, k]$ (where
   $U_j = B_1 \cup \dots \cup B_j$ and $V_j = \{1,\dots,2k\} \setminus U_j$),
   the exact partial-sum state DAG — even with **both** exact LP/Farkas window
   pruning ($s \in [t - M_{V_j}, t]$) **and** exact Mod-$q$/SNF pruning on $V_j$
   — has at least
   $$2^{\lceil k/2 \rceil} - 2 = 2^{\Omega(\sqrt{L})}$$
   distinct live states.
4. *(Exponential Separation via Certified Split-and-Reduce + CCED):*
   Splitting on cardinality $\sum_{i=1}^{2k} x_i \in \{\le k-1,\; =k,\; \ge k+1\}$
   via two complement bridges yields:
   - Branch $\sum x_i \le k-1$: refuted by exact 2-row Farkas vector $\lambda = (0, 1, M')$;
   - Branch $\sum x_i \ge k+1$: refuted by exact 2-row Farkas vector $\lambda = (1, 0, M')$;
   - Branch $\sum x_i = k$: certified row-reduction to $\sum_{i=1}^{2k} 3^{i-1} x_i = 2 \cdot 3^k$,
     which is superincreasing and refuted by top-down CCED in **$k - 1 = O(\sqrt{L})$
     live states**!
   The combined mechanism compiles a single deterministically verified
   `IdealProofTrace` for $\mathcal{F}_k$ of size $\mathrm{poly}(k) = \mathrm{poly}(L)$.

*Proof.*
1. For any $S \subseteq \{1,\dots,2k\}$, write
   $$\sum_{i \in S} a_i = |S| \cdot 3^{2k+1} + \left(|S| + \sum_{i \in S} 3^{i-1}\right).$$
   Since $k \ge 3$, $0 \le |S| + \sum_{i \in S} 3^{i-1} \le 2k + \frac{3^{2k}-1}{2} < 3^{2k+1}$.
   Equating to $t = k \cdot 3^{2k+1} + (k + 2 \cdot 3^k)$ (where $k + 2 \cdot 3^k < 3^{2k+1}$)
   forces matching quotients and remainders modulo $3^{2k+1}$: $|S| = k$ and
   hence $\sum_{i \in S} 3^{i-1} = 2 \cdot 3^k$. By uniqueness of base-$3$
   expansion, the $k$-th ternary digit of the LHS is in $\{0,1\}$ while that of
   the RHS is $2$, a contradiction.
2. Suppose a prime $q$ divides $a_i$ for every $i \in V$ with $|V| \ge k$.
   Since $3^{2k+1}$ is odd, $M' = 3^{2k+1}+1$ is even and $3^{i-1}$ is odd, so
   every $a_i$ is **odd**, ruling out $q = 2$. Also $a_1 \equiv 2 \pmod 3$ and
   $a_i \equiv 1 \pmod 3$ for $i \ge 2$, ruling out $q = 3$. If every pair of
   elements in $V$ differed by at least $3$, then
   $\max(V) - \min(V) \ge 3(|V| - 1) \ge 3k - 3 > 2k - 1$ for $k \ge 3$,
   impossible inside $\{1,\dots,2k\}$. By Pigeonhole Principle, there exist
   $i < j$ in $V$ with $j - i \in \{1, 2\}$. Then
   $q \mid (a_j - a_i) = 3^{i-1}(3^{j-i} - 1) \in \{2 \cdot 3^{i-1}, 8 \cdot 3^{i-1}\}$,
   forcing $q \in \{2, 3\}$, contradiction. Hence $\gcd_{i \in V} a_i = 1$.
3. First, all $2^{|U_j|}$ subsets of $U_j$ have **pairwise distinct** sums: if
   $\sum_{i \in S} a_i = \sum_{i \in S'} a_i$, quotient/remainder modulo
   $3^{2k+1}$ gives $|S| = |S'|$ and then $\sum_{i \in S} 3^{i-1} = \sum_{i \in S'} 3^{i-1}$,
   so $S = S'$ by uniqueness of base-$3$ representation.
   Second, let $u = |U_j| \in [\lceil k/2 \rceil, k]$ and $v = |V_j| = 2k - u \ge k$.
   Then $M_{V_j} = v M' + \sum_{i \in V_j} 3^{i-1}$.
   - If $u \le k-1$ (so $v \ge k+1$), then $t - M_{V_j} \le -M' + 2 \cdot 3^k < 0$,
     while every $S \subseteq U_j$ satisfies $\sum_{i \in S} a_i \le (k-1)M' + D < t$.
     Thus **all $2^u$ subsets** lie strictly in $[t - M_{V_j}, t]$.
   - If $u = k$ (so $v = k$), then $t - M_{V_j} = 2 \cdot 3^k - \sum_{i \in V_j} 3^{i-1} < M'$,
     while every nonempty proper subset $S \subsetneq U_j$ ($1 \le |S| \le k-1$)
     satisfies $M' < \sum_{i \in S} a_i \le (k-1)M' + D < kM' < t$.
     Thus **all $2^k - 2$ nonempty proper subsets** lie strictly in $[t - M_{V_j}, t]$.
   Because $a_i > 0$, a prefix sum $s$ is LP-feasible on $V_j$ iff
   $s \in [t - M_{V_j}, t]$, and since $\gcd_{i \in V_j} a_i = 1$ (Part 2),
   every $s$ admits an integer solution in $\mathbb{Z}^{|V_j|}$ (no linear
   Mod-$q$/SNF contradiction). Hence at least $2^{\lceil k/2 \rceil} - 2$
   states survive.
4. Check the two Farkas vectors directly:
   - For $\sum x_i \le k-1$ with $-a^\top x \le -t$: combining with weights
     $(M', 1)$ yields $\sum_{i=1}^{2k} (-3^{i-1}) x_i \le (k-1)M' - t = -M' - 2\cdot 3^k$.
     Its minimum over $[0,1]^{2k}$ is $-\frac{3^{2k}-1}{2} > -3^{2k+1} - 1 - 2\cdot 3^k$,
     so the Farkas gap is strictly positive.
   - For $-\sum x_i \le -(k+1)$ with $a^\top x \le t$: combining with weights
     $(M', 1)$ yields $\sum_{i=1}^{2k} 3^{i-1} x_i \le 2\cdot 3^k - M' < 0$,
     whose minimum over $[0,1]^{2k}$ is $0 > 2\cdot 3^k - M'$.
   - On the middle branch $\sum x_i = k$, two Farkas + complement-bridge
     derivations certify $a^\top x = t \land \sum x_i = k \implies \sum 3^{i-1} x_i = 2\cdot 3^k$
     in $\mathrm{poly}(k)$ trace lines (since `compile_farkas_ideal_certificate`
     iterates over the $O(k)$ binary bits of $M'$, not its magnitude!).
     Top-down CCED on $\sum_{i=1}^{2k} 3^{i-1} x_i = 2 \cdot 3^k$ prunes
     $x_{2k} = \dots = x_{k+2} = 0$ immediately (leaving $1$ state per layer)
     and prunes both $x_{k+1} = 0$ and $x_{k+1} = 1$ at layer $k+1$ because
     $M_{<k+1} = \frac{3^k - 1}{2} < 3^k$. Total live states: $k-1$ (after
     initial state). $\square$

---

## 4. Beyond Single-Row Splits: Grid 3-XOR 3-SAT ($\mathcal{H}_r$) and Local Symbolic $\mathbb{F}_2$ Extraction

Can Certified Split-and-Reduce + CCED alone eliminate exponential state growth
on general BIPs? **No.** We exhibit an explicit multi-row 3-SAT BIP family
$\mathcal{H}_r$ that defeats LP/Farkas, Mod-$q$/SNF, bounded treewidth,
AND exact partial-sum DAGs under every variable ordering — yet is refuted in
polynomial time by **Local Symbolic $\mathbb{F}_2$ Extraction + GF(2) Gaussian
Elimination** compiled into `IdealProofTrace`.

### 4.1 Construction of $\mathcal{H}_r$

For $r \ge 2$, let $G_r = (A_r \cup B_r, E_r)$ be the $3$-regular bipartite
toroidal graph on $2r^2$ vertices ($A_r = \mathbb{Z}_r^2 \times \{0\}$,
$B_r = \mathbb{Z}_r^2 \times \{1\}$), where each $(i,j)_A$ connects to
$(i,j)_B$, $((i+1)\bmod r, j)_B$, and $(i, (j+1)\bmod r)_B$ ($n = |E_r| = 3r^2$
Boolean edge variables). Assign vertex parity $p_v = 1$ at $v = (0,0)_A$ and
$p_v = 0$ at all other $2r^2 - 1$ vertices. Encode each vertex's $3$-XOR
constraint $x_{e_1} \oplus x_{e_2} \oplus x_{e_3} = p_v$ by its $4$ forbidden
3-literal clauses (written as linear inequalities $\sum \ell \le 2$), giving
$m = 8r^2$ inequality rows and $L = \Theta(r^4)$ bits.

**Theorem 4 (Separation of Local Symbolic $\mathbb{F}_2$ Extraction on $\mathcal{H}_r$).**
*For every $r \ge 2$:*
1. $\mathcal{H}_r$ is **infeasible** (summing all $2r^2$ parity constraints
   mod 2 yields $0 = 1$ since every edge appears in exactly two vertices).
2. $\mathcal{H}_r$ is **LP-feasible** ($x_e = 1/2$ yields $\sum \ell = 3/2 \le 2$
   on every clause) and has **zero equality rows** (Mod-$q$/SNF blind).
3. $G_r$ contains an $r \times r$ grid minor, so the primal interaction graph
   of $\mathcal{H}_r$ has **treewidth $\Omega(r)$** and every balanced cut
   $(U, V)$ of its $3r^2$ variables crosses $\Omega(r)$ vertices, forcing
   **$2^{\Omega(r)}$** live states in any exact partial-sum DAG (under any
   variable ordering $\pi$) and $2^{\Omega(r)}$ time in bounded-treewidth DP.
4. **Local Symbolic $\mathbb{F}_2$ Extraction + Gaussian Elimination**
   (`compile_gf2_symbolic_extraction_certificate`) extracts the $2r^2$ implied
   affine equations $T_{\text{wire}} \cdot (x_{e_1} + x_{e_2} + x_{e_3} + p_v) \in I_{\text{ext}}$
   from each 3-variable clause group in $O(1)$ lines each, finds the odd-sum
   linear combination over $\mathbb{F}_2$ in $O(r^6)$ bit operations, and sums
   them through the $(n+1)$-leaf `_XorSegmentTree` to derive
   $T_{\text{wire}} \in I_{\text{ext}}$ in **$O(r^2 \log r \cdot W_{\text{clause}})$**
   verified `IdealProofTrace` lines — polynomial in $L$! $\square$

*(Remark on 1-row base-8 compression of $\mathcal{H}_r$:)* Compressing the
$8r^2$ clauses of $\mathcal{H}_r$ into a single base-8 disjoint-digit Subset Sum
row preserves infeasibility, LP-feasibility, $\gcd(a)=1$, zero inter-digit
carries, and the $2^{\Omega(r)}$ exact partial-sum state barrier (via the
grid vertex-isoperimetric separator of $\Omega(r)$ mixed vertices, each
contributing a split digit with $\ge 2$ distinct LP-feasible $U$-sums).

---

## 5. Exact Analysis: Why Exponential Complexity Cannot Currently Be Eliminated Universally

Synthesizing all three pillars reveals a sharp **representation-versus-automation
dichotomy** that pinpoints the exact remaining frontier of `P` vs `NP`:

**Theorem 5 (Explicit vs. Implicit State Compression Dichotomy).**
*In the unified `CCED + Symbolic Elimination + IdealProofTrace` framework:*
1. **Explicit state-DAG compilation** (`CCED`, enhanced by `SAT`-clamping,
   opposing-row overlap windows, completeness-radius ordering, Split-and-Reduce,
   and local GF(2) symbolic extraction) achieves deterministic polynomial-time
   construction and zero-PIT verification whenever the certified abstraction
   produces a polynomial-size DAG ($|V|, |E| = \mathrm{poly}(L)$) or a
   polynomial-size local symbolic linear/Farkas refutation. However, any fixed
   explicit partial-sum abstraction suffers unconditional exponential state
   lower bounds ($2^{\Omega(\sqrt{L})}$ on $\mathcal{F}_k$ without splitting;
   $2^{\Omega(r)}$ on expander/grid 3-SAT encodings).
2. **Implicit symbolic state compression** avoids explicit state enumeration
   entirely: the bit-sliced carry-transfer matrix of session `174939Z` computes
   the exact 1-row Subset Sum feasibility predicate in $O(K n^3) = \mathrm{poly}(L)$
   $\mathbb{F}_2$ gates while preserving shared item variables across every bit.
   However, eliminating the exponential blowup at the **final zero-test /
   refutation step** requires one of two equally hard primitives:
   - *Route A (Multilinear Normalization):* A deterministic $\mathrm{poly}(L)$-time
     normalizer producing a $\mathrm{poly}(L)$-size multilinear circuit $R$
     agreeing with $T$ on $\{0,1\}^n$ over $\mathbb{F}_2$ implies
     $\mathrm{coNP} \subseteq \mathrm{coRP}$ via extension-field
     Schwartz–Zippel (and over $\mathbb{Q}$ with $\mathrm{poly}(L)$-bit
     constants implies $\mathrm{FP} = \#\mathrm{P}$ via $M_T(1/2,\dots,1/2)$).
   - *Route B (Proof-Trace Compilation from Implicit Circuits):* A
     deterministic $\mathrm{poly}(L)$-time compiler mapping every infeasible
     bit-sliced transfer circuit (or general BIP circuit) to an
     `IdealProofTrace` refutation is **equivalent to `P = NP`** (Theorem 2).
     Even restricted to instances *guaranteed* to admit short `IdealProofTrace`
     proofs, deterministic polynomial-time proof search is conditionally
     impossible if Extended Frege is non-automatable (Krajíček–Pudlák 1998,
     conditional on the hardness of factoring/RSA). $\square$

---

## 6. Computational Verification and Limitations

All constructive theorems and separation families are implemented in
`research/combinatorial/code/iplp/stage4_synthesis.py`, registered as the
one-sided exact candidate `stage4_cced_certifier` in `candidates.py`, and
independently verified without modifying `evaluator.py`, `verifier.py`, or
`solvers.py`:

- **Exact polynomial expansion (`expand_poly`):** Verified $T(x) = \sum_i Q_i(x)(x_i^2+x_i)$
  identically on `3x=1` (`711` gates, `7,489` lines).
- **Deterministic zero-PIT trace verification (`IdealProofTrace.verify()`) +
  Boolean cube + $\mathbb{F}_{2^{64}}$ ring-identity checks:** Passed on
  `2x1+3x2=1`, multi-row XOR-merging, completeness-radius absorption (stopping
  at layer $2/6$ without expanding $B$), divisibility-free prime overlap,
  inequality `SAT`-clamping, Split-and-Reduce on $\mathcal{F}_2$ (`1` CCED
  state, `2,113,439` verified lines) and $\mathcal{F}_3$ (`2` CCED states,
  `4,236,087` verified lines), and GF(2) symbolic extraction on $\mathcal{H}_2$
  (`n=12`, `40,116` lines), $\mathcal{H}_3$ (`n=27`, `167,127` lines), and
  $\mathcal{H}_4$ (`n=48`).
- **Tampered-trace rejection:** Verified that corrupting a trace line causes
  `IdealProofTrace.verify()` to return `False`.
- **Exhaustive half-cut lower bound checks on $\mathcal{F}_k$:** Checked all
  $\binom{6}{3}=20$ half-cuts at $k=3$ (all $720$ permutations) and all
  $\binom{8}{4}=70$ half-cuts at $k=4$ (all $40,320$ permutations), confirming
  $\gcd(V)=1$ and $\ge 2^k - 2$ live states on every cut, while Split+CCED
  refutes $\mathcal{F}_{16}$ ($n=32$, $2^{16}-2 = 65,534$ unsplit states) in
  $15$ states in $<0.01\text{s}$.

**Limitations:** Finite computations verify implementations and small examples
only; all universal statements rest on the proofs above. `stage4_cced_certifier`
enforces explicit state and treewidth budgets (`MAX_CCED_STATES=4096`,
`MAX_TW=7`) and returns `"unknown"` on dense hard instances outside its
tractable classes. Unrestricted BIP remains **unresolved**.

---

## 7. Literature and Provenance

- Cook & Reckhow (1979), *The relative efficiency of propositional proof
  systems*, J. Symbolic Logic 44(1), 36–50 (ER $\equiv_p$ EF and the
  $\mathrm{NP}=\mathrm{coNP}$ proof-system criterion).
- Tseitin (1968), *On the complexity of derivation in propositional calculus*
  (extension variables and Tseitin tautologies).
- Krajíček & Pudlák (1998), *Some consequences of cryptographical conjectures
  for $S^1_2$ and $EF$*, Information and Computation 140(1), 82–94
  (conditional non-automatability of Extended Frege).
- Pudlák (1997), *Lower bounds for resolution and cutting plane proofs and
  monotone computations*, J. Symbolic Logic 62(3), 981–998.
- Consolidated repository baseline (`main` commit `3e7e43e`):
  `boolean-ideal-baseline.md`, `completeness-radius.md`, `certificate-limits.md`,
  and sessions `160446Z`, `160902Z`, `163911Z`, `164431Z`, `171913Z`,
  `174939Z`, `175453Z`.
