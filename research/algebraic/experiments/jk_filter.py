#!/usr/bin/env python3
"""J_k benchmark gate for candidate BIP algorithms.

J_k is a permutation-matrix instance. It has k^2 Boolean cells x_{ij}, one
exact equality

    sum_{i,j} (B^i + B^{k+j}) x_{ij} = sum_{u=0}^{2k-1} B^u,
    B = 2^ceil(log2(k+1)) > k,

and zero objective, encoded as the two inequalities a.x <= t and -a.x <= -t.
The base-B digits cannot carry, so a point is feasible exactly when its
1-cells form a permutation matrix. The identity permutation is a witness.

The family is polynomial-time solvable by assignment, yet every exact
order-based prefix summary needs 2^Omega(k) states in every order (Stage 5).
The gate therefore gives a fast rejection test: a candidate that constructs
prefix states, a layered cut-rank program, or a bounded-auxiliary extension
will slow down exponentially, while a candidate that uses the global
matching structure can pass.

This module is standalone. It does not import the trusted evaluator, the
candidate registry, or the reference solver. `to_ip_instance` lazily imports
the public model only when an evaluator-compatible instance is requested.

Usage:

    python3 jk_filter.py --k 8 --rank
    python3 jk_filter.py --k 8 --rank --order random --seed 3
    python3 jk_filter.py --self-test
    python3 jk_filter.py --candidate mymodule:my_solver --k 8 --timeout 30
    python3 jk_filter.py --sweep mymodule:my_solver --kmin 3 --kmax 12
"""

from __future__ import annotations

import argparse
import importlib
import itertools
import random
import signal
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from math import comb

VARIANTS = ("feasible", "infeasible")
ORDERS = ("rowmajor", "colmajor", "diagonal", "random")
MAX_EXACT_RANK_K = 11


@dataclass(frozen=True)
class JkInstance:
    """A J_k instance in a lightweight form."""

    k: int
    variant: str
    n: int
    radix: int
    weights: tuple
    target: int
    A: tuple
    b: tuple
    c: tuple

    def length(self):
        """Return the complete binary encoding length of the instance."""
        bits = 0
        for value in (*self.b, *self.c, *[v for row in self.A for v in row]):
            bits += (value.bit_length() + 1) if value != 0 else 1
        return bits

    def as_dict(self):
        """Return the plain-data form handed to a candidate function."""
        return {
            "k": self.k,
            "variant": self.variant,
            "n": self.n,
            "radix": self.radix,
            "weights": list(self.weights),
            "target": self.target,
            "A": [list(row) for row in self.A],
            "b": list(self.b),
            "c": list(self.c),
        }


def radix_for(k):
    """Return the smallest power of two greater than k."""
    return 1 << (k + 1).bit_length()


def build(k, variant="feasible"):
    """Build J_k or its infeasible relative.

    The infeasible relative subtracts B^k from the target, zeroing the digit
    of column 0. Then no cell may occupy column 0, every row still needs one
    selected cell, and the remaining k-1 columns can host at most k-1 cells,
    so the instance is infeasible.
    """
    if k < 1:
        raise ValueError("k must be positive")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {VARIANTS}")
    radix = radix_for(k)
    n = k * k
    weights = tuple(
        radix**i + radix ** (k + j) for i in range(k) for j in range(k)
    )
    target = sum(radix**u for u in range(2 * k))
    if variant == "infeasible":
        target -= radix**k
        if target < 0:
            raise ValueError("infeasible variant target is negative")
    A = (weights, tuple(-weight for weight in weights))
    b = (target, -target)
    c = tuple(0 for _ in range(n))
    return JkInstance(k=k, variant=variant, n=n, radix=radix,
                      weights=weights, target=target, A=A, b=b, c=c)


def identity_cells(k):
    """Return the identity permutation as a set of cell indices."""
    return {i * k + i for i in range(k)}


def cells_to_assignment(cells, k):
    """Return the 0/1 assignment for a set of row-major cell indices."""
    return tuple(1 if index in cells else 0 for index in range(k * k))


def witness(k):
    """Return the identity-permutation witness for feasible J_k."""
    return cells_to_assignment(identity_cells(k), k)


def row_sums(assignment, k):
    """Return the row sums of the k x k cell matrix."""
    return [sum(assignment[i * k + j] for j in range(k)) for i in range(k)]


def column_sums(assignment, k):
    """Return the column sums of the k x k cell matrix."""
    return [sum(assignment[i * k + j] for i in range(k)) for j in range(k)]


def is_permutation(assignment, k):
    """Return True when the assignment is a permutation matrix."""
    if len(assignment) != k * k:
        return False
    if any(value not in (0, 1) for value in assignment):
        return False
    return (all(value == 1 for value in row_sums(assignment, k)) and
            all(value == 1 for value in column_sums(assignment, k)))


def objective(assignment, costs=None):
    """Return the linear objective value of an assignment."""
    if costs is None:
        return 0
    return sum(cost * value for cost, value in zip(costs, assignment))


def reference_optimum(k, costs=None):
    """Return the minimum objective over permutation matrices.

    The feasible set is the set of permutation matrices, so this enumerates
    k! permutations. Use only for small k or as a test oracle.
    """
    best = None
    for perm in itertools.permutations(range(k)):
        value = 0 if costs is None else sum(
            costs[i * k + perm[i]] for i in range(k)
        )
        if best is None or value < best:
            best = value
    return best


def order_cells(k, order="rowmajor", seed=0):
    """Return a variable order as a list of row-major cell indices."""
    n = k * k
    if order == "rowmajor":
        return list(range(n))
    if order == "colmajor":
        return sorted(range(n), key=lambda index: (index % k, index // k))
    if order == "diagonal":
        return sorted(range(n), key=lambda index: (index // k + index % k,
                                                   index // k))
    if order == "random":
        result = list(range(n))
        random.Random(seed).shuffle(result)
        return result
    raise ValueError(f"order must be one of {ORDERS}")


def rowmajor_rank(k, cut):
    """Return the exact cut rank for the row-major order at any cut.

    Write cut = f*k + c, so the prefix holds f full rows and c cells of row f.
    Liveness forces every row and column digit into {0,1}. Rows before f have
    row digit 1, rows after f have row digit 0, and row f is free when c > 0.

    With c = 0 the prefix ends at a row boundary and the suffix is a union of
    full rows, so every column pattern of the right weight is realizable on
    both sides; the rank is C(k, f).

    With c > 0 there are two cases.

    Row f unused contributes C(k, f) column patterns of weight f, except that
    the suffix must cover the k-f free columns with rows f..k-1, where only
    row f is restricted to columns c..k-1. This is feasible unless every free
    column lies in 0..c-1, which requires k-f <= c; subtract C(c, k-f) then.

    Row f used contributes C(k, f+1) column patterns of weight f+1, except
    those avoiding columns 0..c-1, which cannot host row f's cell; subtract
    C(k-c, f+1). The suffix rows f+1..k-1 are full, so no further condition
    is needed.
    """
    if not 0 <= cut <= k * k:
        raise ValueError("cut must lie in [0, k^2]")
    full, partial = divmod(cut, k)
    if partial == 0:
        return comb(k, full)
    unused_row = comb(k, full)
    if k - full <= partial:
        unused_row -= comb(partial, k - full)
    used_row = 0
    if full + 1 <= k:
        used_row = comb(k, full + 1) - comb(k - partial, full + 1)
    return unused_row + used_row


def _matching_exists(adjacency, left_nodes):
    """Return True when every left node can be matched (Kuhn)."""
    match_right = {}

    def augment(node, seen):
        for target in adjacency[node]:
            if target in seen:
                continue
            seen.add(target)
            partner = match_right.get(target)
            if partner is None or augment(partner, seen):
                match_right[target] = node
                return True
        return False

    for node in left_nodes:
        if not augment(node, set()):
            return False
    return True


def exact_rank(k, cut=None, order="rowmajor", seed=0, order_list=None):
    """Return the exact cut rank of the J_k feasibility predicate.

    The rank equals the number of distinct live prefix sums. Because the
    target has all base-B digits equal to one and every prefix digit is a
    nonnegative count, a live prefix has every row and column digit in
    {0,1}. Enumerate those digit vectors and keep the ones realizable on the
    prefix support whose complementary digit vector is realizable on the
    suffix support. Each realizability test is a 0/1 bipartite matching.

    This is exact and avoids enumerating 2^cut prefix assignments. It is
    practical for k <= 11 and is the method used for the k = 3..11 tables.
    """
    if k > MAX_EXACT_RANK_K:
        raise ValueError(
            f"exact_rank is limited to k <= {MAX_EXACT_RANK_K}; "
            "the enumeration is C(2k, k) digit vectors"
        )
    if order_list is None:
        order_list = order_cells(k, order, seed)
    n = k * k
    if len(order_list) != n or sorted(order_list) != list(range(n)):
        raise ValueError("order_list must be a permutation of 0..k^2-1")
    if cut is None:
        cut = n // 2
    prefix = [divmod(index, k) for index in order_list[:cut]]
    suffix = [divmod(index, k) for index in order_list[cut:]]
    prefix_row = [0] * k
    prefix_col = [0] * k
    for row, column in prefix:
        prefix_row[row] += 1
        prefix_col[column] += 1
    allowed_row = []
    for row in range(k):
        suffix_cells = k - prefix_row[row]
        if suffix_cells == 0:
            allowed_row.append((1,))
        elif prefix_row[row] == 0:
            allowed_row.append((0,))
        else:
            allowed_row.append((0, 1))
    allowed_col = []
    for column in range(k):
        suffix_cells = k - prefix_col[column]
        if suffix_cells == 0:
            allowed_col.append((1,))
        elif prefix_col[column] == 0:
            allowed_col.append((0,))
        else:
            allowed_col.append((0, 1))
    prefix_adjacency = {row: [] for row in range(k)}
    suffix_adjacency = {row: [] for row in range(k)}
    for row, column in prefix:
        prefix_adjacency[row].append(column)
    for row, column in suffix:
        suffix_adjacency[row].append(column)
    count = 0
    for row_digits in itertools.product(*allowed_row):
        size = sum(row_digits)
        for col_digits in itertools.product(*allowed_col):
            if sum(col_digits) != size:
                continue
            used_rows = [row for row in range(k) if row_digits[row] == 1]
            used_cols = {col for col in range(k) if col_digits[col] == 1}
            free_rows = [row for row in range(k) if row_digits[row] == 0]
            free_cols = {col for col in range(k) if col_digits[col] == 0}
            if len(used_rows) != len(used_cols):
                continue
            prefix_adj = {
                row: [col for col in prefix_adjacency[row] if col in used_cols]
                for row in used_rows
            }
            if not _matching_exists(prefix_adj, used_rows):
                continue
            suffix_adj = {
                row: [col for col in suffix_adjacency[row] if col in free_cols]
                for row in free_rows
            }
            if not _matching_exists(suffix_adj, free_rows):
                continue
            count += 1
    return count


@dataclass
class GateResult:
    """Outcome of running one candidate on one instance."""

    status: str
    seconds: float
    detail: str = ""
    answer: object = None
    instance: object = None

    @property
    def passed(self):
        return self.status == "pass"


class _Timeout(Exception):
    pass


@contextmanager
def time_limit(seconds):
    """Raise _Timeout after the given wall-clock seconds."""
    if seconds is None or seconds <= 0 or not hasattr(signal, "SIGALRM"):
        yield
        return

    def handler(signum, frame):
        raise _Timeout()

    previous = signal.signal(signal.SIGALRM, handler)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _normalize_answer(answer):
    """Return (status, assignment) from common candidate answer shapes."""
    if answer is None:
        return "unknown", None
    if isinstance(answer, dict):
        return answer.get("status", "unknown"), answer.get("x")
    status = getattr(answer, "status", "unknown")
    assignment = getattr(answer, "x", None)
    return status, assignment


def gate(candidate, k, variant="feasible", time_limit_seconds=60.0,
         costs=None):
    """Run one candidate on one J_k instance and validate its answer.

    `candidate` is a callable taking the instance dict and returning a status
    and an assignment. A pass requires a correct decision:

    - feasible: status optimal and a permutation matrix of optimal cost;
    - infeasible: status infeasible.

    A candidate that returns `unknown` is recorded as `declined`, not as a
    failure. A wrong answer, an exception, or a timeout is a failure.
    """
    instance = build(k, variant)
    payload = instance.as_dict()
    if costs is not None:
        payload["costs"] = list(costs)
    start = time.perf_counter()
    try:
        with time_limit(time_limit_seconds):
            answer = candidate(payload)
    except _Timeout:
        return GateResult("timeout", time.perf_counter() - start,
                          f"exceeded {time_limit_seconds}s", None, instance)
    except Exception as exc:
        return GateResult("error", time.perf_counter() - start,
                          f"{type(exc).__name__}: {exc}", None, instance)
    elapsed = time.perf_counter() - start
    status, assignment = _normalize_answer(answer)
    if status == "unknown":
        return GateResult("declined", elapsed, "candidate declined",
                          answer, instance)
    if variant == "infeasible":
        if status == "infeasible":
            return GateResult("pass", elapsed, "correct infeasibility",
                              answer, instance)
        return GateResult("wrong", elapsed,
                          f"infeasible instance answered {status!r}",
                          answer, instance)
    if status != "optimal":
        return GateResult("wrong", elapsed,
                          f"feasible instance answered {status!r}",
                          answer, instance)
    if assignment is None or not is_permutation(tuple(assignment), k):
        return GateResult("wrong", elapsed, "assignment is not a permutation",
                          answer, instance)
    if costs is not None:
        best = reference_optimum(k, costs)
        value = objective(assignment, costs)
        if value != best:
            return GateResult("wrong", elapsed,
                              f"objective {value} is not optimal {best}",
                              answer, instance)
    return GateResult("pass", elapsed, "correct assignment", answer, instance)


def load_candidate(spec):
    """Load a candidate callable from a `module:function` specification."""
    if ":" not in spec:
        raise ValueError("candidate must be written as module:function")
    module_name, function_name = spec.split(":", 1)
    module = importlib.import_module(module_name)
    function = getattr(module, function_name)
    if not callable(function):
        raise TypeError(f"{spec} is not callable")
    return function


def to_ip_instance(k, variant="feasible", name=None):
    """Return an evaluator-compatible IPInstance via a lazy public import."""
    from iplp.model import IPInstance

    instance = build(k, variant)
    return IPInstance(
        n=instance.n,
        A=instance.A,
        b=instance.b,
        c=instance.c,
        name=name or f"J_{k}_{variant}",
        family="permutation_digits",
        metadata={"k": k, "radix": instance.radix, "variant": variant},
    )


def self_test(max_k=6):
    """Check the witness, the variants, the closed form, and the rank table."""
    expected_ranks = {3: 5, 4: 6, 5: 19, 6: 20}
    for k in range(2, max_k + 1):
        feasible = build(k, "feasible")
        witness_assignment = witness(k)
        if not is_permutation(witness_assignment, k):
            raise AssertionError(f"identity is not a permutation at k={k}")
        total = sum(feasible.weights[j] * witness_assignment[j]
                    for j in range(feasible.n))
        if total != feasible.target:
            raise AssertionError(f"witness misses the target at k={k}")
        infeasible = build(k, "infeasible")
        if total == infeasible.target:
            raise AssertionError(f"infeasible target accepted at k={k}")
        if k in expected_ranks:
            rank = exact_rank(k, cut=(k * k) // 2, order="rowmajor")
            if rank != expected_ranks[k]:
                raise AssertionError(
                    f"rank mismatch at k={k}: {rank} != {expected_ranks[k]}"
                )
            closed = rowmajor_rank(k, (k * k) // 2)
            if rank != closed:
                raise AssertionError(
                    f"closed form mismatch at k={k}: {rank} != {closed}"
                )
    for k in range(2, max_k + 1):
        for cut in range(k * k + 1):
            closed = rowmajor_rank(k, cut)
            if cut <= 8:
                exact = exact_rank(k, cut=cut, order="rowmajor")
                if exact != closed:
                    raise AssertionError(
                        f"closed form mismatch at k={k}, cut={cut}: "
                        f"{exact} != {closed}"
                    )
    return True


def _print_rank(k, cut, order, seed):
    rank = exact_rank(k, cut=cut, order=order, seed=seed)
    instance = build(k)
    print(f"k={k} order={order} cut={cut} n={instance.n} "
          f"L={instance.length()} rank={rank}")
    if order == "rowmajor":
        print(f"closed form = {rowmajor_rank(k, cut)}")


def _print_gate(result):
    print(f"gate status={result.status} seconds={result.seconds:.3f} "
          f"detail={result.detail}")
    if result.instance is not None:
        print(f"  k={result.instance.k} n={result.instance.n} "
              f"L={result.instance.length()}")
    if not result.passed:
        raise SystemExit(1)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k", type=int, default=6)
    parser.add_argument("--variant", choices=VARIANTS, default="feasible")
    parser.add_argument("--rank", action="store_true",
                        help="print the exact cut rank")
    parser.add_argument("--cut", type=int, default=None)
    parser.add_argument("--order", choices=ORDERS, default="rowmajor")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--candidate", default=None,
                        help="module:function to run through the gate")
    parser.add_argument("--sweep", default=None,
                        help="module:function to run for kmin..kmax")
    parser.add_argument("--kmin", type=int, default=3)
    parser.add_argument("--kmax", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args(argv)

    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if args.sweep:
        function = load_candidate(args.sweep)
        for k in range(args.kmin, args.kmax + 1):
            result = gate(function, k, args.variant, args.timeout)
            print(f"k={k:2d} status={result.status:8s} "
                  f"seconds={result.seconds:8.3f} {result.detail}")
            if result.status in ("wrong", "error", "timeout"):
                print("sweep stopped on a failure")
                return 1
        return 0
    if args.candidate:
        function = load_candidate(args.candidate)
        _print_gate(gate(function, args.k, args.variant, args.timeout))
        return 0
    if args.rank:
        _print_rank(args.k, args.cut if args.cut is not None
                    else (args.k * args.k) // 2, args.order, args.seed)
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
