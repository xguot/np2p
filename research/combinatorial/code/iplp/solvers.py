"""Solver backends and the exact reference.

BruteForceSolver enumerates every binary point and is the exact
reference for all instances up to BRUTE_FORCE_MAX_N variables.
ScipySolver wraps scipy.optimize (HiGHS) when scipy is installed;
its results are floating point and therefore advisory only, never an
exact reference. Other established libraries (or-tools, Gurobi, CBC)
plug in here as additional backends without touching anything else.
"""

from dataclasses import dataclass, field
from fractions import Fraction

from .model import IPInstance, LPInstance

try:
    from scipy.optimize import Bounds, LinearConstraint, linprog, milp
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

BRUTE_FORCE_MAX_N = 20

_reference_cache = {}


@dataclass
class SolverResult:
    status: str
    x: object
    objective: object
    is_exact: bool
    info: dict = field(default_factory=dict)


class SolverBackend:
    """Common interface for IP and LP solver backends."""

    is_exact = False

    def solve_ip(self, instance):
        raise NotImplementedError

    def solve_lp(self, lp):
        raise NotImplementedError


class BruteForceSolver(SolverBackend):
    """Exact reference: enumerate all 2^n binary points."""

    is_exact = True

    def __init__(self, max_n=BRUTE_FORCE_MAX_N):
        self.max_n = max_n

    def solve_ip(self, instance):
        if instance.n > self.max_n:
            raise ValueError(
                f"brute force refuses n={instance.n} > {self.max_n}")
        best = None
        best_x = None
        n = instance.n
        A = instance.A
        b = instance.b
        c = instance.c
        for mask in range(1 << n):
            x = [(mask >> j) & 1 for j in range(n)]
            ok = True
            for i, row in enumerate(A):
                total = 0
                for j in range(n):
                    total += row[j] * x[j]
                if total > b[i]:
                    ok = False
                    break
            if not ok:
                continue
            value = sum(c[j] * x[j] for j in range(n))
            if best is None or value < best:
                best = value
                best_x = x
        if best_x is None:
            return SolverResult(status="infeasible", x=None, objective=None,
                                is_exact=True,
                                info={"points": 1 << n})
        return SolverResult(status="optimal", x=tuple(best_x),
                            objective=Fraction(best), is_exact=True,
                            info={"points": 1 << n})


class ScipySolver(SolverBackend):
    """Wrap scipy.optimize HiGHS for LP and MILP solves.

    Floating point backend. Results are advisory: the evaluator never
    treats them as exact references.
    """

    is_exact = False

    def __init__(self, time_limit=None):
        if not SCIPY_AVAILABLE:
            raise ImportError(
                "scipy is not installed; install the lp extra")
        self.time_limit = time_limit

    def solve_lp(self, lp):
        n = lp.n
        c = [float(v) for v in lp.c]
        if lp.m == 0:
            if any(v < 0 for v in c):
                return SolverResult(status="unbounded", x=None,
                                    objective=None, is_exact=False)
            return SolverResult(status="optimal", x=[0.0] * n,
                                objective=0.0, is_exact=False)
        A = [[float(v) for v in row] for row in lp.A]
        b = [float(v) for v in lp.b]
        res = linprog(c=c, A_ub=A, b_ub=b, bounds=[(0, None)] * n,
                      method="highs", time_limit=self.time_limit)
        if not res.success:
            status = "infeasible" if res.status == 2 else "unknown"
            return SolverResult(status=status, x=None, objective=None,
                                is_exact=False,
                                info={"scipy_status": res.status,
                                      "message": res.message})
        return SolverResult(status="optimal", x=list(res.x),
                            objective=float(res.fun), is_exact=False,
                            info={"scipy_status": res.status})

    def solve_ip(self, instance):
        n = instance.n
        c = [float(v) for v in instance.c]
        A = [[float(v) for v in row] for row in instance.A]
        b = [float(v) for v in instance.b]
        res = milp(
            c=c,
            constraints=LinearConstraint(A, -float("inf"), b),
            integrality=[1] * n,
            bounds=Bounds([0] * n, [1] * n),
            options={"time_limit": self.time_limit}
            if self.time_limit is not None else None,
        )
        if res.status == 2:
            return SolverResult(status="infeasible", x=None, objective=None,
                                is_exact=False,
                                info={"scipy_status": res.status,
                                      "message": res.message})
        if res.status != 0:
            return SolverResult(status="unknown", x=None, objective=None,
                                is_exact=False,
                                info={"scipy_status": res.status,
                                      "message": res.message})
        x = tuple(int(round(v)) for v in res.x)
        return SolverResult(status="optimal", x=x,
                            objective=float(res.fun), is_exact=False,
                            info={"scipy_status": res.status})


class ExactSimplexSolver(SolverBackend):
    """Exact LP solver via two-phase simplex with Bland's rule.

    Solve min c^T x subject to A x <= b and x >= 0 exactly, in
    Fraction arithmetic, so every pivot preserves exactness. Bland's
    rule prevents cycling, so the two phases terminate; the pivot
    budget guards runaway instances. Results are exact for LP
    instances only; the solver refuses integer programs.
    """

    is_exact = True
    MAX_PIVOTS = 20000

    def solve_ip(self, instance):
        raise NotImplementedError("exact simplex solves LPs only")

    def solve_lp(self, lp):
        n = lp.n
        m = lp.m
        if m == 0:
            return SolverResult(status="optimal", x=[Fraction(0)] * n,
                                objective=Fraction(0), is_exact=True,
                                info={})
        rows, rhs, slack_signs = self._prepare(lp)
        basis, table, basic_rhs = self._phase_one(
            n, m, rows, rhs, slack_signs)
        if basis is None:
            return SolverResult(status="infeasible", x=None, objective=None,
                                is_exact=True, info={})
        status, x, objective, info = self._phase_two(
            n, m, basis, table, basic_rhs, lp.c)
        return SolverResult(status=status, x=x, objective=objective,
                            is_exact=True, info=info)

    def _prepare(self, lp):
        """Return rows, rhs, and slack signs normalized for phase one.

        Rows with negative rhs are negated, so every rhs is
        nonnegative. The negated rows carry a surplus variable
        (coefficient -1) instead of a slack (coefficient +1):
        a x <= b with b < 0 becomes (-a) x - s + a_art = -b.
        """
        rows = []
        rhs = []
        slack_signs = []
        for i, row in enumerate(lp.A):
            if Fraction(lp.b[i]) >= 0:
                rows.append([Fraction(v) for v in row])
                rhs.append(Fraction(lp.b[i]))
                slack_signs.append(Fraction(1))
            else:
                rows.append([-Fraction(v) for v in row])
                rhs.append(-Fraction(lp.b[i]))
                slack_signs.append(Fraction(-1))
        return rows, rhs, slack_signs

    def _phase_one(self, n, m, rows, rhs, slack_signs):
        """Minimize the sum of artificials; return a feasible basis.

        Return (basis, table, basic_rhs) where basis lists basic
        variable indices, table maps each basic variable to a dict of
        nonbasic coefficients, and basic_rhs maps basic variables to
        their values. Return (None, None, None) when infeasible.
        """
        total = n + 2 * m
        basis = [n + m + i for i in range(m)]
        table = {}
        basic_rhs = {}
        for i, basic in enumerate(basis):
            row = {}
            for j in range(n):
                if rows[i][j] != 0:
                    row[j] = rows[i][j]
            row[n + i] = slack_signs[i]
            table[basic] = row
            basic_rhs[basic] = rhs[i]
        cost = [Fraction(0)] * (n + m) + [Fraction(1)] * m
        pivots = 0
        while True:
            reduced, _ = self._reduced_costs(basis, table, cost, basic_rhs)
            entering = None
            for var in range(total):
                if var in table:
                    continue
                if reduced[var] < 0:
                    entering = var
                    break
            if entering is None:
                break
            leaving = self._select_leaving(basis, table, basic_rhs,
                                           entering)
            if leaving is None:
                raise ValueError("phase one cannot be unbounded")
            self._pivot(basis, table, basic_rhs, leaving, entering)
            pivots += 1
            if pivots > self.MAX_PIVOTS:
                raise ValueError("simplex pivot budget exceeded")
        value = sum(basic_rhs[b] for b in basis if b >= n + m)
        if value > 0:
            return None, None, None
        basis, table, basic_rhs = self._drop_artificials(
            n, m, basis, table, basic_rhs)
        return basis, table, basic_rhs

    def _drop_artificials(self, n, m, basis, table, basic_rhs):
        """Pivot artificials out of the basis; drop redundant rows."""
        while True:
            artificial = None
            for basic in basis:
                if basic >= n + m:
                    artificial = basic
                    break
            if artificial is None:
                return basis, table, basic_rhs
            pivot_out = None
            for var, coeff in table[artificial].items():
                if coeff != 0:
                    pivot_out = var
                    break
            if pivot_out is None:
                basis.remove(artificial)
                del table[artificial]
                del basic_rhs[artificial]
                continue
            self._pivot(basis, table, basic_rhs, artificial, pivot_out)

    def _phase_two(self, n, m, basis, table, basic_rhs, c):
        """Optimize the original objective from a feasible basis."""
        total = n + 2 * m
        cost = [Fraction(0)] * total
        for j in range(n):
            cost[j] = Fraction(c[j])
        pivots = 0
        while True:
            reduced, _ = self._reduced_costs(basis, table, cost, basic_rhs)
            entering = None
            for var in range(n + m):
                if var in table:
                    continue
                if reduced[var] < 0:
                    entering = var
                    break
            if entering is None:
                break
            leaving = self._select_leaving(basis, table, basic_rhs,
                                           entering)
            if leaving is None:
                return "unbounded", None, None, {}
            self._pivot(basis, table, basic_rhs, leaving, entering)
            pivots += 1
            if pivots > self.MAX_PIVOTS:
                raise ValueError("simplex pivot budget exceeded")
        x = [Fraction(0)] * n
        for j in range(n):
            if j in basic_rhs:
                x[j] = basic_rhs[j]
        _, objective = self._reduced_costs(basis, table, cost, basic_rhs)
        info = {
            "basis": list(basis),
            "dictionary": {b: dict(table[b]) for b in basis},
            "rhs": dict(basic_rhs),
        }
        return "optimal", tuple(x), objective, info

    def _reduced_costs(self, basis, table, cost, basic_rhs):
        """Return reduced costs and the current objective value."""
        reduced = {}
        objective = Fraction(0)
        for basic in basis:
            factor = cost[basic]
            objective += factor * basic_rhs[basic]
            for var, coeff in table[basic].items():
                reduced[var] = reduced.get(var, Fraction(0)) \
                    - factor * coeff
        for var, value in enumerate(cost):
            if var in table:
                continue
            reduced[var] = reduced.get(var, Fraction(0)) + value
        return reduced, objective

    def _select_leaving(self, basis, table, basic_rhs, entering):
        """Apply Bland's rule: smallest index among minimal ratios."""
        best = None
        best_ratio = None
        for basic in basis:
            coeff = table[basic].get(entering, Fraction(0))
            if coeff <= 0:
                continue
            ratio = basic_rhs[basic] / coeff
            if best_ratio is None or ratio < best_ratio or (
                    ratio == best_ratio and basic < best):
                best = basic
                best_ratio = ratio
        return best

    def _pivot(self, basis, table, basic_rhs, leaving, entering):
        """Swap the leaving basic variable for the entering one."""
        pivot = table[leaving][entering]
        new_row = {}
        for var, coeff in table[leaving].items():
            if var != entering:
                new_row[var] = coeff / pivot
        new_row[leaving] = Fraction(1) / pivot
        new_rhs = basic_rhs[leaving] / pivot
        for basic in list(basis):
            if basic == leaving:
                continue
            updated = dict(table[basic])
            factor = updated.pop(entering, Fraction(0))
            if factor != 0:
                for var, coeff in new_row.items():
                    if var == leaving:
                        continue
                    updated[var] = updated.get(var, Fraction(0)) \
                        - factor * coeff
                updated[leaving] = updated.get(leaving, Fraction(0)) \
                    - factor / pivot
                basic_rhs[basic] = basic_rhs[basic] - factor * new_rhs
            table[basic] = updated
        table[entering] = new_row
        basic_rhs[entering] = new_rhs
        del table[leaving]
        del basic_rhs[leaving]
        basis[basis.index(leaving)] = entering


def default_reference_solver(instance):
    """Pick the reference for an instance: exact when feasible."""
    if instance.n <= BRUTE_FORCE_MAX_N:
        return BruteForceSolver()
    if SCIPY_AVAILABLE:
        return ScipySolver()
    return None


def reference_solution(instance):
    """Return the cached reference solution for an instance."""
    key = instance.sha256()
    if key not in _reference_cache:
        solver = default_reference_solver(instance)
        _reference_cache[key] = solver.solve_ip(instance) if solver else None
    return _reference_cache[key]
