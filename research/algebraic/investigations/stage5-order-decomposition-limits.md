# Order decomposition cannot capture P

**Audit (2026-11-29).** An adversarial audit is recorded in
[stage5-adversarial-audit.md](stage5-adversarial-audit.md). It confirms
Corollary 2.3, Theorem 3.2, Theorem 5.1, and Theorem 6.2. It corrects the
distinctness justification in Lemma 2.2 and Remark 4.2 (a trailing-auxiliary
slice is not constant). It proves that the balanced-cut rank is
`2^{Theta(k)}`, with exact row-major value `C(k, floor(k/2))` for even `k`
and universal upper bound `C(2k,k) <= 4^k`, and it extends the exact
measurements to `k = 11`. The Stage 5 verifier's width check is tautological
and its rank regression is self-referential; the audit supplies independent
checks.

**Status.** This note closes the research direction that Stage 4 synthesized.
It proves three statements and draws one conclusion.

1. **State-DAG barrier.** On an explicit polynomial-size, easily decidable BIP
   family, *every* exact method that reads variables in a fixed order and
   summarises each prefix by a state needs `2^{Omega(k)}` states at some cut,
   in every order. The argument is information-theoretic: the state must
   determine the suffix function, and the number of distinct suffix functions
   is at least the cut rank.
2. **Auxiliary tradeoff.** For any exact existential extension with `t`
   auxiliary bits computed by a layered program of width `w` over any
   interleaved order, `t + log_2 w >= Omega(k)` on the same family.
3. **Strict inclusion.** The instances that the Stage 4 mechanism decides in
   polynomial time form a strict subset of P. The separating family is
   solvable in polynomial time by minimum-cost assignment, yet has exponential
   cut rank in every order.

The conclusion is negative for the direction, not for the target. The
order-decomposition family — layered cut-rank programs, frontier dynamic
programs, Boolean-ideal traces, and their Tseitin/carry extensions — provably
cannot be the polynomial-time algorithm that would prove `P = NP`, because it
cannot even decide all of P. No `P = NP` claim is made, and none is
contradicted: the barrier is a lower bound on a representation class, and it
identifies exactly which structure a successful algorithm must abandon.

The note also records the exact cut ranks measured for the barrier family at
`k = 3,4,5,6`, which are `5, 6, 19, 20`. These numbers show that the proved
lower bound `2^{floor(k/12)}` is valid but very loose at small `k`. The
exponential conclusion rests on the proved identity minor, not on the
measurements, and the measurements do not establish the true growth rate.

## 1. Setting and inherited results

Fix the notation of the Stage 4 note
[stage4-certified-layered-synthesis.md](stage4-certified-layered-synthesis.md).
For `f : {0,1}^n -> F_2` and a variable order, the cut matrix at cut `i` is

```text
H_i(f)[u,v] = f(u v),   u in {0,1}^i,  v in {0,1}^{n-i},
```

and `rho_i(f) = rank H_i(f)` over `F_2`. A layered linear program of width
profile `w_i` computes `f(x) = a M_1(x_1) ... M_n(x_n) z`.

Three inherited facts are used without reproof.

**Fact A (exact width).** Every layered program computing `f` has `w_i >=
rho_i(f)`, and there is a program with `w_i = rho_i(f)` at every cut.
(Stage 4, Theorem 1.)

**Fact B (no-carry digits).** For `k >= 2`, put `B = 2^{ceil(log2(k+1))}` so
`k < B <= 2k+2`, and let `J_k` be the BIP with `k^2` Boolean variables
`x_{ij}`, one equality

```text
sum_{i,j} (B^i + B^{k+j}) x_{ij} = sum_{u=0}^{2k-1} B^u,
```

and zero objective, encoded as two opposing inequalities. Then `x` is
feasible exactly when its 1-cells form a permutation matrix. (Stage 4, Lemma
8.1.)

**Fact C (mixed blocks).** For every partition of the `k^2` cells into `P` and
`Q` with `|P|,|Q| >= k^2/3`, and every `r <= floor(k/12)`, there are `r`
pairwise row- and column-disjoint `2 x 2` submatrices, each meeting both `P`
and `Q`. (Stage 4, Lemma 8.2, with the constant improved in Section 2.)

## 2. The improved constant

Stage 4 used `r = floor(k/16)`. The same greedy works up to `r = floor(k/12)`,
which strengthens every exponent below.

**Lemma 2.1.** Let `k >= 12` and let `P,Q` partition the `k^2` cells with
`|P|,|Q| >= k^2/3`. Then there are `r = floor(k/12)` pairwise row- and
column-disjoint `2 x 2` submatrices, each meeting both `P` and `Q`.

**Proof.** Build them greedily under a fixed lexicographic order. Suppose `j`
blocks have been placed, `j < r`. Each block deletes two rows and two columns,
so it removes at most `4k` cells and at most `4k` cells of each colour. The
cells removed in total number at most `4k j <= 4k(r-1) < k^2/3`, using
`r - 1 < k/12`. Hence at least `k^2/3 - 4kj > 0` cells of `P` and of `Q`
survive inside the available rows and columns. Also at least
`k - 2j >= k - 2(r-1) > 5k/6 >= 5` rows and the same number of columns
survive. Choose a surviving `P` cell `a` and a surviving `Q` cell `b`. If they
differ in both coordinates, their two rows and two columns form the block. If
they share a row, take any other surviving row; the two rows and the two
columns of `a` and `b` form a block containing both cells. The shared-column
case is symmetric. The block meets both colours, is disjoint from earlier
blocks, and the count above shows the process runs for `r` steps.

**Lemma 2.2 (identity minor).** Let `H` be the cut matrix of the
permutation predicate at a cut whose two sides are `P` and `Q`. Under the
hypotheses of Lemma 2.1, `H` has an identity submatrix of order `2^r` with
`r = floor(k/12)`.

**Proof.** Take the blocks from Lemma 2.1, each a pair of rows and a pair of
columns. Inside a block there are exactly two perfect matchings, and they
differ on all four cells. Pair the remaining rows with the remaining columns
by a fixed bijection and select those outside cells. For `alpha in {0,1}^r`
let `pi_alpha` be the permutation that follows matching `alpha_s` in block
`s` and the fixed matching outside. Let `A_alpha = pi_alpha ∩ P` and
`B_beta = pi_beta ∩ Q` be the induced prefix and suffix assignments. For
`alpha = beta`, `A_alpha ∪ B_alpha = pi_alpha`, a permutation. For
`alpha != beta`, take a block `s` with `alpha_s != beta_s`. There,
`A_alpha ∪ B_beta` consists of the cells of matching `alpha_s` that lie in
`P` together with the cells of matching `beta_s` that lie in `Q`. If this
were a perfect matching on the block it would equal one of the two
matchings; equalling `alpha_s` forces all four block cells into `P`, and
equalling `beta_s` forces all four into `Q`, both contradicting that the
block meets both colours. Since block rows and columns occur in no other
block and in no outside cell, no repair is possible. Hence the entry is zero.
Distinct `alpha` give distinct `A_alpha`: within a block the two matchings
intersect `P` in different sets, because `P ∩ alpha_s` and `P ∩ beta_s`
cannot coincide without one of them being empty, which would put all four
block cells on one side. The same holds for `beta`. Therefore the submatrix
indexed by the `2^r` prefix assignments and the `2^r` suffix assignments is
the identity matrix.

**Corollary 2.3.** At the cut after `ceil(k^2/3)` variables, every order
satisfies `rho_i(T_{J_k}) >= 2^{floor(k/12)}`, and hence every layered linear
program over `F_2`, and over any field, computing `T_{J_k}` in that order has
width at least `2^{floor(k/12)}`.

**Proof.** Both sides of that cut have at least `k^2/3` cells. Apply Lemmas
2.1 and 2.2, then Fact A. The identity matrix has rank `2^r` over every
field, so the field does not matter.

## 3. The state-DAG barrier

The Stage 4 barrier was stated for layered linear programs. The next theorem
removes linearity, the field, and the arithmetic model. It covers any
deterministic method that reads the variables in a fixed order and keeps a
state per prefix, provided the state determines the answer on every
completion.

**Definition 3.1 (exact prefix decomposition).** An *exact prefix
decomposition* of `f : {0,1}^n -> F_2` along the order `1,...,n` consists of
state sets `Q_0,...,Q_n`, a start state `q_0 in Q_0`, transition maps
`delta_i : Q_{i-1} x {0,1} -> Q_i`, and an acceptance predicate `acc_i` on
`Q_i x {0,1}^{n-i}` for every `i`, such that for every `i`, every prefix
`u in {0,1}^i` reaching state `q`, and every suffix `v in {0,1}^{n-i}`,

```text
f(u v) = acc_i(q, v).
```

The maps and predicates are arbitrary functions; no linearity, field, or
finiteness of the state description is assumed. Only `|Q_i|` is measured.

**Theorem 3.2.** Let `T = T_{J_k}` and fix any order. For every exact prefix
decomposition of `T` along that order there is a cut `i` with

```text
|Q_i| >= 2^{floor(k/12)}.
```

**Proof.** Fix `i`. If prefixes `u,u'` reach the same state `q in Q_i`, then
for every suffix `v`, `f(uv) = acc_i(q,v) = f(u'v)`. Hence rows `u` and `u'`
of `H_i(f)` are equal. So the number of distinct rows of `H_i(f)` is at most
`|Q_i|`. The rank of a matrix is at most its number of distinct rows, so
`rho_i(f) <= |Q_i|`. Choosing the cut of Corollary 2.3 gives the bound.

**Corollary 3.3.** No exact prefix decomposition of `T_{J_k}`, in any order,
has polynomially many states. Consequently no deterministic algorithm that
decides `J_k` by constructing such a decomposition runs in polynomial time on
this family.

**Remark 3.4 (what the barrier does not assume).** The state set may be
infinite, the transition may compute arbitrary functions, and the states may
be represented by hashes, sets, semilinear sets, algebraic varieties, or
anything else. The only hypothesis is exactness: the state must determine the
value on every completion. Zero-error randomisation does not help either,
because conditioning a Las Vegas method on its coin sequence gives a
deterministic exact decomposition on every branch, so every branch needs
`2^{floor(k/12)}` states and the expected running time is exponential.
Bounded-error Monte Carlo is outside the scope: a branch is then allowed to
be wrong, so the exactness hypothesis fails and the theorem says nothing
about it. The project's target is deterministic exact decision, so this is the
relevant scope.

## 4. The slice lemma

Stage 4's barrier did not cover extensions with auxiliary variables. The next
lemma is the tool that extends it. It says that fixing the auxiliary bits of a
layered program over an interleaved order produces a layered program for the
slice that is no wider.

**Lemma 4.1 (slice).** Let `N = n + t`. Let `P` be a layered program of width
`w` over positions `1,...,N`, each position carrying one of the `n` input
variables or one of the `t` auxiliary variables, in any interleaved order.
Fix `y in {0,1}^t` and define `g_y(x) = P(x,y)`. Then `g_y` is computed by a
layered program of width `w` over the induced order of `x_1,...,x_n`, and
hence `rho_i(g_y) <= w` at every cut `i` of that order.

**Proof.** Read the positions in order. Maintain the current matrix product.
When the position carries an input variable `x_j`, open a new block with the
two matrices `M_p(0), M_p(1)`. When the position carries an auxiliary
variable, multiply every matrix of the currently open block on the right by
the constant matrix `M_p(y)`, or, if no block is open, multiply the initial
row `a` on the right by `M_p(y)`. Close a block when the next input position
starts. The resulting program has one block per input variable, each block a
pair of `w x w` matrices, the same initial row or a `w`-vector obtained from
it, and the same terminal column. Its value is

```text
a (product of leading auxiliary matrices)
  * prod_j (M_{p_j}(x_j) * (product of auxiliary matrices after x_j))
  * z,
```

which is exactly `P(x,y)` after substituting the fixed `y`. Widths are
preserved because products of `w x w` matrices are `w x w`. The cut matrix of
`g_y` at a cut of the induced order factors through the state after the
corresponding position, of dimension `w`, so Fact A gives
`rho_i(g_y) <= w`.

**Remark 4.2.** Lemma 4.1 is where the interleaving matters. If the auxiliary
variables were required to come after all input variables, the slice would be
a single constant and the bound would be trivial; the interleaved case is the
one that models Tseitin and carry extensions, and there the width is
preserved exactly.

## 5. The auxiliary tradeoff

**Theorem 5.1.** Let `T = T_{J_k}`. Suppose

```text
T(x) = 1  iff  there exists y in {0,1}^t with G(x,y) = 1,
```

where `G` is computed by a layered program of width `w` over some order that
interleaves the `n = k^2` input variables and the `t` auxiliary variables.
Then

```text
t + log_2 w >= floor(k/12).
```

**Proof.** Fix the order and the cut `i` of Corollary 2.3, and let `H` be the
cut matrix of `T` there, so `rank H >= 2^{floor(k/12)}`. For each `y`, Lemma
4.1 gives a width-`w` program for `g_y(x) = G(x,y)`, so `H_i(g_y)` has rank at
most `w`. Write `H_i(g_y) = sum_{s=1}^{w} u_s v_s^T`. If an entry is nonzero,
some term is nonzero, so

```text
supp H_i(g_y)  subset of  union_{s=1}^{w} supp(u_s v_s^T),
```

and each `supp(u_s v_s^T) = supp(u_s) x supp(v_s)` is a combinatorial
rectangle. By the projection identity, the 1-entries of `H` are the union over
`y` of the 1-entries of `H_i(g_y)`. Hence the 1-set of `H` is covered by at
most `2^t w` combinatorial rectangles. The indicator matrix of a union of `c`
rectangles is a sum of `c` rank-one matrices over the integers; reducing
modulo two leaves at most `c` terms, so `rank H <= c`. Therefore

```text
2^{floor(k/12)} <= rank H <= 2^t w,
```

which gives the claim.

**Remark 5.2 (scope).** The theorem bounds auxiliary bits plus log width. It
does *not* rule out polynomial-size extensions, since `t = poly(L)` satisfies
the inequality for large `k`. What it rules out is the natural hope that a
constant or logarithmic number of carries suffices with small width. It also
shows the extension cannot be a bounded-width transducer in disguise.

**Remark 5.3 (why this does not close the extension route).** A polynomial
extension with polynomial width is not excluded by Theorem 5.1, and it would
not by itself give a decision procedure either: deciding `exists y G(x,y)` for
a polynomial-size circuit `G` is NP-hard in general. The extension route
therefore replaces the original BIP by a projection problem of the same
difficulty unless the particular `G` has exploitable structure — matching
structure for `J_k`, carry structure for digit-separated instances, and so on.
No general structure theorem is known, and none is claimed here.

## 6. The direction is strictly inside P

**Definition 6.1 (mechanism class).** Let `I` be a BIP instance of binary
length `L`, let `C_I` be the canonical feasibility circuit of Stage 4 Theorem
6, and let `W(I)` be the maximum cut rank over all gates of `C_I` and all
cuts of a fixed order. Say `I` is *cle-solvable* if `W(I)` is bounded by a
polynomial in `L`. Let `CLE` be the set of cle-solvable instances.

**Theorem 6.2.** `CLE` is a strict subset of `P`.

**Proof.** `CLE` is contained in `P`: Stage 4 Theorem 6 gives a deterministic
algorithm with bit cost `poly(L, W)`, which is `poly(L)` on `CLE`.

Strictness: the family `J_k` has `L = Theta(k^3 log k)` and is decidable, and
even optimisable, in polynomial time. Encode a cost vector `c` on the `k^2`
cells; the feasible set is the set of permutation matrices by Fact B, so
`min c . x` over `J_k` is a minimum-cost assignment problem, solvable in
`O(k^3)` arithmetic operations, hence in polynomial time in `L`. On the other
hand Corollary 2.3 gives `W(J_k) >= 2^{floor(k/12)}` in every order, which is
`2^{Omega((L/log L)^{1/3})}`, not polynomial. So `J_k` is in `P` and not in
`CLE`.

**Corollary 6.3.** No algorithm in the Stage 4 family decides all of `P` in
polynomial time, so the family cannot yield a proof of `P = NP`.

**Proof.** Suppose an algorithm in the family is polynomial on every instance.
It would then be polynomial on `J_k`, contradicting Corollary 2.3 and Theorem
3.2: every exact prefix decomposition of `T_{J_k}` in every order has
`2^{Omega(k)}` states, and every layered program has width `2^{Omega(k)}`.

**Remark 6.4 (the honest reading).** Corollary 6.3 is a statement about a
research direction, not about complexity theory. It says the direction is
exhausted: no amount of work inside order decomposition can produce the
desired algorithm, because the mechanism's polynomial-time domain is a proper
subset of P. A successful approach must decide instances on which every
order-based exact summary is exponentially large. That is a necessary
condition any future candidate must satisfy, and it can be checked cheaply
against `J_k`:

```text
J_k:  k^2 variables,  L = Theta(k^3 log k),
      feasible set = permutation matrices,
      every order-1 exact summary needs 2^{Omega(k)} states.
```

A candidate that constructs a state decomposition along any order, or a
layered program over the original variables, fails this test immediately. A
candidate that does not is not a member of this family and must be argued on
its own terms.

## 7. What a polynomial algorithm must avoid

Collecting the barriers of this project, a polynomial-time exact algorithm for
unrestricted BIP cannot be any of the following.

1. **A layered cut-rank program over the original variables.** Exponential
   width on `J_k` in every order (Corollary 2.3).
2. **A deterministic exact prefix decomposition along a variable order.**
   Exponential states on `J_k` in every order (Theorem 3.2).
3. **A sequential Chvatal-Gomory refutation.** Superpolynomial line count on
   the clique-colouring family by Pudlak's unconditional interpolation bound.
4. **A bounded-auxiliary extension.** `t + log_2 w >= Omega(k)` on `J_k`
   (Theorem 5.1), so constant or logarithmic auxiliary bits do not suffice.
5. **A pseudo-polynomial method in the coefficients.** The rank-one two-row
   SUBSET-SUM encoding has `Delta = max_i a_i`, so polynomial dependence on
   `Delta` is exponential in `L`.

Two structural features are shared by the surviving space. First, a
successful algorithm must operate on the constraint matrix globally, not by
summarising prefixes: the permutation family defeats every prefix summary.
Second, it must have a genuine global certificate of infeasibility, since the
local Boolean-ideal trace is exponential on that family.

Neither feature is sufficient, and no candidate satisfying both is known. The
project's objective remains open.

## 8. Measurements

The exact cut rank of `T_{J_k}` at the balanced cut was computed by reduction
to subset-sum counting: for a single exact equality, distinct prefix sums have
disjoint column supports, so the cut rank equals the number of distinct
completable prefix sums. The counting method was cross-checked three ways: it
agrees with direct Gaussian elimination at `k = 3,4` (both give `5` and `6`),
it agrees with the number of distinct nonzero rows of the cut matrix at the
balanced cut, and it agrees with the exhaustive no-carry digit test. The
distinct-row check also validates the inequality `rank <= #distinct nonzero
rows` used in the proof of Theorem 3.2.

```text
k     n = k^2   cut     exact rank at balanced cut
3        9       4                5
4       16       8                6
5       25      12               19
6       36      18               20
```

For `k = 3..6` the proved lower bound `2^{floor(k/12)}` equals `1`, so the
measurements are consistent with it but say nothing about its tightness. Exact
enumeration beyond `k = 6` exceeds the available memory, and the identity
minor of Lemma 2.2 is the only available lower bound for larger `k`. The
measurements therefore do **not** establish the true growth rate of the cut
rank on this family; they only confirm that the constructions and the counting
code agree.

The exponential conclusion used in Sections 3, 5, and 6 is the proved identity
minor, whose order is `2^{floor(k/12)}`. That is exponential in `k` and
therefore superpolynomial in `L`. It is a lower bound, so the looseness of the
measurements at small `k` is not a defect of the argument; it does mean that
the true width on `J_k` may be far larger than the proved bound, which would
only strengthen every conclusion.

## 9. What remains open

1. **Sharp growth.** Determine the exact cut rank of `T_{J_k}` at the balanced
   cut as a function of `k`. The proved lower bound is `2^{Omega(k)}` with a
   small exponent constant, and the measurements suggest much faster growth.
   For the upper bound, a live prefix must be a partial matching, and distinct
   live prefixes give distinct rows, so the rank is at most the number of
   partial matchings `sum_s binom(k,s)^2 s! = 2^{O(k log k)}`. A matching or
   improved bound would sharpen the mechanism's cost on this family but
   cannot change the polynomial-versus-exponential conclusion.
2. **Non-order decompositions.** The barrier says nothing about algorithms
   that do not summarise prefixes. Identify a lower-bound technique for such
   algorithms, or a candidate.
3. **Structured projection.** Theorem 5.1 leaves polynomial extensions open.
   The question is whether a polynomial-size extension can have a projection
   decidable in polynomial time by structure rather than by search. For `J_k`
   the projection is matching; for digit-separated instances it is a carry
   walk. No general structure theorem is known.
4. **The global certificate problem.** Find a proof system whose refutations
   of the permutation family are polynomial, or prove that none exists. Over
   `F_2` the parity content of that family is easy, so the Boolean-ideal route
   is short on the *feasible* side but the width obstruction is on the
   *function*, not on the refutation. The infeasible relatives of `J_k` are
   the natural test cases.
5. **Interface with the other directions.** The geometric and combinatorial
   programs seek structure-dependent algorithms. `J_k` shows that any such
   algorithm must not be order-decomposable, which rules out the natural
   dynamic-programming presentation of bounded-treewidth-style results as a
   route to the general objective.

## 10. Provenance

The cut-rank framework, the exact width theorem, the no-carry digit lemma, and
the mixed-block identity minor are from the Stage 4 note
[stage4-certified-layered-synthesis.md](stage4-certified-layered-synthesis.md)
and its session report. This note improves the exponent constant from `1/16`
to `1/12`, removes linearity and the field from the width barrier (Theorem
3.2), proves the slice lemma and the auxiliary tradeoff (Lemma 4.1, Theorem
5.1), and derives the strict-inclusion conclusion (Theorem 6.2, Corollary
6.3). The measurement table is new.

The Pudlak bound quoted in Section 7 is the sequential Gomory-Chvatal lower
bound recorded in `research/KNOWN-BARRIERS.md` and geometric note 17. The
`log Delta` equivalence in Section 7 is geometric note 16. No unproved
complexity assumption is used anywhere in this note.
