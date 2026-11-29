# Certified layered elimination: Stage 4 synthesis and its width barrier

**Successor.** [Stage 5](stage5-order-decomposition-limits.md) improves the
exponent constant of Section 8 from `1/16` to `1/12`, removes linearity and
the field from the width barrier, and proves that the mechanism's
polynomial-time domain is a strict subset of `P`. The statements below are
unchanged and remain valid; read them with the successor note for the
stronger forms.

**Status.** This note completes the constructive synthesis of symbolic
elimination, compositional state DAGs, and Boolean-ideal proof traces for
binary integer programming. It proves a total, deterministic, universally
correct compiler whose bit cost is polynomial in the input length `L` and a
cut-rank width `W`. It also proves that `W` cannot be made polynomial in `L`
inside the mechanism: an explicit polynomial-size BIP family has
`W = 2^{Omega(k)}` for **every** variable order, with
`2^{Omega((L/log L)^{1/3})}` along the family. The mechanism is therefore
total and universally correct, but provably not a polynomial-time BIP
algorithm. No `P = NP` claim is made, and none follows: the lower bound is on
the layered-linear representation used by the mechanism, not on every
algorithm. The instance family in the lower bound is trivially feasible (the
identity permutation) and its predicate is a row and column count.

The note is organized as follows. Sections 1 and 2 fix definitions and prove
the exact width characterization. Section 3 gives the compositional width
calculus and the frontier-state bound that covers the earlier restricted
classes. Section 4 constructs the Boolean-ideal trace. Section 5 proves the
exact optimization DAG. Section 6 states the master compiler theorem.
Section 7 proves order sensitivity on a family where the exponential can be
removed. Section 8 proves the unconditional barrier. Section 9 states
precisely what remains open. Section 10 records provenance and the finite
checks.

## 1. Setting

A binary integer program is

```text
minimize c^T x  subject to  A x <= b,  x in {0,1}^n,
```

with `A in Z^{m x n}`, `b in Z^m`, and `c in Z^n`. Let `F(I)` be its feasible
set and let

```text
T_I : {0,1}^n -> F_2,    T_I(x) = 1  iff  x in F(I)
```

be the feasibility predicate. Let `L` be the length of a standard binary
encoding of `(A,b,c)`, and let `B` be one plus the maximum bit length of any
absolute coefficient, right-hand side, or objective entry. All arithmetic
bounds below are in bit operations on a Turing machine; indexing overhead is
charged explicitly where it matters.

Fix an order of the input variables. After relabelling, the order is
`1,2,...,n`. For `f : {0,1}^n -> F_2` and a cut `0 <= i <= n`, define the cut
matrix

```text
H_i(f)[u,v] = f(u v),    u in {0,1}^i,  v in {0,1}^{n-i},
```

where `u v` is concatenation, the rows are indexed by prefixes, and the
columns by suffixes. All ranks are over `F_2`. Put

```text
rho_i(f) = rank H_i(f),      R(f) = max_{0 <= i <= n} rho_i(f).
```

A layered linear program of width profile `w_0,...,w_n` consists of a row
`a in F_2^{w_0}`, matrices `M_i(0), M_i(1) in F_2^{w_{i-1} x w_i}` for
`1 <= i <= n`, and a column `z in F_2^{w_n}`. It computes

```text
f(x) = a M_1(x_1) M_2(x_2) ... M_n(x_n) z.
```

Its polynomial lift is

```text
M_i(X) = M_i(0) + X (M_i(0) + M_i(1))
```

over `F_2`, and

```text
P(X) = a M_1(X_1) M_2(X_2) ... M_n(X_n) z.
```

Every factor is affine in one variable, so `P` is multilinear. Evaluating
`P` at a cube point reproduces the program value. The width at cut `i` is
`w_i`; the width of the program is `max_i w_i`.

Two elementary facts are used repeatedly.

**Fact 1.1 (row support).** For a matrix `H` over a field, `rank H` is at most
the number of distinct nonzero rows and at most the number of distinct
nonzero columns.

**Fact 1.2 (Kronecker rank).** For matrices `P,Q` over a field,
`rank(P kron Q) = rank(P) rank(Q)`.

## 2. Exact width characterization

The first theorem identifies the minimal possible width at every cut. It is
the mathematical core of the symbolic-elimination strand: the rank profile is
not merely an upper bound produced by a particular compiler, but the exact
minimum for the whole layered-linear class.

**Theorem 1 (exact width profile).** Fix `f : {0,1}^n -> F_2` and an order.
For every layered linear program computing `f`, its width at cut `i` is at
least `rho_i(f)`. Conversely, from any layered linear program computing `f`
one can construct deterministically, in polynomial time in `n` and the
program widths, a layered linear program computing `f` whose width at every
cut `i` is exactly `rho_i(f)`.

**Proof of the lower bound.** Let the program have width profile
`w_0,...,w_n`. At cut `i`, write

```text
p(u) = a M_1(u_1) ... M_i(u_i) in F_2^{1 x w_i},
q(v) = M_{i+1}(v_{i+1}) ... M_n(v_n) z in F_2^{w_i x 1}.
```

Then `f(u v) = p(u) q(v)`. Let `P` be the matrix with rows `p(u)` and `Q`
the matrix with columns `q(v)`. The cut matrix satisfies `H_i(f) = P Q`.
Hence

```text
rho_i(f) = rank(P Q) <= min(rank P, rank Q) <= w_i.
```

This proves the lower bound at every cut simultaneously.

**Proof of the upper bound.** Let `(a, M_i(b), z)` be any program computing
`f`, with widths `w_i`.

*Forward pass.* For `0 <= i <= n`, let

```text
R_i = span{ a M_1(u_1) ... M_i(u_i) : u in {0,1}^i } subset F_2^{w_i}
```

be the reachable prefix row space, and put `p_i = dim R_i`. Choose a matrix
`U_i` whose rows are a basis of `R_i`. The rows of `U_{i-1} M_i(b)` lie in
`R_i`, so there is a unique matrix `K_i(b)` with

```text
U_{i-1} M_i(b) = K_i(b) U_i.        (2.1)
```

Let `a_1` be the coordinate row of `a` in the basis `U_0`, so
`a = a_1 U_0`, and let `z_1 = U_n z`. By (2.1),

```text
a_1 K_1(x_1) ... K_n(x_n) z_1
  = a M_1(x_1) ... M_n(x_n) z = f(x).
```

The forward program has width profile `p_i`. By construction, its reachable
prefix rows span the whole coordinate space `F_2^{p_i}`: the coordinate rows
are the coordinates of `R_i`, and `U_i` is a basis of `R_i`.

*Backward pass.* For `0 <= i <= n`, let

```text
S_i = span{ M_{i+1}(v_{i+1}) ... M_n(v_n) z_1 : v in {0,1}^{n-i} }
    subset F_2^{p_i}
```

be the reachable suffix column space of the forward program, and put
`s_i = dim S_i`. Choose a matrix `V_i` whose columns are a basis of `S_i`.
For every `b`, the matrix `K_i(b)` maps `S_i` into `S_{i-1}`: prepending one
bit to a suffix preserves reachability. Hence there is a unique matrix
`J_i(b)` with

```text
K_i(b) V_i = V_{i-1} J_i(b).        (2.2)
```

Let `a_2 = a_1 V_0` and let `z_2` be the coordinate column satisfying
`V_n z_2 = z_1`; both exist because `a_1` is a row over `F_2^{p_0}` and
`z_1` lies in `S_n`. By (2.2),

```text
a_2 J_1(x_1) ... J_n(x_n) z_2
  = a_1 V_0 J_1(x_1) ... J_n(x_n) z_2
  = a_1 K_1(x_1) V_1 J_2(x_2) ... J_n(x_n) z_2
  = ...
  = a_1 K_1(x_1) ... K_n(x_n) V_n z_2
  = a_1 K_1(x_1) ... K_n(x_n) z_1
  = f(x).
```

The new program has width profile `s_i`.

It remains to identify `s_i` with `rho_i(f)`. In the new program, the suffix
columns at cut `i` span the whole coordinate space `F_2^{s_i}`: by (2.2),
the new suffix column for `v` is the coordinate vector of the old suffix
column `K_{i+1}(v_{i+1}) ... K_n(v_n) z_1` in the basis `V_i`, and those old
columns span `S_i`. The new prefix rows at cut `i` are

```text
a_1 K_1(x_1) ... K_i(x_i) V_i.
```

The forward prefix rows `a_1 K_1(x_1) ... K_i(x_i)` span `F_2^{p_i}`.
Multiplying a spanning set on the left by `V_i` gives a set whose span is
the row space of `V_i`, of dimension `s_i`. Hence the new prefix rows also
span `F_2^{s_i}`. Therefore the cut matrix of the new program factors as
`P_i Q_i` with both factors of rank `s_i`, so its rank is `s_i`. Since the new
program computes `f`, `s_i = rho_i(f)`. This holds for every cut
simultaneously.

**Constructive cost.** The forward pass forms at most `2 p_{i-1}` images and
computes a basis of their span; the backward pass forms at most `2 s_{i+1}`
images. Each step is Gaussian elimination on vectors of length at most the
current width. For a program of maximum width `w = max_i w_i`, the two passes
use `O(n w^3)` field operations and `O(n w^2)` bits of stored bases and
matrices, plus the coordinate solves. All entries are in `F_2`, so each field
operation is a constant-bit Boolean operation, and address arithmetic costs
`O(log(n w + 2))` bits per access. The construction is deterministic after a
fixed pivot convention.

**Corollary 2.1 (canonical minimal width).** The minimum over all layered
linear programs computing `f` of the maximum width is exactly `R(f)`, and
the minimum width at cut `i` is exactly `rho_i(f)`.

**Remark 2.2 (zero spaces).** If `f = 0`, all `rho_i(f)` are zero and the
construction produces width zero. If a basis is empty, its coordinate space
is zero-dimensional; the identities (2.1) and (2.2) remain valid for empty
matrices. For the compiler below it is convenient to pad a zero-dimensional
space to width one by a zero row or column; this changes neither the computed
function nor the bound by more than a constant factor.

**Remark 2.3 (why this is not a polynomial algorithm).** Theorem 1 is an
exact characterization for a fixed order and function. It does not say that
`rho_i(f)` is small or computable from a succinct description of `f` in
polynomial time. In the compiler, the function is given by a circuit, and the
reduction is applied to explicit programs whose widths are bounded by the
rank parameter; the rank itself is never enumerated. Section 8 proves that
the parameter can be superpolynomial even for a polynomial-size BIP.

## 3. Compositional width calculus and frontier states

The gatewise construction builds a program for each source gate from the
programs of its children, then applies Theorem 1 to restore the rank-normal
form. The following rules bound the width before and after normalization.

Let `f` and `g` be functions on disjoint variable sets `S` and `T`. At a cut,
let `rho_S(f)` denote the cut rank of `f` at the induced cut on `S` (the
number of variables of `S` in the prefix), and similarly `rho_T(g)`. The
full cut matrix of `f` is a blow-up of the induced one by all-ones factors in
the variables outside `S`, so its rank equals `rho_S(f)`.

**Theorem 2 (composition rules).** For every cut:

1. **Sum.** `rho(f + g) <= rho_S(f) + rho_T(g)`.
2. **Product.** `rho(f g) <= rho_S(f) rho_T(g)`.
3. **Rectangle.** If the cut splits both `S` and `T` into nonempty prefix and
   suffix parts, then `rho(f g) = rho_S(f) rho_T(g)`.
4. **Selector.** If `f = (1+x_1) f_0 + x_1 f_1` with `f_0,f_1` independent of
   `x_1`, then `rho_i(f) <= rho_{i-1}(f_0) + rho_{i-1}(f_1)` for `i >= 1`,
   and `rho_0(f) <= 1`, `rho_1(f) <= 2`.

**Proof.** (1) For a prefix `u`, the suffix function of `f+g` is the sum of
the suffix functions of `f` and `g` extended constantly in the other
variables. If `A` spans the `f`-suffix functions and `B` spans the
`g`-suffix functions, then `A+B` spans the sums, so the dimension is at most
`|A|+|B|`. The cut rank is the dimension of the span of the suffix functions,
which gives the bound.
(2) The suffix function of `f g` is the pointwise product of the two suffix
functions, that is, the tensor product of the two vectors of values. The span
of a set of tensor products is contained in the tensor product of the spans,
whose dimension is the product. (3) Under the rectangle condition, the full
cut matrix is the Kronecker product of the two induced cut matrices, so Fact
1.2 gives equality. (4) For `i >= 1`, the prefix contains `x_1`; prefixes with
`x_1=0` have suffix functions in the span of the `f_0` suffix functions, and
prefixes with `x_1=1` in the span of the `f_1` suffix functions. The span of
the union is their sum. For `i=0` there is one row. For `i=1` the cut matrix
has two rows, so its rank is at most two.

The product rule is the mathematical reason a naive tensor construction can
blow up: a product of `k` factors each of width two has width `2^k` before
normalization. Theorem 1 then compresses it to the rank profile of the
product, which can be much smaller. This is the precise sense in which
symbolic elimination removes the product blow-up of compositional state
DAGs.

**Theorem 3 (frontier-state bound).** Suppose a deterministic state DAG for
`f` and the order has a state set `Q_i` at cut `i`, and every suffix function
`f(u .)` is determined by the state reached after reading the prefix `u`.
Then `rho_i(f) <= |Q_i|` for every `i`. Consequently `R(f) <= max_i |Q_i|`.

**Proof.** Two prefixes that reach the same state have identical suffix
functions, hence identical rows of `H_i(f)`. The number of distinct rows is
at most `|Q_i|`, and the rank is at most the number of distinct rows (Fact
1.1).

Theorem 3 is the bridge from the compositional-state-DAG strand to the rank
calculus: any polynomial-size state DAG certifies a polynomial rank bound,
and Theorem 1 then constructs a rank-normal program of that width. The
converse is also useful: the rank-normal program itself is a state DAG with
`rho_i(f)` states at cut `i`, so the two notions have the same optimal width.

**Corollary 3.1 (pathwidth).** If the constraint hypergraph has a path
decomposition with bags of size at most `p+1` and the order lists variables
compatibly with the bags, then `R(T_I) <= 2^{p+1}`. With a tree decomposition
of width `tw`, linearizing it into a path decomposition of width
`O(tw log n)` gives `R(T_I) <= 2^{O(tw log n)} = n^{O(tw)}`, polynomial for
fixed `tw`.

**Corollary 3.2 (carry chains).** Suppose the equality system has a level
structure with weights `1 = w_1 | w_2 | ... | w_K`, level sizes `k_j`, and
recursive carry bounds `kappa_j` as in the compositional carry-chain theorem.
At a cut inside level `j`, the frontier state is the incoming carry and the
partial sum of the processed level-`j` items, so there are at most
`(kappa_{j-1}+1)(k_j+1)` states and

```text
R(T_I) <= max_j (kappa_{j-1}+1)(k_j+1).
```

This is a **maximum** over levels, not the product `prod_j (kappa_j+1)` that
appears in the composed multiplier size of the unreduced carry construction.
The rank-normal form removes the product blow-up; the ideal trace remains
local. In particular, whenever the level sizes and carry bounds are
polynomial, the compiler of Section 6 is polynomial on the instance.

**Corollary 3.3 (fixed column types).** If the columns of `A` take only `q`
distinct patterns, the feasibility predicate depends only on the vector of
counts of selected columns of each type. The number of count vectors is at
most `(n+1)^q`, so `R(T_I) <= (n+1)^q`, polynomial for fixed `q`.

**Corollary 3.4 (block separability).** If the rows split into blocks with
disjoint variable supports, and the order lists one block after another,
then the cut rank at a block boundary is one, and inside a block it is at
most the rank of that block's predicate. Hence `R(T_I) <= max_j R(T_j)`.
This covers separated and block-diagonal structures without a product over
blocks.

The corollaries recover the restricted classes of the earlier sessions as
special cases of one theorem. They do not cover all BIP instances; Section 8
shows that no rank bound of this form can be polynomial on every instance.

## 4. Deterministic Boolean-ideal trace

Let `R = F_2[X_1,...,X_n]` and `g_i = X_i^2 + X_i`. The Boolean ideal is
`I = <g_1,...,g_n>`. It is exactly the kernel of evaluation on the cube: a
polynomial vanishes at every Boolean point if and only if it lies in `I`.
Every polynomial has a unique multilinear representative modulo `I`, obtained
by repeatedly replacing `X_i^2` with `X_i`.

Let `C` be a division-free Boolean circuit over `F_2` with input variables
`X_1,...,X_n` and gates for addition (XOR), multiplication (AND), and the
constant one. For each gate `g`, let `C_g` be its output polynomial and let
`f_g` be the Boolean function it computes. The compiler produces for each
gate a layered linear program `P_g` and polynomials `Q_{g,i}` with

```text
C_g + P_g = sum_i Q_{g,i} g_i.        (4.1)
```

The program `P_g` is the rank-normal form of the synchronized compositional
construction below; its polynomial is multilinear and agrees with `C_g` on
the cube.

**Base cases.** For the constant `c in {0,1}`, use width one with all
transitions equal to one, initial row `c`, and terminal column `c`; then
`P = C = c` and all multipliers are zero. For the variable `X_j`, use width
one, transition `X_j` at position `j`, all other transitions one, initial
row one, terminal column one; then `P = C = X_j` and all multipliers are
zero.

**Addition.** For `h = u + v`, use the direct sum of the two programs:
concatenate the initial rows, take block-diagonal transitions, and
concatenate the terminal columns. The resulting polynomial is `P_u + P_v`,
and `C_h = C_u + C_v`. Adding the two parent identities gives

```text
C_h + P_h = sum_i (Q_{u,i} + Q_{v,i}) g_i.
```

**Multiplication.** For `h = u v`, first form the tensor program

```text
a = a_u kron a_v,    K_i(X) = M^u_i(X) kron M^v_i(X),
z = z_u kron z_v.
```

Its polynomial is `P_u P_v` by the mixed-product law. Each `K_i(X)` is
quadratic in `X_i`. Let

```text
D_i(X) = K_i(0) + X (K_i(0) + K_i(1))
```

be the unique affine matrix agreeing with `K_i` at `X=0` and `X=1`, and let
`P_h` be the program with transitions `D_i` and the same boundaries. Then
`P_h` is multilinear and agrees with `P_u P_v` on the cube. Write
`Delta A_i = A_i(0) + A_i(1)` and similarly for `B`. Entrywise,

```text
K_i(X) + D_i(X) = (X^2 + X) (Delta A_i kron Delta B_i) = g_i (Delta A_i kron Delta B_i).
```

Telescoping the product of the `K_i` against the product of the `D_i` gives

```text
P_u P_v + P_h = sum_i g_i E_i,
```

where

```text
E_i = a K_1 ... K_{i-1} (Delta A_i kron Delta B_i) D_{i+1} ... D_n z.
```

Adding the parent identities,

```text
C_h + P_h
  = C_u C_v + P_u P_v + (P_u P_v + P_h)
  = (C_u + P_u) C_v + P_u (C_v + P_v) + sum_i g_i E_i
  = sum_i (Q_{u,i} C_v + P_u Q_{v,i} + E_i) g_i.
```

Thus

```text
Q_{h,i} = Q_{u,i} C_v + P_u Q_{v,i} + E_i.        (4.2)
```

**Reduction.** The rank-normalization of a program applies the constant
coordinate changes of Theorem 1. Each intertwining identity holds at `X=0`
and `X=1`; both sides are affine in the layer variable, so the identity holds
as an affine polynomial identity and the polynomial of the program is
unchanged. Reduction contributes zero to (4.1). Source fan-out reuses the
already reduced program for the shared gate; the identity is attached to the
gate, not to the occurrence.

**Theorem 4 (ideal trace).** For every division-free Boolean circuit `C`,
the construction above produces, deterministically and gate by gate,
multilinear layered programs `P_g` and multiplier circuits `Q_{g,i}` such
that (4.1) holds as a formal identity in `R` for every gate `g`. For the
output gate, `P` is the unique multilinear representative of `C` on the cube.
If `C` is infeasible, then `P = 0` and

```text
C = sum_i Q_i g_i,
```

an explicit Boolean-ideal refutation. If `C` is feasible, then `P` is
nonzero and evaluates to one at every feasible assignment.

**Proof.** The base cases, addition, multiplication, and reduction steps are
proved above. Induction over a topological order of the circuit DAG gives
(4.1) for every gate. The polynomial `P` is multilinear because every
transition matrix is affine in one variable. It agrees with `C` on the cube
by construction. Uniqueness of the multilinear representative follows by
induction on the variables: evaluate at `X_n=0` and `X_n=1`; both restrictions
agree with `C`, and their multilinear representatives determine `P`. If `C`
is infeasible, `C` evaluates to zero at every cube point, so `P` does too; a
multilinear polynomial vanishing on the whole cube is the zero polynomial.
Then (4.1) reads `C = sum_i Q_i g_i`.

**Deterministic checker.** The trace is a finite record of
`(gate identifier, operation, parent identifiers)`, the matrices and reduction
bases of each program, and the multiplier circuits with their local rule
references. A checker replays the record from the source circuit and checks:

1. the circuit is well formed and topologically ordered;
2. every program has the declared dimensions and entries in `F_2`;
3. every reduction basis is independent and spans the claimed space, and
   every intertwining identity (2.1) and (2.2) holds entrywise;
4. every multiplier circuit is exactly the canonical circuit produced by the
   local rule (4.2), compared gate by gate by reference;
5. the initial and terminal boundaries and the output pointer are correct.

The checker uses only field bits, references, and constant matrices. It never
takes the equality of two unrelated arithmetic circuits as a premise and never
runs a polynomial identity test. The final relation then follows by the
induction of Theorem 4. For the infeasibility conclusion, the checker also
replays the optimization DAG of Section 5 and verifies that it has no
accepting row; the soundness of that step is Theorem 5.

**Size of the trace.** After reduction every program has width at most `W`.
A tensor product is formed at width at most `W^2`; a direct sum at width at
most `2W`. The defect `E_i` is a product of `n` matrices of width at most
`W^2`, so a direct circuit for one `E_i` has `O(n W^4)` gates; sharing prefix
rows and suffix columns across the `n` indices reduces the constant and, in
the implementation used for the bound, gives `O(n W^4)` gates per product
gate. There are `n` multipliers per gate and `O(s)` gates, so the trace has
`O(s n^2 W^4)` gates and `O(s n^2 W^4 log(s n W + 2))` bits, plus the
`O(s n W^2)` stored matrices. This is polynomial in `s`, `n`, and `W`.

## 5. Exact optimization DAG

The final rank-normal program computes `T_I`. Adding an objective-comparison
gate would change the circuit and could increase the rank, so the objective
is handled directly on the program, not by a new predicate.

**Theorem 5 (graded basis).** Let `(a, M_i(b), z)` be a layered linear
program of width profile `w_i` computing `T_I`, and let `c in Z^n` be an
integer objective. The following deterministic algorithm returns an optimal
feasible assignment or proves infeasibility.

Initialize `S_0 = {(a,0,bottom)}` if `a != 0`, and `S_0 = empty` otherwise.
For `i = 1,...,n`, form all candidates

```text
(p M_i(b), k + c_i b, (index of p in S_{i-1}, b))
```

for `(p,k,pointer) in S_{i-1}` and `b in {0,1}`. Sort the candidates by
`(cost, then a fixed deterministic tie-break)`. Scan in order, retaining a
candidate exactly when its row is linearly independent of the rows already
retained at layer `i`; keep the actual row, its cost, and its pointer. Let
`S_i` be the retained list. At the end, evaluate `p z` for every
`(p,k,pointer) in S_n`. If no row has `p z = 1`, report infeasible. Otherwise
take a row of minimum cost with `p z = 1` and follow its pointers back to
layer zero, obtaining an assignment `x`; output `x` and its cost.

**Invariant.** For every reachable prefix row `p` at layer `i` with cost `k`
(that is, `p = a M_1(u_1) ... M_i(u_i)` and `k = sum_{j<=i} c_j u_j` for some
`u in {0,1}^i`), there are retained rows `p_1,...,p_t in S_i` with costs
`k_1,...,k_t <= k` and coefficients `lambda_j in F_2` such that
`p = sum_j lambda_j p_j`.

**Proof of the invariant.** The base `i=0` is immediate. For the step, write
`p = p' M_{i+1}(b)` with `p'` reachable at layer `i` and cost
`k' = k - c_{i+1} b`. By induction, `p' = sum_j lambda_j p'_j` with retained
`p'_j` of cost `k'_j <= k'`. Then

```text
p = sum_j lambda_j (p'_j M_{i+1}(b)).
```

Each candidate `q_j = p'_j M_{i+1}(b)` has cost `k'_j + c_{i+1} b <= k`. The
greedy scans candidates in nondecreasing cost. When it reaches `q_j`, either
it retains `q_j`, or `q_j` is dependent on previously retained rows, all of
which have cost at most the cost of `q_j`. In either case `q_j` lies in the
span of retained rows of cost at most `k'_j + c_{i+1} b <= k`. A sum of such
expressions lies in the span of retained rows of cost at most `k`. This
proves the invariant; negative objective entries cause no difficulty because
only the order of the costs is used.

**Correctness.** Every retained row is reachable: its pointer chain records
the bits that produced it. If an assignment `x` is feasible with cost `k`,
then its final row `p(x)` is reachable with cost `k` and `p(x) z = 1`. By the
invariant, `p(x)` is a combination of retained rows of cost at most `k`;
evaluating at `z` gives one retained row of cost at most `k` with
`p z = 1`. Hence the minimum over retained accepting rows is at most the
optimum. Conversely, an accepting retained row yields a feasible assignment
of exactly its cost. Therefore the minimum is the optimum. If no retained
row accepts, no feasible assignment exists, again by the invariant.

**Complexity.** Each layer has at most `2 w_{i-1}` candidates. Gaussian
elimination on vectors of length `w_i` costs `O(w_i^3)` field operations; the
sort costs `O(w_i log w_i)` comparisons of integers with `O(L)` bits. The
total is `O(n w^3)` field operations, `O(n w log w)` comparisons, and
`O(n w)` stored rows, where `w = max_i w_i`. On the rank-normal program,
`w = R(T_I) <= W`, so the DAG has polynomial size in `n` and `W`.

**Remark 5.1 (why normalization must precede the objective).** The raw
compositional program for a product of `k` independent factors can have width
`2^k`; running the graded basis on it would retain up to `2^k` rows even when
the rank-normal width is two. The rank-normal form is therefore not an
optimization of the trace only: it is what makes the exact optimization DAG
small. The two strands are not independent.

## 6. The master compiler

**Theorem 6 (certified layered elimination).** There is a deterministic
algorithm `CLE` that, given a BIP instance `I` and a variable order, runs in
bit time polynomial in `L` and `W`, where

```text
W = max(1, max over gates g and cuts i of rho_i(f_g)),
```

and outputs one of the following.

1. A feasible assignment `x` with `c^T x = min{c^T y : y in F(I)}`, together
   with the rank-normal program, the Boolean-ideal trace (4.1), and the
   graded-basis records that certify optimality.
2. A Boolean-ideal refutation `C = sum_i Q_i g_i` of the feasibility
   predicate, together with the rank-normal program and the empty-cost-DAG
   record.

The algorithm is total and correct for every BIP instance. The width
parameter satisfies `W <= 2^{floor(n/2)}`.

**Construction.** Build the canonical circuit `C` for `T_I` as follows. For
row `j`, put

```text
K_j = sum_{i : a_{ji}<0} |a_{ji}|,
M_j = sum_i |a_{ji}|,
T_j = b_j + K_j.
```

Then `sum_i a_{ji} x_i <= b_j` is equivalent to

```text
sum_{i : a_{ji}>=0} a_{ji} x_i
  + sum_{i : a_{ji}<0} |a_{ji}| (1 - x_i) <= T_j.
```

The left side is a sum of nonnegative integers bounded by `M_j`; its bit
length is `O(B + log n)`. Compute it with a balanced binary adder tree, compare
it with the nonnegative threshold `T_j` by a subtractor, and AND the `m` row
indicators. If `T_j < 0`, the row is the constant zero; if `T_j >= M_j`, it is
the constant one. Constants and empty rows are handled directly. Every
coefficient is a fixed bit of the input, so the circuit has

```text
s = O(m n (B + log n + 1))
```

gates, which is polynomial in `L`. The circuit uses the same input wire in
every coefficient position; fan-out is free in the circuit model and is
handled by gate sharing in the compiler.

Process the gates in topological order. For each gate, form the direct sum
for addition or the tensor product for multiplication from the already
rank-normal child programs, then apply the two passes of Theorem 1. The
temporary width is at most `max(2W, W^2, 1)`; the reduction brings it to at
most `W`. Build the ideal multipliers by the local rules of Theorem 4. Build
the optimization DAG of Theorem 5 on the final rank-normal program. The
final program is the unique multilinear representative of `C`; the DAG
decides whether it has an accepting row and recovers the minimum-cost one.

**Correctness.** The canonical circuit computes `T_I` exactly: the shifted
sum is nonnegative, the comparison is exact, and the AND is the conjunction
of the row predicates. By Theorem 4, the final program is the multilinear
representative of `T_I` and the trace is a formal Boolean-ideal identity. By
Theorem 5, the graded basis returns the exact optimum or proves
infeasibility. The two output cases are exhaustive and mutually exclusive.
The trace and the DAG records are deterministic functions of the input; no
randomness and no oracle is used.

**Bit complexity.** The canonical circuit has `s = poly(L)` gates. For each
gate, the reduction uses `O(n W_t^3)` field operations with
`W_t <= max(2W, W^2)`, so `O(n W^6)` field operations; the matrices and bases
occupy `O(n W^2)` bits after reduction and `O(n W^4)` bits temporarily. The
ideal trace adds `O(s n^2 W^4)` gates. The optimization DAG uses
`O(n W^3)` field operations and `O(n W)` cost-labeled rows with `O(L)`-bit
costs. Charging address arithmetic of `O(log(s n W + 2))` bits per access,
the total is

```text
O(s n^2 (W+1)^6 (L + log(s n W + 2)))
```

bit operations, which is `poly(L, W)`; a conservative coarse form is
`C (L + s + n + W)^10` for an absolute constant `C`. Since
`rho_i(f) <= min(2^i, 2^{n-i}) <= 2^{floor(n/2)}`, the width satisfies
`W <= 2^{floor(n/2)}`. The bound is therefore polynomial for fixed `n`, for
`n = O(log L)`, and on every class in Section 3 with a polynomial frontier.
It is exponential in the worst case; Section 8 proves that this is not an
artifact of the analysis.

**What is not claimed.** The theorem does not give a polynomial bound in `L`
for unrestricted BIP. It does not claim that `W` is computable in polynomial
time from the input; the compiler computes the programs themselves and the
bound uses the resulting widths. It does not replace the trusted evaluator or
provide a registered candidate; the finite checks in Section 10 exercise the
mathematics, not a production solver.

## 7. Order sensitivity: a family where the exponential is removable

The width parameter depends on the variable order, and the dependence is
real. The following family shows both directions: one order has exponential
width, another has constant width.

**Theorem 7 (duplicated powers).** For `k >= 1`, let `I_k` have `2k`
variables `x_1,...,x_k,y_1,...,y_k`, weights `w(x_i) = w(y_i) = 2^{i-1}`,
target `t = 2^k - 1`, and the single equality

```text
sum_i 2^{i-1} (x_i + y_i) = t,
```

encoded as two opposing inequalities. Then:

1. `F(I_k) = {x : x_i + y_i = 1 for all i}`, and the feasibility predicate is
   `f_k = prod_i (x_i + y_i)` over `F_2`.
2. In the separated order `x_1,...,x_k,y_1,...,y_k`, the cut after the first
   `k` variables has `rho_k(f_k) = 2^k`; the cut matrix is a permutation
   matrix.
3. In the matched order `x_1,y_1,x_2,y_2,...,x_k,y_k`, `rho_i(f_k) <= 2` for
   every cut, and the rank-normal width is at most two.
4. For every fixed variable order `pi` of the `2k` positions, there is a
   relabelling of `I_k` (the same multiset of weights placed so that `pi`
   reads the separated sequence) under which the width at the middle cut is
   `2^k`. Hence no single fixed order is uniformly good for the family; the
   matched order must be chosen from the instance. Pairing equal weights is
   computable in polynomial time.

**Proof.** (1) Write `c_i in {0,1,2}` for the number of selected copies of
weight `2^{i-1}`. The sum is `sum_i c_i 2^{i-1}`. The target is odd, so
`c_0 = 1`. Subtract one and divide by two; induction on `k` gives `c_i = 1`
for every `i`. Conversely, one copy of each weight sums to `t`. This proves
the characterization.
(2) At the middle cut, the prefix sum is `p = sum_i 2^{i-1} x_i` and the
suffix sum is `q = sum_i 2^{i-1} y_i`. The predicate is `1[p+q=t]`, and the
map `p -> t-p` is a bijection on `{0,...,2^k-1}`. The cut matrix is the
permutation matrix of this bijection, of rank `2^k`.
(3) At a cut after `j` full pairs, the predicate factors as
`f_L(x_1,y_1,...,x_j,y_j) f_R(x_{j+1},y_{j+1},...)`, so the cut matrix is the
outer product of the two indicator vectors and has rank at most one. At a cut
inside pair `j`, the prefix contains `x_j` but not `y_j`; the predicate is
`(x_j + y_j)` times a product of the other pairs, so the suffix function is
one of at most two nonzero forms, `y_j f_R` or `(1+y_j) f_R`; the cut matrix
has rank at most two. The boundary cuts have rank at most one.
(4) A fixed order is a permutation `pi` of the positions. Assign to position
`pi(j)` the `j`-th weight of the separated sequence
`(1,2,4,...,2^{k-1},1,2,4,...,2^{k-1})`. The resulting instance is a
relabelling of `I_k`, so it is in the family. Reading in the order `pi`
reproduces the separated sequence, so the middle cut has rank `2^k` by part
(2). The matched order is obtained by sorting the weights and pairing equal
ones, which is polynomial in the input length.

**Remark 7.1.** The separated order's ranks actually grow as `2^i` up to the
middle cut and decrease symmetrically afterwards; the permutation-matrix
minor at the middle is the clean statement. The matched order's rank is at
most two at every cut. This is a concrete case where the exponential state
space of the raw sum enumeration is not a property of the instance but of the
ordered representation. The cost DAG on the matched rank-normal program has
`O(k)` rows, while the raw partial-sum enumeration has `2^k` states. With the
matched order, the canonical circuit has `O(k^2)` gates and width two, so
Theorem 6 gives a bit cost polynomial in `k`; with the separated order the
same compiler pays `2^k` at the middle cut. The order is chosen from the
instance by pairing equal weights, which is polynomial.

## 8. Unconditional width barrier for the mechanism

The previous section shows that order choice can remove the exponential on
some families. The next theorem shows that it cannot do so in general, even
for instances that are easy to decide. This is the central negative result of
the Stage 4 synthesis.

**Instance family `J_k`.** Let `k >= 24` and let

```text
B = 2^{ceil(log2(k+1))},       so k < B <= 2k+2.
```

There are `n = k^2` Boolean variables `x_{ij}`, `0 <= i,j < k`. Define

```text
a_{ij} = B^i + B^{k+j},        t = sum_{u=0}^{2k-1} B^u.
```

The instance `J_k` is the single equality `a . x = t`, encoded as the two
inequalities `a . x <= t` and `-a . x <= -t`, with zero objective. The dense
binary input length is `L = Theta(k^3 log k)`, since there are `k^2`
coefficients of `O(k log k)` bits and two rows.

**Lemma 8.1 (no carries).** For every `x in {0,1}^{k^2}`,

```text
a . x = t   iff   sum_j x_{ij} = 1 for all i  and  sum_i x_{ij} = 1 for all j.
```

That is, the feasible set is exactly the set of permutation matrices.

**Proof.** Write `r_i = sum_j x_{ij}` and `c_j = sum_i x_{ij}`. Then

```text
a . x = sum_i r_i B^i + sum_j c_j B^{k+j},
```

and `0 <= r_i, c_j <= k < B`. The base-`B` representation of `t` has digit one
in each of the `2k` positions. By uniqueness of the base-`B` expansion, the
equality holds exactly when every digit is one, that is, `r_i = c_j = 1` for
all `i,j`.

**Lemma 8.2 (mixed 2x2 blocks).** For every partition of the `k^2` cells into
two sets `P` and `Q` with `|P|,|Q| >= k^2/3`, there exist

```text
r = floor(k/16)
```

pairwise row- and column-disjoint `2 x 2` submatrices, each containing at
least one cell of `P` and at least one cell of `Q`.

**Proof.** Color each cell by its side. Build the blocks greedily. Suppose
`j < r` blocks have been chosen. They remove at most `4k j <= 4k r <= k^2/4`
cells, so at least `k^2/3 - k^2/4 = k^2/12 > 0` cells of each color remain;
at least `k - 2j >= k - k/8 > 2` rows and the same number of columns remain.
Choose a remaining cell `a` of `P` and a remaining cell `b` of `Q`. If they
differ in both coordinates, the `2 x 2` submatrix on their rows and columns
contains both. If they share a row, choose any other remaining row; the
`2 x 2` submatrix on the two rows and the two columns contains both cells.
The shared-column case is symmetric. The chosen block meets both colors by
construction and is row- and column-disjoint from the earlier ones. Delete
its rows and columns and repeat. The counting bound guarantees that the
process continues for `r` steps. The choices are deterministic under a fixed
lexicographic order.

**Lemma 8.3 (identity minor).** Let `P,Q` be a partition as in Lemma 8.2 and
let `H` be the cut matrix of the permutation-predicate at that cut, with rows
indexed by `P`-assignments and columns by `Q`-assignments. Then `H` has an
identity submatrix of order `2^r`; in particular `rank H >= 2^r`.

**Proof.** Apply Lemma 8.2 and let the selected blocks be
`(R_1,C_1),...,(R_r,C_r)`, each a pair of rows and a pair of columns. In each
block there are exactly two perfect matchings, the diagonal and the
anti-diagonal; they differ on all four cells. Pair the remaining rows with
the remaining columns by any fixed bijection, and set those outside cells to
one. For an orientation vector `alpha in {0,1}^r`, define the `P`-assignment
that selects, in block `s`, the cells of the `alpha_s` matching that lie in
`P`, and selects the outside cells that lie in `P`. Define the
`Q`-assignment analogously from `beta`. Because each block meets both `P` and
`Q`, and the two matchings differ on every cell of the block, distinct
`alpha` give distinct `P`-assignments, and distinct `beta` give distinct
`Q`-assignments. The combined assignment is a permutation matrix exactly when
`alpha = beta`: the outside cells form a fixed perfect matching on the
remaining rows and columns, and each block's rows and columns are matched
inside the block, so a disagreement in a block leaves a local pattern that is
not a perfect matching, with no outside cell incident to the block's rows or
columns able to repair it. Therefore the submatrix indexed by `alpha,beta` is
the identity matrix.

**Theorem 8.4 (every order has an exponential cut).** For every order of the
`k^2` variables of `J_k`, some cut has cut rank at least `2^{floor(k/16)}`.
Consequently every layered linear program computing the feasibility predicate
of `J_k` in that order has width at least `2^{floor(k/16)}`.

**Proof.** In any order, the cut after `ceil(k^2/3)` variables has both sides
of size at least `k^2/3`. Lemma 8.3 gives a cut matrix of rank at least
`2^{floor(k/16)}` at that cut. The lower bound of Theorem 1 applies to every
layered program in that order.

**Corollary 8.5 (the mechanism is not polynomial).** For the family `J_k`,
the width parameter of Theorem 6 satisfies

```text
W >= 2^{floor(k/16)} = 2^{Omega((L/log L)^{1/3})}
```

for every variable order. Hence the CLE compiler's bit cost is

```text
2^{Omega((L/log L)^{1/3})}
```

on a polynomial-size BIP family. The explicit bound `poly(L,W)` of Theorem 6
cannot be improved to `poly(L)` inside the mechanism, and the exponential
parameter cannot be eliminated by choosing a different order or a different
division-free circuit over the same variables. Because the bound is on the
final gate's function, it applies to whatever order is used for that gate;
choosing different orders for other gates does not evade it. The lower bound
is unconditional: it uses no complexity assumption.

**Proof.** The final gate of any canonical circuit for `J_k` is the
permutation predicate. By Theorem 8.4, its cut rank is at least
`2^{floor(k/16)}` in every order. The final gate is included in the maximum
defining `W`, so `W` is at least that large. The compiler's rank-normal
program for the final gate has width equal to the cut rank (Theorem 1), and
the compiler must store or process that program, so its bit cost is at least
the width. The substitution `k = Theta((L/log L)^{1/3})` follows from
`L = Theta(k^3 log k)`.

**Remark 8.6 (what the barrier does not say).** The barrier is a lower bound
on layered linear programs over the `k^2` original variables, which is the
representation class of the CLE mechanism. It does **not** say that `J_k` is
hard: the identity permutation is feasible and the predicate is a row and
column count, so the instance is easy. It does not rule out a polynomial-time BIP
algorithm that uses a different representation, a Tseitin extension with
auxiliary variables, or a proof system outside the layered-linear class. It
does not prove `P != NP`. It does prove that the Stage 4 mechanism, as a
no-auxiliary layered-linear compiler, cannot be the desired polynomial-time
algorithm, and that its width parameter is a genuine obstruction rather than
a loose analysis.

**Remark 8.7 (the auxiliary-variable escape).** If one adds carry or slack
variables, the feasible set becomes a predicate on a larger variable set.
The cut-rank lower bound of Theorem 8.4 applies to the original variables
only; a cut of the enlarged order can put almost all carry variables on one
side and induce an unbalanced or low-rank item partition. The duplicated
powers family in Section 7 is an example where a matched order with no
auxiliaries already achieves width two, and the carry-chain construction is
an example where auxiliary state makes a digit-separated instance tractable.
Whether every BIP admits a polynomial-size auxiliary extension with a
polynomial-width order is open. This is the precise remaining structural
question; it is not resolved here.

## 9. What is established and what remains open

**Proved.**

1. The exact width characterization of Theorem 1: minimal width at cut `i`
   equals `rho_i(f)`, with a constructive two-pass reduction.
2. The composition rules of Theorem 2 and the frontier-state bound of
   Theorem 3.
3. The polynomial-width corollaries for bounded pathwidth, bounded treewidth
   (with the `n^{O(tw)}` linearization), polynomial carry chains, fixed column
   types, and block-separable instances.
4. The Boolean-ideal trace of Theorem 4, its deterministic local checker, and
   its size bound.
5. The exact optimization DAG of Theorem 5 and its invariant.
6. The master compiler of Theorem 6: total, deterministic, universally
   correct, with bit cost `poly(L,W)` and `W <= 2^{floor(n/2)}`.
7. The order-sensitivity theorem for duplicated powers, Theorem 7.
8. The unconditional width barrier for the permutation-matrix family,
   Theorem 8.4, and the mechanism limit, Corollary 8.5.

**Not established.**

1. A polynomial bound on `W` for all BIP instances, or an algorithm that
   selects a polynomial-width order/circuit for every instance. Corollary 8.5
   shows this is impossible within the no-auxiliary layered-linear mechanism.
2. A polynomial-time unrestricted BIP algorithm. In particular, no `P = NP`
   proof is obtained; the barrier is representation-specific and the hard
   family is easy.
3. A lower bound against algorithms that use auxiliary variables, Tseitin
   projections, or other proof systems. The barrier does not apply to them.
4. A polynomial-size auxiliary extension with a polynomial-width order for
   every BIP. This is the natural next target; it is not known whether it
   exists.
5. A deterministic polynomial-time multiplier construction for a Tseitin
   extension that preserves the projection to the original variables, and a
   verifier for the projection step. The trace of Theorem 4 constructs the
   multilinear representative of the original circuit; the extension and
   projection case is open.
6. A practical implementation and evaluator registration. The session
   verifier checks the mathematics on small instances; it is not a candidate
   solver.

**Relation to the earlier constructions.** The sequential and simultaneous
Boolean-ideal compilers produced the multilinear representative with explicit
bounds `O(6^n (s+1))` and `O((s+1) 2^n)`. The rank-normal form is the
compressed version: it constructs the same representative through matrices of
width `rho_i`, so its trace has size polynomial in `s`, `n`, and `W` instead
of `2^n`. When `W = 2^{n/2}` the bound is still exponential, but smaller than
the dense normal form; when `W` is polynomial (treewidth, carry chains, fixed
types), it is polynomial. The carry-chain composition's product
`prod_j (kappa_j+1)` is replaced by the maximum frontier in Corollary 3.2.
The direct-coefficient transfer circuit of the earlier session is one possible
source circuit; the compiler accepts it because the trace construction is
gate-generic. The barrier shows that no source circuit over the original
variables can remove the rank parameter.

## 10. Provenance, literature, and finite checks

**Provenance.** The compression note of session
`20261129T203602Z-stage4-constructive-synthesis` (`notes/compression.md`)
introduced the cut-rank compiler, the forward/backward reduction, the tensor
defect identity, and the graded cost basis. Its `notes/barrier.md` proved the
permutation-matrix identity-minor barrier. This note closes the synthesis by
(1) proving the exact width characterization in the form used here, (2)
joining the reduction to the Boolean-ideal trace and the optimization DAG in
one master theorem, (3) proving the composition and frontier calculus that
recovers the restricted classes, (4) proving the order-sensitivity theorem
for duplicated powers, and (5) deriving the mechanism limit from the barrier.
The earlier sessions `20261129T164431Z-simultaneous-boolean-elimination`,
`20261129T160446Z-constructive-f2-ideal-multipliers`,
`20261129T160902Z-compositional-block-certificates`,
`20261129T174939Z-direct-coefficient-ideal-certificates`, and
`20261129T184644Z-unified-baseline-review` supply the ideal-trace, carry-chain,
and audit foundations cited above.

**Literature.** The forward/backward basis reduction is the linear-algebra
core of weighted automata over a field; see Stefan Kiefer, *Notes on weighted
automata over a field*, arXiv:2009.01217. The permutation-matrix predicate is
a standard hard function for ordered binary decision diagrams; see Ingo
Wegener, *Branching Programs and Binary Decision Diagrams*, SIAM 2000,
chapter 4. The ideal-proof framing is Grochow and Pitassi, *Circuit
Complexity, Proof Complexity, and Polynomial Identity Testing: The Ideal
Proof System*, JACM 65(6), 2018. The carry-chain theorem and its recursive
carry bounds are from session `20261129T160902Z`. The lower bound does not
rely on Pudlak's sequential CG lower bound or on any unproved complexity
assumption.

**Finite checks.** `verify_stage4.py` in this session directory checks, with
fixed seeds and exhaustive small scans:

1. the exact width characterization on random layered programs for
   `n <= 5` (forward and backward programs compute the same function, the
   width profile equals the cut ranks, and the intertwining identities hold);
2. the duplicated-powers ranks for `k <= 5`: separated middle rank `2^k`,
   matched maximum at most two, and the equality characterization;
3. the composition rules on random disjoint-support functions;
4. the graded cost DAG against brute force for random programs and random
   signed costs;
5. the permutation-matrix barrier's no-carry characterization for `k=3,4`,
   the mixed-block greedy for `k` up to 64, and the `2^r x 2^r` identity minor
   for structured and random balanced partitions;
6. the tensor defect identity and the local multiplier rule on small random
   polynomial programs.

The checks validate the code paths and the constructions on finite inputs.
They are not proofs of the universal statements; the proofs are in Sections
2 through 8. The run produced the following counts, all passing: width
profiles 150, duplicated powers 5, composition 60, selector 80, cost DAG 180,
barrier 17, tensor defect 24. The project suites also passed: 202 tests with
4 skipped because SciPy is unavailable, 13 top-level tests, and the
algebraic verifier's 105,840 exhaustive tiny signed cases plus 300 equality
and 300 inequality randomized cases. Exact commands and outputs are in the
session report.

## Appendix A. Notation index

```text
F_2                     field with two elements
H_i(f)                  cut matrix at cut i
rho_i(f)                rank of H_i(f)
R(f)                    max_i rho_i(f)
W                       max over gates and cuts of rho_i(f_g)
g_i                     X_i^2 + X_i
I                       Boolean ideal <g_1,...,g_n>
C                       source Boolean circuit
P_g                     multilinear program for gate g
Q_{g,i}                 ideal multipliers for gate g
E_i                     tensor defect coefficient at layer i
```

## Appendix B. Proof dependency map

```text
Theorem 1  lower bound: factorization of H_i
           upper bound: forward reachability basis, backward suffix basis
Theorem 2  suffix-function spans; Kronecker rank
Theorem 3  distinct rows
Theorem 4  gate induction; tensor defect telescope; reduction preserves P
Theorem 5  graded greedy invariant; pointer reconstruction
Theorem 6  canonical circuit; Theorems 1, 4, 5; operation counts
Theorem 7  base-2 digit uniqueness; product factorization; fixed-order relabel
Theorem 8  no-carry digits; mixed 2x2 lemma; identity minor; every order
```
