# Geometric migration verification

These checks validate repository behavior and links, not universal
mathematical claims or complexity bounds. The existing combinatorial
package and trusted evaluator were retained; no duplicate evaluator was
created.

## Passed

- Destination suite:
  PYTHONPATH=research/combinatorial/code python3 -B -m unittest discover -s research/combinatorial/tests -v
  completed with 202 tests run: 198 passed and four optional SciPy tests skipped
  because SciPy is not installed (132.398 seconds).
- Evaluator pipeline self-test completed in an isolated temporary copy of
  the existing combinatorial package and its data. It checked 30 instances
  across nine families: brute_force received 30 correct verdicts;
  intentionally weak candidates produced the expected false-infeasibility,
  wrong-optimum, or unresolved verdicts. The self-test database remained in
  the temporary copy. A direct run against the destination database was
  prevented by the managed read-only mount, so no persisted experiment
  records were changed.
- Algebraic verifier:
  python3 -B research/algebraic/experiments/verify_bip_algebra.py
  passed 105,840 exhaustive tiny signed-BIP cases, 300 random equality
  cases, and 300 random inequality cases.
- Bounded-subdeterminant limit:
  python3 -B research/geometric/experiments/verify_bounded_delta_limit.py
  exited 0 with exact integer arithmetic. It confirmed block-diagonal witness
  determinants `2^m` for `m = 1..6` on disjoint-triangle graphs, the same
  bound on connected variants at `m = 2,3,4`, `Delta = 4` for the
  triangle-free Petersen graph, `Delta = 1` for three bipartite samples,
  `Delta = 2` for `K3`, `C5` and `K5`, and an exhaustive sweep of 33,864
  graphs on 3 to 6 vertices in which all 28,263 non-bipartite cases have an
  odd-cycle minor of absolute determinant 2. These validate the enumerated
  instances; note 18 proves the general statements independently.
- The Codex history bundle verifies as a complete history with ref
  research/codex-c8d at 074fae03c83909547f277efef385459be8076765.
  The existing combinatorial bundle also verifies as complete at its
  recorded main ref.
- The trusted evaluator, verifier, and exact reference solver are byte
  identical to the audited Codex versions. The suite includes the
  candidate-name trust test, which passed.
- The merged repository's 51 Markdown files have no broken relative
  links. The pre-migration destination's 32 Markdown files also had no
  broken relative links.

## Evidence limits

Finite tests only check their inputs. The geometric theorems, literature
claims, and conditional UGC implication rest on the stated proofs and
citations, not on the evaluator. The source Codex checkout lacked raw census
and SQLite records; the destination's existing combinatorial import retains
its own census data. No new large-scale census was run during migration.
