"""Candidate algorithm interface, registry, and example candidates.

Example candidates exist only to exercise the framework. They are
labeled clearly and are not research results. New candidate algorithms
subclass CandidateAlgorithm and register with the decorator; the
evaluator never imports this module and treats every candidate as an
opaque object.
"""

from abc import ABC, abstractmethod
from fractions import Fraction
from itertools import combinations, product
from math import lcm

from .model import CandidateResult, Formulation, LPInstance
from .solvers import SCIPY_AVAILABLE, ExactSimplexSolver

REGISTRY = {}


def register(cls):
    """Register a candidate class under its name attribute."""
    REGISTRY[cls.name] = cls
    return cls


def get_candidate(name):
    if name not in REGISTRY:
        raise KeyError(f"unknown candidate {name!r}")
    return REGISTRY[name]()


def list_candidates():
    return sorted(REGISTRY)


class CandidateAlgorithm(ABC):
    """Standardized interface every candidate algorithm implements."""

    name = ""
    description = ""

    @abstractmethod
    def solve(self, instance):
        """Return a CandidateResult for the given IPInstance."""

    def formulations(self, instance):
        """Return Formulation objects produced, for size tracking."""
        return ()


@register
class BruteForceCandidate(CandidateAlgorithm):
    """Example exact baseline: enumerate every binary point."""

    name = "brute_force"
    description = "Example exact baseline using full enumeration."

    def solve(self, instance):
        from .solvers import BruteForceSolver
        result = BruteForceSolver().solve_ip(instance)
        if result.status == "optimal":
            return CandidateResult(status="optimal", x=result.x,
                                   objective=result.objective)
        return CandidateResult(status="infeasible")


@register
class ZeroPointCandidate(CandidateAlgorithm):
    """Example baseline: return the zero vector whenever feasible."""

    name = "zero_point"
    description = ("Example baseline: claim x = 0 with objective 0 "
                   "whenever feasible.")

    def solve(self, instance):
        from .verifier import verify_feasible
        x = tuple([0] * instance.n)
        if verify_feasible(instance, x):
            return CandidateResult(status="optimal", x=x,
                                   objective=Fraction(0))
        return CandidateResult(status="infeasible")


@register
class LPRelaxRoundCandidate(CandidateAlgorithm):
    """Example heuristic: solve the LP relaxation and round. Not exact."""

    name = "lp_relax_round"
    description = ("Example heuristic: round the LP relaxation. "
                   "Deliberately inexact; used to test the evaluator.")

    def solve(self, instance):
        if not SCIPY_AVAILABLE:
            return CandidateResult(status="unknown",
                                   note="scipy backend unavailable")
        from .solvers import ScipySolver
        from .verifier import verify_feasible
        lp = instance.lp_relaxation()
        result = ScipySolver().solve_lp(lp)
        if result.status != "optimal":
            return CandidateResult(status="unknown",
                                   note=f"LP status {result.status}")
        x = tuple(1 if v >= 0.5 else 0 for v in result.x)
        if not verify_feasible(instance, x):
            return CandidateResult(status="unknown", x=None,
                                   note="rounded point infeasible")
        return CandidateResult(
            status="optimal", x=x,
            objective=instance.objective_at(x),
            note="rounded LP relaxation solution",
            formulations=self.formulations(instance),
        )

    def formulations(self, instance):
        lp = instance.lp_relaxation()
        return (Formulation(kind="lp_relaxation", rows=lp.m, cols=lp.n,
                            nnz=lp.nnz,
                            max_abs_coeff=instance.max_abs_coeff()),)


def _interval_residues(lo, hi, p):
    """Return the residues mod p hit by the integer interval [lo, hi]."""
    if hi < lo:
        return ()
    stop = min(hi, lo + p - 1)
    return tuple(set(w % p for w in range(lo, stop + 1)))


def _knapsack_shape(instance):
    """Return the common ratio lambda when c = -lambda a, else None.

    Accept only single-constraint instances whose objective is a
    negative multiple of the row coefficients, so that minimizing
    c x is equivalent to maximizing the row value a x.
    """
    if instance.m != 1:
        return None
    a = instance.A[0]
    lam = None
    for j in range(instance.n):
        if a[j] == 0:
            if instance.c[j] != 0:
                return None
            continue
        ratio = Fraction(-instance.c[j], a[j])
        if ratio <= 0 or (lam is not None and ratio != lam):
            return None
        lam = ratio
    return lam


@register
class JointResidueCertifier(CandidateAlgorithm):
    """One-sided exact infeasibility certificates from joint residues.

    For each pair of rows and each small modulus, count the binary
    points whose two row sums fall in each residue pair, by cyclic
    convolution over Z_p x Z_p. When every residue pair compatible
    with the row bounds has count zero, no binary point satisfies
    both rows, so the instance is infeasible. The certificate is
    sound by construction (Theorem 1 and its lemma) and costs
    O(n p^2) per pair and modulus, hence polynomial time.
    """

    name = "joint_residue_certifier"
    description = (
        "One-sided exact infeasibility certificates from joint residue "
        "class counts over pairs of rows; polynomial time; never "
        "claims infeasibility without a proof."
    )
    PRIMES = (2, 3, 5, 7, 11, 13)
    MAX_PAIRS = 600

    def solve(self, instance):
        m = instance.m
        for i, row in enumerate(instance.A):
            lo = sum(min(0, v) for v in row)
            if lo > instance.b[i]:
                return CandidateResult(
                    status="infeasible",
                    note=f"row {i} minimum {lo} exceeds bound "
                         f"{instance.b[i]}",
                )
        pairs = [(i, j) for i in range(m) for j in range(i + 1, m)]
        pairs = pairs[:self.MAX_PAIRS]
        for p in self.PRIMES:
            for i, j in pairs:
                if self._pair_certificate(instance, i, j, p):
                    return CandidateResult(
                        status="infeasible",
                        note=f"joint residue certificate over rows "
                             f"{i},{j} modulo {p}",
                    )
        return CandidateResult(status="unknown")

    def _pair_certificate(self, instance, i, j, p):
        n = instance.n
        row_i = instance.A[i]
        row_j = instance.A[j]
        counts = {(0, 0): 1}
        for t in range(n):
            shift = (row_i[t] % p, row_j[t] % p)
            updated = dict(counts)
            for key, value in counts.items():
                nxt = ((key[0] + shift[0]) % p,
                       (key[1] + shift[1]) % p)
                updated[nxt] = updated.get(nxt, 0) + value
            counts = updated
        residues_i = _interval_residues(
            sum(min(0, v) for v in row_i), instance.b[i], p)
        residues_j = _interval_residues(
            sum(min(0, v) for v in row_j), instance.b[j], p)
        return all(
            counts.get((r, s), 0) == 0
            for r in residues_i for s in residues_j)


@register
class DftKnapsackSolver(CandidateAlgorithm):
    """Exact knapsack solver via finite-field DFT counting.

    For a single-constraint instance whose objective is a negative
    multiple of the row, count the number of binary points at each
    achievable weight exactly: pick a prime p larger than the weight
    span, a prime q > 2^n with q == 1 (mod p), and a primitive p-th
    root of unity in F_q, then apply Theorem 4. The exact count
    vector decides the optimum and drives witness recovery. Correct
    for every accepted instance; pseudo-polynomial because p grows
    with the coefficient span.
    """

    name = "dft_knapsack_solver"
    description = (
        "Exact knapsack solver via finite-field DFT counting; "
        "pseudo-polynomial, correct on every instance it accepts; "
        "declines with unknown outside the guard limits."
    )
    MAX_N = 22
    MAX_P = 512
    MAX_Q_SCAN = 5000

    def solve(self, instance):
        lam = _knapsack_shape(instance)
        if lam is None:
            return CandidateResult(
                status="unknown",
                note="requires one constraint with c = -lambda a",
            )
        n = instance.n
        if n > self.MAX_N:
            return CandidateResult(status="unknown",
                                   note=f"n={n} above guard")
        a = list(instance.A[0])
        span = sum(abs(v) for v in a)
        p = self._next_prime(span + 1)
        if p > self.MAX_P:
            return CandidateResult(status="unknown",
                                   note=f"prime {p} above guard")
        q, omega = self._field(p, n)
        if q is None:
            return CandidateResult(status="unknown",
                                   note="no suitable field found in scan")
        counts = self._count_vector(a, p, q, omega)
        lo = sum(min(0, v) for v in a)
        hi = sum(max(0, v) for v in a)
        cap = instance.b[0]
        if cap < lo:
            return CandidateResult(status="infeasible",
                                   note="capacity below row minimum")
        best = None
        for w in range(min(cap, hi), lo - 1, -1):
            if counts[w - lo] > 0:
                best = w
                break
        if best is None:
            return CandidateResult(status="infeasible")
        x = self._recover_witness(a, best, p, q, omega)
        return CandidateResult(
            status="optimal", x=tuple(x),
            objective=instance.objective_at(x),
            note=f"DFT counting over F_{q}, p={p}",
        )

    def _next_prime(self, start):
        candidate = max(2, start)
        while not self._is_prime(candidate):
            candidate += 1
        return candidate

    def _is_prime(self, value):
        if value < 2:
            return False
        if value % 2 == 0:
            return value == 2
        d = 3
        while d * d <= value:
            if value % d == 0:
                return False
            d += 2
        return True

    def _field(self, p, n):
        """Return (q, omega) with q prime, q > 2^n, and omega of order p."""
        k = (1 << n) // p
        q = k * p + 1
        while q <= (1 << n):
            q += p
        scanned = 0
        while not self._is_prime(q):
            q += p
            scanned += 1
            if scanned > self.MAX_Q_SCAN:
                return None, None
        factors = self._prime_factors(q - 1)
        for g in range(2, q):
            if all(pow(g, (q - 1) // f, q) != 1 for f in factors):
                omega = pow(g, (q - 1) // p, q)
                if pow(omega, p, q) == 1 and omega != 1:
                    return q, omega
        return None, None

    def _prime_factors(self, value):
        factors = set()
        d = 2
        while d * d <= value:
            while value % d == 0:
                factors.add(d)
                value //= d
            d += 1
        if value > 1:
            factors.add(value)
        return factors

    def _count_vector(self, a, p, q, omega):
        """Return exact counts C(w) for w in the weight span, in F_q."""
        lo = sum(min(0, v) for v in a)
        hi = sum(max(0, v) for v in a)
        bases = [pow(omega, v % p, q) for v in a]
        prods = []
        for k in range(p):
            value = 1
            for base in bases:
                value = value * (1 + pow(base, k, q)) % q
            prods.append(value)
        inv_p = pow(p, q - 2, q)
        counts = [0] * (hi - lo + 1)
        for w in range(lo, hi + 1):
            acc = 0
            cur = 1
            w_inv = pow(omega, (-w) % p, q)
            for k in range(p):
                acc = (acc + prods[k] * cur) % q
                cur = cur * w_inv % q
            counts[w - lo] = acc * inv_p % q
        return counts

    def _recover_witness(self, a, target, p, q, omega):
        """Recover a binary point of weight target from exact counts."""
        n = len(a)
        x = [0] * n
        remaining = target
        for j in range(n):
            if a[j] == 0:
                continue
            suffix = a[j + 1:]
            lo = sum(min(0, v) for v in suffix)
            hi = sum(max(0, v) for v in suffix)
            trial = remaining - a[j]
            count = 0
            if lo <= trial <= hi:
                bases = [pow(omega, v % p, q) for v in suffix]
                inv_p = pow(p, q - 2, q)
                trial_inv = pow(omega, (-trial) % p, q)
                acc = 0
                cur = 1
                for k in range(p):
                    value = 1
                    for base in bases:
                        value = value * (1 + pow(base, k, q)) % q
                    acc = (acc + value * cur) % q
                    cur = cur * trial_inv % q
                count = acc * inv_p % q
            if count > 0:
                x[j] = 1
                remaining = trial
        return x


@register
class SuperincreasingGreedy(CandidateAlgorithm):
    """Exact greedy solve on super-increasing knapsack instances.

    When the row coefficients form a super-increasing sequence, the
    greedy choice of the largest fitting coefficient is provably
    optimal for maximizing the row value under the capacity bound.
    Classical result, included as a rigorous baseline partial result;
    the candidate returns unknown when the sequence is not
    super-increasing, so it is never wrong.
    """

    name = "superincreasing_greedy"
    description = (
        "Exact greedy solve for single-constraint instances with "
        "super-increasing coefficients; provably exact on that class; "
        "unknown otherwise."
    )

    def solve(self, instance):
        lam = _knapsack_shape(instance)
        if lam is None:
            return CandidateResult(status="unknown",
                                   note="requires c = -lambda a")
        n = instance.n
        a = list(instance.A[0])
        if any(v <= 0 for v in a):
            return CandidateResult(status="unknown",
                                   note="coefficients must be positive")
        order = sorted(range(n), key=lambda j: a[j])
        total = 0
        for j in order:
            if a[j] <= total:
                return CandidateResult(
                    status="unknown",
                    note="coefficients not super-increasing",
                )
            total += a[j]
        residual = instance.b[0]
        if residual < 0:
            return CandidateResult(
                status="infeasible",
                note="nonnegative coefficients and negative capacity",
            )
        x = [0] * n
        for j in reversed(order):
            if a[j] <= residual:
                x[j] = 1
                residual -= a[j]
        return CandidateResult(
            status="optimal", x=tuple(x),
            objective=instance.objective_at(x),
            note="greedy on super-increasing coefficients",
        )


def _frac(value):
    """Return the fractional part of a Fraction in [0, 1)."""
    return value - Fraction(value.numerator // value.denominator)


def _integral_binary(x):
    """Check that an LP vertex is a binary point."""
    return x is not None and all(v == 0 or v == 1 for v in x)


def _solve_relaxation(c, rows, rhs, n):
    """Solve the LP over the current row system exactly."""
    lp = LPInstance(c=c, A=tuple(tuple(r) for r in rows),
                    b=tuple(rhs), n=n)
    return ExactSimplexSolver().solve_lp(lp)


@register
class CgClosureSolver(CandidateAlgorithm):
    """Exact LP relaxation with bounded-denominator CG closure rounds.

    Each round adds every Chvatal-Gomory cut whose multiplier vector
    has entries k/D for k in 0..D-1 and whose row combination is
    integral. Every cut is valid for the integer hull, and the LP is
    a relaxation of it, so the candidate answers only when the LP
    proves the answer: infeasible LP implies IP infeasibility, and an
    integral LP optimum is the IP optimum. Sound by construction;
    polynomial for fixed D and row count.
    """

    name = "cg_closure_solver"
    description = (
        "Exact LP relaxation with bounded-denominator Chvatal-Gomory "
        "closure rounds; one-sided: answers only when the rounded LP "
        "proves the integer answer."
    )
    MAX_ROWS = 10
    MAX_ROUNDS = 4
    CUT_BUDGET = 8192

    def solve(self, instance):
        lp = instance.lp_relaxation()
        rows = [list(r) for r in lp.A]
        rhs = list(lp.b)
        notes = []
        for _ in range(self.MAX_ROUNDS):
            result = _solve_relaxation(lp.c, rows, rhs, lp.n)
            if result.status == "infeasible":
                notes.append("LP relaxation infeasible")
                return CandidateResult(status="infeasible",
                                       note="; ".join(notes))
            if result.status == "optimal" and _integral_binary(result.x):
                x = tuple(int(v) for v in result.x)
                notes.append("LP relaxation integral")
                return CandidateResult(
                    status="optimal", x=x,
                    objective=instance.objective_at(x),
                    note="; ".join(notes),
                )
            if len(rows) > self.MAX_ROWS:
                notes.append("row count above CG budget")
                return CandidateResult(status="unknown",
                                       note="; ".join(notes))
            denominator = self._pick_denominator(len(rows))
            if denominator is None:
                notes.append("no denominator fits the cut budget")
                return CandidateResult(status="unknown",
                                       note="; ".join(notes))
            new_rows, new_rhs = self._cg_cuts(rows, rhs, denominator)
            if not new_rows:
                notes.append("no new CG cuts")
                return CandidateResult(status="unknown",
                                       note="; ".join(notes))
            notes.append(
                f"added {len(new_rows)} CG cuts with D={denominator}")
            rows.extend(new_rows)
            rhs.extend(new_rhs)
        notes.append("CG round budget exhausted")
        return CandidateResult(status="unknown", note="; ".join(notes))

    def _pick_denominator(self, m):
        for denominator in (2, 3, 4):
            if denominator ** m <= self.CUT_BUDGET:
                return denominator
        return None

    def _cg_cuts(self, rows, rhs, denominator):
        """Return CG cuts with multiplier entries k/D, k in 0..D-1."""
        m = len(rows)
        n = len(rows[0])
        seen = set()
        new_rows = []
        new_rhs = []
        for combo in product(range(denominator), repeat=m):
            if not any(combo):
                continue
            coeffs = [0] * n
            for i, k in enumerate(combo):
                if k:
                    for j in range(n):
                        coeffs[j] += k * rows[i][j]
            if any(coeffs[j] % denominator != 0 for j in range(n)):
                continue
            cut = tuple(coeffs[j] // denominator for j in range(n))
            total = sum(k * rhs[i] for i, k in enumerate(combo))
            bound = total // denominator
            key = (cut, bound)
            if key in seen:
                continue
            seen.add(key)
            new_rows.append(list(cut))
            new_rhs.append(bound)
        return new_rows, new_rhs


@register
class GomoryCutSolver(CandidateAlgorithm):
    """Exact simplex with Gomory fractional cuts at the LP optimum.

    The cuts are generated from the tableau row of the most
    fractional basic variable, so they are objective-dependent: each
    cut separates the current LP optimum. The tableau cut uses exact
    rational fractional parts; after substituting integral row slacks,
    the row added in the original variables is an integer CG cut. Its
    coefficients are bounded using the current row magnitudes and cut
    count, not just the original matrix determinant. One-sided: answers
    only when the LP proves infeasibility or integral optimality. The
    implementation has a fixed cut budget, and no polynomial bound is
    claimed for its pivot or cut count in a general solver.
    """

    name = "gomory_cut_solver"
    description = (
        "Exact simplex with Gomory fractional cuts at the current LP "
        "optimum; one-sided exact within an iteration budget."
    )
    MAX_CUTS = 32

    def solve(self, instance):
        lp = instance.lp_relaxation()
        rows = [list(r) for r in lp.A]
        rhs = list(lp.b)
        notes = []
        for _ in range(self.MAX_CUTS):
            result = _solve_relaxation(lp.c, rows, rhs, lp.n)
            if result.status == "infeasible":
                notes.append("LP relaxation infeasible")
                return CandidateResult(status="infeasible",
                                       note="; ".join(notes))
            if result.status == "optimal" and _integral_binary(result.x):
                x = tuple(int(v) for v in result.x)
                notes.append("LP relaxation integral")
                return CandidateResult(
                    status="optimal", x=x,
                    objective=instance.objective_at(x),
                    note="; ".join(notes),
                )
            cut = self._gomory_cut(lp, rows, rhs, result)
            if cut is None:
                notes.append("no fractional basic row")
                return CandidateResult(status="unknown",
                                       note="; ".join(notes))
            row, bound = cut
            rows.append(row)
            rhs.append(bound)
            notes.append("added Gomory cut")
        notes.append("cut budget exhausted")
        return CandidateResult(status="unknown", note="; ".join(notes))

    def _gomory_cut(self, lp, rows, rhs, result):
        """Build a Gomory cut from the most fractional basic row."""
        basis = result.info["basis"]
        dictionary = result.info["dictionary"]
        basic_rhs = result.info["rhs"]
        best = None
        for basic in basis:
            value = basic_rhs[basic]
            part = _frac(value)
            if part > 0 and (best is None or part > best[0]):
                best = (part, basic)
        if best is None:
            return None
        frac_rhs = best[0]
        row = dictionary[best[1]]
        coeff = [Fraction(0)] * lp.n
        bound = Fraction(0)
        for var, coeff_value in row.items():
            part = _frac(coeff_value)
            if var >= lp.n + len(rows):
                continue
            if var < lp.n:
                coeff[var] -= part
            else:
                t = var - lp.n
                for j in range(lp.n):
                    coeff[j] += part * rows[t][j]
                bound += part * rhs[t]
        bound -= frac_rhs
        return [c for c in coeff], bound


@register
class ResidueNoCertifier(CandidateAlgorithm):
    """One-sided exact NO certificates for equality subset-sum.

    For an instance a x = t (two rows), count the binary points whose
    weight falls in each residue class modulo a small prime p, by
    exact cyclic convolution over Z_p. When the residue class of t is
    empty, no solution exists and the instance is infeasible: a sound
    certificate. A nonempty class carries no YES information, since
    it may contain only aliased weights t +- k p (Theorem 8 of
    07-audit-o1.md); the candidate then declines. Polynomial time,
    no number-theoretic assumptions, never wrong.
    """

    name = "residue_no_certifier"
    description = (
        "One-sided exact NO certificates for equality subset-sum via "
        "small-prime residue class counts; polynomial time; never wrong."
    )
    PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)

    def solve(self, instance):
        if instance.m != 2:
            return CandidateResult(status="unknown",
                                   note="requires equality form a x = t")
        a = instance.A[0]
        if tuple(-v for v in a) != instance.A[1] \
                or -instance.b[0] != instance.b[1]:
            return CandidateResult(status="unknown",
                                   note="requires equality form a x = t")
        t = instance.b[0]
        if t == 0:
            x = tuple([0] * instance.n)
            return CandidateResult(
                status="optimal", x=x,
                objective=instance.objective_at(x),
                note="zero target attained by the zero vector",
            )
        lo = sum(min(0, v) for v in a)
        hi = sum(max(0, v) for v in a)
        if t < lo or t > hi:
            return CandidateResult(
                status="infeasible",
                note=f"target {t} outside the weight span [{lo}, {hi}]",
            )
        for p in self.PRIMES:
            counts = self._residue_counts(a, p)
            if counts[t % p] == 0:
                return CandidateResult(
                    status="infeasible",
                    note=f"residue class {t % p} modulo {p} empty",
                )
        return CandidateResult(status="unknown",
                               note="no empty residue class found")

    def _residue_counts(self, a, p):
        """Return exact counts of x with a x == r mod p, for each r."""
        counts = {0: 1}
        for value in a:
            shift = value % p
            updated = dict(counts)
            for r, count in counts.items():
                nxt = (r + shift) % p
                updated[nxt] = updated.get(nxt, 0) + count
            counts = updated
        return [counts.get(r, 0) for r in range(p)]


def _covering_shape(instance):
    """Return True when the instance is a triangle covering instance.

    Rows are 0/-1 with exactly three nonzeros and right-hand side -1,
    so row x <= -1 means the three triangle vertices sum to at least
    one. The objective coefficients are nonnegative (deletion
    weights).
    """
    if any(v != -1 for v in instance.b):
        return False
    for row in instance.A:
        if sum(1 for v in row if v != 0) != 3:
            return False
        if any(v not in (0, -1) for v in row):
            return False
    if any(v < 0 for v in instance.c):
        return False
    return True


def _subsets_of(items):
    """Return all subsets of an iterable as tuples."""
    items = list(items)
    out = []
    for size in range(len(items) + 1):
        out.extend(combinations(items, size))
    return out


def _solve_covering_lp(n, rows, rhs, weights):
    """Solve min w x over rows x <= rhs and 0 <= x <= 1 exactly."""
    lp_rows = [tuple(v for v in row) for row in rows]
    lp_rhs = list(rhs)
    for j in range(n):
        row = [0] * n
        row[j] = 1
        lp_rows.append(tuple(row))
        lp_rhs.append(1)
    lp = LPInstance(c=tuple(weights), A=tuple(lp_rows),
                    b=tuple(lp_rhs), n=n)
    return ExactSimplexSolver().solve_lp(lp)


def _integral_01(x):
    """Check that a point is binary."""
    return x is not None and all(v == 0 or v == 1 for v in x)


@register
class TriangleLpCertifier(CandidateAlgorithm):
    """LP-based exact certifier for triangle vertex deletion.

    Solve the covering LP min w x over row x >= 1 and 0 <= x <= 1 in
    exact arithmetic. When the returned vertex is integral it is
    feasible for the IP and, since the LP is a relaxation, the point
    is optimal. Sound unconditionally. Balanced triangle hypergraphs
    are a sufficient completeness class by the
    Fulkerson-Hoffman-Oppenheim theorem. A nonbalanced instance may
    also be answered when the simplex returns an integral optimal
    vertex, but the existence of such a vertex alone is not a
    completeness guarantee.
    """

    name = "triangle_lp_certifier"
    description = (
        "Exact covering LP certifier for triangle vertex deletion; "
        "one-sided: answers optimal only when the LP vertex is "
        "integral, which proves the IP optimum."
    )

    def solve(self, instance):
        if not _covering_shape(instance):
            return CandidateResult(
                status="unknown",
                note="requires triangle covering shape",
            )
        n = instance.n
        if instance.m == 0:
            x = tuple([0] * n)
            return CandidateResult(status="optimal", x=x,
                                   objective=Fraction(0),
                                   note="no triangles")
        try:
            result = _solve_covering_lp(n, instance.A, instance.b,
                                        instance.c)
        except ValueError:
            return CandidateResult(status="unknown",
                                   note="LP pivot budget exceeded")
        if result.status != "optimal":
            return CandidateResult(status="unknown",
                                   note=f"LP status {result.status}")
        if not _integral_01(result.x):
            return CandidateResult(
                status="unknown",
                note="covering LP vertex fractional",
                formulations=self.formulations(instance),
            )
        from .verifier import verify_feasible
        x = tuple(int(v) for v in result.x)
        if not verify_feasible(instance, x):
            return CandidateResult(status="unknown",
                                   note="LP point not feasible")
        return CandidateResult(
            status="optimal", x=x,
            objective=instance.objective_at(x),
            note="integral covering LP vertex proves optimality",
            formulations=self.formulations(instance),
        )

    def formulations(self, instance):
        lp = LPInstance(c=tuple(instance.c),
                        A=tuple(tuple(-v for v in row) for row in instance.A),
                        b=tuple(-v for v in instance.b), n=instance.n)
        return (Formulation(kind="covering_lp", rows=lp.m, cols=lp.n,
                            nnz=lp.nnz, max_abs_coeff=1),)


@register
class TriangleTransversalSolver(CandidateAlgorithm):
    """Branching LP certifier over small vertex sets for TVD.

    For every vertex set X up to the budget and every guess Y of the
    deleted vertices inside X, solve the residual covering LP
    (variables restricted to the complement of X) exactly. Let L be
    the minimum over guesses of w(Y) plus the residual LP value. When
    the minimizing guess has an integral LP optimum, the combined
    point is feasible and has weight L, and L is a lower bound on the
    IP optimum, so the point is optimal. Sound unconditionally;
    complete whenever a special-cycle transversal of size within the
    budget exists, since the residual hypergraphs are then balanced
    and their covering LPs integral (Fulkerson-Hoffman-Oppenheim).
    """

    name = "triangle_transversal_solver"
    description = (
        "Branching LP certifier for triangle vertex deletion over "
        "vertex sets up to a budget; one-sided and exact when it "
        "answers."
    )
    MAX_X_SIZE = 3
    MAX_N = 14
    MAX_ROWS = 24
    MAX_LP_SOLVES = 4000

    def solve(self, instance):
        if not _covering_shape(instance):
            return CandidateResult(
                status="unknown",
                note="requires triangle covering shape",
            )
        n = instance.n
        if instance.m == 0:
            x = tuple([0] * n)
            return CandidateResult(status="optimal", x=x,
                                   objective=Fraction(0),
                                   note="no triangles")
        if n > self.MAX_N:
            return CandidateResult(status="unknown",
                                   note=f"n={n} above branching budget")
        if instance.m > self.MAX_ROWS:
            return CandidateResult(status="unknown",
                                   note="row count above branching budget")
        from .verifier import verify_feasible
        budget = min(self.MAX_X_SIZE, n)
        lp_solves = 0
        for xsize in range(budget + 1):
            for X in combinations(range(n), xsize):
                if lp_solves > self.MAX_LP_SOLVES:
                    return CandidateResult(status="unknown",
                                           note="LP budget exhausted")
                Xset = set(X)
                cols = [j for j in range(n) if j not in Xset]
                weights = [instance.c[j] for j in cols]
                best_total = None
                best_s = None
                best_Y = None
                for Y in _subsets_of(X):
                    Yset = set(Y)
                    rows = []
                    valid = True
                    for row in instance.A:
                        tri = set(j for j, v in enumerate(row) if v)
                        if tri & Yset:
                            continue
                        rest = tri - Xset
                        if not rest:
                            valid = False
                            break
                        rows.append([-1 if j in rest else 0
                                     for j in cols])
                    if not valid:
                        continue
                    try:
                        res = _solve_covering_lp(len(cols), rows,
                                                 [-1] * len(rows), weights)
                    except ValueError:
                        continue
                    lp_solves += 1
                    if res.status != "optimal":
                        continue
                    total = sum(instance.c[j] for j in Y) + res.objective
                    if best_total is None or total < best_total:
                        best_total = total
                        best_Y = tuple(Y)
                        best_s = None if not _integral_01(res.x) else \
                            [cols[j] for j, v in enumerate(res.x) if v]
                if best_total is None or best_s is None:
                    continue
                S = set(best_Y) | set(best_s)
                x = tuple(1 if j in S else 0 for j in range(n))
                if not verify_feasible(instance, x):
                    continue
                if instance.objective_at(x) != best_total:
                    continue
                return CandidateResult(
                    status="optimal", x=x,
                    objective=best_total,
                    note=(f"branching certifier with |X|={xsize} "
                          f"proved optimality by residual LPs"),
                    formulations=self.formulations(instance),
                )
        return CandidateResult(
            status="unknown",
            note="no branching certificate within budget",
            formulations=self.formulations(instance),
        )

    def formulations(self, instance):
        lp = LPInstance(c=tuple(instance.c),
                        A=tuple(tuple(-v for v in row) for row in instance.A),
                        b=tuple(-v for v in instance.b), n=instance.n)
        return (Formulation(kind="covering_lp", rows=lp.m, cols=lp.n,
                            nnz=lp.nnz, max_abs_coeff=1),)


@register
class BooleanIdealCertifier(CandidateAlgorithm):
    """Deterministic Boolean-ideal certificate compiler for LP/equality/carry/treewidth classes.

    One-sided and exact whenever it returns ``optimal`` or ``infeasible``.
    Honest fallback to ``unknown`` on unrestricted hard LP-fractional instances.
    """

    name = "boolean_ideal_certifier"
    description = (
        "Certified LP-integral, F_2 Farkas ideal trace, equality mod-q, "
        "tiny-prime carry ideal, and bounded-treewidth DP/ideal compiler."
    )
    MAX_TW = 7
    MAX_TRACE_N = 8
    MAX_TRACE_ACTIVE_ROWS = 6
    MAX_MODQ_TRACE_N = 6

    def solve(self, instance):
        from .ideal_circuits import (
            compile_farkas_ideal_certificate,
            find_exact_farkas_multipliers,
        )
        from .ideal_solvers import (
            TinyPrimeCarryIdeal,
            compile_mod_q_equality_certificate,
            compile_treewidth_bip,
            extract_equality_system,
            find_mod_q_equality_contradiction,
        )
        from .verifier import verify_feasible

        n = instance.n
        m = instance.m
        A = tuple(tuple(int(v) for v in row) for row in instance.A)
        b = tuple(int(v) for v in instance.b)

        if m == 0:
            x = tuple(1 if instance.c[i] < 0 else 0 for i in range(n))
            if verify_feasible(instance, x):
                return CandidateResult(
                    status="optimal", x=x,
                    objective=instance.objective_at(x),
                    note="unconstrained binary minimization",
                    formulations=self.formulations(instance),
                )

        # 1. Exact LP relaxation
        lp = instance.lp_relaxation()
        try:
            lp_res = ExactSimplexSolver().solve_lp(lp)
        except ValueError:
            lp_res = None

        if lp_res is not None and lp_res.status == "optimal" and _integral_01(lp_res.x):
            x = tuple(int(v) for v in lp_res.x)
            if verify_feasible(instance, x):
                return CandidateResult(
                    status="optimal", x=x,
                    objective=instance.objective_at(x),
                    note="LP relaxation optimal at binary vertex",
                    formulations=self.formulations(instance),
                )

        if lp_res is not None and lp_res.status == "infeasible":
            lam = find_exact_farkas_multipliers(A, b, n)
            if lam is not None:
                active = sum(1 for v in lam if v > 0)
                max_lam = max(lam) if lam else 0
                if n <= self.MAX_TRACE_N and active <= self.MAX_TRACE_ACTIVE_ROWS and max_lam <= 64:
                    cert = compile_farkas_ideal_certificate(A, b, n, lam)
                    if cert is not None and cert.get("trace_verified"):
                        return CandidateResult(
                            status="infeasible",
                            note=(
                                f"F_2 Farkas ideal trace verified "
                                f"(gates={cert['total_gates']}, lines={cert['trace_lines']})"
                            ),
                            formulations=self.formulations(instance),
                        )
                return CandidateResult(
                    status="infeasible",
                    note=f"exact integer Farkas certificate (active_rows={active})",
                    formulations=self.formulations(instance),
                )

        # 2. Certified equality system (mod-q duality + tiny-prime carry ideal)
        eq_rows = extract_equality_system(A, b)
        if eq_rows:
            mc = find_mod_q_equality_contradiction(A, b)
            if mc is not None:
                # Directly verify integer identity on (lam_le, lam_ge) before trusting
                col_le = [sum(mc.lam_le[j] * A[j][i] for j in range(m)) for i in range(n)]
                col_ge = [sum(mc.lam_ge[j] * A[j][i] for j in range(m)) for i in range(n)]
                rhs_le = sum(mc.lam_le[j] * b[j] for j in range(m))
                rhs_ge = sum(mc.lam_ge[j] * b[j] for j in range(m))
                ok_mod = (
                    all(v >= 0 for v in mc.lam_le)
                    and all(v >= 0 for v in mc.lam_ge)
                    and col_le == [mc.q * wi for wi in mc.w]
                    and col_ge == [-mc.q * wi for wi in mc.w]
                    and rhs_le == mc.q * mc.q_star + mc.rem
                    and rhs_ge == -(mc.q * mc.q_star + mc.rem)
                    and (mc.q == 0 or 1 <= mc.rem < mc.q)
                )
                if ok_mod:
                    within_modq_budget = (
                        n <= self.MAX_MODQ_TRACE_N
                        and mc.q <= 19
                        and len(A) <= 10
                        and max((abs(v) for v in mc.w), default=0) <= 64
                        and max((v for v in mc.lam_le + mc.lam_ge), default=0) <= 32
                    )
                    if within_modq_budget:
                        cert = compile_mod_q_equality_certificate(A, b, n, mc)
                        if cert is not None and cert.get("trace_verified"):
                            return CandidateResult(
                                status="infeasible",
                                note=(
                                    f"mod-{mc.q} equality F_2 ideal trace verified "
                                    f"(gates={cert['total_gates']}, lines={cert['trace_lines']})"
                                ),
                                formulations=self.formulations(instance),
                            )
                    return CandidateResult(
                        status="infeasible",
                        note=f"verified mod-{mc.q} equality contradiction (rem={mc.rem})",
                        formulations=self.formulations(instance),
                    )

            carry = TinyPrimeCarryIdeal(
                tuple(er.coeffs for er in eq_rows),
                tuple(er.rhs for er in eq_rows),
                n,
            )
            c_status, _ = carry.solve_linear_and_low_arity()
            if c_status == "infeasible":
                return CandidateResult(
                    status="infeasible",
                    note=f"tiny-prime carry ideal contradiction mod p={carry.p}",
                    formulations=self.formulations(instance),
                )

        # 3. Bounded-treewidth exact DP and compositional ideal compiler
        tw_res = compile_treewidth_bip(
            instance,
            max_tw=self.MAX_TW,
            build_ideal_proof=(n <= 10 and m <= 16),
            max_ideal_tw=4,
        )
        if tw_res is not None:
            if tw_res["status"] == "optimal":
                x = tw_res["x"]
                if verify_feasible(instance, x):
                    return CandidateResult(
                        status="optimal", x=x,
                        objective=tw_res["objective"],
                        note=f"bounded-treewidth exact DP (tw={tw_res['treewidth']})",
                        formulations=self.formulations(instance),
                    )
            elif tw_res["status"] == "infeasible":
                cert = tw_res.get("certificate")
                extra = f", gates={cert['total_gates']}" if cert else ""
                return CandidateResult(
                    status="infeasible",
                    note=f"bounded-treewidth certificate (tw={tw_res['treewidth']}{extra})",
                    formulations=self.formulations(instance),
                )

        return CandidateResult(
            status="unknown",
            note="outside bounded LP/Farkas/equality/carry/treewidth classes",
            formulations=self.formulations(instance),
        )

    def formulations(self, instance):
        lp = instance.lp_relaxation()
        return (Formulation(kind="lp_relaxation", rows=lp.m, cols=lp.n,
                            nnz=lp.nnz, max_abs_coeff=instance.max_abs_coeff()),)


@register
class Stage4CcedCertifier(CandidateAlgorithm):
    """Stage 4 unified synthesis: CCED + Split-and-Reduce + GF(2) symbolic extraction
    + Farkas/Mod-q/treewidth compiled into deterministic F_2 `IdealProofTrace` certificates.

    One-sided and exact whenever it returns ``optimal`` or ``infeasible``.
    Honest fallback to ``unknown`` when state/treewidth budgets are exceeded.
    """

    name = "stage4_cced_certifier"
    description = (
        "Unified Stage-4 compositional elimination-DAG (CCED) with XOR-merged "
        "state wires, SAT-clamping, overlap/completeness-radius ordering, "
        "certified Split-and-Reduce, GF(2) symbolic extraction, and F_2 "
        "IdealProofTrace verification."
    )
    MAX_CCED_STATES = 4096
    MAX_CCED_TRACE_STATES = 32
    MAX_CCED_TRACE_N = 8
    MAX_CCED_TRACE_M = 8
    MAX_TW = 7
    MAX_TRACE_N = 8
    MAX_TRACE_ACTIVE_ROWS = 6
    MAX_MODQ_TRACE_N = 6
    MAX_GF2_TRACE_N = 36

    def solve(self, instance):
        from .ideal_circuits import (
            compile_farkas_ideal_certificate,
            find_exact_farkas_multipliers,
        )
        from .ideal_solvers import (
            TinyPrimeCarryIdeal,
            compile_mod_q_equality_certificate,
            compile_treewidth_bip,
            extract_equality_system,
            find_mod_q_equality_contradiction,
        )
        from .stage4_synthesis import (
            build_cced_dag,
            compile_cced_ideal_certificate,
            compile_gf2_symbolic_extraction_certificate,
            compile_split_and_reduce_certificate,
            detect_affine_shift_split,
        )
        from .verifier import verify_feasible

        n = instance.n
        m = instance.m
        A = tuple(tuple(int(v) for v in row) for row in instance.A)
        b = tuple(int(v) for v in instance.b)

        if m == 0:
            x = tuple(1 if instance.c[i] < 0 else 0 for i in range(n))
            if verify_feasible(instance, x):
                return CandidateResult(
                    status="optimal", x=x,
                    objective=instance.objective_at(x),
                    note="unconstrained binary minimization",
                    formulations=self.formulations(instance),
                )

        # 1. Exact LP relaxation & Farkas IdealProofTrace
        lp = instance.lp_relaxation()
        try:
            lp_res = ExactSimplexSolver().solve_lp(lp)
        except ValueError:
            lp_res = None

        if lp_res is not None and lp_res.status == "optimal" and _integral_01(lp_res.x):
            x = tuple(int(v) for v in lp_res.x)
            if verify_feasible(instance, x):
                return CandidateResult(
                    status="optimal", x=x,
                    objective=instance.objective_at(x),
                    note="LP relaxation optimal at binary vertex",
                    formulations=self.formulations(instance),
                )

        if lp_res is not None and lp_res.status == "infeasible":
            lam = find_exact_farkas_multipliers(A, b, n)
            if lam is not None:
                active = sum(1 for v in lam if v > 0)
                max_lam = max(lam) if lam else 0
                if n <= self.MAX_TRACE_N and active <= self.MAX_TRACE_ACTIVE_ROWS and max_lam <= 64:
                    cert = compile_farkas_ideal_certificate(A, b, n, lam)
                    if cert is not None and cert.get("trace_verified"):
                        return CandidateResult(
                            status="infeasible",
                            note=(
                                f"F_2 Farkas ideal trace verified "
                                f"(gates={cert['total_gates']}, lines={cert['trace_lines']})"
                            ),
                            formulations=self.formulations(instance),
                        )
                return CandidateResult(
                    status="infeasible",
                    note=f"exact integer Farkas certificate (active_rows={active})",
                    formulations=self.formulations(instance),
                )

        # 2. Certified Mod-q equality contradiction
        eq_rows = extract_equality_system(A, b)
        if eq_rows:
            mc = find_mod_q_equality_contradiction(A, b)
            if mc is not None:
                col_le = [sum(mc.lam_le[j] * A[j][i] for j in range(m)) for i in range(n)]
                col_ge = [sum(mc.lam_ge[j] * A[j][i] for j in range(m)) for i in range(n)]
                rhs_le = sum(mc.lam_le[j] * b[j] for j in range(m))
                rhs_ge = sum(mc.lam_ge[j] * b[j] for j in range(m))
                ok_mod = (
                    all(v >= 0 for v in mc.lam_le)
                    and all(v >= 0 for v in mc.lam_ge)
                    and col_le == [mc.q * wi for wi in mc.w]
                    and col_ge == [-mc.q * wi for wi in mc.w]
                    and rhs_le == mc.q * mc.q_star + mc.rem
                    and rhs_ge == -(mc.q * mc.q_star + mc.rem)
                    and (mc.q == 0 or 1 <= mc.rem < mc.q)
                )
                if ok_mod:
                    within_modq = (
                        n <= self.MAX_MODQ_TRACE_N
                        and mc.q <= 19
                        and len(A) <= 10
                        and max((abs(v) for v in mc.w), default=0) <= 64
                        and max((v for v in mc.lam_le + mc.lam_ge), default=0) <= 32
                    )
                    if within_modq:
                        cert = compile_mod_q_equality_certificate(A, b, n, mc)
                        if cert is not None and cert.get("trace_verified"):
                            return CandidateResult(
                                status="infeasible",
                                note=(
                                    f"mod-{mc.q} equality F_2 ideal trace verified "
                                    f"(gates={cert['total_gates']}, lines={cert['trace_lines']})"
                                ),
                                formulations=self.formulations(instance),
                            )
                    return CandidateResult(
                        status="infeasible",
                        note=f"verified mod-{mc.q} equality contradiction (rem={mc.rem})",
                        formulations=self.formulations(instance),
                    )

        # 3. Stage-4 Local Symbolic GF(2) Extraction + Gaussian Elimination
        gf2_res = compile_gf2_symbolic_extraction_certificate(
            A, b, n,
            max_block_vars=4,
            build_ideal_proof=(n <= self.MAX_GF2_TRACE_N and m <= 128),
        )
        if gf2_res is not None and gf2_res["status"] == "infeasible":
            if gf2_res.get("trace_verified"):
                return CandidateResult(
                    status="infeasible",
                    note=(
                        f"GF(2) symbolic extraction F_2 ideal trace verified "
                        f"(eqs={gf2_res['used_equations']}, gates={gf2_res['total_gates']}, "
                        f"lines={gf2_res['trace_lines']})"
                    ),
                    formulations=self.formulations(instance),
                )
            return CandidateResult(
                status="infeasible",
                note=f"GF(2) symbolic extraction contradiction (eqs={gf2_res['used_equations']})",
                formulations=self.formulations(instance),
            )

        # 4. Stage-4 Certified Affine-Shift Split-and-Reduce
        aff_split = detect_affine_shift_split(A, b, n)
        if aff_split is not None:
            build_sr_trace = (n <= 4 and aff_split.base.bit_length() <= 14)
            sr_res = compile_split_and_reduce_certificate(
                A, b, n, aff_split,
                c=instance.c,
                max_states=self.MAX_CCED_STATES,
                build_ideal_proof=build_sr_trace,
            )
            if sr_res is not None:
                if sr_res["status"] == "optimal":
                    x = sr_res["x"]
                    if verify_feasible(instance, x):
                        return CandidateResult(
                            status="optimal", x=x,
                            objective=instance.objective_at(x),
                            note=(
                                f"Split-and-Reduce + CCED optimal "
                                f"(k*={aff_split.k_star}, states={sr_res['cced_states']})"
                            ),
                            formulations=self.formulations(instance),
                        )
                elif sr_res["status"] == "infeasible":
                    extra = (
                        f", gates={sr_res['total_gates']}, lines={sr_res['trace_lines']}"
                        if sr_res.get("trace_verified") else ""
                    )
                    return CandidateResult(
                        status="infeasible",
                        note=(
                            f"Split-and-Reduce + CCED infeasible "
                            f"(k*={aff_split.k_star}, states={sr_res['cced_states']}{extra})"
                        ),
                        formulations=self.formulations(instance),
                    )

        # 5. Stage-4 Unified CCED (XOR-merged DAG + SAT-clamping + overlap + completeness-radius)
        cced_res = build_cced_dag(instance, max_states=self.MAX_CCED_STATES)
        if cced_res.status == "optimal" and cced_res.x is not None:
            if verify_feasible(instance, cced_res.x):
                return CandidateResult(
                    status="optimal", x=cced_res.x,
                    objective=cced_res.objective,
                    note=cced_res.note,
                    formulations=self.formulations(instance),
                )
        elif cced_res.status == "infeasible":
            within_cced_trace = (
                n <= self.MAX_CCED_TRACE_N
                and m <= self.MAX_CCED_TRACE_M
                and cced_res.total_states <= self.MAX_CCED_TRACE_STATES
                and instance.max_abs_coeff().bit_length() <= 16
            )
            if within_cced_trace:
                cert = compile_cced_ideal_certificate(A, b, n, cced_res)
                if cert is not None and cert.get("trace_verified"):
                    return CandidateResult(
                        status="infeasible",
                        note=(
                            f"CCED F_2 ideal trace verified "
                            f"(states={cert['cced_states']}, gates={cert['total_gates']}, "
                            f"lines={cert['trace_lines']})"
                        ),
                        formulations=self.formulations(instance),
                    )
            return CandidateResult(
                status="infeasible",
                note=cced_res.note,
                formulations=self.formulations(instance),
            )

        # 6. Tiny-prime carry filter (for wide multi-row equalities)
        if eq_rows:
            carry = TinyPrimeCarryIdeal(
                tuple(er.coeffs for er in eq_rows),
                tuple(er.rhs for er in eq_rows),
                n,
            )
            c_status, _ = carry.solve_linear_and_low_arity()
            if c_status == "infeasible":
                return CandidateResult(
                    status="infeasible",
                    note=f"tiny-prime carry ideal contradiction mod p={carry.p}",
                    formulations=self.formulations(instance),
                )

        # 7. Bounded-treewidth fallback
        tw_res = compile_treewidth_bip(
            instance,
            max_tw=self.MAX_TW,
            build_ideal_proof=(n <= 10 and m <= 16),
            max_ideal_tw=4,
        )
        if tw_res is not None:
            if tw_res["status"] == "optimal":
                x = tw_res["x"]
                if verify_feasible(instance, x):
                    return CandidateResult(
                        status="optimal", x=x,
                        objective=tw_res["objective"],
                        note=f"bounded-treewidth exact DP (tw={tw_res['treewidth']})",
                        formulations=self.formulations(instance),
                    )
            elif tw_res["status"] == "infeasible":
                cert = tw_res.get("certificate")
                extra = f", gates={cert['total_gates']}" if cert else ""
                return CandidateResult(
                    status="infeasible",
                    note=f"bounded-treewidth certificate (tw={tw_res['treewidth']}{extra})",
                    formulations=self.formulations(instance),
                )

        return CandidateResult(
            status="unknown",
            note="outside bounded Stage-4 CCED/Split/GF(2)/LP/Mod-q/treewidth budgets",
            formulations=self.formulations(instance),
        )

    def formulations(self, instance):
        lp = instance.lp_relaxation()
        return (Formulation(kind="lp_relaxation", rows=lp.m, cols=lp.n,
                            nnz=lp.nnz, max_abs_coeff=instance.max_abs_coeff()),)


@register
class Stage5NonOrderCertifier(CandidateAlgorithm):
    """Stage 5 non-order-based certified reductions compiled into `IdealProofTrace`.

    Applies global non-order-based reductions BEFORE any order-based state DAG:
    1. Exact LP / Farkas IdealProofTrace.
    2. Global carry-free radix / mixed-base unpacking (power-of-2 bit-block &
       arbitrary integer radix) -> exact O(k^3) Birkhoff/Hungarian primal-dual
       & Hall-violator solver, unpacked LP/Farkas, unpacked Mod-q, and unpacked
       local GF(2) symbolic extraction, compiled directly into verified F_2
       `IdealProofTrace` certificates (zero variable order, zero state DAGs).
    3. Direct Mod-q, local GF(2) symbolic extraction, and affine-shift
       Split-and-Reduce.
    4. Bounded Stage-4 CCED / tiny-prime / treewidth fallback with honest
       ``unknown`` outside declared budgets.
    """

    name = "stage5_non_order_certifier"
    description = (
        "Stage 5 non-order-based certified radix/mixed-base unpacking + global "
        "Birkhoff/Hungarian/Hall/LP/Mod-q/GF(2) IdealProofTrace compiler with "
        "bounded Stage-4 fallback; strictly one-sided exact."
    )
    MAX_UNPACK_TRACE_N = 18
    MAX_UNPACK_TRACE_BLOCKS = 10

    def solve(self, instance):
        from .stage5_non_order import solve_via_non_order_unpacking
        from .verifier import verify_feasible

        # Global non-order-based carry-free unpacking + Birkhoff/Hall/LP/Mod-q/GF(2)
        # Try BEFORE Stage-4 LP/CCED so packed J_k (even large k) clears immediately in O(k^3)!
        unp = solve_via_non_order_unpacking(
            instance,
            build_ideal_proof=True,
            max_trace_n=self.MAX_UNPACK_TRACE_N,
            max_trace_blocks=self.MAX_UNPACK_TRACE_BLOCKS,
        )
        if unp is not None:
            if unp["status"] == "optimal" and unp.get("x") is not None:
                x = unp["x"]
                if verify_feasible(instance, x):
                    cert = unp.get("optimality_certificate")
                    extra = (
                        f", opt_trace_lines={cert['trace_lines']}"
                        if (cert and cert.get("trace_verified")) else ""
                    )
                    return CandidateResult(
                        status="optimal", x=x,
                        objective=instance.objective_at(x),
                        note=(
                            f"Stage-5 non-order {unp['method']} "
                            f"(unpacked={unp['num_unpacked_eqs']} eqs{extra})"
                        ),
                        formulations=self.formulations(instance),
                    )
            elif unp["status"] == "infeasible":
                cert = unp.get("certificate")
                extra = (
                    f", F_2 trace verified (gates={cert['total_gates']}, lines={cert['trace_lines']})"
                    if (cert and cert.get("trace_verified")) else ""
                )
                return CandidateResult(
                    status="infeasible",
                    note=(
                        f"Stage-5 non-order {unp['method']} "
                        f"(unpacked={unp['num_unpacked_eqs']} eqs{extra})"
                    ),
                    formulations=self.formulations(instance),
                )

        # Fallback to Stage 4 global + bounded CCED pipeline (LP-Farkas, Mod-q, GF(2), Split, CCED, TW)
        return Stage4CcedCertifier().solve(instance)

    def formulations(self, instance):
        lp = instance.lp_relaxation()
        return (Formulation(kind="lp_relaxation", rows=lp.m, cols=lp.n,
                            nnz=lp.nnz, max_abs_coeff=instance.max_abs_coeff()),)
