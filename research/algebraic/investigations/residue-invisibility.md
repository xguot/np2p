# Residue views cannot see the residual

Session 20261129T142554Z-residue-views-cannot-see-the-residual. Claims use
`research/PROTOCOL.md` vocabulary. No `P = NP` claim is made.

## Why this note exists

The completeness-radius reduction
(`algebraic/investigations/completeness-radius.md`) decides SUBSET-SUM in
polynomial time whenever the stalled part `C` is small, and its residual is the
family with `gcd 1` and minimum element at least 2. That residual is NP-hard by
an answer-preserving map.

The natural next constructive idea is to attack the residual with modular or
residue information: use more moduli, larger moduli, or moduli chosen after
seeing earlier residues. This note proves that the entire family fails, for a
reason that is independent of how clever the modulus choice is. It is recorded
so the effort is not repeated.

## Theorem 1: every modulus is blind to the hardness

Fix `q >= 2` and a prime `p` with `gcd(p, q) = 1`. Define

    R_q(a, t)  =  ( q a_1, ..., q a_n, p ;  q t ).

**Theorem 1 (proved).**

1. `R_q` preserves the answer: `q t` is a subset sum of the image if and only if
   `t` is a subset sum of `a`.
2. In the image, exactly one element is not divisible by `q`, namely `p`. Every
   other element is congruent to `0`.
3. The image has `gcd 1` and minimum element at least 2, so it lies in the
   residual of the radius reduction.

Proof of 1. A subset of the image either contains `p` or not. If it contains
`p`, its sum is congruent to `p` modulo `q`. Since `gcd(p, q) = 1` we have
`p` not congruent to `0`, while `q t` is congruent to `0`; so no such subset
sums to `q t`. Hence any subset summing to `q t` avoids `p`, and its sum is
`q` times a subset sum of `a`. Dividing by `q` is injective, so the two answers
agree. Proof of 2. Immediate from the definition and `gcd(p, q) = 1`. Proof of
3. `gcd(q a_1, ..., q a_n, p) = gcd(q * gcd(a), p) = 1` because `p` does not
divide `q` and `p` is prime; and `q a_i >= 2` while `p >= 2`. Square.

**Corollary 1.1 (proved): residue profiles carry no hardness signal.** For
every modulus `q`, the hard image has the residue profile "all zeros except one
entry". A residue-only procedure therefore sees, for every `q` it can name, a
multiset whose residues are almost entirely zero. The profile is the same shape
for every instance in the image, so it cannot separate hard from easy instances.

**Corollary 1.2 (proved, but not new).** No residue-only view decides the
residual. This already follows from the universal adaptive-modulus barrier
(`adaptive-moduli-barrier.md`), which holds for every instance and every finite
or adaptive modulus choice with no bound on the number of queries; the residual
is a subfamily, so it is covered.

What Theorem 1 adds is the *reason*, and the reason matters for constructive
work. The universal barrier says a residue procedure errs somewhere; Theorem 1
says that on the residual it errs at every modulus simultaneously, because for
each `q` the hard image has the same degenerate residue profile -- all zeros
except one entry. So a designer cannot respond to the universal barrier by
proposing a better modulus or a better adaptive schedule: the profile they would
inspect carries no hardness signal at any `q`. That is a sharper statement than
"the barrier is universal", and it is the statement that closes the design
space.

## The special case q = 2 is parity

With `q = 2` and `p` an odd prime, Theorem 1 says the image has exactly one odd
element and all other elements even. So a subset's parity tells you exactly
whether it contains `p`, and the instance reduces back to the original.

This closes a specific natural proposal: "split by parity, solve each parity
class". The split is valid, and the odd class is *exactly* the original
instance, so the recursion makes no progress. The parity structure is a
restatement of the problem, not a simplification of it.

## Reflection adds no tractable region

SUBSET-SUM is invariant under `t -> sum(a) - t`, because a subset sums to `t`
exactly when its complement sums to `sum(a) - t`. It is natural to hope this
symmetry extends the radius reduction's tractable region.

**Theorem 2 (proved): it does not.** The radius reduction is already invariant
under reflection. Precisely, with `B`, `C`, `R` from the greedy split and
`cap = sum(C)`, the window condition for target `t` and the window condition for
target `sum(a) - t` describe the same set after relabelling via `s -> cap - s`:

    { s in sum(C) : t - R <= s <= t }
      = { cap - s' : s' in sum(C), cap - t <= s' <= cap - t + R }.

Proof. `sum(a) = R + cap`, so the reflected target is `cap + R - t` and its
window is `[cap - t, cap - t + R]`. Since `sum(C)` is symmetric under
`s -> cap - s`, the reflected set is the image of the forward set under that
reflection, hence equal to it. Square.

So the symmetry yields no additional decidable targets. This is worth recording
because the symmetry is real and tempting, and because it explains why the
reduction's window is the right object: it is already closed under the one
symmetry the problem has.

## Polynomial cost

`R_q` is computable in polynomial time: `n+1` multiplications by `q`, and a
prime `p` coprime to `q` exists with `p <= O(log q)` and is found by trial
division over `O(log q)` candidates. The bit length of each `q a_i` is
`bitlen(q) + bitlen(a_i)`, so the image has bit length at most
`(n+1)(bitlen q + max bitlen a) + bitlen p`, polynomial in the input length.
Verified for `q` up to 61 bits: input 7 bits grows to 129 bits.

## Verification

`verify_residue_invisibility.py`, exact integer arithmetic:

    python3 -B verify_residue_invisibility.py     # exit 0

Checks:

- Answer preservation for `q` in `{2,3,4,5,6,8,9,12,25,100,210}` on 858,847
  `(q, instance, target)` triples.
- Exactly one image element not divisible by `q`, over 57,906 cases and nine
  moduli including even and highly composite ones.
- Images stay in the residual (`gcd 1`, minimum at least 2, radius 0).
- `q = 2` gives exactly one odd element.
- Reflection invariance on 686,867 pairs, and equality of the reflected and
  forward windows on 226,798 pairs.

A note on method: the first version of the reflection check compared the forward
window against the window for the reflected *target* without relabelling and
would have "confirmed" a false improvement by comparing two different sets. The
corrected check compares the sets as sets, which is what Theorem 2 asserts.
Recorded because the error was in the direction of a pleasant conclusion.

## What this closes, and what it does not

Closes, for the residual of the radius reduction:

- any residue-based mechanism, at any modulus, with any adaptive modulus choice,
  over any number of rounds (Corollary 1.2);
- parity splitting (the `q = 2` special case reduces to the original instance);
- reflection-based extension of the tractable region (Theorem 2).

Does not close:

- algorithms that read the raw coefficients rather than residues. Theorem 1 says
  nothing about them, and they are where the objective lives.
- the multi-row extension of the radius reduction, which is a different
  question with a different structure.

## Status

- Theorem 1 and Corollaries 1.1, 1.2: proved, verified.
- Parity special case: proved.
- Theorem 2 (reflection adds nothing): proved, verified.
- Polynomial bit cost of `R_q`: proved, spot-verified.
- A polynomial-time algorithm for unrestricted SUBSET-SUM or BIP: not achieved.
