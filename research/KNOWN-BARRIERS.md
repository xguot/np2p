# Known barriers and scope limits

## The unrestricted target

The project seeks an exact deterministic polynomial-time algorithm for all
binary integer programs, equivalently a proof of P = NP. A uniform
polynomial dependence on input length and log max(1, Delta) is already
this full objective. A polynomial dependence on Delta is only pseudo-polynomial for
the rank-one two-row SUBSET-SUM encoding. The proof is in
[geometric note 16](geometric/notes/16-log-delta-and-the-unrestricted-objective.md).

## Sequential Gomory–Chvatal reasoning

Pudlak's unconditional interpolation lower bound forces a superpolynomial
line count on the clique-coloring family for every sequential CG proof,
including the tableau cuts produced by the Gomory candidate. Arbitrarily
large coefficients, a different pivot rule, or removal of a fixed cut cap
cannot evade a line-count lower bound for that proof system and family.
This is a proof-system limitation, not a lower bound for all algorithms.

Polynomial CG rank is compatible with exponential sequential proof length:
a rank round applies all valid cuts at once, while proof length charges
individual derived inequalities. Polynomial rank does not give an efficient
closure representation. First-closure optimization is NP-hard. See
[geometric note 17](geometric/notes/17-pudlak-proof-length-and-escape-routes.md)
and [note 16](geometric/notes/16-log-delta-and-the-unrestricted-objective.md).

The Gomory implementation also has separate implementation limits: a
fixed cut budget and a pivot cap in its exact Bland-rule simplex. Removing
those limits removes only the wrapper restrictions. The uncapped Bland
method has exponential worst-case basis count; a polynomial pivot or cut
bound does not follow from coefficient bit-growth estimates.

## Determinants and triangle transversals

The C8d counterexample has Delta = 2 and unbounded special odd-cycle
transversal. Determinant packing therefore cannot yield a determinant-only
transversal budget or the associated residual-LP enumeration. Bounded
Delta also does not imply bounded graph treewidth or exactness of the
natural cover LP. The valid Fulkerson–Hoffman–Oppenheim implication is
one-way: balanced matrices have integral covering polyhedra; the converse
uses all submatrices. See
[geometric audit](geometric/AUDIT.md) and
[combinatorial audit](combinatorial/AUDIT.md).

The C8d family does not prove fixed-Delta Triangle Vertex Deletion hard.
On the private-witness family, an objective-preserving weighted stable-set
reduction is tractable at fixed Delta. General fixed-Delta TVD remains
open; bounded cores, pair rows, rings, and supplied interfaces are
restricted classes, not a universal decomposition.

## Layered cut rank and the permutation-matrix family

**Proved, mechanism-specific.** For a Boolean function `f` and an order, the
cut matrix at cut `i` has rank at most the width of any layered linear
program computing `f`; the bound is exact by a forward/backward reduction.
On the permutation-matrix BIP family `J_k` (`k^2` items of weight
`B^i + B^{k+j}`, target `sum_u B^u`, `B > k`), every order has a balanced cut
with an explicit identity minor of order `2^{floor(k/16)}`. Hence every
division-free layered linear program over the original variables has width
`2^{Omega((L/log L)^{1/3})}` on a polynomial-size, trivially feasible
instance. This rules out the Stage 4 certified layered elimination mechanism
as a polynomial-time BIP algorithm. It is not a lower bound for algorithms
using auxiliary variables, Tseitin projections, or other proof systems, and it
is not a proof of `P != NP`. See
[the Stage 4 synthesis note](algebraic/investigations/stage4-certified-layered-synthesis.md).

## Numeric size, proximity, and algebraic encodings

The Cook–Gerards–Schrijver–Tardos proximity bound has linear dependence on
Delta, and naive neighborhood enumeration is exponential in coefficient
bit length on SUBSET-SUM. Dense generating functions are pseudo-polynomial;
small moduli can alias distinct sums; positional integer encodings can have
bit length proportional to the numeric target. These failures do not rule
out every algebraic method. Review
[the geometric audit](geometric/notes/16-log-delta-and-the-unrestricted-objective.md)
and [the algebraic audit](algebraic/AUDIT.md).

A stronger proof system, implicit cut representation, certificate family,
or oracle is only a research direction until its construction, queries,
arithmetic, correctness, and worst-case bit costs are proved polynomial.
No restricted proof-system progress establishes P = NP.
