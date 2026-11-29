# What a compact certificate can and cannot buy

Session 20261129T140645Z-compact-bip-circuit-certificates. Claims are labeled
with `research/PROTOCOL.md` vocabulary. No `P = NP` claim is made.

## The question

The session objective asks which exact BIP feasibility certificates admit
compact arithmetic-circuit representations, whether such representations can be
constructed and deterministically verified in polynomial time, and whether any
candidate yields a decision algorithm. This note settles the third part: what a
compact certificate system can deliver structurally, and why the canonical
candidate is circular rather than merely inefficient.

## Theorem 1: a certificate system is not a weakening of the objective

Let `R` be a relation on (instance, certificate) pairs, computable in time
polynomial in the total input length. Say `R` **certifies infeasibility** if

- (soundness) `(I, c) in R` implies `I` is infeasible;
- (completeness) every infeasible `I` admits some `c` with `(I, c) in R` and
  `|c| <= poly(|I|)`.

**Theorem 1 (proved).** If such an `R` exists, then `NP = coNP`. If in addition
a certificate can be *computed* in polynomial time from `I`, then `P = NP`.

Proof. The set of infeasible instances is decided by the nondeterministic
machine that guesses `c` and runs `R`, so infeasibility lies in `NP`. BIP
feasibility is `NP`-complete -- it contains SUBSET-SUM, which is `NP`-hard --
so its complement in `NP` gives `NP = coNP`.

For the second part, suppose a polynomial-time algorithm `C` outputs `c` for
every infeasible instance. Given `I`, compute `c = C(I)` and test `R(I, c)`.
Accept the pair as infeasible exactly when `R` accepts. Soundness of `R` means
acceptance implies infeasibility; completeness plus the guarantee on `C` means
infeasibility implies acceptance. So infeasibility is in `P`, and since
feasibility is in `NP` with a polynomial witness, feasibility is in `P` as
well. Square.

**Consequence.** The certificate direction is not an easier problem than the
primary objective. Any proposal in this direction must supply a *construction*
step, and by Theorem 1 that step together with deterministic verification is
already `P = NP`. Reporting "compact certificates exist" is therefore not
progress unless construction is also addressed; and addressing construction
would settle the objective.

This is elementary, and it is the correct answer to the session's third
question. The rest of this note examines the one candidate that has been
proposed concretely, to see whether it at least supplies a construction.

## Theorem 2: the inverse Nullstellensatz certificate is circular

Take the single-equation encoding of SUBSET-SUM: decide whether there is
`x in {0,1}^n` with `f(x) = 0`, where

    f(x) = sum_i a_i x_i - t.

Write `R_F = F[x_1..x_n] / (x_i^2 - x_i)` for the Boolean quotient ring over a
field `F`. An inverse certificate is a multilinear `h` with `f h = 1` in `R_F`,
which yields the Nullstellensatz identity `1 = f h + sum_i q_i(x)(x_i^2 - x_i)`.

**Theorem 2 (proved).** `f` is a unit of `R_F` if and only if the instance is
infeasible. The inverse, when it exists, is unique in multilinear form, and at
every Boolean point `p` it equals `1 / f(p)`.

Proof. `R_F` is isomorphic to the ring of all functions `{0,1}^n -> F`, via
evaluation at the Boolean points: the map is surjective, and both sides have
dimension `2^n`. So `f` is a unit exactly when `f(p) != 0` for every Boolean
`p`. And `f(p) = 0` for exactly those `p` whose support sums to `t`; there is
such a `p` precisely when the instance is feasible. Uniqueness of the
multilinear representative is the standard reduction `x_i^2 -> x_i`, which is
confluent and terminates. Evaluating the identity `f h = 1` at `p` gives
`h(p) = 1 / f(p)`. Square.

**Corollary 2.1 (the circularity).** The certificate exists exactly when the
answer is NO. Its only available compact description is the rational expression
`1 / f`, which is *defined* only on inputs where `f` does not vanish -- that
is, only when the answer is already known.

So the canonical compact-circuit candidate does not supply a construction. It
restates "the answer is NO" in the language of polynomial identities. A circuit
`C` with `C = h` on the cube exists by definition once the instance is
infeasible, and it is `O(n)` size, namely `1 / (sum_i a_i x_i - t)`; but writing
it down presupposes that the denominator is invertible on the cube, which is the
original question.

**Corollary 2.2 (what the `2^n` lower bound does and does not show).** The
companion session `20261129T133305Z` proves that the *unique multilinear*
representative of `h` has all `2^n` squarefree coefficients nonzero when every
`a_i >= 2`. That is a lower bound on the expanded monomial list. It is not a
lower bound on circuit size, and it does not by itself refute the
compact-circuit route: a circuit may evaluate `1/f` without materialising
`2^n` coefficients. What refutes that route as an *algorithm* is Corollary 2.1,
not the support count. The distinction matters, because the support bound has
been read both ways.

## Where verification sits

Verifying a proposed circuit `C` amounts to checking `f C = 1` on the Boolean
cube, i.e. checking that a specific arithmetic circuit represents the zero
function modulo `(x_i^2 - x_i)`. That is a polynomial identity testing problem.
Randomised polynomial-time verification is available (evaluate at random points
over a large field); deterministic polynomial-time verification for general
circuits is open. So verification is the *easier* half here, and it is already
not known to be deterministic polynomial time.

This does not change the conclusion of Theorem 1. Even with perfect
verification, a certificate must be produced, and Theorem 1 says producing it is
the objective.

## What is left to try in this direction

Two honest options, neither of which this session achieved.

1. A certificate system whose certificates are *computed by a closed-form
   polynomial-time formula on the instance*, not searched for. Theorem 1 says
   this would prove `P = NP`, so it is the objective restated.
2. A certificate system for a *strictly smaller* class, together with a
   decomposition showing the complement is tractable. That is ordinary
   algorithm design, and the second note in this session does exactly that for
   the radius parameter.

## Status

- Theorem 1 (certificate system implies `NP = coNP`; plus construction implies
  `P = NP`): proved.
- Theorem 2 (unit iff infeasible, unique inverse equals `1/f`): proved.
- Corollary 2.1 (the compact candidate is circular): proved.
- Corollary 2.2 (the support bound is not a circuit bound): proved.
- Deterministic polynomial-time verification of general circuit identities:
  open, and inherited from polynomial identity testing.
- No decision algorithm is produced by the certificate route in this session.
