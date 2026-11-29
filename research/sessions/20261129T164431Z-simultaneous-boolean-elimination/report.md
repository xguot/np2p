# Final report

## Question and conclusion

Can simultaneous Boolean-ideal elimination and shared arithmetic-circuit
representations avoid the exponential growth of sequential variable
elimination for unrestricted BIP?

**Proved constructive improvement:** for every `s`-gate arithmetic circuit
`C` over `F_2`, simultaneous interpolation builds its unique multilinear
representative `R` and exact multipliers `Q_i` such that

    C = R + sum_i Q_i (x_i^2+x_i).

The construction uses `O((s+1)2^n)` gates, improves the explicit sequential
`O(6^n(s+1))` bound, and carries a deterministic local division trace. Its
bit complexity is still `2^n poly(s,n)`, so it does not give a polynomial
unrestricted BIP algorithm.

**Representation boundary:** keeping `C` as a circuit over the Boolean
quotient is an `O(s)` representation of its residue class, but deciding if
that class is zero is coNP-complete. The simultaneous algorithm explicitly
constructs the normal form and multipliers; it does not solve the zero test
without the full cube-dependent work.

Dense ANF coefficient tables and fixed-order cofactor DAGs fail as universal
polynomial-size strategies. Their counterexamples do not rule out other
shared arithmetic circuits, and no general circuit lower bound is claimed.

## Classification

- **Proved:** the simultaneous interpolation identity constructs the unique
  multilinear representative and exact Boolean-ideal multipliers for every
  `F_2` arithmetic circuit.
- **Proved:** the gate count is `O((s+1)2^n)`; gate identifiers and local
  traces give `O((s+1)2^n(n+log(s+1)))` output bits and bit operations, up to
  polynomial overhead for the input-circuit encoding.
- **Proved:** the original circuit interpreted in the Boolean quotient is an
  `O(s)` representation; quotient-zero testing is coNP-complete by a
  linear-size CNF reduction.
- **Refuted as an ordinary-circuit shortcut:** writing the global
  multilinearization as one `ML_n` macro gives succinct syntax, but its
  evaluation/verification cost is unaccounted for. A polynomial-time evaluator
  at extension-field points would imply `coNP subseteq coRP`.
- **Proved:** an `O(n)`-gate OR circuit has `2^n-1` nonzero ANF coefficients.
- **Proved:** the fixed-order cofactor DAG for the `O(k)`-gate inner-product
  circuit has at least `2^k` distinct residual functions after its x-prefix.
- **Proved, conditional consequence:** a deterministic polynomial-time
  normalizer producing polynomial-size multilinear circuits with the same
  Boolean values would put `CUBE-ZERO` in `coRP` by extension-field
  Schwartz-Zippel testing, hence `coNP subseteq coRP`. This is not a
  refutation.
- **Refuted:** coefficient-list size or fixed-order cofactor width gives a
  universal polynomial bound on normalizer construction.
- **Unresolved:** whether all such normal forms have polynomial-size ordinary
  arithmetic circuits; whether they can be constructed in deterministic
  polynomial input-bit time; and whether their residuals can be zero-tested
  deterministically in polynomial time.

## Correctness argument

For `a in {0,1}^n`, define `delta_0(z)=1+z`, `delta_1(z)=z`, and
`delta_a(x)=product_i delta_{a_i}(x_i)`. These indicators sum to one and
evaluate as the Kronecker delta on the cube. Therefore

    R(x)=sum_a C(a) delta_a(x)

is multilinear and agrees with `C` on every Boolean point. Uniqueness of the
multilinear representative follows by induction on the variables.

For a fixed assignment `a`, let `F_0^a=C(a)` and
`F_i^a=C(x_1,...,x_i,a_{i+1},...,a_n)`. The telescoping sum

    C(x)+C(a) = sum_i (F_i^a+F_{i-1}^a)

holds over `F_2`. Each summand vanishes when `x_i=a_i`, so write it as
`(x_i+a_i)D_{i,a}`. Compute `D_{i,a}` by dividing `F_i^a` gatewise by
`x_i+a_i` while maintaining `E=(z+c)q+r`, with `r` independent of `z`.
The remainder is exactly `F_{i-1}^a`, since both restrictions are generated
from the same source circuit with the same substitutions. Addition adds
pairs; for multiplication use

    q=(z+c)q_a q_b + q_a r_b + q_b r_a,   r=r_a r_b.

Expansion proves every local recurrence. Since
`delta_u(x_i)(x_i+u)=x_i^2+x_i` and the prefix indicators sum to one, grouping
the full-cube interpolation identity by coordinate gives

    Q_i=sum_{u,b} delta_b^{>i}(x) D_{i,(u,b)},
    C+R=sum_i Q_i(x_i^2+x_i).

This proves the formal decomposition, not just equality on the cube. The
complete derivation is in
[the simultaneous elimination note](../../algebraic/investigations/simultaneous-boolean-elimination.md).

## Worst-case bit complexity

At coordinate `i`, only `2^(n-i+1)` pairs `(a_i,a_{>i})` are needed because
the earlier assignment prefix sums out to one. The total number of quotient
subcircuits is `2^(n+1)-2`. Each quotient trace and its shared remainder
restriction use `O(s+1)` gates. All full-cube and suffix indicator families
use `O(2^n)` shared trie gates. Evaluating `C` on all Boolean assignments
costs `O(s2^n)` bit operations. Hence the total circuit has
`O((s+1)2^n)` gates.

Gate references use `O(n+log(s+1))` bits. Including all local recurrence
traces, output writing and deterministic construction cost
`O((s+1)2^n(n+log(s+1)))` bit operations and bits, up to the polynomial
input-encoding overhead. For BIP, a feasibility circuit has `s=poly(L)` and
`n<=L`; the bound is exponential in the complete input length in the worst
case. It is polynomial for fixed `n` or `n=O(log L)`.

## Construction and identity testing are separate

- The local trace verifies the constructed decomposition deterministically
  in time polynomial in trace size. It avoids PIT for that decomposition.
- An arbitrary proposed equality of formal arithmetic-circuit polynomials
  can be tested randomly over a sufficiently large field/extension using
  Schwartz-Zippel. This tests formal polynomial equality, not equality only
  on Boolean inputs.
- Zero-testing `[C]` in the Boolean quotient asks whether `C` vanishes at all
  Boolean points and is coNP-complete. The formal polynomial `x^2+x` is
  nonzero but has zero quotient class.
- Replacing elimination by a single `ML_n` opcode is a compact program
  description, not a standard arithmetic circuit. A checker must either
  expand/verify its semantics or account for an evaluator for the macro; the
  latter has the same residual-zero consequence.
- If a polynomial-time normalizer produced a polynomial-size multilinear
  circuit `R` preserving Boolean values, `R` would be formally zero exactly
  on `CUBE-ZERO` inputs. Random evaluation over an extension field larger
  than `2n` would then put `CUBE-ZERO` in `coRP`, since `deg(R)<=n`. A
  deterministic zero test of the same outputs would decide `CUBE-ZERO` in
  `P`. The randomized claim uses the Schwartz-Zippel degree and field-size
  bound; see [Schwartz (1980)](https://pages.cs.wisc.edu/~cs787-1/Schwartz1980.pdf).

## Adversarial checks and limitations

The OR family has a compact multilinear circuit `1+product_i(1+x_i)`, but
its coefficient list contains every nonempty squarefree monomial. Thus an
explicit ANF list is not a circuit lower bound. For the inner-product family
`sum_i x_i y_i`, fixing the x-prefix gives `2^k` pairwise distinct linear
forms in y, as witnessed by evaluating at the corresponding unit vector. This
is an exponential lower bound for the specified ordered cofactor DAG, while
the source circuit is already multilinear and linear size.

For any multilinear form `R=sum_S alpha_S x_S`, the top coefficient is
`alpha_[n]=sum_{a in {0,1}^n}R(a)` in `F_2`, by Möbius inversion. A succinct
all-assignments summation node therefore hides parity over the whole cube;
the explicit evaluation enumerates `2^n` assignments, and the node itself
does not provide a polynomial-time coefficient evaluator. These examples
falsify the stated compression candidates only. They do not establish a
lower bound against all arithmetic circuits.

No finite experiment was needed for the universal claims: each follows from
the gate recurrences or explicit function families. No executable candidate
or trusted component was changed, so the repository test suites were not
rerun. The worktree passed `git diff --check` before checkpointing.

## Literature and provenance

- Schwartz's polynomial identity test is used only for formal circuit
  identity testing and the conditional `coRP` consequence; it is not used to
  verify the local division traces or to decide Boolean-quotient zero.
- Reviewed the concluded sequential compiler session
  `20261129T160446Z-constructive-f2-ideal-multipliers` (final commit
  `4d9a6ec`), which proves an `O(6^n(s+1))` explicit bound.
- Reviewed the earlier compact-certificate, circuit-construction, and
  symbolic-beyond-fixed-types reports, including their restrictions and
  refutations.
- At review, `20261129T160902Z-compositional-block-certificates`,
  `20261129T162015Z-symbolic-ideal-multipliers`, and
  `20261129T163911Z-boolean-ideal-multipliers` were separate active
  worktrees. Their incomplete code/status was not incorporated as an
  established result. No session branch was merged.
- No trusted evaluator, verifier, reference solver, candidate registry, or
  verdict criterion was modified.

## Remaining questions

1. Can one construct a standard multilinear arithmetic circuit for every
   Boolean-circuit quotient class in deterministic polynomial input-bit
   time, without producing all cofactors or all truth-table coefficients?
2. Can semantic sharing be certified without a coNP-hard Boolean-cube
   equivalence test?
3. Is there an input-sensitive simultaneous multiplier construction with
   polynomial worst-case bit complexity, or a polynomial-size lower-bound
   family for a suitable unrestricted circuit model?
4. Can residual zero be tested deterministically in polynomial time without
   solving the original BIP feasibility problem?
