# C8g–C8i audit and a tractable family beyond special-cycle transversals

This note audits the phase-2 statements recorded in the earlier
[phase-2 note](12-round-4-phase-2.md). Its branch-level history and the
original worktree provenance are preserved in the Git bundle.

## Results

The phase-2 claims are:

* C8g: the fractional special-cycle transversal satisfies
  `tau*_spec <= Delta`.
* C8h: `tau_spec <= 3 tau*_spec`.
* C8i: `Delta >= 2^floor(tau_spec/2)`.

C8g and C8i are false without assumptions: the C8d Escher-wall construction
has `Delta = 2` and unbounded integral and fractional special-cycle
transversal numbers. C8h is not refuted by the C8d examples alone. A separate
reduction shows that C8h, together with the usual `P != NP` consequence used
in UGC-based inapproximability claims, would contradict UGC. Thus C8h is
conditionally refuted, not unconditionally settled here.

The composition statement called Theorem 9.9 in the phase-2 note is correct
as a linear algebra lemma. With the row and column orderings in that
statement, its matrix has form

```text
    [ B1  X ]
    [  0 B2 ]
```

and its determinant is `det(B1) det(B2)`. The difficulty is proving the
zero block for proposed graph obstructions. The Escher-wall family shows
that an induction which only finds many special-cycle transversals cannot
obtain that zero pattern from bounded `Delta`.

The conditional residual-LP reduction in Theorem 9.7 is sound. If a set `X`
hits every special vertex set, every residual row submatrix is balanced and
its covering LP is integral. The C8d family proves that no bound on `|X|`
depending only on `Delta` can make this a general fixed-`Delta` algorithm.
This invalidates the proposed completeness route, not the one-sided
certifier or the conditional theorem.

## Transfer facts for the C8d construction

For a graph `Q`, let `Q^(3)` be obtained by replacing every edge by a path of
length three. Every cycle of `Q` expands to a unique cycle in `Q^(3)` whose
length is three times as large. Consequently `Q^(3)` is triangle-free and
preserves odd-cycle parity and vertex-disjoint odd-cycle packing.

It also preserves both the integral and fractional odd-cycle transversal
values. An OCT of `Q` lifts by keeping the same original vertices. In the
other direction, map every deleted internal subdivision vertex to either
endpoint of its original edge, and keep deleted original vertices. This
maps an OCT of `Q^(3)` to an OCT of `Q` without increasing its size.

For the fractional LP, write `I_e` for the two internal vertices replacing
edge `e=uv`. Given a feasible fractional cover `y` on `Q^(3)`, put its
original-vertex weight at `u` and split each internal weight equally between
`u` and `v`:

```text
y'(u) = y(u) + (1/2) sum_{e incident to u} sum_{w in I_e} y(w).
```

The total weight is unchanged. For every cycle of `Q`, the sum of `y'` on
that cycle is at least the sum of `y` on its expanded cycle: internal
weights on the cycle edges are preserved, while weights on incident
off-cycle edges can only add nonnegative mass. Thus `y'` is feasible.
Conversely, a feasible cover on `Q` lifts by assigning zero to internal
vertices. Hence

```text
oct(Q^(3)) = oct(Q),       oct*(Q^(3)) = oct*(Q),
ocp(Q^(3)) = ocp(Q).
```

Here `oct*` is the LP
`min sum_v y_v` subject to `sum_{v in C} y_v >= 1` for every odd cycle
`C`, and `y >= 0`.

Apply the private-witness construction from
[`12-c8d-refutation.md`](12-c8d-refutation.md) to a triangle-free graph `H`.
Its triangles are `T_e={u,v,z_e}` for `e=uv`, and its incidence matrix is
`[B_H | I]`. A private witness appears in one triangle only, so the special
cycle vertex sets are exactly the odd-cycle vertex sets of `H`. In
particular,

```text
Delta(A_T(G_H)) = 2^ocp(H),
tau_spec(G_H) = oct(H),
tau*_spec(G_H) = oct*(H).
```

## C8g: unconditional refutation

Escher walls have odd-cycle packing number one and unbounded odd-cycle
transversal number. This remains true after replacing every edge by a
length-three path, so the graphs can be taken triangle-free. The C8d
construction then gives `Delta=2` and unbounded `tau_spec`.

To obtain an unbounded *fractional* transversal, use Reed's
half-integral Erdős–Pósa theorem: for every `k` there is a number `f(k)` such
that every graph either has `k` odd cycles with each vertex in at most two
of them, or has an odd-cycle transversal of size at most `f(k)`. Choose an
Escher wall subdivision with `oct > f(k)`. It has such a half-integral
packing of `k` odd cycles. Assign weight `1/2` to each packed cycle in the
fractional packing LP. The load at each vertex is at most one, giving
fractional packing value `k/2`. By LP duality, `oct* >= k/2`.

The special-cycle cover LP in `G_H` is exactly this odd-cycle cover LP:
the special sets correspond cycle by cycle, and witnesses belong to no
special set. Thus `tau*_spec` is unbounded while `Delta=2`, refuting C8g.
This also shows why the fractional route cannot recover a determinant-only
bound even after replacing the integral transversal with its LP relaxation.

## Incidence-graph interpretation of the obstruction

For any triangle hypergraph, form its bipartite incidence graph `L`, with
one side for triangles and one side for original vertices. A special odd
cycle of length `k` is exactly a chordless cycle of length `2k` in `L`:
the alternating triangle and vertex nodes give the cycle, and the condition
`T_j intersect X = {x_j,x_{j+1}}` says there are no chords among the
selected nodes. Since `k` is odd, these are precisely the chordless cycles
of length `2 mod 4`. This is also the incidence-graph characterization of
balancedness: a 0/1 matrix is balanced exactly when its incidence graph has
no chordless cycle of length `2 mod 4`.

The determinant packing argument sees collections of these cycles whose
full row supports are disjoint. In the incidence graph, that support
condition removes both shared row/variable nodes and cross-edges between
the selected row and variable sets, giving the block diagonal minor. The
Escher-wall construction has only one such support-disjoint obstruction
but arbitrarily large special-cycle transversal. It therefore defeats an
ordinary packing-covering argument for this induced modular-cycle family.
The half-integral theorem does not restore a determinant bound: its
half-integral packing becomes arbitrarily large on the same family, while
`Delta` stays two.

This points to a structural alternative. A bounded-`Delta` algorithm may
need a decomposition of the typed incidence graph along the Escher-wall
case and dynamic programming over the shared original-vertex states. A
generic cycle transversal is too weak: the objective may delete only the
variable-side nodes, triangle-row nodes are immutable, and the cost of a
variable is shared across all incident rows. This is the group-constrained
optimization obstacle absent from ordinary cycle deletion.

Sources: Fiorini, Joret, Weltge, and Yuditsky describe Escher walls and the
unbounded OCT versus `ocp=1` phenomenon in their [bounded-subdeterminant,
two-nonzero paper](https://arxiv.org/abs/2106.05947). Reed's half-integral
theorem is also stated in the [Kawarabayashi–Reed SODA paper](https://epubs.siam.org/doi/10.1137/1.9781611973075.31).

## C8i: unconditional refutation

On the same family, `Delta=2` while `tau_spec` is unbounded. For any
`tau_spec >= 4`, C8i would require `Delta >= 4`; therefore C8i fails. The
31-vertex finite witness with `(Delta,tau)=(2,3)` is not by itself enough to
refute C8i; the unbounded family is essential.

## C8h: conditional refutation under UGC

The C8d construction and Escher walls do not by themselves violate a
constant ratio between `tau_spec` and `tau*_spec`. However, the reductions
above transfer C8h to the standard odd-cycle transversal LP on every graph.
For any graph `Q`, first form its length-three subdivision `H=Q^(3)`, then
form `G_H`. The transfer equalities give

```text
tau_spec(G_H) = oct(Q),       tau*_spec(G_H) = oct*(Q).
```

Consequently, C8h would imply `oct(Q) <= 3 oct*(Q)` for every graph `Q`.

The value `oct*(Q)` is computable in polynomial time by the ellipsoid method.
Its exponentially many odd-cycle constraints have a polynomial-time
separation oracle: find a minimum-weight odd cycle for vertex lengths `y_v`.
One implementation uses the parity double cover with each transition
`uv` assigned length `(y_u+y_v)/2`; a shortest odd closed walk decomposes
into cycles, at least one of which is odd and no heavier. Repeating from
each root finds a violated cycle or certifies feasibility.

Ghoshal and Louis prove under UGC that OCT is NP-hard to distinguish between
instances with optimum at most `epsilon*n` and instances whose optimum is
larger by a factor that can be made arbitrarily large, even with a fixed
maximum-degree bound for each chosen `epsilon` (their Theorem 1.8). Choose a
gap factor greater than three. If C8h held, then on YES instances
`oct* <= epsilon*n`, while on NO instances
`oct* >= oct/3 > epsilon*n`. Computing `oct*` and comparing to an
intermediate threshold would solve this UGC-hard distinction in polynomial
time, and so would imply `P=NP`. Thus C8h is incompatible with UGC under the
standard `P != NP` assumption for turning NP-hardness into inapproximability.

This is an assumption-based refutation: without UGC (and the usual
`P != NP` assumption), the argument does not settle the numerical
inequality. It also explains why the small-cycle
evidence does not extend automatically. The phase-2 Lovasz bound for sets of
size at most seven is a valid generic set-cover bound (`H_7 < 3`), but it
does not cover arbitrary long odd cycles.

Source: Ghoshal and Louis, [Approximation Algorithms and Hardness for Strong
Unique Games](https://arxiv.org/abs/2005.08918), Theorem 1.8 and its OCT
corollary.

## Alternative tractability theorem: private-witness triangle instances

The C8d construction is an obstruction to bounding the special-cycle
transversal, but its *TVD objective* has another exact formulation. This
formulation handles arbitrary nonnegative weights on both core vertices and
private witnesses.

Let `H=(U,F)` be triangle-free. Give each `u in U` a deletion cost `a_u`
and each witness `z_e` a deletion cost `b_e`, all nonnegative. Let `G_H`
be the private-witness graph. For a retained core set `S subseteq U`, the
optimal witness choices are forced only on edges whose two endpoints are
both retained. Therefore

```text
OPT_TVD(G_H) = min_{S subseteq U} [ sum_{u notin S} a_u
                                   + sum_{e in E(H[S])} b_e ].       (1)
```

Now form `Q` by replacing each edge `e=uv` of `H` with a length-three path
`u-a_e-b_e-v`. Give each core vertex `u` weight `a_u` and both internal
vertices `a_e,b_e` weight `b_e`. Denote the maximum weight of an independent
set by `alpha_w(Q)`. For a fixed selected core set `S`, the best choice on
each subdivided edge contributes `b_e` unless both endpoints of `e` are in
`S`, in which case it contributes zero. Hence

```text
alpha_w(Q) = sum_{e in F} b_e
             + max_{S subseteq U} [ sum_{u in S} a_u
                                    - sum_{e in E(H[S])} b_e ].
```

Comparing with (1) gives the exact identity

```text
OPT_TVD(G_H) = sum_{u in U} a_u + sum_{e in F} b_e - alpha_w(Q).       (2)
```

For unit deletion costs, (2) simplifies to
`OPT_TVD(G_H)=|U|-alpha(H)`, the vertex-cover number of `H`. Indeed,
`max_S (|S|-|E(H[S])|)=alpha(H)`: if a maximizing `S` had a vertex of
induced degree at least two, removing it would increase the expression;
when the induced maximum degree is at most one, each component contributes
at most one and one can choose an independent set of that size.

Every cycle of `Q` is the length-three expansion of a cycle of `H`, and
vertex-disjointness is preserved. Thus `ocp(Q)=ocp(H)`. The determinant
identity gives `Delta(A_T(G_H))=2^ocp(H)`. If
`Delta(A_T(G_H)) <= D` for fixed `D`, then
`ocp(Q) <= floor(log_2 D)`. Fiorini, Joret, Weltge, and Yuditsky give a
strongly polynomial algorithm for weighted stable set on graphs with any
fixed bound on `ocp`. Apply it to `Q`, then recover `S` and delete exactly
the witnesses for edges in `H[S]`. By (2), this is an optimal weighted
TVD solution.

The resulting running time is `|V(Q)|^{c(floor(log_2 D))}` times a
polynomial in the input weight bit length, for a function `c` from the
bounded-`ocp` stable-set algorithm. It is polynomial for every fixed `D`;
the exponent is large and depends on `D`. This theorem covers the whole
private-witness family, including the graphs where `tau_spec` is
unbounded. It is a structural alternative to deleting a bounded
special-cycle transversal. It does not yet extend to arbitrary triangle
incidence matrices.

Source: Fiorini et al., [Integer programs with bounded subdeterminants and
two nonzeros per row](https://arxiv.org/abs/2106.05947), Theorem 2.

## Directions that remain live for general TVD

1. **Use bounded packing without demanding a bounded transversal.** The
   determinant controls packings of disjoint determinant witnesses, while
   Escher walls show that their transversal can be arbitrarily large. The
   bounded-`ocp` stable-set algorithm succeeds by decomposing the large-wall
   case and optimizing across it. A TVD algorithm may need a comparable
   decomposition rather than a small deletion set.
2. **Separate private witnesses and group interactions.** On `[B_H | I]`,
   each private triangle witness becomes two vertices on a subdivided edge,
   and the deletion objective becomes weighted stable set. For a general
   triangle matrix, columns may occur in many rows and these edge gadgets
   interact. A useful next step is to identify a maximal private-witness
   part, eliminate it by this reduction, and characterize the residual
   coupling constraints.
3. **Treat the objective as a group-constrained problem.** Duplicating each
   occurrence of an original vertex makes triangle gadgets disjoint, but
   requires all occurrences in a group to share one deletion decision.
   The private-witness identity gives a concrete instance where these
   couplings become ordinary stable-set constraints. Extending that
   conversion while controlling `Delta` is open.
4. **Do not use C8h as a determinant bridge.** Under UGC, the special-cycle
   fractional cover can have no universal factor-three comparison with its
   integral transversal. A replacement would need objective-specific
   inequalities or a structural decomposition that sees more than the
   fractional cycle-cover value.

The independent evaluator, verifier, and reference solver were not changed.
No census or test suite was run for this note; the claims above are proved
by reductions and cited theorems, with the C8h conclusion explicitly
conditional on UGC.
