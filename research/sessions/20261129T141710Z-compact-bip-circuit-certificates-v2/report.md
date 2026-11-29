# Final report

## Question and result

This session investigated arithmetic-circuit representations of exact BIP
infeasibility certificates, with separate obligations for existence, size,
construction, verification, and decision.

**Main result (proved, restricted):** if a BIP constraint matrix has at most
`q` distinct column vectors for a fixed constant `q`, a deterministic
`L^{O(q)}`-bit algorithm decides feasibility, returns a binary witness on YES,
and on NO constructs a polynomial-size Boolean-ideal identity for an
input-derived violation polynomial, with the inverse circuit and every
Boolean-ideal multiplier. The certificate package includes the exact table
and interpolation trace linking that polynomial to the BIP. This is a
fixed-column-type result, not an unrestricted BIP algorithm.
For this class the identity uses an interpolated violation polynomial V; the
certificate package includes its exact derivation from the input table, which
ensures V vanishes on Boolean assignments exactly when the BIP constraints
are feasible. Thus the identity is not presented as a generic IPS refutation
using the original inequalities as generators.

The subfamily `2x_1+3x_2+2(x_3+...+x_n)=1` has an `O(n^3)`-gate construction
despite its unique multilinear inverse having `2^n` nonzero monomials. This
proves that expanded support is not a circuit-size lower bound.

No unrestricted BIP algorithm or universal polynomial-size certificate bound
was obtained. The illustrative `(2,3,2,...,2)` family is always infeasible;
the broader fixed-column-type class has both YES and NO instances but is solved
by its polynomial count-grid enumeration. The unrestricted polynomial-size
existence, deterministic verification, and construction questions remain
unresolved.

## Classification

- **Proved:** for every infeasible Boolean equality system, the sum of squared
  integer residuals is a unit in the Boolean quotient ring, giving an exact
  Boolean-ideal certificate. Truth-table interpolation and monomial reduction
  construct one in exponential time and size.
- **Proved:** the symmetric family above has a polynomial-size full identity
  and deterministic polynomial-time construction. Correctness follows from
  exact Lagrange interpolation and the elementary-symmetric recurrence in
  [`compact-circuit-certificates.md`](../../algebraic/investigations/compact-circuit-certificates.md).
- **Proved, restricted:** for any fixed number q of distinct columns in the
  BIP matrix, enumerating the type counts gives a deterministic polynomial-bit
  feasibility algorithm. On NO instances, tensor-grid interpolation and exact
  monic division construct a polynomial-size Boolean-ideal identity for a
  derived violation polynomial V. The structured certificate also includes
  the exact input-to-V derivation, checked by replaying the constructor. When
  q grows with the input, this bound may be exponential.
- **Proved implication:** polynomial-size no-certificates with a deterministic
  polynomial-time sound verifier imply `NP=coNP`; a total polynomial-time
  constructor plus such verification implies `P=NP`.
- **Refuted:** a standalone `1/G` division expression is not an answer-free
  construction; it is defined on the whole Boolean cube exactly for NO
  instances, and it omits the Boolean-ideal multipliers.
- **Refuted as a full certificate:** the Fermat candidate `h=G^(p-2)` alone
  fails on a feasible equation. On a NO instance with a supplied prime above
  the computable polynomial-bit bound `B` for `G`, it gives a small pointwise
  multiplier, but compact construction
  of the required `q_i` remains unresolved.
- **Externally established:** generic IPS certificates are complete without a
  size bound by Nullstellensatz; the standard circuit verifier uses
  randomized PIT. The deterministic verification requirement remains
  separate.
- **Conditional:** under `VP != VNP`, Hrubeš proves that some polynomial-time
  computable Boolean functions have multilinearizations requiring
  superpolynomial arithmetic circuits. This is a warning about generic
  multilinearization, not a lower bound for the specific BIP inverse here.
- **Unresolved:** whether all infeasible BIP instances have polynomial-size
  arithmetic-circuit certificates; whether such certificates can be
  deterministically verified or constructed in polynomial bit time.

## Correctness argument and candidate audit

For a BIP equality encoding `F_j(u)=0` on the Boolean cube, set
`G=sum_j F_j^2`. The quotient by `u_i^2-u_i` is isomorphic to the algebra of
all rational-valued functions on `{0,1}^N`. Thus `G` is invertible iff it
vanishes nowhere on the cube, which for integer residuals is equivalent to
infeasibility. Its unique multilinear inverse `h` satisfies `Gh-1` in the
Boolean ideal. This proves completeness but not compactness or construction.

The restricted construction sets `y=sum_i w_i`, interpolates `H_0,H_1` on
`0,...,m`, and defines `h=H_0(y)+z(H_1(y)-H_0(y))`. The residual is reduced to
`((1-z)c_0+zc_1)R(y)+3(z^2-z)(H_1-H_0)`, where
`R(y)=product_{k=0}^m(y-k)`. The recurrences for the elementary symmetric
polynomials express `R(y)` as `sum_i Q_{i,m+1}(w)(w_i^2-w_i)`. Substitution
gives the full identity with explicit multipliers. The complete proof and
recurrences are in the linked algebraic note.

For the fixed-column-type theorem, group equal columns and enumerate the
Cartesian grid of counts. On each count vector, compute the sum of squared
positive row violations. If all grid values are positive, interpolate both
that table as a polynomial V and its pointwise reciprocal. V equals the
violation value on every Boolean assignment, so V=0 is equivalent to BIP
feasibility. Their product minus one vanishes on the count grid, hence is a sum
of multiples of its univariate grid polynomials. Each grid polynomial is
itself an explicit combination of the Boolean axioms in its column group.
Tensor interpolation, dense division, and the elementary-symmetric
recurrences give an identity for V, while the exact table/interpolation
construction links V to the input. All dimensions and bit lengths are
polynomial for fixed q.

The Fermat candidate is deliberately left unresolved at the full-certificate
step. Repeated squaring gives a short circuit for `h=G^(p-2)` when a prime is
supplied above the computable bound `B`, but a feasible witness has `G=0`, so
`G^(p-1)-1=-1 mod p`. Even on NO inputs, a valid proof
must also supply circuits `q_i` for the formal Boolean-ideal identity; no
polynomial construction for those multipliers was found.

## Worst-case bit complexity

For the explicit two-type family, each Lagrange denominator has `O(m log m)` bits.
Each numerator-product coefficient has `O(m log m)` bits, and adding the
`m+1` rational terms gives a conservative `O(m^2 log m)` bit bound on every
coefficient of `H_0,H_1`. Exact interpolation therefore takes polynomial bit
time. The `H_e` Horner circuits are linear size. Recomputing all elementary
symmetric circuits with each variable omitted costs `O(m^3)` gates; all
`Q_i` recurrences cost `O(m^2)` more. Factorials have `O(m log m)` bits.
The output contains `O(m^3)` gates and polynomial-bit constants, hence has
polynomial encoding length and is produced in polynomial worst-case bit time.

For a general fixed-`q` matrix, the count grid has at most `(n+1)^q` points.
The tensor interpolation polynomials and their product have at most
`(2n+1)^q` dense coefficients. Each interpolation, division, and multiplier
construction uses `L^{O(q)}` exact rational bit operations and outputs
`L^{O(q)}` circuit bits. Thus this is polynomial in the complete binary input
length for every fixed q. With distinct powers of two in a one-row instance,
`q=n` and the grid has `2^n` points; this falsifies any claim that this
particular count-grid algorithm is polynomial uniformly in q, without
refuting other algorithms.

For unrestricted BIP, the direct inverse uses `2^N` Boolean points and
exponential total encoding length, although each individual reciprocal has
polynomial bit length. The BIP slack encoding has `N=poly(L)`, so this remains
exponential in the complete binary input length `L`.

## Computational checks and limitations

The exact session checker is
[`verify_compact_circuit_certificates.py`](verify_compact_circuit_certificates.py).
It generated the DAG circuits and expanded their outputs over `Q` for
`m=1,...,7`, verifying the formal identity and every Boolean inverse value.
It also reproduced the Fermat h-only failure on the feasible equation `x+y=1`
over `F_11`, where `p=11` exceeds the computable bound `B=9`. The observed
gate counts were `42, 83, 146, 237, 362, 527, 738` for `m=1,...,7`; these are
finite implementation checks, not the complexity
proof. The symbolic recurrence proves the identity for all `m`.

Project regression checks and the separate algebraic verifier are recorded
below. The combinatorial suite passed 202 tests with four SciPy-dependent
skips; the top-level suite passed 14 tests with no skips. The separate
`verify_bip_algebra.py` checker passed 105,840 exhaustive tiny signed cases,
300 random equality cases, 300 random inequality cases, and its stored
counterexample witnesses. `git diff --check` passed. These checks can expose
implementation errors but do not establish the universal theorem.

No edits were made to the trusted evaluator, verifier, exact reference solver,
candidate registry, or verdict criteria. No candidate was registered because
the new code is a session-local certificate checker, not a general BIP solver.

## Literature and provenance

- Grochow and Pitassi, “Circuit Complexity, Proof Complexity, and Polynomial
  Identity Testing: The Ideal Proof System,” *JACM* (2016): Nullstellensatz
  completeness without a size bound and generic randomized-PIT verification.
  [Primary paper](https://www.cs.toronto.edu/~toni/Papers/jacm-gp.pdf).
- Hrubeš, “On Hardness of Multilinearization and VNP-Completeness in
  Characteristic 2,” ECCC TR15-067 (2015), journal version 2016: the stated
  `VP != VNP`-conditional multilinearization barrier.
  [Primary report](https://eccc.weizmann.ac.il/report/2015/067/).
- The exact dense-support result and its proof are retained in prior session
  `20261129T133305Z` and the already established
  [`certificate-limits.md`](../../algebraic/investigations/certificate-limits.md).
  This session preserves the distinction between monomial support and circuit
  size instead of repeating the prior lower bound.
- Reviewed the prior session branches `20261129T060748Z-p-np-overnight`,
  `20261129T133305Z-dual-certificate-frontier`,
  `20261129T140645Z-compact-bip-circuit-certificates`,
  `20261129T134900Z-bounded-delta-cannot-capture-np-hardness`, and
  `20261129T135512Z-adaptive-moduli-do-not-rescue-residue-views`. The latter
  two are separate combinatorial barrier results and do not address the
  algebraic circuit construction here. Earlier compact-certificate wording in
  `certificate-limits.md` was corrected on this branch: `1/f` is not the only
  compact description, and only its answer-dependent validity is established.
  This session started from clean commit
  `d6a6ad40086fc6d675483282425c338c1f344279` on branch
  `research/20261129-0125-overnight` and did not merge any session branch.

## Remaining questions

1. Is there any uniform polynomial-size circuit certificate system for all
   BIP no-instances with a deterministic polynomial-time verifier? If so, it
   implies `NP=coNP`.
2. Can the finite-field Fermat multiplier be accompanied by polynomial-size,
   efficiently constructed Boolean-ideal multipliers, with a supplied prime
   above the computable bound and all bit costs included?
3. Can the fixed-column-type construction be improved when the number of
   distinct columns grows with the input, or does a different representation
   avoid the `(n+1)^q` grid? The powers-of-two instance defeats this grid method
   but gives no lower bound against other algorithms.
4. Can any proposed unrestricted constructor avoid already deciding BIP in
   disguise? By the certificate implication above, a successful deterministic
   construction plus sound verification yields `P=NP`.


## Additional branch review and implementation scope

The repository had seven other session branches at final review. In addition
to the five branches already discussed above, I read the reports and
checkpoints for sessions 20261129T142554Z-residue-views-cannot-see-the-residual
and 20261129T144243Z-summary-compression-floor. They concern residue-based
views and one-pass subset-sum summaries, respectively, and do not alter the
algebraic certificate result. The current session is the eighth branch. The
exact script implements only the symmetric-family construction from Theorem 2;
Theorem 3's general fixed-q algorithm is a proved exact coefficient
construction, not an empirically tested generic implementation.
