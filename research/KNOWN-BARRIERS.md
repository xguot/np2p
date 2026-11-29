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
with an explicit identity minor of order `2^{floor(k/12)}`. Hence every
division-free layered linear program over the original variables has width
`2^{Omega((L/log L)^{1/3})}` on a polynomial-size, trivially feasible
instance. This rules out the Stage 4 certified layered elimination mechanism
as a polynomial-time BIP algorithm. It is not a lower bound for algorithms
using auxiliary variables, Tseitin projections, or other proof systems, and it
is not a proof of `P != NP`. See
[the Stage 4 synthesis note](algebraic/investigations/stage4-certified-layered-synthesis.md).

**Proved, broader.** The same family defeats every exact deterministic
prefix summarisation. If state sets `Q_i` with transitions along an order
satisfy that the state determines the answer on every completion, then
`|Q_i| >= rank H_i(f)` at every cut, so some cut needs `2^{Omega(k)}` states
in every order. The state representation is unrestricted: nonlinear, infinite,
set-valued, hashed, or algebraic. Zero-error randomisation is covered branch
by branch. Exact existential extensions are also constrained: `t` auxiliary
bits plus layered width `w` obey `t + log_2 w >= Omega(k)` on `J_k`. Since
`J_k` is in `P` by minimum-cost assignment, the mechanism's polynomial-time
domain is a strict subset of `P`. See
[the Stage 5 note](algebraic/investigations/stage5-order-decomposition-limits.md).

**Proved exact growth and audit.** The balanced-cut rank is `2^{Theta(k)}`.
The universal upper bound is `C(2k,k) <= 4^k`, because a live prefix has
every digit in `{0,1}`. The row-major order attains `C(k,k/2)` for even `k`
and `C(k+1,(k+1)/2)-1` for odd `k`; diagonal orders attain the Catalan
numbers on the measured range `k = 3..11`. An adversarial audit found no
broken Stage 5 theorem. It corrected the distinctness justification in Lemma
2.2, corrected Remark 4.2 (a trailing-auxiliary slice is not constant), and
confirmed the Stage 5 ranks `5, 6, 19, 20` by independent Gaussian
elimination. The barrier concerns exact prefix representations, not the
existence of polynomial-size circuits: the canonical circuit for `T_{J_k}`
is polynomial in `L`, while its prefix normalisation is exponential. See
[the audit](algebraic/investigations/stage5-adversarial-audit.md).

**Proved, non-bipartite relative.** `J_k` is bipartite, so the Birkhoff
polytope makes its LP relaxation integral. The matching family `M_k` on
`K_{2k}` closes that loophole: its degree-constraint LP has a half-integral
vertex that violates an odd-set inequality and has no perfect matching in its
support, with a strict integrality gap. `M_k` is still decidable in polynomial
time by blossom, and its cut rank is `2^{Omega(k)}` at a proved cut and
`2^{Theta(k)}` by measurement, so it defeats order decomposition at least as
strongly as `J_k`. Every-order exponential rank for `M_k` is measured on five
orders at `k <= 8` and remains conjectural in general, unlike the proved
`J_k` every-order bound. See
[the Stage 6 note](algebraic/investigations/stage6-blossom-gate.md).

**Measured, adaptive branching.** Adaptive variable-ordering does not rescue
prefix-based search on `J_k`: most-constrained-variable and degree-ordered
branching both grow like the static search on the infeasible relative, and
only structure-aware propagation (Hall or blossom) decides quickly. This is
finite evidence, not a theorem. See
[the Stage 6 report](algebraic/investigations/stage6-report.md).

**Proved, measurement caveat.** The proved lower bound `2^{floor(k/12)}` is
valid but loose at small `k`. Exact balanced-cut ranks are `5, 6, 19, 20` at
`k = 3,4,5,6`; exact enumeration beyond `k = 6` exceeds available memory, so
the true growth rate on this family is unresolved between `2^{Omega(k)}` and
`2^{O(k log k)}`. The superpolynomial conclusion uses only the proved lower
bound.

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
