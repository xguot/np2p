# C8f: special odd cycles and total unimodularity of triangle matrices

**Status.** C8f is **not resolved here**. This note records three verified
structural facts that sharpen its statement, and an exhaustive finite check
that finds no counterexample through `n = 6`. It corrects a definitional
subtlety that a careless test gets wrong, and it shows that C8f is an
*equivalence*, not an implication.

## 1. The conjecture

From [note 09](../notes/09-theorems-round-4.md), Theorem 9.5 and the paragraph
after it:

> Whether balanced triangle hypergraphs are totally unimodular remains C8f.

Equivalently, in the catalogue of
[note 00](../notes/00-program.md): *no special odd cycle implies TU for
triangle hypergraphs*. Recorded as verified through `n = 7`, open in general.

Let `G` be a graph on `n` vertices and let `A = A_{T(G)}` be its triangle
incidence matrix: one row per triangle of `G`, one column per vertex, and
`A[f, v] = 1` iff `v` is a vertex of triangle `f`. Total unimodularity means
every square submatrix has determinant in `{-1, 0, 1}`.

## 2. Three structural facts

**Fact 2.1 (special odd cycle equals odd hole).** `A` has no special odd cycle
if and only if `A` has no square submatrix of odd order `>= 3` with exactly two
1s in every row and every column.

*Proof.* A special odd cycle of length `k` consists of rows
`T_j = {x_j, x_{j+1}, z_j}` with the `x_j` distinct. Restricting to the
`k` columns `x_1, ..., x_k`, row `T_j` meets exactly `{x_j, x_{j+1}}` provided
`z_j` is not among the `x`'s, so each row has exactly two 1s; each `x_j` lies
in exactly `T_{j-1}` and `T_j`, so each column has exactly two 1s. That is an
odd hole. Conversely, an odd hole on column set `C` gives `|C| = k` odd, each
row meeting `C` in exactly two columns and each column of `C` lying in exactly
two rows. The rows therefore form a 2-regular multigraph on `C`, a disjoint
union of cycles whose total length is odd, so some cycle is odd and yields a
special odd cycle. The witness vertices `z_j` are only required not to lie in
`C`; **they need not be distinct.**

Fact 2.1 matters because the distinctness of witnesses is a natural but wrong
reading. The first version of the probe in
[`probe_c8f_tu.py`](../experiments/probe_c8f_tu.py) required distinct
witnesses and thereby reported `K_4` as a counterexample. That report was
wrong: `K_4` has triangles `{0,1,2}`, `{0,2,3}`, `{0,1,3}`, all three with
witness `0` on the cycle `(1,2,3)`, so it has a special odd cycle and does not
satisfy the hypothesis.

**Fact 2.2 (odd cycles have determinant two).** The `k x k` incidence matrix of
an odd cycle has determinant `2` for `k = 3, 5, 7` (checked exactly), and in
general equals `±2`. Hence an odd hole is a TU violation, so

```text
TU  ==>  no odd hole  ==>  no special odd cycle.
```

**Fact 2.3 (C8f is an equivalence).** By Fact 2.2 total unimodularity implies
the hypothesis of C8f. So C8f asserts the converse and is therefore equivalent
to

```text
A_{T(G)} is totally unimodular   <=>   T(G) has no special odd cycle.
```

All the content is in the direction "no special odd cycle implies TU". The
reverse direction is trivial and gives a cheap one-sided test: any graph with a
special odd cycle is expected to be non-TU, and a graph that is TU is
automatically balanced. This is why the finite check below is organised as
"test TU, and if it fails, check whether the failure is an odd hole".

## 3. Exhaustive check through n = 6

[`probe_c8f_tu.py`](../experiments/probe_c8f_tu.py) enumerates every graph on
`n <= 6` vertices, builds `T(G)` and `A`, tests for an odd hole by Fact 2.1
(exhaustively over odd row-and-column subsets), and runs an exact TU test over
every square submatrix using fraction-free integer determinants, reporting any
`|det| >= 2` with its witnessing rows and columns. Only graphs satisfying the
hypothesis (no odd hole) are TU-tested.

```text
n   graphs   no-odd-hole graphs   C8f refutations
3        8                    1                 0
4       64                   22                 0
5     1024                  570                 0
6    32768                21090                 0
```

The TU scan runs only on the no-odd-hole graphs. In the current output the
"balanced" count is the number of graphs that survive the odd-hole filter, so
the two columns are the same filter by construction; earlier drafts printed
them as two counters, which was a tautology and has been removed.

No graph on at most six vertices has a triangular incidence matrix that is
odd-hole-free but not totally unimodular. This is consistent with the recorded
verification through `n = 7` and extends the independently checked range down
to `n = 3` with a different implementation.

**What this does not show.** It is a finite check, not a proof. It says nothing
about `n >= 7`, and in particular the `n = 7` claim in the source notes was not
re-verified here: the exhaustive TU test over all `2^21` graphs on seven
vertices is too slow in the current pure-Python implementation, because a
`K_4`-free graph on seven vertices can carry twelve triangles and the exact
submatrix scan is cubic in the row count per submatrix.

## 4. Why the conjecture is plausible, and where to attack it

By Fact 2.3, C8f asks whether odd-hole-freeness forces every square submatrix
of `A_{T(G)}` to have determinant in `{-1, 0, 1}`. Three observations bound the
problem.

- **Order three is settled.** Exactly six `3 x 3` `0/1` matrices have
  `|det| = 2`, verified by exhaustive enumeration, and every one has all row
  and column sums equal to two. So every order-three TU violation of a `0/1`
  matrix is an odd hole, and odd-hole-freeness rules out all of them.
- **`K_4` is excluded.** `T(K_4)` has a special odd cycle by Fact 2.1, so a
  balanced triangle hypergraph is `K_4`-free. `K_4`-free graphs have
  `O(n^2)` edges and bounded triangle density per edge, which limits the
  submatrices available.
- **The real risk is order at least four.** A `4 x 4` `0/1` submatrix can have
  determinant `2` without being an odd hole, since the odd-hole condition
  constrains only odd orders. No such submatrix arises from a triangle
  hypergraph in the checked range, but that is exactly the gap a proof must
  close.

A natural proof strategy is Ghouila-Houri: `A` is TU iff for every set of rows
there is a signing `±1` making every column sum lie in `{-1, 0, 1}`. For
triangles, a column is a vertex `v`, and the condition is that the signed
number of chosen triangles through `v` lies in `{-1, 0, 1}`. A vertex lying in
`t` chosen triangles admits such a signing only if the signs can be balanced to
`t mod 2`; parity alone is never an obstruction, so the difficulty is global
consistency, that is, a two-colouring of the chosen triangles with discrepancy
at most one at every vertex. Whether odd-hole-freeness forces such a colouring
is the open question.

## 5. Reproduce

```text
python3 research/combinatorial/experiments/probe_c8f_tu.py --nmax 5
  confirms K_4 is excluded by the corrected hypothesis
python3 research/combinatorial/experiments/probe_c8f_tu.py --nmax 6
  RESULT: no refutation found in the scanned range
python3 -m unittest tests.test_c8f_probe
```

## 6. Verdict

- **C8f broken?** No. No counterexample on `n <= 6`.
- **C8f resolved?** No. It is open, and this note adds no proof.
- **What changed.** C8f is now known to be an equivalence (Fact 2.3) rather
  than an implication; "special odd cycle" is pinned to the odd-hole condition
  with witnesses not required to be distinct (Fact 2.1); and `K_4` is
  clarified to satisfy the negation of the hypothesis, not the hypothesis.
