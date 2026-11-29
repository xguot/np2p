# Why ordinary duality does not certify the affine-coset gap

**Status:** proved limitation for convex-separation certificates; the unrestricted BIP problem remains open. This note follows the exact affine-coset reduction in [`coset-gap.md`](coset-gap.md). It does not refute nonlinear, disjunctive, modular-subset-sum, or proof-system certificates.

## Candidate and falsification

Candidate claim: after Smith normal form confirms that the integer affine system `a^T u=t` has a solution, an infeasible binary instance can be rejected by a linear hyperplane separating the integer affine coset from the cube `[0,1]^n`.

This is false, even in two variables. For `a=(1,3)` and `t=2`, the binary sums are `0,1,3,4`, so the BIP is infeasible. Yet the integer equation has solution `u0=(2,0)`, and the cube relaxation contains `x=(1/2,1/2)`, since `x_1+3x_2=2`. There can be no strict linear separator between the affine coset and the cube: their convex hulls intersect at this point.

The example is smallest by maximum coefficient among positive two-item weights: for maximum coefficient at most two, the only sorted pairs are `(1,1)`, `(1,2)`, `(2,2)`; their attainable sums have no interior gap compatible with the gcd divisibility condition. This minimality is a finite elementary check, not needed for the theorem below.

## Theorem: the affine-coset convex hull is the full hyperplane

Let `a in Z_{>0}^n`, `n >= 2`, `g=gcd(a_1,...,a_n)`, and `t` be an integer with `g | t`. Define

```text
L_t = {u in Z^n : a^T u=t},     H_t = {x in R^n : a^T x=t}.
```

Then `L_t` is nonempty and

```text
conv(L_t) = H_t.
```

If additionally `0<t<S=sum_i a_i`, then `H_t` intersects the cube at

```text
x* = (t/S, ..., t/S) in (0,1)^n.
```

Therefore every instance in this range, including every no-instance, defeats any infeasibility certificate that consists only of a strict linear separation between the unrestricted integer affine solution set and the binary cube.

### Proof

The divisibility condition `g|t` is exactly the one-row Smith-normal-form condition, so there is `u0 in Z^n` with `a^T u0=t`. Let `K={v in Z^n:a^T v=0}`. Its rank is `n-1`, and its real span is the null hyperplane `H_0={v in R^n:a^T v=0}`. Thus `L_t=u0+K` and its affine span is `H_t`.

For completeness, the convex hull of a full-rank lattice in its real span is that entire span. Choose a lattice basis `b_1,...,b_(n-1)` of `K`. For any `v=sum_j alpha_j b_j`, write `alpha_j=f_j+theta_j` with integer `f_j` and `theta_j in [0,1)`. The point `v` is the convex combination of the `2^(n-1)` lattice points `sum_j(f_j+epsilon_j)b_j`, `epsilon_j in {0,1}`, with product Bernoulli weights whose coordinate means are `theta_j`. Hence `conv(K)=H_0`, and translation gives `conv(L_t)=H_t`.

Finally, `a^T x*=sum_i a_i(t/S)=t`, and `0<t<S` puts every coordinate strictly between zero and one. Thus `H_t` and the cube intersect. A strict separating hyperplane cannot exist. ∎

## Explicit infinite adversarial family

For every integer `k>=3`, take

```text
a=(1,3,2^k),     t=2.
```

The gcd is one and `(2,0,0)` solves the unrestricted integer equation. No binary subset sums to two: using the weight `1` alone gives one, the weight `3` is too large, and `2^k` is too large. The LP witness is

```text
x=(2/(2^k+4), 2/(2^k+4), 2/(2^k+4)),
```

which lies strictly inside the cube and has `a^T x=2`. The input bit length grows with `k`, while the SNF and LP checks continue to accept.

## What the failed dual route establishes

- **Proved:** Smith normal form decides whether the unbounded integer affine coset exists. Once it exists, it forgets the cube restriction.
- **Proved:** Farkas separation of the affine equation and `[0,1]^n` cannot certify the interior no-instances above; the real relaxation is feasible.
- **Proved:** Even allowing a linear inequality valid on every point of `L_t` does not help here. Such an inequality is valid on `conv(L_t)=H_t`, which contains the fractional cube point `x*`.
- **Not proved:** This does not rule out CG or split cuts, modular subset-sum tables, nonlinear dual witnesses, short algebraic proofs, or a polynomial-time algorithm that does not use a separator. Those methods combine the lattice and cube information in ways absent from the candidate model.

The exact gap in the coset reduction is therefore not an SNF invariant or a convex distance-to-hyperplane calculation. It is the intersection of a lattice coset with the cube's vertices. A successful dual approach must encode that nonconvex vertex condition and account for its construction and verification cost. This sharpens the open question in `coset-gap.md`; it does not solve the structured infinity-norm SVP target.

## Second attempt: an inverse Nullstellensatz certificate

The failed convex separator suggests using the Boolean equations directly. For an infeasible equality `f(x)=0` on the Boolean cube, the class of `f` is a unit in

```text
Q[x_1,...,x_n] / <x_i^2-x_i : 1<=i<=n>.
```

Its inverse gives a Nullstellensatz certificate `1=f h+sum_i q_i(x)(x_i^2-x_i)`. This is an exact existence theorem for every no-instance of one equation. It does not yet give an efficient certificate representation.

There is a sharp size obstruction for the standard explicit monomial representation. Take any positive integers `a_i>=2`, set `f(x)=sum_i a_i x_i-1`, and let `h` be the unique multilinear polynomial with `h(x)=1/f(x)` on the Boolean cube. Write

```text
h(x) = sum_{S subseteq [n]} c_S product_{i in S} x_i.
```

Möbius inversion gives, for `k=|S|`,

```text
c_S = sum_{T subseteq S} (-1)^(k-|T|) / (sum_{i in T} a_i - 1).
```

For every nonempty `T`, the denominator is positive. Expanding `product_{i in S}(u^(a_i)-1)` and integrating each nonempty term yields

```text
c_S = (-1)^(k+1) *
      [1 + integral_0^1 (1 - product_{i in S}(1-u^(a_i))) / u^2 du].
```

The integral is finite and nonnegative, so every `c_S` is nonzero (the empty-set case is `c_empty=-1`). Thus the unique multilinear inverse has exactly `2^n` monomials. Any explicit sparse polynomial `h` has at least that many monomials too: reduction modulo `x_i^2-x_i` maps each monomial to one squarefree monomial and cannot create new support positions.

Now use the input family

```text
a=(2,3,2,...,2),     t=1.
```

Its encoding length is `O(n)`, its gcd is one, and `(-1,1,0,...,0)` solves the unrestricted integer equation. No binary point solves it because every nonempty subset sum is at least two. Its LP relaxation is feasible at `x_i=1/(sum_j a_j)` for every i. Therefore the canonical dense Nullstellensatz inverse certificate is exponentially large even on a family with a nonempty affine lattice and a feasible cube relaxation.

This is a **proved lower bound only for expanded monomial certificates of the form `1=f h+sum_i q_i(x)(x_i^2-x_i)`**. It is not an arithmetic-circuit lower bound: symmetry or a circuit could encode the same dense multilinear function compactly. A circuit certificate would also need a polynomial-time deterministic verifier for the claimed ideal identity; ordinary circuit identity checking does not follow from the dense coefficient formula. No unrestricted BIP conclusion follows.

### Why the inverse certificate exists

Reduce `f h-1` using `x_i^2=x_i` to its unique multilinear remainder. This remainder vanishes at every Boolean point by the definition of `h`. A multilinear polynomial that vanishes on the whole Boolean cube is zero (evaluate on subsets and apply Möbius inversion). Hence `f h-1` lies in the Boolean ideal, giving the displayed certificate. The existence proof does not construct a compact `h` or the quotient polynomials `q_i`.

## Exact adversarial check

`verify_coset_dual_collapse.py` exhaustively scans positive sorted weight vectors of lengths 2 through 5 with entries at most 12. For every gcd-one interior target missing from the subset-sum set, it checks an exact Bezout solution to the unrestricted equation and the rational interior LP witness. This is a finite bug check; the theorem supplies the universal claim.
