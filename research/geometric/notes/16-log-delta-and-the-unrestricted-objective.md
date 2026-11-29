# Log-determinant dependence and the unrestricted BIP objective

This note returns the research program to unrestricted binary integer
programming. It audits the proposed replacement of dependence on $\Delta$
by dependence on $\log\Delta$, corrects the earlier Chvátal–Gomory rank
barrier, and records what the determinant, LP, proximity, and generating-
function routes currently establish. No proof of $P=NP$ is claimed.

## 1. A uniform $\mathrm{poly}(L,\log\Delta)$ solver is exactly the target

Let an instance of BIP have encoding length $L$, matrix $A\in\mathbb Z^{m\times
n}$, integer right-hand side and objective, and binary variables. Put
$\widehat\Delta(A)=\max\{1,\Delta(A)\}$, where $\Delta(A)$ is the largest
absolute square subdeterminant.

**Theorem 16.1 (log-determinant equivalence).** A deterministic algorithm
that solves every BIP exactly in time polynomial in $L$ and
$\log\widehat\Delta(A)$ exists if and only if $P=NP$.

**Proof.** Under the standard explicit encoding of BIP, $m,n\leq L$.
Therefore $\log\widehat\Delta(A)$ is polynomially bounded by $L$. If
$C=\max\{1,\max_{ij}|A_{ij}|\}$, every order-$r$ minor satisfies, by
Hadamard's inequality,

```text
|det B| <= (sqrt(r) C)^r,
log_2(1 + Delta(A)) <= O(r log r + r log C) = O(L^2),
```

since $r\le\min(m,n)\le L$ and $\log C\le L$. Hence a uniform
$\mathrm{poly}(L,\log\widehat\Delta)$ BIP algorithm is an ordinary
polynomial-time BIP algorithm.

For the reverse implication from such an algorithm to $P=NP$, reduce
positive-integer SUBSET-SUM with weights $a_1,\ldots,a_n$ and target $t$ to

```text
A = [ a_1  a_2  ...  a_n ]       b = [ t ],
    [ -a_1 -a_2 ... -a_n ]           [ -t ],
minimize 0^T x,       x in {0,1}^n.
```

The two inequalities impose $\sum_i a_ix_i=t$. Every nonzero square minor
of $A$ has order one: every order-two determinant vanishes because the rows
are negatives. Therefore

```text
Delta(A) = max_i a_i.
```

The reduction has polynomial encoding length, and $\log\Delta(A)$ is at most
the largest weight bit length. Exact BIP feasibility would decide
SUBSET-SUM, so the proposed algorithm implies $P=NP$.

Conversely, if $P=NP$, BIP feasibility with an additional objective bound
$c^Tx\le K$ is a polynomially verifiable decision problem and hence is
polynomial-time decidable. The objective lies between
$-n\|c\|_\infty$ and $n\|c\|_\infty$, so binary search finds its optimum
with polynomially many decision calls. Fixing variables one at a time and
repeating the decision query recovers an optimal binary vector in polynomial
time. Thus $P=NP$ gives an exact polynomial-time BIP optimizer. $\square$

This pins down the scale question: a polynomial dependence on $\Delta$ is
pseudo-polynomial on the two-row subset-sum instance; a uniform polynomial
dependence on $\log\Delta$ is already the full $P=NP$ problem. The subset-sum
matrix has rank one (its two rows are negatives) and has no nonzero order-two
minor, so the obstruction is present even when all higher-order determinant
interactions vanish. Large
one-by-one minors alone carry the binary-encoded numerical hardness.

## 2. Correction: CG rank is polynomial, but full closure optimization is hard

The previous round-2 register claimed that 0/1 polytopes can have
exponential Chvátal–Gomory rank. That claim is false. Chvátal, Cook, and
Hartmann established lower bounds for several natural relaxations; Rothvoß
and Sanità later proved an $\Omega(n^2)$ lower bound for a family in the
$0/1$ cube. They did not prove an exponential lower bound. In fact, all
polytopes $P\subseteq[0,1]^n$ have CG rank $O(n^2\log n)$ by Eisenbrand and
Schulz, and a 2026 result of Del Pia improves the upper bound to
$12.22n^2+n\log_2 n+2n+4$. Together with the quadratic lower bound, the
maximum rank in the cube is $\Theta(n^2)$.

So the *idealized full closure* reaches the integer hull after polynomially
many rounds for every BIP LP relaxation. This is a rank theorem, not a
polynomial-time algorithm. A round intersects the current relaxation with
all Chvátal–Gomory cuts, and it gives no polynomial-time separation or
optimization routine for that closure. Cornuéjols, Lee, and Li prove that
optimizing over the first CG closure is NP-hard even when the input
polytope lies in $[0,1]^n$ (also for a rational simplex). Thus replacing an
exponential rank argument by the polynomial rank theorem does not produce a
polynomial solver; the cost of constructing or optimizing over the closure
is already hard at rank one.

Del Pia also proves an objective-specific rank bound: for
$c\in\mathbb Z^n$, the inequality

```text
c^T x <= max{c^T y : y in P intersect Z^n}
```

is valid after at most
$12.22n^2+2n+2\log_2\|c\|_\infty+4$ full-closure rounds, when
$P\subseteq[0,1]^n$ contains an integer point. The logarithmic dependence on
the objective norm is promising at the level of *depth*. The proof measures
progress relative to integer support values
$h_P(v)=\max_{y\in P\cap\mathbb Z^n}v^Ty$ along a multiscale chain of
rounded normals. Turning this rank argument into an algorithm requires a
way to generate enough valid cuts without already solving hard support or
separation problems. Unless $P=NP$, the known first-closure hardness rules
out treating a generic exact closure-optimization oracle as a polynomial-time
subroutine for this step.

The old C7 status is therefore withdrawn and replaced by:

> **C7 corrected.** Polynomial CG rank is sufficient for every binary
> relaxation (indeed $\Theta(n^2)$ is the worst-case rank in the cube), but
> polynomial-time construction or optimization over the full closures does
> not follow. Generic first-closure optimization is NP-hard.

This is a material change to the interpretation of round 2. The bounded
multiplier implementation remains a sound, incomplete certificate
procedure. Its unresolved cases do not demonstrate a rank lower bound.
Likewise, a tableau Gomory sequence can use more cuts than the number of
full-closure rounds: rank counts simultaneous access to every cut in a
round, not the length of a particular cut-generation path.

Note 17 sharpens this distinction with Pudlák's unconditional lower bound:
the clique--coloring BIP family has exponentially long sequential
Gomory--Chvátal refutations even though its 0/1 relaxation has polynomial
CG rank. This rules out a polynomially bounded pure-CG proof trace on that
family; it is not a lower bound on algorithms that use a different proof
system or emit no CG proof.

## 3. What the existing numeric and continuous methods do buy

### Exact LP arithmetic

An exact rational simplex basis has entries whose numerator and denominator
bit lengths are bounded by determinants of submatrices of $(A,b)$. Thus
arithmetic per pivot is polynomial in the input bit length and in
$\log\widehat\Delta$. The existing exact-simplex analysis is right about
bit growth. Its worst-case number of pivots is bounded by the number of
bases, which can be exponential in dimension. The missing improvement is
combinatorial search, not representing a determinant-sized integer. The
current exact-simplex implementation additionally stops with an explicit
error after 20,000 pivots in either phase; the basis-count bound describes
the uncapped mathematical method.

The tableau Gomory implementation has a useful additional invariant. For
an integral current system $A x\leq b$ with $x\geq0$ integral, substituting
the integral slacks into a fractional tableau cut yields
\[
  \lfloor v^T A\rfloor x\leq\lfloor v^T b\rfloor,
  \qquad v\in[0,1)^m.
\]
So every stored cut is integral, and every later slack remains integral at
integer points. If the current maximum row magnitude is $C$ and there are
$m$ rows, the next row has magnitude at most $mC+1$. After $T$ cuts the
coefficient bit length is $O(B_0+T\log(m+T+1))$, where $B_0$ is the input
coefficient bit length. Consequently coefficient growth does not rule out
a polynomial-length sequence of these cuts. This only controls bit growth;
it gives neither a polynomial bound on the number of selected cuts nor a
polynomial pivot bound for the implemented simplex routine. The derivation
is recorded in Theorem 5b of [the round-2 theorem note](../../combinatorial/notes/04-theorems-round-2.md).

### Proximity enumeration

The Cook–Gerards–Schrijver–Tardos theorem bounds the distance from an LP
optimum to some integer optimum by $n\Delta$; later work improves the
constant but retains linear dependence on $\Delta$. Enumerating the
resulting integer box costs roughly $(O(n\Delta))^n$, which is exponential
in the coefficient bit length on the two-row subset-sum embedding. The
bound is valid but does not yield a log-$\Delta$ algorithm.

### Residues and generating functions

For SUBSET-SUM, the coefficient of $z^t$ in
$F(z)=\prod_i(1+z^{a_i})$ is the exact number of witnesses. A dense
coefficient array has length $1+\sum_i a_i$, which is pseudo-polynomial.
Evaluating modulo a period can alias sums that differ by that period; to
avoid wraparound uniformly, a period greater than the total weight is
sufficient; smaller periods require instance-specific alias checks and can
fail on adversarial instances. Encoding the whole polynomial by evaluating
at an integer base also fails: $F(2)$ can have $\Theta(\sum_i a_i)$ bits.
The earlier DFT audit in [note 07](../../combinatorial/notes/07-audit-o1.md) additionally shows that
a count modulo $p$ is not a YES certificate for equality when other sums
can be congruent to $t$.
These are precise failures of dense, modular, and positional encodings, not
a proof against every algebraic method.

### Combinatorial augmentation

Graver and circuit augmentation are powerful when the matrix structure
bounds the relevant directions or supplies an efficient best-augmentation
oracle. The private-witness and two-sparse triangle results are examples of
that structural regime. For unrestricted BIP, any claimed polynomial
best-augmentation oracle that suffices to solve every instance would itself
solve the two-row SUBSET-SUM family. No general bound depending only
polynomially on $L$ and $\log\Delta$ has been established here.

## 4. Consequence for the triangle-deletion program

The triangle results are useful structural evidence, but they remain
restricted: bounded-$\Delta$ algorithms exploit private witnesses, sparse
rows, balanced blocks, or low-dimensional interfaces. The two-row
SUBSET-SUM matrix has arbitrary binary coefficients and $\Delta=\max_i a_i$;
it is already a BIP instance before any triangle structure is imposed.
Thus no fixed-$\Delta$ result advances the unrestricted target unless it is
paired with a new reduction or algorithm handling arbitrary numerical
magnitudes.

The primary open task is now sharply stated: construct a deterministic,
polynomial-bit algorithm that decides the two-row equality family (and
therefore SUBSET-SUM), then lift it to arbitrary BIP, or find a direct route
for all BIP instances. For proposed algebraic, combinatorial, or continuous
methods, the independent audit checkpoint is whether every modulus, cut
oracle, proximity search, augmentation oracle, and output has polynomial
bit complexity on the displayed two-row embedding. Nothing in the current
record proves $P=NP$.

## References

* Karp, [Reducibility among combinatorial problems](https://doi.org/10.1007/978-1-4684-2001-2_9) (1972).
* Del Pia, [A quadratic upper bound on the Chvátal rank of polytopes in the
  0/1-cube](https://arxiv.org/abs/2609.32210) (2026).
* Eisenbrand and Schulz, [Bounds on the Chvátal rank of polytopes in the
  0/1-cube](https://doi.org/10.1007/s00493-003-0020-5) (2003).
* Chvátal, Cook, and Hartmann, [On cutting-plane proofs in combinatorial
  optimization](https://doi.org/10.1016/0024-3795(89)90476-X) (1989).
* Rothvoß and Sanità, [0/1 Polytopes with Quadratic Chvátal Rank](https://arxiv.org/abs/1204.4753).
* Cornuéjols, Lee, and Li, [On the Rational Polytopes with Chvátal Rank 1](https://www.andrew.cmu.edu/user/gc0v/webpub/OnChvatalRank1Polyhedra_112916.pdf) (2016).
* Celaya, Kuhlmann, Paat, and Weismantel, [Improving the Cook et al. Proximity Bound Given Integral Valued Constraints](https://arxiv.org/abs/2111.01782) (2021).
* Cook, Gerards, Schrijver, and Tardos, [Sensitivity theorems in integer programming](https://doi.org/10.1007/BF02592083) (1986).
