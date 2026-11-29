# Adaptivity in the modulus does not rescue the residue view

Session 20261129T135512Z-adaptive-moduli-do-not-rescue-residue-views. Claims
are labeled with the vocabulary of `research/PROTOCOL.md`. No `P = NP` claim is
made.

## What was open

The fixed-modulus barrier in `notes/modular-query-barrier.md` of session
20261129T060748Z rules out any procedure whose view is residues modulo a fixed
finite modulus set. That note recorded two exclusions, and the second is the
subject here:

> Outside the model (unresolved): moduli chosen as a function of the instance
> values (e.g. M = a_1 + 3), and queries that depend on raw values beyond
> residues.

There are two very different things bundled in "instance-dependent moduli", and
they must be separated.

1. **Residue-adaptive moduli.** Each modulus may depend arbitrarily on the
   residue answers already received. The procedure still never sees the raw
   instance, so it cannot compute `a_1 + 3`.
2. **Value-dependent moduli.** A modulus may depend on the raw coefficients,
   for example `p = a_1 + 3`. This is strictly more powerful and is genuinely
   outside any residue view, because computing `a_1 + 3` requires reading
   `a_1`.

This note proves that case 1 gives no additional power, and that case 2 remains
outside the barrier and is a different problem.

## Model

A **residue-adaptive procedure** is a deterministic machine that receives the
item count `n` and target `t`, and then engages in a finite dialogue:

- it emits a modulus `p >= 2`, and a coordinate specification: either all
  coordinates, or a subset of them;
- it receives, for each requested coordinate `i`, the residue `a_i mod p`, and
  also `t mod p`;
- it may then emit another modulus, as an arbitrary function of everything it
  has received so far;
- after finitely many rounds it halts with `YES` or `NO`.

It never receives an item value, a bit of an item, a comparison of an item, or
any function of an item other than residues modulo moduli it has chosen. The
round count and the bit lengths of the moduli may be any functions of `n`, `t`,
and the answers -- no polynomial bound is assumed.

**Theorem (proved).** No residue-adaptive procedure decides Subset Sum.

## Proof

Fix any residue-adaptive procedure `P`. Run `P` on the instance

    I  =  (a, t),   a = (1, 0, ..., 0),   t = 1.

Call the moduli it emits `p_1, ..., p_r`; this list is well defined because `P`
halts. For each `i`, let `S_i` be the set of coordinates `P` requests in round
`i`, and let

    L  =  lcm { p_i : 1 in S_i },

that is, the least common multiple of the moduli under which coordinate 1 was
actually inspected. If coordinate 1 is never inspected, take `L = 1`. `L` is a
positive integer because the list is finite.

Now define the second instance

    I'  =  (a', t),   a' = (1 + L, 0, ..., 0),   t = 1.

**Claim 1.** `P` follows exactly the same dialogue on `I` and `I'`.

Proof by induction on the round. The two instances have the same `n` and the
same `t`. Suppose the dialogues agree through round `i - 1`, so `P` emits the
same `p_i` and the same coordinate set `S_i` on both. For each `j` in `S_i`,
the residues agree:

- if `j = 1`, then `a'_1 - a_1 = L`, and `p_i` divides `L` by construction of
  `L` whenever `1` is in `S_i`, so `a'_1 = a_1 (mod p_i)`;
- if `j != 1`, then `a'_j = a_j = 0`.

The target residues agree since `t` is the same. So round `i` returns identical
answers, and the induction continues. Since `P` halts on `I` after `r` rounds
with the same transcript on `I'`, it halts on `I'` too, with the same output.

**Claim 2.** The correct answers on `I` and `I'` differ.

The subset sums of `I` are `{0, 1}`, so target `1` is feasible and the answer is
`YES`. The subset sums of `I'` are `{0, 1 + L}`, and `1 + L >= 2 > 1`, so
target `1` is infeasible and the answer is `NO`.

By Claim 1, `P` returns the same answer on both; by Claim 2 one of those answers
is wrong. Since `P` was arbitrary, no residue-adaptive procedure decides Subset
Sum. Square.

## Why the adversary stays small

The construction would be vacuous if `1 + L` had super-polynomially many bits
while the procedure ran in polynomial time, because then `I'` would not be a
legitimate instance of the same problem size. It does not. If the procedure
emits `r` moduli whose bit lengths are `b_1, ..., b_r`, then

    bitlength(L)  <=  bitlength(prod p_i)  <=  sum_i b_i,

because the lcm divides the product and the bit length of a product is at most
the sum of the bit lengths. So the adversary's value `1 + L` has bit length at
most the total number of bits the procedure ever wrote down. Running time bounds
that quantity: a procedure that runs in time `T` emits at most `T` bits in
total, hence `bitlength(1 + L) <= T`.

Consequently, for any procedure with a polynomial running time `poly(N)` on
inputs of encoding length `N`, the adversary instance also has polynomial size,
namely `O(poly(N))` bits for the single modified coefficient plus the `n` zeros.
The pair is a legitimate polynomial-size pair, and the barrier applies. This is
what distinguishes the theorem from a triviality: the lcm is not allowed to
blow up, because the procedure's own output budget controls it.

For a concrete instance, six moduli `2, 3, 5, 7, 11, 13` give `L = 30030` and an
adversary value `1 + L = 30031` of 15 bits, against 18 bits spent writing the
moduli. Verified exactly.

## Sharpness: what this does not cover

**Value-dependent moduli remain outside.** Suppose the procedure emits
`p = a_1 + 3`, which requires reading `a_1`. Then on `I'` the modulus is
`a'_1 + 3 = 1 + L + 3`, not `a_1 + 3`, so the dialogues diverge at round one and
Claim 1 fails. This is not a gap in the proof to be patched: such a procedure is
not a residue view at all, because computing the modulus already consumes raw
information. The two cases are genuinely different, and only case 1 is settled
here.

A single raw aggregate can carry enough information to separate the pair. For
`I` and `I'` above the positive weight spans are `1` and `1 + L`, which differ.
So any model that permits even one raw aggregate is outside the barrier, and the
barrier must not be cited against such procedures. This is the same boundary
recorded for the weight span in
`algebraic/investigations/moment-and-residue-barriers.md`.

**Two forms of adaptivity that are also covered.** The proof never uses that the
moduli are the same for different coordinates, nor that the coordinate sets are
nested or monotone. It handles:

- per-coordinate moduli, since `L` is defined over the moduli applied to
  coordinate 1 only, and the modification touches only coordinate 1;
- arbitrary adaptivity, since the induction only needs the *moduli actually
  emitted to be a finite list*, which halting guarantees.

It also does not require the moduli to be prime, or distinct, or of bounded
size, or polynomially many. The only quantitative input is the bit-length bound
used to keep the adversary small.

**The combined residue-plus-moment view is not covered by this proof.** If a
procedure may also query symmetric moments, the adversary must preserve those
moments as well, and the simple shift `a_1 -> a_1 + L` changes `s_1`. Whether an
analogous adaptive-modulus statement holds for the combined view is unresolved
here. The non-adaptive combined case is proved in the 20261129T060748Z session.

## Consequences for the recorded barrier

- The fixed-modulus barrier stands and is strengthened: it holds against every
  finite-modulus view, non-adaptive or residue-adaptive, with no bound on the
  number of queries, the choice of moduli, or the evaluation cost.
- The open question recorded in that session narrows. "Instance-adaptive
  moduli" should be read from now on as "raw-value-dependent moduli". The
  residue-only adaptive case is no longer open.
- Since a raw-value-dependent modulus requires reading the raw instance, the
  remaining question is not about residues at all. It is the general question of
  what a raw-input algorithm can do, which is where the primary objective lives.

## Verification

`verify_adaptive_moduli.py`, exact integer arithmetic:

    python3 -B verify_adaptive_moduli.py     # exit 0

It checks, for seven adaptive strategies including per-coordinate moduli,
answer-dependent selection, composite moduli, deferred inspection, and a single
round, that residues agree on every queried modulus, that the answers differ at
`t = 1`, and that `bitlength(L)` never exceeds the total bit length of the
emitted moduli. It also checks the sharpness direction: a raw-value-dependent
modulus makes the dialogues diverge, and a raw weight span separates the pair.
The bit-length bound was additionally verified over 1,819 modulus sets built
from moduli in `{2,3,4,5,7,9,11,13,16,25,49,121}`.

One defect was found by this verification and is recorded because it is easy to
repeat. The proof names the perturbed coefficient `a_1`, one-indexed, and the
first version of the script tested `1 in coords` against zero-indexed
positions, so it perturbed the wrong coefficient and the transcript check
failed for a strategy that inspects coordinate `0` early. The construction is
correct; the indexing convention was not. The script now names the position
once as `MODIFIED = 0` with a comment, and the failure is kept as a reminder
that a passing proof and a passing test can disagree about which coordinate
they mean.

Only the `bitlength(L) <= sum of bitlengths` step needs checking, since
`transcripts_match` reconstructs the whole adversarial dialogue. The simulation
is a bug check on the construction and the accounting; the theorem is the proof
above.

## Status

- Theorem (no residue-adaptive procedure decides Subset Sum): proved.
- Bit-length accounting keeping the adversary polynomial: proved and verified.
- Correspondence to the halting transcript, per-coordinate moduli, arbitrary
  answer-dependent selection: proved.
- Value-dependent moduli: explicitly outside, with the divergence mechanism
  identified.
- Adaptive moduli combined with moment queries: unresolved.
