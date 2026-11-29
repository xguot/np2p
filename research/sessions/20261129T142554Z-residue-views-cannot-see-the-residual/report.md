# Final report

Session 20261129T142554Z-residue-views-cannot-see-the-residual, branch
`research/session/20261129T142554Z-residue-views-cannot-see-the-residual`.
Claims use `research/PROTOCOL.md` vocabulary. No `P = NP` claim is made.

## Question and claim

The completeness-radius reduction decides SUBSET-SUM in polynomial time when
the stalled part is small, and its residual is the family with `gcd 1` and
minimum element at least 2. The natural next constructive idea is to attack that
residual with modular information: more moduli, larger moduli, or moduli chosen
adaptively. This session asks whether any such view can work, and whether the
reflection symmetry `t -> sum(a) - t` extends the tractable region.

Answers, both proved: no residue view works, for a reason that holds at every
modulus simultaneously; and reflection adds nothing, because the radius
reduction is already reflection-invariant.

## Classification

- Theorem 1 (the map `R_q(a,t) = (qa, p; qt)` for `gcd(p,q)=1` preserves
  answers, makes exactly one image element non-zero mod `q`, and lands in the
  residual): proved; verified on 858,847 `(q, instance, target)` triples.
- Corollary 1.1 (residue profiles carry no hardness signal at any `q`): proved.
- Corollary 1.2 (no residue-only view decides the residual): proved, and
  explicitly not new -- it follows from the universal adaptive-modulus barrier.
  What is new is the reason: the hardness is invisible at every modulus at once.
- Parity special case `q = 2` (exactly one odd element; parity splitting
  reduces back to the original instance): proved.
- Theorem 2 (reflection adds no tractable region; the reduction is already
  reflection-invariant): proved; verified on 686,867 and 226,798 pairs.
- Polynomial bit cost of `R_q`: proved; spot-verified up to `q` of 61 bits.
- A polynomial-time algorithm for unrestricted BIP: not achieved.

## Correctness argument

Theorem 1, part 1. A subset of the image either contains `p` or not. If it does,
its sum is congruent to `p` mod `q`, which is non-zero because `gcd(p,q)=1`,
while `qt` is congruent to `0`; so no such subset sums to `qt`. Hence any subset
summing to `qt` avoids `p` and its sum is `q` times a subset sum of `a`, and
dividing by `q` is injective. Part 2 is immediate. Part 3:
`gcd(q a_1, ..., q a_n, p) = gcd(q*gcd(a), p) = 1` since `p` is prime and does
not divide `q`, and `q a_i >= 2`, `p >= 2`.

Theorem 2. With `B`, `C`, `R` from the greedy split and `cap = sum(C)`, we have
`sum(a) = R + cap`. The reflected target is `cap + R - t`, whose window is
`[cap - t, cap - t + R]`. Since `sum(C)` is symmetric under `s -> cap - s`, the
reflected set is the image of the forward set under that reflection, hence equal
to it as a set. So the same targets are decided, and no new region appears.

## Worst-case bit complexity

`R_q` costs `n+1` multiplications and a prime search over `O(log q)` candidates,
since a prime coprime to `q` exists below `O(log q)`. Image bit length is at most
`(n+1)(bitlen q + max bitlen a) + bitlen p`, polynomial in the input length.
Verified: a 7-bit input with `q` of 61 bits grows to 129 bits.

## Computational checks and limitations

`verify_residue_invisibility.py`, exact integer arithmetic, exit 0:

- answer preservation for 11 moduli including even and highly composite ones, on
  858,847 triples;
- exactly one non-zero residue per image, 57,906 cases over nine moduli;
- images stay in the residual (`gcd 1`, min at least 2, radius 0);
- `q = 2` yields one odd element;
- reflection invariance on 686,867 pairs and reflected-window equality on
  226,798 pairs.

Limitation, recorded because it matters: the first version of the reflection
check compared the forward window with the window for the reflected target
without relabelling, which compares two different sets and would have
"confirmed" a tractable extension that does not exist. The corrected check
compares sets as sets. The error pointed at a pleasant conclusion, which is
exactly the kind that survives review, so it is recorded in the note.

## Literature and provenance

No external claim is load-bearing. Theorem 1 is elementary and proved here; the
`q = 2` case is the `T_p` map from
`algebraic/investigations/completeness-radius.md`. The universal barrier invoked
in Corollary 1.2 is from
`algebraic/investigations/adaptive-moduli-barrier.md`. No citation was fetched,
so nothing here rests on an unverified source.

## Remaining questions

- Algorithms that read raw coefficients are untouched by this note and are where
  the objective lives.
- The multi-row extension of the completeness-radius reduction is open and has a
  different structure; this note does not address it.
- Whether the residual admits any polynomial-time algorithm by a non-residue
  route: open, and this session's evidence is only that the modular family is
  exhausted.

## Integrate before trusting

Re-run the verifier, check Theorems 1 and 2 against `PROTOCOL.md`, then record
in `research/KNOWN-BARRIERS.md` that for every modulus the residual's hard image
has a degenerate residue profile, and in `research/OPEN-PROBLEMS.md` that
residue-based approaches to the residual are exhausted so effort should go to
raw-input methods.
