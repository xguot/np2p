# Verification receipts

## Migrated test suite

From the `np2p` repository root:

```sh
PYTHONPATH=research/combinatorial/code \
    python3 -m unittest discover -s research/combinatorial/tests -v
```

Independent post-migration receipt (2026-11-28):

```
Ran 202 tests in 130.694s
OK (skipped=4)
```

The four skips are optional SciPy checks: `test_lp_relax_round_runs`, plus
`test_lp_matches_vertex_enumeration`, `test_milp_matches_brute_force`, and
`test_floating_backend_not_exact` in `TestScipy`. SciPy is not installed.
`code/pyproject.toml` declares it only in the optional `lp` extra; the exact
Python reference and trusted evaluator do not depend on it. No test failed.

## New research certificate

```sh
PYTHONPATH=research/combinatorial/code python3 -m iplp.c8d_refutation
```

Exit status was zero. The output reports a triangle-free graph `H` with 13
vertices, 18 edges, odd-cycle transversal 3 and odd-cycle packing 1; its
private-witness construction has 31 vertices, 54 edges, and 18 triangles.
The displayed odd-cycle minor has determinant 2. The exact upper bound
`Delta=2` uses the unsigned-incidence determinant theorem, not enumeration of
all minors of the full triangle matrix.

## Trusted evaluator and reference path

The following destination files are byte-for-byte equal to the source-main
files:

| File | SHA-256 |
|---|---|
| `code/iplp/evaluator.py` | `4bf0ae6d1348f9659cad3eedf95568e9855b520a1bca15b2626d6539012bb285` |
| `code/iplp/verifier.py` | `821f4e91b54f42be02d226fb7e2ce4693d67b1c6d281902a35a8229620ebe46f` |
| `code/iplp/solvers.py` | `3c95829bcbdf8c5ad7af92885b0f66a6246d5677396adabbfd938fc7dd1f3c39` |

The persistent store matched the source by SHA-256 after the full suite:
`61d481339738fd49a0b807d5896b5d443d3b13f233aadb17acf839969cc4a51e`.

## Source history

`provenance/intprog-history.bundle` passed `git bundle verify` and contains
the complete history with `main` at
`552763bbc08e5fcfd510750a40fe8706ff2124ff`,
`research/codex-c8d` at
`074fae03c83909547f277efef385459be8076765`, and tag
`round4-phase2-base` at
`9cde98379d363023db243640fde5e6fdd463d8ec`. It also records the two checked
out HEADs. The earlier bundle contained only main at `93f6729`; the complete
bundle now supersedes it.

The verified bundle was also cloned as a bare repository in a temporary
directory. `show-ref` returned the three source refs above, and `cat-file`
found all three referenced commit objects.

## References and local dependencies

The three tracked source PDFs hash-match their existing copies under
`research/geometric/references/`; no duplicate copies were added. A Markdown
link scan found zero broken local links across 30 combinatorial research
documents. Searches of the migrated code and tests found no absolute source
paths, `docs/research` paths, or source-worktree imports.
