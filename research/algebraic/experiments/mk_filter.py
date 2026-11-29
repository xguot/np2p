#!/usr/bin/env python3
"""M_k benchmark gate: perfect matching on a non-bipartite graph.

J_k encodes bipartite matching (permutation matrices), so its LP relaxation is
already integral: the Birkhoff polytope has integral vertices and the degree
constraints suffice. A candidate that clears the J_k gate by solving an LP, or
by any method that only uses total unimodularity, learns nothing about
non-bipartite matching, where odd-set (blossom) inequalities are unavoidable.

M_k closes that gap. It is the perfect-matching problem on the complete graph
K_{2k}, encoded as one exact equality under a radix that cannot carry:

    vertices v = 0 .. 2k-1, edges e = {a,b},
    weight w_e = B^a + B^b,        B = 2^ceil(log2(2k)) > 2k-1,
    target  t  = sum_{v=0}^{2k-1} B^v,
    single equality  sum_e w_e x_e = t,  x in {0,1}^m,  m = C(2k,2).

Every digit of the left side is the degree of a vertex, which lies in
[0, 2k-1] < B, so there are no carries. The equality holds exactly when every
digit is one, that is, when every vertex has degree exactly one: the selected
edges form a perfect matching. The zero objective makes this a decision
problem, and the instance is encoded as the two opposing inequalities
a.x <= t and -a.x >= -t.

Three properties make M_k a strictly harder gate than J_k.

1. In P. Perfect matching is decidable in polynomial time (Edmonds' blossom
   algorithm), and the identity-like matching gives an explicit witness for
   the feasible variant.
2. Exponential cut rank. The exact cut rank equals the number of vertex
   subsets that are covered by a prefix matching and whose complement is
   covered by a suffix matching. At dense cuts this is close to 2^{2k-1}, so
   it grows like 4^k in every order measured. Section-level detail is in
   ``probe_mk_rank.py`` and the accompanying investigation note.
3. Fractional LP relaxation. The degree-constraint LP has the half-integral
   point 1/2 on both triangles {0,1,2} and {3,4,5}, with 1 on a fixed pairing
   of the remaining vertices. It satisfies every degree constraint, violates
   the odd-set inequality x(delta({0,1,2})) >= 1, and its support contains no
   perfect matching. So the degree LP is strictly larger than the matching
   polytope and blossom inequalities are required.

This module is standalone. It does not import the trusted evaluator, the
candidate registry, or the reference solver. ``to_ip_instance`` lazily imports
the public model only when an evaluator-compatible instance is requested.

Usage:

    python3 mk_filter.py --k 5 --rank
    python3 mk_filter.py --k 5 --rank --order random --seed 2
    python3 mk_filter.py --k 5 --blossom
    python3 mk_filter.py --self-test
    python3 mk_filter.py --candidate mymodule:solve --k 6 --timeout 60
    python3 mk_filter.py --sweep mymodule:solve --kmin 3 --kmax 8
"""

from __future__ import annotations

import argparse
import importlib
import itertools
import random
import sys
import time
from dataclasses import dataclass
from fractions import Fraction

from jk_filter import (VARIANTS, GateResult, _Timeout, load_candidate,
                       time_limit)

ORDERS = ("rowmajor", "colmajor", "crossfirst", "splitclique", "random")
MAX_EXACT_RANK_K = 10


@dataclass(frozen=True)
class MkInstance:
    """An M_k instance in a lightweight form."""

    k: int
    variant: str
    vertices: int
    n: int
    radix: int
    edges: tuple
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
            "vertices": self.vertices,
            "n": self.n,
            "radix": self.radix,
            "edges": [list(edge) for edge in self.edges],
            "weights": list(self.weights),
            "target": self.target,
            "A": [list(row) for row in self.A],
            "b": list(self.b),
            "c": list(self.c),
        }


def radix_for(k):
    """Return the smallest power of two greater than 2k-1."""
    return 1 << (2 * k).bit_length()


def complete_edges(k):
    """Return the edge list of K_{2k} in lexicographic order."""
    vertices = 2 * k
    return [(a, b) for a in range(vertices) for b in range(a + 1, vertices)]


def build(k, variant="feasible"):
    """Build M_k or its infeasible relative.

    The infeasible relative zeroes the base-B digit of vertex 0 by subtracting
    B^0 from the target. Vertex 0 then needs degree 0, so it is uncovered and
    no perfect matching exists.
    """
    if k < 3:
        raise ValueError("k must be at least 3; K_4 has no odd cycle")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {VARIANTS}")
    vertices = 2 * k
    radix = radix_for(k)
    edges = complete_edges(k)
    weights = tuple(radix**a + radix**b for a, b in edges)
    target = sum(radix**v for v in range(vertices))
    if variant == "infeasible":
        target -= 1
        if target < 0:
            raise ValueError("infeasible variant target is negative")
    A = (weights, tuple(-weight for weight in weights))
    b = (target, -target)
    c = tuple(0 for _ in range(len(edges)))
    return MkInstance(k=k, variant=variant, vertices=vertices, n=len(edges),
                      radix=radix, edges=edges, weights=weights,
                      target=target, A=A, b=b, c=c)


def pair_matching(k):
    """Return a perfect matching of K_{2k} as a set of edge indices.

    This is the witness for the feasible variant: (0,1), (2,3), ...
    """
    index = {edge: position for position, edge in enumerate(complete_edges(k))}
    return {index[(2 * s, 2 * s + 1)] for s in range(k)}


def witness(k):
    """Return the 0/1 assignment for the pairing witness."""
    cells = pair_matching(k)
    return tuple(1 if index in cells else 0 for index in range(len(complete_edges(k))))


def selected_edges(assignment, k):
    """Return the edges chosen by an assignment, or None if it is not 0/1."""
    edges = complete_edges(k)
    if len(assignment) != len(edges):
        return None
    if any(value not in (0, 1) for value in assignment):
        return None
    return [edges[index] for index, value in enumerate(assignment) if value]


def is_perfect_matching(assignment, k):
    """Return True when the chosen edges form a perfect matching."""
    chosen = selected_edges(assignment, k)
    if chosen is None:
        return False
    degree = [0] * (2 * k)
    for a, b in chosen:
        degree[a] += 1
        degree[b] += 1
        if degree[a] > 1 or degree[b] > 1:
            return False
    return all(value == 1 for value in degree)


def covered_vertices(assignment, k):
    """Return the vertex mask covered by the chosen edges, or None."""
    chosen = selected_edges(assignment, k)
    if chosen is None:
        return None
    mask = 0
    for a, b in chosen:
        if (mask >> a) & 1 or (mask >> b) & 1:
            return None
        mask |= (1 << a) | (1 << b)
    return mask


def order_indices(k, order="rowmajor", seed=0):
    """Return a variable order as a list of edge indices."""
    edges = complete_edges(k)
    count = len(edges)
    if order == "rowmajor":
        return list(range(count))
    if order == "colmajor":
        return sorted(range(count),
                      key=lambda index: (edges[index][1], edges[index][0]))
    if order == "crossfirst":
        half = k
        cross = [index for index, (a, b) in enumerate(edges)
                 if (a < half) != (b < half)]
        intra = [index for index, (a, b) in enumerate(edges)
                 if (a < half) == (b < half)]
        return cross + intra
    if order == "splitclique":
        # Inside-half edges first, then cross edges. At the middle cut the
        # prefix is a union of two cliques and the suffix is the complete
        # bipartite graph between the halves, which is the one cut where the
        # mixed-block lower bound is proved for every k. See the note.
        half = k
        inside = [index for index, (a, b) in enumerate(edges)
                  if (a < half) == (b < half)]
        cross = [index for index, (a, b) in enumerate(edges)
                 if (a < half) != (b < half)]
        return inside + cross
    if order == "random":
        result = list(range(count))
        random.Random(seed).shuffle(result)
        return result
    raise ValueError(f"order must be one of {ORDERS}")


def _matchable_table(k, edge_indices):
    """Return a bytearray marking vertex subsets perfectly matchable on a set."""
    vertices = 2 * k
    edges = complete_edges(k)
    adjacency = [0] * vertices
    for index in edge_indices:
        a, b = edges[index]
        adjacency[a] |= 1 << b
        adjacency[b] |= 1 << a
    size = 1 << vertices
    matchable = bytearray(size)
    matchable[0] = 1
    for mask in range(1, size):
        if mask.bit_count() & 1:
            continue
        low = mask & -mask
        vertex = low.bit_length() - 1
        rest = mask ^ low
        candidates = adjacency[vertex] & rest
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            if matchable[rest ^ bit]:
                matchable[mask] = 1
                break
    return matchable


def live_sets(k, order_list, cut):
    """Return the number of vertex subsets covered by a prefix and completed by a suffix."""
    prefix = _matchable_table(k, order_list[:cut])
    suffix = _matchable_table(k, order_list[cut:])
    full = (1 << (2 * k)) - 1
    total = 0
    for mask in range(1 << (2 * k)):
        if suffix[mask] and prefix[full ^ mask]:
            total += 1
    return total


def exact_rank(k, cut=None, order="rowmajor", seed=0, order_list=None):
    """Return the exact cut rank of the M_k feasibility predicate.

    For a single exact equality, distinct live prefix sums have disjoint
    column supports, so the cut rank is the number of distinct live prefix
    sums. Under the radix encoding a live prefix sum is a degree vector with
    every digit in {0,1} whose support is matched by the prefix and whose
    complement is matched by the suffix. Vertex subsets of even size are in
    bijection with such degree vectors, so the rank equals the number of live
    vertex subsets.

    The test is exact and runs in O(2^{2k}) time.
    """
    if k > MAX_EXACT_RANK_K:
        raise ValueError(
            f"exact_rank is limited to k <= {MAX_EXACT_RANK_K}; "
            "the vertex-subset DP is 2^{2k}"
        )
    if order_list is None:
        order_list = order_indices(k, order, seed)
    count = len(complete_edges(k))
    if len(order_list) != count or sorted(order_list) != list(range(count)):
        raise ValueError("order_list must be a permutation of the edge indices")
    if cut is None:
        cut = count // 2
    return live_sets(k, order_list, cut)


def max_rank(k, order="rowmajor", seed=0):
    """Return the maximum exact cut rank over all cuts."""
    order_list = order_indices(k, order, seed)
    count = len(order_list)
    best = 0
    best_cut = 0
    for cut in range(count + 1):
        value = live_sets(k, order_list, cut)
        if value > best:
            best = value
            best_cut = cut
    return best, best_cut


def lowering_blocks(k, order_list, cut):
    """Return disjoint mixed 4-blocks that give a 2^r rank lower bound.

    A block is four vertices whose six edges in K_{2k} contain a perfect
    matching entirely in the prefix and a different perfect matching entirely
    in the suffix. Such a block supports an independent bit: choosing it in or
    out of the covered set keeps both sides matchable. Pairwise vertex-disjoint
    blocks multiply, giving a rank lower bound of 2^r. The selection is
    greedy under a fixed lexicographic order, so it is deterministic.
    """
    edges = complete_edges(k)
    index_of = {edge: position for position, edge in enumerate(edges)}
    prefix = set(order_list[:cut])
    suffix = set(order_list[cut:])
    available = set(range(2 * k))
    blocks = []
    matchings = (
        ((0, 1), (2, 3)),
        ((0, 2), (1, 3)),
        ((0, 3), (1, 2)),
    )
    while len(available) >= 4:
        chosen = None
        ordered = sorted(available)
        for quad in itertools.combinations(ordered, 4):
            prefix_matchings = []
            suffix_matchings = []
            for layout in matchings:
                pairs = {(quad[layout[0][0]], quad[layout[0][1]]),
                         (quad[layout[1][0]], quad[layout[1][1]])}
                normalized = {tuple(sorted(pair)) for pair in pairs}
                if all(index_of[pair] in prefix for pair in normalized):
                    prefix_matchings.append(normalized)
                if all(index_of[pair] in suffix for pair in normalized):
                    suffix_matchings.append(normalized)
            if prefix_matchings and suffix_matchings:
                chosen = quad
                break
        if chosen is None:
            break
        blocks.append(chosen)
        available.difference_update(chosen)
    return blocks


def rank_lower_bound(k, order_list, cut):
    """Return (2^r, r) from the greedy mixed-block construction."""
    blocks = lowering_blocks(k, order_list, cut)
    return 1 << len(blocks), len(blocks)


def blossom_certificate(k):
    """Return the half-integral degree-LP point and the odd-set violation.

    The point puts 1/2 on every edge of the triangles {0,1,2} and {3,4,5} and
    1 on the pairing (6,7), (8,9), ... of the remaining vertices. It satisfies
    every degree constraint with equality, and it violates the odd-set
    inequality for {0,1,2}: the total weight leaving that set is zero.
    """
    if k < 3:
        raise ValueError("k must be at least 3")
    edges = complete_edges(k)
    index_of = {edge: position for position, edge in enumerate(edges)}
    point = {}
    triangles = [(0, 1, 2), (3, 4, 5)]
    for triangle in triangles:
        for a, b in itertools.combinations(triangle, 2):
            point[index_of[(a, b)]] = Fraction(1, 2)
    for vertex in range(6, 2 * k, 2):
        point[index_of[(vertex, vertex + 1)]] = Fraction(1)
    return point


def check_blossom_certificate(k):
    """Verify the half-integral point, the odd-set violation, and the gap.

    Costs are zero on edges whose endpoints lie in the same triangle
    {0,1,2} or {3,4,5}, and one on every other edge. The half-integral point
    spends `k-3`, because its only cost-one edges are the `k-3` tail pairs.
    Every integer perfect matching spends at least `k-2`, because a matching
    uses at most one edge inside each triangle, so at least `k-2` of its `k`
    edges cost one. Hence the fractional optimum is strictly below the integer
    optimum and the degree LP is not integral.
    """

    def inside_triangle(a, b):
        return (a < 3 and b < 3) or (3 <= a < 6 and 3 <= b < 6)
    edges = complete_edges(k)
    index_of = {edge: position for position, edge in enumerate(edges)}
    point = blossom_certificate(k)
    degree = [Fraction(0)] * (2 * k)
    for index, value in point.items():
        a, b = edges[index]
        degree[a] += value
        degree[b] += value
    degree_ok = all(value == 1 for value in degree)
    odd_set = {0, 1, 2}
    boundary = sum((value for index, value in point.items()
                    if (edges[index][0] in odd_set) != (edges[index][1] in odd_set)),
                   Fraction(0))
    support = {edges[index] for index in point}
    support_indices = [index_of[edge] for edge in support]
    matchable = _matchable_table(k, support_indices)
    support_has_matching = bool(matchable[(1 << (2 * k)) - 1])
    costs = [0 if inside_triangle(a, b) else 1 for a, b in edges]
    fractional_cost = sum((value for index, value in point.items()
                           if costs[index] == 1), Fraction(0))
    integer_cost = minimum_cost_matching(k, costs)
    return {
        "degree_satisfied": degree_ok,
        "boundary_weight": boundary,
        "blossom_violated": boundary < 1,
        "support_has_perfect_matching": support_has_matching,
        "fractional_cost": fractional_cost,
        "integer_cost": integer_cost,
        "integrality_gap": (integer_cost is not None
                            and fractional_cost < integer_cost),
    }


def gate(candidate, k, variant="feasible", time_limit_seconds=60.0, costs=None):
    """Run one candidate on one M_k instance and validate its answer."""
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
    status = "unknown"
    assignment = None
    if isinstance(answer, dict):
        status = answer.get("status", "unknown")
        assignment = answer.get("x")
    elif answer is not None:
        status = getattr(answer, "status", "unknown")
        assignment = getattr(answer, "x", None)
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
    if assignment is None or not is_perfect_matching(tuple(assignment), k):
        return GateResult("wrong", elapsed,
                          "assignment is not a perfect matching",
                          answer, instance)
    if costs is not None:
        chosen = selected_edges(tuple(assignment), k)
        value = sum(costs[instance.edges.index(edge)] for edge in chosen)
        best = minimum_cost_matching(k, costs)
        if value != best:
            return GateResult("wrong", elapsed,
                              f"objective {value} is not optimal {best}",
                              answer, instance)
    return GateResult("pass", elapsed, "correct perfect matching",
                      answer, instance)


def minimum_cost_matching(k, costs):
    """Return the minimum-cost perfect matching by DP over vertex subsets.

    The DP is exact and runs in O(2^{2k} k) time, which is practical for the
    gate sizes. The factorial enumeration it replaces is not.
    """
    vertices = 2 * k
    edges = complete_edges(k)
    index_of = {edge: position for position, edge in enumerate(edges)}
    weight = {}
    for (a, b), position in index_of.items():
        weight[(1 << a) | (1 << b)] = costs[position]
    size = 1 << vertices
    best = [None] * size
    best[0] = 0
    for mask in range(1, size):
        if mask.bit_count() & 1:
            continue
        low = mask & -mask
        rest = mask ^ low
        candidates = rest
        value = None
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            pair = low | bit
            prior = best[rest ^ bit]
            if prior is None:
                continue
            candidate = prior + weight[pair]
            if value is None or candidate < value:
                value = candidate
        best[mask] = value
    return best[size - 1]


def to_ip_instance(k, variant="feasible", name=None):
    """Return an evaluator-compatible IPInstance via a lazy public import."""
    from iplp.model import IPInstance

    instance = build(k, variant)
    return IPInstance(
        n=instance.n,
        A=instance.A,
        b=instance.b,
        c=instance.c,
        name=name or f"M_{k}_{variant}",
        family="nonbipartite_matching",
        metadata={"k": k, "radix": instance.radix, "variant": variant},
    )


def self_test(max_k=6):
    """Check the witness, the variants, the rank identity, and the blossom data."""
    for k in range(3, max_k + 1):
        instance = build(k, "feasible")
        pairing = witness(k)
        if not is_perfect_matching(pairing, k):
            raise AssertionError(f"pairing witness is not a perfect matching k={k}")
        total = sum(instance.weights[index] * pairing[index]
                    for index in range(instance.n))
        if total != instance.target:
            raise AssertionError(f"witness misses the target k={k}")
        rejected = build(k, "infeasible")
        if total == rejected.target:
            raise AssertionError(f"infeasible target accepted k={k}")
        if k <= 7:
            rank = exact_rank(k, cut=instance.n // 2)
            if rank < 2:
                raise AssertionError(f"rank too small k={k}: {rank}")
        data = check_blossom_certificate(k)
        expectations = {
            "degree_satisfied": True,
            "blossom_violated": True,
            "support_has_perfect_matching": False,
            "integrality_gap": True,
        }
        for key, expected in expectations.items():
            if data[key] is not expected:
                raise AssertionError(
                    f"blossom check failed k={k} key={key} "
                    f"got={data[key]} expected={expected}"
                )
    return True


def _print_rank(k, cut, order, seed, bound):
    instance = build(k)
    if cut is None:
        cut = instance.n // 2
    order_list = order_indices(k, order, seed)
    rank = exact_rank(k, cut=cut, order_list=order_list)
    print(f"k={k} |V|={instance.vertices} n={instance.n} L={instance.length()} "
          f"order={order} cut={cut} rank={rank}")
    if bound:
        value, count = rank_lower_bound(k, order_list, cut)
        print(f"mixed blocks={count} rank lower bound=2^{count}={value}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--variant", choices=VARIANTS, default="feasible")
    parser.add_argument("--rank", action="store_true")
    parser.add_argument("--cut", type=int, default=None)
    parser.add_argument("--order", choices=ORDERS, default="rowmajor")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--bound", action="store_true",
                        help="print the mixed-block rank lower bound")
    parser.add_argument("--blossom", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--candidate", default=None)
    parser.add_argument("--sweep", default=None)
    parser.add_argument("--kmin", type=int, default=3)
    parser.add_argument("--kmax", type=int, default=8)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args(argv)

    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if args.blossom:
        for key, value in check_blossom_certificate(args.k).items():
            print(f"  {key}: {value}")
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
        result = gate(function, args.k, args.variant, args.timeout)
        print(f"gate status={result.status} seconds={result.seconds:.3f} "
              f"detail={result.detail}")
        if result.instance is not None:
            print(f"  k={result.instance.k} n={result.instance.n} "
                  f"L={result.instance.length()}")
        return 0 if result.passed else 1
    if args.rank:
        _print_rank(args.k, args.cut, args.order, args.seed, args.bound)
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
