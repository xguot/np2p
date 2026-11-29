# Resume checkpoint

The session is complete and concluded with outcome `restricted`. Read
`report.md` first, then `notes/ap-representations.md` for the proofs.

State of the work:

- `research/combinatorial/code/iplp/apsets.py` holds the representation:
  `describe_by_step` builds one interval list per residue class modulo a
  chosen step, `extreme_from_classes` answers span-aware extreme queries,
  `describe_trace` and `verify_trace` implement the checkable derivation, and
  `fixed_value_optimum` is the bounded-distinct-value optimizer.
- `research/combinatorial/code/iplp/candidates.py` registers
  `ap_summary_solver`, a thin wrapper over the module.
- `research/combinatorial/tests/test_apsets.py` covers the description, the
  trace, the optimizer, the shape reduction, witness recovery, and the
  separation families.
- `verify_ap_representations.py` is the exact evidence script: 138901
  membership comparisons, 90650 component checks, 1847062 extreme comparisons,
  375 accepted traces against 1260 tampers, 3730 optimizer windows, and the
  candidate evidence including a 1400-column instance checked against a
  bitmask oracle.
- `experiments/ap-representations.json` with `experiments/runs/` is the
  reproducible evaluator record: 55 instances, 55 correct, no counterexamples.

Verified commands at conclusion: the combinatorial suite (221 tests, `OK`, 4
skipped for missing SciPy), the top-level suite (13 tests, `OK`), the algebraic
verifier (105840 exhaustive cases and 600 random instances), the session
verifier (exit 0), and the evaluator run above.

The main mathematical results are in the note: exact description and query
cost in the representation length, the cardinality-versus-length separation
with values 1 and 2^(n-1) at cardinality 2^n, the unconditional 3-AP-free lower
bound for the ternary family, the separated-block family of length two, the
trace certificate bound, and the span-free bounded-distinct-value algorithm.

Open threads: a representation whose primitive is not union with a shift; the
gap between the elementary n^(k-1) bound and a singly exponential dependence on
the number of distinct values; composability of separated blocks; and any
search over snapshots that escapes the ternary bound.

Do not merge this branch without an independent review of the proofs and the
candidate. Nothing here is progress on `P = NP`.
