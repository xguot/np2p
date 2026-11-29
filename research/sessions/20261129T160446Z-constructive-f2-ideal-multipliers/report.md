# Final report

## Question and conclusion

For a BIP feasibility predicate T(x), infeasibility is equivalent to

    T in I_n = <x_1^2+x_1, ..., x_n^2+x_n> over F_2.

This session developed two constructive circuit transformations and tested
whether either removes the unrestricted decision bottleneck.

**Proved, limited construction:** division by one Boolean generator has a
deterministic O(s)-gate quotient/remainder circuit and a local proof trace.
Sequential division constructs exact Boolean-ideal multipliers plus the
multilinear residual, without materializing its coefficient array. Its
explicit total bound is O(6^n(s+1)) gates and
O(6^n(s+1)(n+log(s+2))) bits. It is exponential in the unrestricted number
of variables.

**Proved, compositional boundary:** local gate equations have polynomial-size
certificates of circuit evaluation. Eliminating gate variables leaves the
input-only assertion T in I_n, which is the original BIP infeasibility
problem.

No polynomial-size unrestricted multiplier constructor, deterministic
residual verifier, or deterministic BIP decision algorithm was established.
The trusted evaluator, exact verifier, reference solver, candidate registry,
and verdict criteria were not modified.

## Classification

- **Proved:** over F_2, a gatewise compiler divides any s-gate arithmetic
  circuit C by one generator x_j^2+x_j and returns Q,A,B with
  C=Q(x_j^2+x_j)+A+B x_j. Its local recurrence trace is deterministically
  verifiable and has O(s) gates.
- **Proved:** repeating the compiler gives
  T=sum_j Q_j(x_j^2+x_j)+R, where R is the unique multilinear polynomial
  agreeing with T on the Boolean cube. T is in I_n exactly when R is zero.
- **Proved:** the explicit repeated compiler has O(6^n(s+1)) output gates;
  no lower bound on every possible circuit normalizer is claimed.
- **Proved:** Boolean gate equations yield O(s^2)-gate identities for
  y_out+T(x). Their elimination leaves T in the input Boolean ideal.
- **Proved:** CUBE-ZERO for F_2 arithmetic circuits is coNP-complete by a
  linear-size CNF reduction; the same reduction works over prime fields.
  A polynomial-size multilinear normalizer over a sufficiently large prime
  field would put this problem in coRP by Schwartz-Zippel; a deterministic
  residual-zero test would imply P=NP.
- **Proved, black-box scope:** cube sampling requires 2^n queries in the
  worst case for feasibility predicates with singleton support.
- **Refuted:** circuit-output idempotence proves the output is zero. The
  counterexample T=x has T^2+T=x^2+x but T is nonzero on the cube.
- **Unresolved:** polynomial-size Boolean-ideal multipliers for all
  infeasible BIP instances; deterministic polynomial-time construction and
  verification; an unrestricted deterministic BIP decision algorithm.

## Correctness arguments

### One-variable circuit division

Fix z=x_j, write g=z^2+z, and treat all other variables as coefficients.
Maintain at every circuit node v the identity

    C_v=Q_v g + A_v+B_v z.

Leaves use (Q,A,B)=(0,c,0) for a constant c, (0,0,1) for z, and (0,y,0)
for another variable y. Addition adds the three components. For a product of
children a,b, define R_a=A_a+B_a z and R_b=A_b+B_b z, then set

    Q = Q_a Q_b g + Q_a R_b + Q_b R_a + B_a B_b,
    A = A_a A_b,
    B = A_a B_b + B_a A_b + B_a B_b.

Expanding the product and using z^2=z+g proves the identity. The degree-less-
than-two remainder is unique and equals

    C|_{z=0} + z(C|_{z=0}+C|_{z=1}).

There are at most 17 new gates per source multiplication, three per source
addition, and two gates for the final remainder. The trace is checked by
recomputing these local recurrences; no polynomial identity test is used for
that step.

### Repeated elimination and the decision residual

Apply one-variable division to C_0=T in x_1,...,x_n in sequence. The exact
identities telescope to

    T=sum_{j=1}^n Q_j(x_j^2+x_j)+C_n.

Each remainder is interpolation in the selected coordinate. Interpolation
preserves degree at most one in coordinates already processed, so C_n is
multilinear. It has the same Boolean values as T. A multilinear polynomial
vanishing on the cube is formally zero: induction on n writes it as
A+x_n B; evaluations at x_n=0 and x_n=1 force A=B=0. Thus the q_j are exact
ideal multipliers on every infeasible input, provided the final residual is
zero. On a feasible input it is nonzero.

The compiler constructs Q_j and C_n for every input; it does not know whether
C_n is zero. Its local trace certifies the decomposition only. Testing the
multilinear residual is exactly the original decision problem.

### Gate-variable composition

For a Boolean circuit, introduce one wire variable y_g per gate and its local
equation e_g=y_g+P_g(parent wires). Let t_g(x) be the semantic value after
substituting prior gate polynomials and d_g=y_g+t_g(x). For NOT, XOR, and AND,
respectively,

    d_g=e_g+d_u,
    d_g=e_g+d_u+d_v,
    d_g=e_g+d_u y_v+t_u d_v.

The last equality follows by expanding in characteristic two. Propagating a
vector of multipliers for the e_g yields y_out+T(x) in the ideal generated by
the local gate equations. The vector has polynomial circuit size (O(s^2)
gates under the direct implementation).

Add Boolean equations for input and gate wires and the output assertion
y_out+1=0. This augmented system is infeasible exactly when T has no
satisfying Boolean input. The gate-equation identity eliminates y_out+T, but
the remaining input-only identity is T in I_n. Local composition alone has
not constructed its multipliers.

### Decision and verification barriers

Given a CNF, for each clause define

    c = 1 + product_{literal L in clause}(1+L),
    T = product_{clauses} c

over F_2. At a Boolean point c is one exactly when the clause is satisfied;
T is nonzero somewhere exactly when the formula is satisfiable. The circuit
uses O(number of literal occurrences) gates. A nonzero point witnesses the
complement of CUBE-ZERO, proving coNP membership; this reduction proves
coNP-hardness.

Suppose a deterministic polynomial-time normalizer produced a polynomial-size
multilinear circuit R over F_p, p>2n, preserving every Boolean value of a BIP
predicate. For nonzero R of degree at most n, the zero probability at a
uniform point of F_p^n is at most n/p. This bound follows by induction on the
number of variables: write R as degree r in the last variable with leading
coefficient R_r. At most (n-r)p^(k-2) prefixes make R_r vanish; they
contribute at most that many times p roots. Other prefixes contribute at
most r roots. Total zeros are at most n p^(k-1). Random evaluation would put
CUBE-ZERO in coRP, hence coNP in coRP. This is a conditional consequence,
not a refutation. A deterministic zero test of R would give P=NP.

A prime p>2n can be found in polynomial time in n: Bertrand's postulate
gives one in (2n+1,4n+2), and trial division over that interval uses
O(n^(3/2) polylog n) bit operations. The cited [Erdős proof of Bertrand's
postulate](https://academicweb.nd.edu/~dgalvin1/pdf/bertrand.pdf) supplies the
external existence claim.

For sampling, fix a bit vector a and let

    delta_a(x)=product_{i:a_i=1} x_i product_{i:a_i=0}(1+x_i).

This has O(n) gates, is one only at a, and is the feasibility predicate of a
BIP instance fixing each variable to a_i. A deterministic black-box sampler
using fewer than 2^n points cannot distinguish the all-zero predicate from
some unqueried delta_a after observing only zeros. With q randomized queries,
averaging over uniform a gives hit probability at most q/2^n. This rules out
polynomial query sampling, not algorithms that exploit the input structure.

## Worst-case bit complexity

Let s_j be the gate count of remainder C_j. The recurrence for affine
remainders costs at most six gates per multiplication, two per addition, and
two output gates, so s_(j+1)<=6s_j+2. The full quotient trace costs at most
17s_j+O(1) gates at stage j. Summing gives O(6^n(s+1)) gates overall. Gate
indices take O(n+log(s+2)) bits, yielding
O(6^n(s+1)(n+log(s+2))) total bits and construction time up to polynomial
overhead. For a BIP input of length L, n and the predicate-circuit size s
are polynomial in L, so the bound is exponential in the unrestricted case.
Over F_2, coefficients have constant bit length.

For a fixed number of variables, or n=O(log L), the construction is
polynomial in L. Unrestricted BIP allows n=Theta(L), and no polynomial bound
is proved. The q circuits plus recurrence trace are not by themselves a NO
certificate until the residual-zero condition is verified.

## Computational checks and limitations

`verify_boolean_elimination.py` uses exact sparse polynomial arithmetic over
F_2. It checked seven small circuit inputs, the telescoping identities,
multilinearity and Boolean-value agreement of each final residual, and an
exact semantic-difference identity for a mixed NOT/XOR/AND gate circuit. It
also reproduces T=x as an idempotence counterexample. One initial test-harness
failure exposed missing zero-padding for predecessor-gate multiplier vectors;
after fixing that harness bug, all exact checks passed. These checks test the
implementation and examples; the universal claims follow from the written
recurrences.

Project checks:

- `python3 -B research/sessions/20261129T160446Z-constructive-f2-ideal-multipliers/verify_boolean_elimination.py`: passed.
- `PYTHONPATH=research/combinatorial/code python3 -m unittest discover -s research/combinatorial/tests -v`: 202 passed, 4 skipped because SciPy is unavailable.
- `python3 -m unittest discover -s tests -v`: 13 passed.
- `python3 -B research/algebraic/experiments/verify_bip_algebra.py`: 105,840 exhaustive tiny signed cases and 600 randomized equality/inequality cases passed.
- `git diff --check`: passed after final edits.

No candidate was registered. No trusted evaluator, exact verifier, reference
solver, or verdict criterion was changed.

## Literature and provenance

- Bertrand's postulate is used only to show that a prime greater than 2n and
  less than 4n+2 exists; trial division then makes this *small-threshold*
  prime selection polynomial in n. See
  [Erdős's proof](https://academicweb.nd.edu/~dgalvin1/pdf/bertrand.pdf).
- Schwartz-Zippel is proved in the decision-barrier argument above; no
  unproved PIT derandomization is assumed.
- The prior Frobenius compiler remains on its separate branch
  `20261129T152232Z-symbolic-bip-circuits-beyond-types` (final commit
  `da946a01`). The ring-correction/block-circuit branch
  `20261129T155455Z` concluded restricted during this investigation (final
  commit `291e39ae`); I reviewed its note and do not merge or alter its
  findings.
- At final review, `20261129T160902Z-compositional-block-certificates` and
  `20261129T162015Z-symbolic-ideal-multipliers` were active in separate
  worktrees. I read their session objectives/status; the first had a
  work-in-progress block-certificate checker and an unfinished report, while
  the second had only just started and also had an unfinished report. Their
  work is not incorporated as established results, and no branch was merged.

## Remaining questions

1. Can an input-sensitive transformation construct polynomial-size
   multipliers for T in I_n on every infeasible unrestricted BIP?
2. Can one normalize a general arithmetic circuit modulo the Boolean ideal
   with deterministic polynomial worst-case gate and bit complexity?
3. Can a deterministic verifier check the final residual without solving the
   coNP-complete cube-zero problem?
4. Can a compact proof trace certify R=0 without a multilinear coefficient
   expansion or a hidden PIT oracle?
5. Does any of these routes yield a deterministic polynomial-time unrestricted
   BIP decision algorithm? No such answer is established here.
