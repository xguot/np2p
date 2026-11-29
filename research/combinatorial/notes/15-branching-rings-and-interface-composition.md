# Branching, triangle rings, matching, and bounded-interface composition

This note records four constructive extensions of the fixed-determinant
triangle-deletion work. It compares the fixed-$(D,q)$ Kober reduction with a
direct branch, gives an exact algorithm for the unbounded-$q$ triangle ring,
proves matching-based covering results, and states a composition theorem for
instances joined through a bounded variable interface. The interface theorem
is a sufficient condition, not a decomposition theorem derived from $\Delta$
alone.

## 1. Branch on the core triangles

Let $A=A_T(G)$, let $\Delta(A)\le D$, and call a triangle core if none of its
vertices has triangle-frequency one. Let $\mathcal C$ be the core set and
$q=|\mathcal C|$. All weights below are nonnegative.

**Theorem 15.1 (explicit branching reduction).** For fixed $D$, weighted TVD
on this class can be solved in

```text
3^q T_pw(N,L;D)
```

time, where $T_pw$ is the running time of the established private-witness
algorithm on an instance of encoding size $N$ and weight bit length $L$.
For fixed $D$, $T_pw=N^{c_D}\operatorname{poly}(L)$ for a constant $c_D$;
thus this is FPT in $q$ and polynomial for every fixed $(D,q)$.

**Proof.** Fix an ordering of the core triangles. At a core triangle, branch
on one of its three vertices and add that vertex to a set $X$ of vertices
deleted by the branch. There are at most $3^q$ leaves. In each leaf, delete
$X$ and solve the remaining induced instance using the private-witness
algorithm.

Every original core triangle is hit by $X$. Every triangle that remains was
noncore originally. Choose one frequency-one vertex as its witness. Such a
witness cannot belong to any core triangle, since its frequency is one, so
it has not been deleted in this branch unless the triangle was already hit.
It remains frequency one in the induced residual graph: deleting vertices
cannot create a new triangle or increase a triangle frequency. Thus every
remaining row has a private witness. The residual matrix is obtained by
deleting rows and columns from $A$, so its maximum subdeterminant is at most
$D$.

For optimality, take any optimum deletion set $S^*$. In each core triangle
choose one vertex of $S^*$; the resulting branch has $X\subseteq S^*$. Its
residual optimum costs at most $w(S^*\setminus X)$, so the branch's total
cost is at most $w(S^*)$. Conversely every branch solution is a feasible
TVD set in $G$, and therefore has cost at least $w(S^*)$. The minimum over
the branches is exactly $w(S^*)$. Reconstruction is the union of $X$ with
the residual private-witness solution. $\square$

The reduction in [note 14](14-kober-reduction-and-core-triangles.md) reaches
the same fixed-$(D,q)$ conclusion by encoding the $q$ core constraints as
exceptional rows and slack columns, then applying Kober's two-sparse-most IP
theorem. The direct branch gives a transparent $3^q$ factor and calls the
already established private-witness solver on minors of the original matrix;
it does not inflate the determinant bound to $4^qD$. The Kober reduction
remains useful as an objective-preserving IP formulation, but the theorem
invoked there states polynomiality for each fixed $q$ and does not give this
explicit parameter dependence. Neither argument is polynomial when $q$ is
unbounded.

## 2. The $\Delta=3$ ring has unbounded $q$ and a linear-time DP

For odd $k\ge7$, the triangles of $C_k^2$ are exactly the cyclic triples
$\{i,i+1,i+2\}$, so its incidence matrix is $M_k$. Every row has three
vertices, each vertex has triangle-frequency three, and hence $q=k$.
Theorem 9.4 bounds every proper minor by three; the full determinant is
three when $3\nmid k$ and zero when $3\mid k$. In particular, for odd
$k\ge7$ with $3\nmid k$, $\Delta(C_k^2)=3$. Thus $q$ is not bounded by
$\Delta$ even at $D=3$.

Weighted TVD on this family is the cyclic covering problem

```text
minimize  sum_i w_i x_i
subject to x_i + x_{i+1} + x_{i+2} >= 1  (all i modulo k),
           x_i in {0,1}.
```

Here $x_i=1$ means delete vertex $i$. Enumerate the four choices of
$(x_0,x_1)$. For each choice, process $i=2,\ldots,k-1$ from left to right,
storing the minimum cost for each of the four possible last-two-bit states.
When choosing $x_i$, require
$x_{i-2}+x_{i-1}+x_i\ge1$. At the end check the two wraparound constraints
$x_{k-2}+x_{k-1}+x_0\ge1$ and
$x_{k-1}+x_0+x_1\ge1$. The recurrence has four states and two transitions
per state at each position. It takes $O(k)$ arithmetic operations and
polynomial bit complexity in the input weights; storing predecessor states
recovers an optimum. Forced values on any subset of variables are handled
by disallowing incompatible transitions.

There is also an objective-specific LP route. A result of Cornuéjols and
Novick, recalled by Bianchi, Nasini, and Tolomei, states that for a circulant
covering matrix each face obtained by fixing one variable to one is integral.
Every binary cover has at least one selected variable, so minimizing over the
$k$ faces solves weighted cover by at most $k$ linear programs. This does
not say the unconditioned covering relaxation is integral: when $3\nmid k$,
the vector $x_i=1/3$ is feasible and $\det M_k=3$ makes it the unique solution
of $M_kx=\mathbf1$. The direct DP is simpler for this ring, while the
fixed-coordinate LP result illustrates an objective-specific way to recover
exactness without integrality of the whole relaxation. See [Bianchi, Nasini,
and Tolomei](https://doi.org/10.1016/j.dam.2013.10.005), which identifies the
closed-neighborhood matrix of a cycle with the three-consecutive-ones
circulant family.

## 3. Matching algorithms for sparse covering systems

The following regimes are distinct: row supports of size at most two give
weighted vertex cover, while column frequency at most two gives weighted
edge cover.

**Theorem 15.2 (rank-two columns).** Let $A$ be a $0/1$ covering matrix
whose columns contain at most two ones. Minimum-weight covering with
nonnegative costs is polynomial-time solvable, with no determinant
assumption.

**Proof.** Make one graph node for each row. A column with ones in rows
$u,v$ is an edge $e=uv$ of cost $c_e$ (parallel edges are allowed); a column
with its only one in row $u$ is a singleton option at $u$. Covering all rows
is exactly choosing pair and singleton options that cover all graph nodes.
If some row has no option the instance is infeasible.

For each node $u$, let $\mu(u)$ be the cheapest cost of any option covering
$u$. For each pair edge $e=uv$, assign transformed weight
$p_e=\mu(u)+\mu(v)-c_e$. Find a maximum-weight matching $M$ in the pair-edge
multigraph, allowing the empty matching and negative edge weights. The cover
optimum is

```text
sum_u mu(u) - sum_{e in M} p_e.                              (3)
```

For an upper bound, take the matching edges and, for every unmatched node,
choose a cheapest covering option. Their union covers all rows and costs at
most (3), since a pair option chosen at both endpoints is paid only once.
For a lower bound, take any cover and a maximal matching among its chosen
pair options. Every unmatched node has a chosen covering option; no chosen
pair option can join two unmatched nodes, by maximality. Assign one such
option to each unmatched node. These assigned options are distinct and
disjoint from the matching edges. Since an assigned option costs at least
$\mu(u)$, the cover costs at least

```text
sum_{e in M'} c_e + sum_{u unmatched by M'} mu(u)
= sum_u mu(u) - sum_{e in M'} p_e
>= sum_u mu(u) - sum_{e in M} p_e,
```

where $M'$ is the chosen matching and $M$ is maximum transformed-weight.
Maximum-weight matching is polynomial-time solvable; the proof accommodates
singleton columns and parallel columns. Rational costs can be scaled to
integers using a common denominator of polynomial bit length. $\square$

If instead every row contains at most two ones, the cover problem is weighted
vertex cover in the graph whose vertices are columns and whose edges are the
two-column rows, with singleton rows forcing their sole column. This is not
polynomial for general graphs. With a fixed subdeterminant bound, the
complementary stable-set formulation has bounded odd-cycle packing and the
algorithm of Fiorini, Joret, Weltge, and Yuditsky applies. This distinction
prevents conflating two-sparse rows with the matching algorithm above.

**Theorem 15.3 (private triples plus pair rows).** Consider a weighted
covering system with nonnegative costs in which every three-element row has
a designated variable occurring in no other row, and all other rows have
size at most two. If the incidence matrix has maximum absolute
subdeterminant at most fixed $D$, then the system is solvable in polynomial
time. The number of private triples and the interaction graph's treewidth
are unrestricted.

**Proof.** An empty row makes the instance infeasible. Singleton rows force
their variable to be deleted; delete those variables and all rows they hit.
For each remaining private triple, call its unique witness $z$ and write the
other two variables as a pair $uv$. If both $u,v$ are retained, the witness
must be selected to cover the row; aggregate witness costs as $\beta_{uv}$
over triples with the same pair. The remaining two-element rows impose
hard constraints forbidding simultaneous retention of their endpoints.
Let $U$ be the non-witness variables, with deletion costs $a_u$. The exact
retained-set objective is

```text
min  sum_{u notin S} a_u + sum_{uv in E_beta, u,v in S} beta_uv,
     subject to uv not subset S for every hard pair row.       (4)
```

Construct a graph $Q$ on core vertices $U$. Put a direct edge $uv$ for each
hard pair row. For every distinct private pair $uv$, add a length-three path
$u-p_{uv}-r_{uv}-v$. If a hard pair and a private pair use the same $uv$,
keep both the direct edge and the path. Give each core vertex weight $a_u$
and each of the two internal path vertices weight $\beta_{uv}$. Direct
edges enforce the hard constraints. For a fixed retained core set $S$, a
path contributes $\beta_{uv}$ to a maximum-weight independent set unless
both endpoints lie in $S$, in which case it contributes zero. Hence, with
$\alpha_w(Q)$ denoting maximum independent-set weight,

```text
OPT = sum_u a_u + sum_{uv} beta_uv - alpha_w(Q).              (5)
```

To verify the determinant bound, form a simple graph $H$ with one edge for
each distinct pair appearing in either a private triple or a hard pair row.
Its unsigned edge-vertex incidence matrix is a row/column submatrix of the
given covering matrix (use the private triple row restricted to its two
non-witness columns). Thus $\Delta(B_H)\le D$. In $Q$, each edge of $H$ is
represented by a path of length one, three, or both. Suppressing internal
degree-two path vertices maps every odd cycle of $Q$ to an odd cycle of
$H$, and every odd cycle of $H$ lifts; the two routes in the "both" case
form only an even 4-cycle. Vertex-disjoint odd-cycle packings are preserved,
since distinct lifted cycles can share only original endpoints. Therefore
$\operatorname{ocp}(Q)=\operatorname{ocp}(H)$. The unsigned-incidence
determinant theorem gives

```text
Delta(B_Q) = 2^ocp(Q) = 2^ocp(H) = Delta(B_H) <= D.
```

The edge inequalities of the stable-set IP on $Q$ have two nonzeros per
row, and adding unit variable bounds does not increase the subdeterminant
bound. The fixed-$D$ algorithm of Fiorini, Joret, Weltge, and Yuditsky solves
this weighted stable-set IP in polynomial time. Equation (5) recovers an
optimum cover and therefore an optimum deletion set. All graph and matrix
operations are polynomial in the input size, with polynomial bit complexity
for integer or rational costs: for rational costs, multiply by the product
of input denominators, whose bit length is at most the sum of their bit
lengths. $\square$

This is a $\Delta$-only extension of the private-witness theorem to systems
with arbitrarily many pair rows and unbounded interaction treewidth. It does
not cover arbitrary core triangles: a core row has no unique witness, and
its direct stable-set encoding adds a three-variable constraint. Replacing
each such constraint by a selector triangle can create arbitrarily many
vertex-disjoint odd cycles and make the stable-set determinant grow
exponentially in their number, as shown in note 14.

## 4. A bounded-interface composition theorem

The preceding solvers compose when different row families communicate
through a small set of variables.

**Theorem 15.4 (bounded variable interface).** Let a weighted covering
instance have $\Delta(A)\le D$ for fixed $D$, and suppose it is supplied
with a designated interface $Z$ of size $s$, a component partition, and
cyclic orders for any cyclic-window blocks. Suppose its variables partition as

```text
V = Z disjoint-union U_1 disjoint-union ... disjoint-union U_m,
```

and its rows partition into $R_Z,R_1,\ldots,R_m$, with each row in $R_i$
contained in $U_i\cup Z$ and each row in $R_Z$ contained in $Z$. Suppose
that, for every assignment of deleted/retained values to $Z$, each residual
covering problem on an interior $U_i$ is either balanced, has row size at
most two, has column frequency at most two, is a private-triple-plus-pair
system from Theorem 15.3, or is a cyclic three-window system handled by the
DP of Section 2. Every residual matrix is a row/column submatrix of $A$,
so it inherits the determinant bound. Then the full
instance is solvable in $2^s\operatorname{poly}(N,L)$ time (for fixed $D$),
where $N$ is the incidence input size and $L$ the cost bit length. The
decomposition must be supplied or found in polynomial time. For each of the
$2^s$ interface states, component type membership is tested in polynomial
time: balancedness has a polynomial-time recognition algorithm, the sparse
and private-witness conditions are directly checkable, and a cyclic order
certifies the window condition. The determinant bound is a promise on $A$
and is inherited, not recomputed for each block.

**Proof.** Enumerate the set $Y\subseteq Z$ assigned deleted. Its cost is
$w(Y)$. Discard every row hit by $Y$. In every remaining row, all interface
variables are fixed retained and contribute no deletion, so remove those
columns. If a surviving interface-only row or any other row becomes empty,
this state is infeasible. Preprocess singleton rows by forcing their
interior variable deleted and removing the rows it hits. Every remaining row
now lies in exactly one interior $U_i$. The interiors are disjoint and no
row contains variables from two interiors, so the residual objective is the
sum of independent component objectives. Solve each by its stipulated
algorithm, add $w(Y)$, and take the cheapest feasible state. The state
containing the interface part of a global optimum appears in the enumeration,
and the independent component optima recover its best completion. There are
$2^s$ states; each uses polynomially many polynomial-time component solves,
giving the stated bound and polynomial bit complexity. $\square$

This theorem includes mixtures of balanced covering blocks, matching
blocks, private-witness blocks, and cyclic-window blocks. It allows
arbitrarily large and high-treewidth interiors. Its limitation is equally
clear: it assumes the interface and component descriptions. The
Escher-wall/private-witness examples have unbounded treewidth but are
handled directly by Theorem 15.3; the ring has $q=k$ but is handled by the
cyclic-window DP. Neither example supplies a decomposition theorem for
every bounded-$\Delta$ triangle matrix.

## 5. Status of the determinant-only objective

The results here identify two unbounded phenomena compatible with fixed
$\Delta$: an unbounded special-cycle transversal at $\Delta=2$, and an
unbounded number $q$ of core triangles at $\Delta=3$. They also give
constructive algorithms for both benchmark families by different
mechanisms: bounded odd-cycle packing in the private-witness reduction and
cyclic finite-state optimization in the ring.

The strongest new determinant-only statement in this note is the
private-triples-plus-pair-rows theorem: for every fixed $D$, the number of
such rows and the interaction treewidth may be arbitrary. For general
triangle matrices, however, no proof currently derives a bounded-interface
decomposition, a bounded-state dynamic program, or an objective-preserving
bounded-subdeterminant IP from $\Delta$ alone. Proving such a structural
theorem—or producing a fixed-$\Delta$ hardness obstruction—remains open.

Primary literature used here: Kober, [Totally $\Delta$-modular IPs with
two non-zeros in most rows](https://arxiv.org/abs/2411.15282); Fiorini,
Joret, Weltge, and Yuditsky, [Integer programs with bounded subdeterminants
and two nonzeros per row](https://arxiv.org/abs/2106.05947); Bianchi,
Nasini, and Tolomei, [Some advances on the set covering polyhedron of
circulant matrices](https://doi.org/10.1016/j.dam.2013.10.005); Zambelli,
[A polynomial recognition algorithm for balanced matrices](https://doi.org/10.1016/j.jctb.2005.02.006).
