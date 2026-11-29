# Pudlák's lower bound: the boundary of sequential CG methods

This note records the precise proof-complexity boundary for the tableau
Gomory method and separates it from the unrestricted BIP objective. It is
written as a self-contained result for later integration into `np2p`. It
does not claim a proof of $P=NP$ or of $P\ne NP$.

## 1. Pudlák's theorem and its hard family

Pudlák's 1997 result proves an exponential lower bound on cutting-plane
proof length using feasible interpolation. Here the lower-bound system is
the sequential Gomory--Chvátal (G-C, or pure CG) proof system: each line is
an inequality derived from earlier lines by nonnegative combination and
integer rounding. Length counts derived inequalities. The bound is not a
restriction on coefficient magnitudes: Pudlák's interpolation uses
monotone real circuits with arbitrary nondecreasing real functions as
gates, and applies without a coefficient-size bound.

The standard hard family is the clique--coloring system. Let the graph have
$N$ vertices, let $k=\lfloor N^{2/3}\rfloor$ (rounding the parameter in the
usual way), and use binary variables:

* $z_{ij}$ says whether $ij$ is an edge of a common graph;
* $x_i$ selects vertices for a clique witness;
* $y_{is}$ assigns vertex $i$ to one of $k-1$ colors.

The constraints, together with $0\leq x,y,z\leq1$, are
\[
\begin{aligned}
  &\sum_i x_i\geq k,\\
  &x_i+x_j\leq1+z_{ij} &&(i<j),\\
  &\sum_{s=1}^{k-1}y_{is}=1 &&(i=1,\ldots,N),\\
  &y_{is}+y_{js}\leq2-z_{ij} &&(i<j,\ s=1,\ldots,k-1).
\end{aligned}
\]
An integer solution would exhibit a graph with both a $k$-clique and a
$(k-1)$-coloring, which is impossible. The system has polynomial encoding
length (at most $O(N^3)$ rows/variables and coefficients of $O(\log N)$
bits).

Pudlák's interpolation converts a G-C refutation with $T$ derived lines
into a monotone real separator for graphs with a $k$-clique versus
$(k-1)$-colorable graphs, using $O(TN^4)$ monotone operations in the
standard analysis. The monotone real circuit lower bound is
$2^{\Omega((N/\log N)^{1/3})}$. Consequently
\[
  T\geq 2^{\Omega((N/\log N)^{1/3})}/\operatorname{poly}(N),
\]
which is superpolynomial in the $O(N^3\log N)$-scale encoding length. This is an
unconditional lower bound for one polynomial-size family of infeasible
binary integer systems. See Pudlák's [paper](https://doi.org/10.2307/2275583)
and the detailed theorem, interpolation bound, and inequality encoding in
Dash's [analysis](https://pubsonline.informs.org/doi/10.1287/moor.1050.0151).

## 2. Applicability to `GomoryCutSolver`

The implication is direct for this candidate. Theorem 5b in
[the round-2 theorem note](../../combinatorial/notes/04-theorems-round-2.md) proves that after
substituting integral row slacks, each tableau fractional cut stored by
the implementation has the form
\[
  \lfloor v^T A\rfloor x\leq\lfloor v^T b\rfloor,
  \qquad v\in[0,1)^m.
\]
It is an integer Gomory--Chvátal cut of the current integer system. The
original rows and all previously added rows are integral, so this remains
true at every iteration.

On the clique--color family the objective can be zero. If a sequential
Gomory/CG procedure returns infeasible by making its current LP relaxation
infeasible, its cut trace plus a rational Farkas contradiction is a CP
refutation: clear denominators in the Farkas multipliers and combine the
integral rows, using at most linearly many additional derivation lines.
The lower bound is independent of coefficient magnitude, so it forces
$2^{N^{\Omega(1)}}$ cuts on this family. Choosing the most fractional
tableau row, changing the LP pivot
rule, or allowing arbitrarily large cut coefficients cannot avoid the
line-count lower bound. This is a proof-system limitation, not a claim
about the behavior of one heuristic.

The conclusion has a precise scope:

* It rules out a polynomial worst-case bound for **any solver whose only
  infeasibility reasoning is a line-by-line Gomory--Chvátal proof**.
* It does not prove that BIP itself needs exponential time, and it does not
  rule out a polynomial-time decision algorithm that never constructs a
  CP refutation.
* It applies to this hard family, not to every BIP instance. The fixed
  32-cut budget only makes the current implementation incomplete; removing
  that budget still leaves the proof-system lower bound.

The LP work per iteration is a separate issue. The uncapped Bland simplex
rule has an exponential basis-count bound, and the implementation has a
20,000-pivot cap per phase. Replacing it with a polynomial-time exact LP
algorithm would remove that implementation bottleneck. The coefficient
growth estimate in Theorem 5b,
$O(B_0+T\log(m+T+1))$ bits after $T$ cuts, also shows that cut arithmetic
alone is not the obstruction when $T$ is polynomial. Neither change can
make a CP proof have fewer lines than Pudlák's lower bound.

## 3. Why polynomial CG rank is compatible with exponential proof length

CG rank counts **simultaneous closure rounds**. The $r$th closure applies
all valid CG cuts to the current polytope at once. A CP proof length counts
the inequalities used to realize a contradiction, one derived line at a
time. A single rank round can contain exponentially many distinct cuts.
Therefore polynomial rank does not imply polynomial proof length.

Every 0/1 relaxation has polynomial CG rank: Eisenbrand--Schulz give
$O(n^2\log n)$, and Del Pia proves the sharper
$12.22n^2+n\log_2n+2n+4$ upper bound; Rothvoß--Sanità give the matching
$\Omega(n^2)$ order of growth for the maximum rank. Pudlák's family can
therefore have polynomial rank and still require exponentially many
sequential CP lines. The two measures charge different objects.

Nor does a simultaneous-round theorem supply a polynomial algorithm. The
first-closure optimization problem is NP-hard even for a polytope in the
unit cube. An implementation that materializes every cut can pay
exponential cost in one round; an implicit closure representation needs
efficient, bit-complexity-bounded operations of its own. These facts
reconcile the rank theorem with Pudlák's lower bound without weakening
either result.

## 4. What could escape this lower bound

An escape must change the proof system or the computational model, or avoid
producing CP proofs at all. A polynomial-time algorithm is not required to
output an infeasibility certificate in the CP system. The following are
research directions, not established algorithms for general BIP.

### Implicit or batched representations

A circuit, generating function, oracle, or extended formulation might
represent many inequalities without writing one CP line per inequality.
That representation is useful only if its construction, optimization or
separation queries, and all arithmetic on its coefficients run in
polynomial bit complexity. A succinct object whose expansion is an
exponential CP proof is a different proof system; the cost of evaluating
it must be charged. Generic optimization over the first CG closure is
already NP-hard, so a generic closure oracle is not the missing
polynomial-time operation unless $P=NP$.

### Stronger inference systems

Split cuts, lift-and-project cuts, Sherali--Adams/Lovász--Schrijver cuts,
and branching add reasoning not present in a pure G-C sequence, so Pudlák's
pure-G-C theorem alone does not transfer to them. Dash extends the lower
bound on this clique--coloring family to a specific L-M-G branch-and-cut
system using 0/1 branching, lift-and-project cuts, G-C cuts, and $N_0$
matrix cuts. That result is still system-specific: adding a named cut
family is not by itself an escape, and a proposed stronger system needs a
separate simulation or lower-bound audit.

### Algebraic and geometric certificates

Pudlák's lower bound is monotone: its interpolant is a monotone real
circuit. It does not cover arbitrary circuits with subtraction,
cancellation, or nonmonotone algebraic operations. For example, an
inconsistent linear system over $\mathbb F_2$ has a short algebraic
refutation: Gaussian elimination finds a linear combination of its rows
equal to $0=1$. This is a genuine escape on that structured class, not a
method for arbitrary BIP.

More generally, binary constraints can be encoded as Boolean polynomial
equations, and an infeasible system has an ideal-membership or
Nullstellensatz certificate. A polynomial-time route would need uniform
polynomial bounds on certificate degree, representation size, coefficient
bit length, and the time to find or evaluate the certificate. The standard
Boolean quotient has dimension $2^n$, so dense algebraic representations
can be exponential. No such uniform bound is established for unrestricted
BIP. Nonmonotone algebraic methods are outside Pudlák's theorem, but that
does not imply they solve the two-row SUBSET-SUM instances.

## 5. Boundary for the unrestricted objective

The log-determinant result in [note 16](16-log-delta-and-the-unrestricted-objective.md)
still governs the primary objective: a deterministic exact BIP algorithm
polynomial in input length and $\log\Delta$ exists iff $P=NP$. Pudlák
shows that a proof-logging algorithm restricted to CP lines cannot achieve
this target. A route toward unrestricted tractability must therefore
demonstrate at least one of the following:

1. a polynomial-time decision/optimization computation that does not
   compile to a polynomial-length CP proof on the clique--color family;
2. a stronger inference system with a constructive, polynomial-time
   derivation mechanism and explicit bit bounds; or
3. a specialized implicit representation whose queries are proved
   polynomial-time on both clique--color and the rank-one two-row
   SUBSET-SUM embedding.

Pudlák's result is unconditional and is not a conjecture to overcome by
better pivot selection. It is the boundary against which these changed
models must be measured.

## References

* Pudlák, [Lower bounds for resolution and cutting plane proofs and
  monotone computations](https://doi.org/10.2307/2275583), *J. Symbolic
  Logic* 62(3), 981--998 (1997).
* Pudlák, [The lengths of proofs](https://users.math.cas.cz/~pudlak/length.pdf),
  §9.3, including the clique--coloring interpolation and coefficient-
  unrestricted monotone-real circuit version.
* Dash, [Exponential Lower Bounds on the Lengths of Some Classes of
  Branch-and-Cut Proofs](https://doi.org/10.1287/moor.1050.0151),
  *Math. Oper. Res.* 30(3), 678--700 (2005).
* Del Pia, [A quadratic upper bound on the Chvátal rank of polytopes in
  the 0/1-cube](https://arxiv.org/abs/2609.32210) (2026).
* Rothvoß and Sanità, [0/1 Polytopes with Quadratic Chvátal
  Rank](https://arxiv.org/abs/1204.4753).
* Cornuéjols, Lee, and Li, [On the Rational Polytopes with Chvátal Rank
  1](https://www.andrew.cmu.edu/user/gc0v/webpub/OnChvatalRank1Polyhedra_112916.pdf)
  (2016).
