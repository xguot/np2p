# Binary feasibility as a constant-gap affine lattice problem

**Status:** exact reduction, proved below. It is a new search direction for
this repository, not a new BIP algorithm or a claim of novelty in lattice
complexity. Closest-vector hardness in the infinity norm is known; the
purpose here is to expose a particularly simple gap formulation for the
unrestricted BIP interface.

## Encode inequalities using binary slack bits

Let `A x <= b`, with `x in {0,1}^n` and signed integer entries. For row `j`
define

```text
l_j = sum_i min(0, A[j,i])
U_j = b_j - l_j.
```

If `U_j < 0`, that row is infeasible. Otherwise a feasible assignment has
integer slack `s_j=b_j-(Ax)_j` in `[0,U_j]`.

Every integer in `[0,U]` can be represented as a subset sum of `O(log(U+1))`
positive integers whose total is exactly `U`. For `U>=1`, let
`k=ceil(log2(U+1))`, use weights `1,2,...,2^(k-2)`, and append
`r=U-(2^(k-1)-1)`. Since `1<=r<=2^(k-1)`, these weights form a complete
sequence: their subset sums cover every value from zero to their total `U`.
For `U=0`, use no slack bits. Thus each inequality system has a polynomial
size equivalent equality system

```text
C u = b,     u in {0,1}^N,
```

where `u` contains the original variables and all slack bits. The number and
bit lengths of the new columns are polynomial in the binary input size.

## The affine-coset gap

Consider the integer solution set

```text
L_b = {u in Z^N : C u = b}
```

and its distance in the infinity norm from the cube center
`c=(1/2,...,1/2)`:

```text
d = min_{u in L_b} ||u-c||_infinity.
```

Smith normal form can first test in deterministic polynomial bit time whether
`L_b` is empty. If it is empty, the BIP instance is infeasible. If it is
nonempty, every `u` in `L_b` has integer coordinates.

**Lemma.** The BIP instance is feasible exactly when `d=1/2`; otherwise
`d>=3/2`.

**Proof.** An integer coordinate has distance `1/2` from `1/2` exactly when
it is zero or one. Any other integer has distance at least `3/2`. Hence an
integer solution has infinity distance `1/2` exactly when every coordinate
is binary. If no binary solution exists, each lattice point has a
nonbinary coordinate and its infinity distance is at least `3/2`. ∎

This gives a factor-three promise gap. Any algorithm that returns a
`gamma`-approximate closest lattice point for these instances with
`gamma<3` would decide BIP: on a feasible instance its output has distance
less than `3/2`, so integrality forces every coordinate to be binary; on an
infeasible instance no binary point satisfies the equality. The returned
candidate can be checked exactly using integer arithmetic.

The same center gives a weaker relative gap in Euclidean distance: feasible
points have distance `sqrt(N)/2`, while any nonbinary integer point has
distance at least `sqrt(N+8)/2`. The ratio is `sqrt(1+8/N)`, which tends to
one. In the infinity norm the ratio remains three. The small divisibility
trap `2*x1+3*x2=1` also shows why the integer restriction matters: the real
point `(1/2,0)` satisfies the equation and lies at infinity distance `1/2`
from the center, while the closest integer solution `(-1,1)` is at distance
exactly `3/2`.

## An exact gap-SVP embedding

The affine-coset formulation can be lifted to a homogeneous lattice without
using an approximation oracle. Assume the Smith normal form check found an
integer solution `u0` to `C u=b`. Let
`K={v in Z^N:Cv=0}`, choose an integer basis matrix `B` for `K`, and put
`q=1-2u0`. Define the lattice in `Z^(N+1)` by

```text
Lambda = { (2v + k q, k) : v in K, k in Z }.
```

It has a polynomial-bit basis consisting of the columns `(2B,0)` together
with `(q,1)`. The exact gap is

```text
BIP feasible     iff lambda_infinity(Lambda) = 1
BIP infeasible   iff lambda_infinity(Lambda) >= 2.
```

For `k=0`, any nonzero vector has infinity norm at least two because it is
`2v` for a nonzero integer `v`. For `|k|>=2`, the last coordinate already
has magnitude at least two. For `k=1`, the first block is
`1-2(u0-v)`; all its coordinates are odd, and its norm is one exactly when
`u0-v` is binary. That vector is a BIP witness since `v` is in the integer
kernel. For `k=-1`, the same argument uses `u0+v`. Conversely, any binary
solution produces a norm-one lattice vector. This proves both directions.

Consequently, a polynomial-time `gamma`-approximation for SVP in the infinity
norm on this structured lattice family, for any fixed `gamma<2`, would decide
unrestricted BIP: on a yes instance the optimum is one, so the returned
integer vector has norm below two and hence norm one; on a no instance every
nonzero vector has norm at least two. This is a reduction and an algorithmic
target, not an algorithm or a novelty claim. The integer kernel basis and
matrix have polynomial bit length by exact Smith/Hermite normal form
computation.

There is a relevant parameterized boundary. Kuhlmann and Weismantel give an
FPT algorithm for SVP in the infinity norm parameterized by `Delta`, the
largest absolute full-rank subdeterminant of the basis matrix, with an
arithmetic-operation bound polynomial in `Delta` ([paper](https://arxiv.org/abs/2508.02249)).
That result does not yield polynomial time for this unrestricted reduction:
`Delta` need not be polynomial in the binary input length. For example, the
kernel of `C=[1,2^L]` has basis `(2^L,-1)`; with `u0=0`, the displayed lifted
basis has a full-rank minor of magnitude `2^(L+1)+2`. The bit length is
`O(L)`, while the minor's value is exponential in `L`. Whether the structured
gap-SVP instances admit a different exact polynomial algorithm remains open.

## What this does and does not provide

The reduction preserves universal correctness and uses only polynomial-bit
integer data. It identifies a concrete algorithmic target: a deterministic
polynomial-bit approximation with factor strictly below three for this
structured family of infinity-norm affine-coset instances.

## Failed shortcut: Smith normal form plus linear programming

The integer-feasibility test from Smith normal form and the real cube
relaxation do not combine into an exact test. For
`2*x1 + 3*x2 = 1`, the gcd is one, so the integer affine coset is nonempty.
The LP relaxation also has the feasible point `(1/2,0)` inside `[0,1]^2`,
but the four binary assignments give left sides `0,2,3,5`, so none solves
the equation. In geometric terms, the real affine hyperplane intersects
the cube even though the affine lattice misses all cube vertices; therefore
a hyperplane-separation certificate for the LP relaxation cannot resolve
this instance. An exact method has to use information beyond divisibility
and convex separation.

It does **not** supply that approximation. The target is NP-hard: a successful
polynomial algorithm would solve unrestricted BIP and imply P=NP. The direct
Smith-normal-form plus convex-separation attempt is refuted in
[coset-dual-collapse.md](coset-dual-collapse.md): on interior subset-sum
no-instances, the unrestricted integer coset has a convex hull that intersects
the binary cube, so it cannot separate the no-instance from its LP relaxation.
Ordinary
LLL/Babai guarantees do not give this factor-three infinity-norm guarantee,
and the archive's floating-point Euclidean CVP experiments do not test it.
The fact that exact CVP in infinity norm is NP-hard is established in the
lattice literature (for example, the [Archive of Formal Proofs CVP hardness
development](https://www.isa-afp.org/entries/CVP_Hardness.html)); that result
does not itself rule out or provide the specific approximation above.

The next mathematical checks for this direction are: characterize the
integer-coset inputs generated by BIP (they may be much more structured than
general CVP), derive exact dual certificates for the `1/2` versus `3/2`
gap, and determine whether the basis geometry of the lifted lattices admits
a polynomial bound or exploitable structure beyond the `Delta` parameter.
A failed reduction must be recorded as such; no approximation guarantee is
assumed.
