# Final report

Session 20261129T135512Z-adaptive-moduli-do-not-rescue-residue-views, branch
`research/session/20261129T135512Z-adaptive-moduli-do-not-rescue-residue-views`.
Claims are labeled with `research/PROTOCOL.md` vocabulary. No `P = NP` claim is
made.

## Question and claim

Session 20261129T060748Z recorded as unresolved: "moduli chosen as a function
of the instance values (e.g. M = a_1 + 3)". That phrasing merges two different
models. This session separates them and settles the first.

Claim proved: permitting a residue-only decision procedure to choose its
moduli ADAPTIVELY, as an arbitrary function of the residue answers it has
already received, gives it no additional power. No such procedure decides
Subset Sum.

## Classification

- Theorem (no residue-adaptive procedure decides Subset Sum): proved.
- Adversary size bound, `bitlength(1+L) <= total bits emitted`: proved and
  verified.
- Coverage of per-coordinate moduli, arbitrary answer-dependent selection,
  composite moduli, deferred inspection, and unbounded round counts: proved.
- Value-dependent moduli (`p = a_1 + 3`): explicitly outside the model, with
  the divergence mechanism identified. Unresolved and now correctly scoped.
- Adaptive moduli combined with symmetric-moment queries: unresolved.

## Correctness argument

Fix a residue-adaptive procedure `P`. Run it on `I = ((1,0,...,0), 1)` and
record the moduli `p_1..p_r` it emits, where `r` is finite because `P` halts.
Let `L` be the lcm of the moduli under which coordinate 1 was inspected, or 1
if it never was. Set `I' = ((1+L,0,...,0), 1)`.

Claim 1: `P` follows the same dialogue on `I` and `I'`. By induction on the
round. Both instances share `n` and `t`. If the dialogues agree through round
`i-1`, then `P` emits the same `p_i` and the same coordinate set on both. For
an inspected coordinate `j = 1`, `a'_1 - a_1 = L` and `p_i | L`, so the
residues agree; for `j != 1` both are 0; the target is identical. So round `i`
returns identical answers, and the induction continues. `P` halts on `I'` with
the same transcript and thus the same output.

Claim 2: the correct answers differ. The subset sums of `I` are `{0,1}`, so
target 1 is feasible. Those of `I'` are `{0, 1+L}` with `1+L >= 2 > 1`, so
target 1 is infeasible.

So `P` errs on one of the pair, and `P` was arbitrary.

## Worst-case bit complexity

The construction is only meaningful if the adversary stays the same size. If
`P` emits `r` moduli of bit lengths `b_1..b_r`, then `L` divides `prod p_i`, so
`bitlength(L) <= sum_i b_i`. A procedure running in time `T` emits at most `T`
bits total, hence `bitlength(1+L) <= T`. So for any polynomial-time procedure
on inputs of length `N`, the adversary instance also has polynomial size. No
polynomial bound is assumed in the theorem itself; the bound is only used to
show the adversary is legitimate.

## Computational checks and limitations

`verify_adaptive_moduli.py` exits 0 with exact integer arithmetic. It checks
seven adaptive strategies (fixed primes, answer-dependent selection,
perturbed-coefficient-only, per-coordinate, deferred inspection, composite
moduli, single round), the never-inspected case, the value-dependent sharpness
direction, and the bit-length bound over 1,819 modulus sets. One indexing
defect in the first version of the script is recorded in the note: it tested a
one-indexed name against zero-indexed positions and perturbed the wrong
coefficient. The construction was right; the check was wrong.

Limitations: the simulation is a bug check, not the proof. The theorem covers
residues only. It does not cover procedures that read any raw aggregate, and it
does not cover the combined residue-plus-moment view with adaptive moduli.

## Literature and provenance

No external claim is made in this note, so no citation is load-bearing. The
adversary is the same lcm-aliasing device as the fixed-modulus barrier in
session 20261129T060748Z, extended by an adaptive induction. The nearest
published framing found earlier in this repository was that no source appears
to state the fixed-modulus barrier for Subset Sum; that status is unchanged and
this note does not improve on it.

## Remaining questions

- Do adaptive moduli help when combined with symmetric-moment queries? The
  simple shift changes `s_1`, so a joint adversary needs a different
  construction.
- Raw-value-dependent moduli require reading the raw instance and are outside
  every residue view. They belong to the general raw-input question, not to
  this barrier.
- The primary objective is untouched: no exact deterministic polynomial-time
  algorithm for unrestricted BIP is proposed, and none follows from a negative
  result.

## Integrate before trusting

Re-run `verify_adaptive_moduli.py`, check the induction against
`PROTOCOL.md`, then record in `research/KNOWN-BARRIERS.md` that the
fixed-modulus barrier extends to residue-adaptive moduli, and in
`research/OPEN-PROBLEMS.md` that the open question is now specifically
raw-value-dependent moduli rather than "instance-adaptive" moduli generally.
