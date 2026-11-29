"""Deterministic instance generators: random, structured, adversarial.

Every generator returns a list of IPInstance objects whose metadata
records the generating parameters and any facts known independently of
the solvers (planted points, known optima, integrality gaps). The
evaluator never reads this metadata; it exists for analysis and as a
cross-check for the generators themselves.
"""

import random
from fractions import Fraction
from itertools import permutations

from .model import IPInstance
from .subdet import triangles_of


def _rng(seed):
    return random.Random(seed)


def random_bip(n, m, seed=0, coeff_range=(-2, 2), b_range=(-1, 3),
               c_range=(-5, 5), trials=1):
    """Uniform random instances with no planted structure."""
    rng = _rng(seed)
    out = []
    for t in range(trials):
        A = tuple(tuple(rng.randint(*coeff_range) for _ in range(n))
                  for _ in range(m))
        b = tuple(rng.randint(*b_range) for _ in range(m))
        c = tuple(rng.randint(*c_range) for _ in range(n))
        out.append(IPInstance(
            n=n, A=A, b=b, c=c,
            name=f"random-{n}-{m}-{seed}-{t}", family="random",
            metadata={"seed": seed, "trial": t, "n": n, "m": m,
                      "coeff_range": list(coeff_range)},
        ))
    return out


def planted_bip(n, m, seed=0, coeff_range=(-2, 2), c_range=(-5, 5),
                trials=1):
    """Instances with a known feasible point recorded in metadata."""
    rng = _rng(seed)
    out = []
    for t in range(trials):
        xstar = [rng.randint(0, 1) for _ in range(n)]
        A = tuple(tuple(rng.randint(*coeff_range) for _ in range(n))
                  for _ in range(m))
        b = tuple(
            sum(row[j] * xstar[j] for j in range(n)) + rng.randint(0, 3)
            for row in A)
        c = tuple(rng.randint(*c_range) for _ in range(n))
        out.append(IPInstance(
            n=n, A=A, b=b, c=c,
            name=f"planted-{n}-{m}-{seed}-{t}", family="planted",
            metadata={"seed": seed, "trial": t,
                      "planted_x": list(xstar)},
        ))
    return out


def knapsack_bip(n, seed=0, trials=1):
    """Subset-sum style instances; the zero point is always feasible."""
    rng = _rng(seed)
    out = []
    for t in range(trials):
        a = [rng.randint(1, 20) for _ in range(n)]
        cap = sum(a) // 2
        out.append(IPInstance(
            n=n, A=(tuple(a),), b=(cap,), c=tuple(-v for v in a),
            name=f"knapsack-{n}-{seed}-{t}", family="knapsack",
            metadata={"seed": seed, "trial": t, "capacity": cap,
                      "known_feasible": True},
        ))
    return out


def cnf_to_bip(clauses, n_vars):
    """Reduce a CNF formula to an equivalent feasibility BIP.

    Each clause is a list of signed 1-based literals; a negative entry
    means a negated variable. A clause is satisfied iff
    -sum_{pos} x_i + sum_{neg} x_i <= |neg| - 1.
    """
    rows = []
    rhs = []
    for clause in clauses:
        neg = [lit for lit in clause if lit < 0]
        row = [0] * n_vars
        for lit in clause:
            if lit > 0:
                row[lit - 1] -= 1
            else:
                row[-lit - 1] += 1
        rows.append(tuple(row))
        rhs.append(len(neg) - 1)
    return IPInstance(n=n_vars, A=tuple(rows), b=tuple(rhs),
                      c=tuple([0] * n_vars), name="cnf", family="3sat",
                      metadata={"clauses": clauses})


def _sat_brute(clauses, n_vars):
    for mask in range(1 << n_vars):
        if all(
            any((lit > 0 and (mask >> (lit - 1)) & 1)
                or (lit < 0 and not ((mask >> (-lit - 1)) & 1))
                for lit in clause)
            for clause in clauses):
            return True
    return False


def random_3sat_bip(n_vars, n_clauses, seed=0, trials=1):
    """Random 3-SAT formulas reduced to BIP feasibility instances."""
    rng = _rng(seed)
    out = []
    for t in range(trials):
        clauses = []
        for _ in range(n_clauses):
            vs = rng.sample(range(1, n_vars + 1), 3)
            clauses.append([v if rng.random() < 0.5 else -v for v in vs])
        base = cnf_to_bip(clauses, n_vars)
        metadata = dict(base.metadata)
        metadata["seed"] = seed
        metadata["trial"] = t
        if n_vars <= 12:
            metadata["known_feasible"] = _sat_brute(clauses, n_vars)
        out.append(IPInstance(
            n=base.n, A=base.A, b=base.b, c=base.c,
            name=f"3sat-{n_vars}-{n_clauses}-{seed}-{t}", family="3sat",
            metadata=metadata,
        ))
    return out


def pigeonhole_bip(n_holes, trials=1):
    """Pigeonhole instances with one more pigeon than holes."""
    n_pigeons = n_holes + 1
    k = n_pigeons * n_holes

    def index(p, h):
        return p * n_holes + h

    rows = []
    rhs = []
    for p in range(n_pigeons):
        row = [0] * k
        for h in range(n_holes):
            row[index(p, h)] = 1
        rows.append(tuple(row))
        rhs.append(1)
        rows.append(tuple(-v for v in row))
        rhs.append(-1)
    for h in range(n_holes):
        row = [0] * k
        for p in range(n_pigeons):
            row[index(p, h)] = 1
        rows.append(tuple(row))
        rhs.append(1)
    return [IPInstance(
        n=k, A=tuple(rows), b=tuple(rhs), c=tuple([0] * k),
        name=f"pigeonhole-{n_holes}", family="pigeonhole",
        metadata={"n_holes": n_holes, "known_feasible": False},
    )] * trials


def bipartite_matching_bip(k, seed=0, trials=1):
    """Min cost perfect matching on K_{k,k}; totally unimodular."""
    rng = _rng(seed)
    out = []
    for t in range(trials):
        n = k * k

        def index(i, j):
            return i * k + j

        rows = []
        rhs = []
        for i in range(k):
            row = [0] * n
            for j in range(k):
                row[index(i, j)] = 1
            rows.append(tuple(row))
            rhs.append(1)
            rows.append(tuple(-v for v in row))
            rhs.append(-1)
        for j in range(k):
            row = [0] * n
            for i in range(k):
                row[index(i, j)] = 1
            rows.append(tuple(row))
            rhs.append(1)
            rows.append(tuple(-v for v in row))
            rhs.append(-1)
        c = [rng.randint(1, 10) for _ in range(n)]
        optimum = None
        if k <= 8:
            optimum = min(sum(c[i * k + p[i]] for i in range(k))
                          for p in permutations(range(k)))
        out.append(IPInstance(
            n=n, A=tuple(rows), b=tuple(rhs), c=tuple(c),
            name=f"matching-{k}-{seed}-{t}", family="matching",
            metadata={"seed": seed, "trial": t, "k": k,
                      "totally_unimodular": True,
                      "known_optimum": optimum},
        ))
    return out


def odd_cycle_matching_bip(**kwargs):
    """Perfect matching on K3: infeasible IP, feasible LP relaxation.

    The fractional point x = (1/2, 1/2, 1/2) satisfies the relaxation,
    so relaxation based candidates cannot prove infeasibility here.
    """
    rows = (
        (1, 1, 0), (-1, -1, 0),
        (1, 0, 1), (-1, 0, -1),
        (0, 1, 1), (0, -1, -1),
    )
    rhs = (1, -1, 1, -1, 1, -1)
    return [IPInstance(
        n=3, A=rows, b=rhs, c=(0, 0, 0),
        name="odd-cycle-K3", family="odd_cycle",
        metadata={"known_feasible": False,
                  "lp_witness": "x = (1/2, 1/2, 1/2)"},
    )]


def vertex_cover_triangle_bip(**kwargs):
    """Min vertex cover of K3: IP optimum 2, LP relaxation 3/2."""
    rows = ((-1, -1, 0), (-1, 0, -1), (0, -1, -1))
    rhs = (-1, -1, -1)
    return [IPInstance(
        n=3, A=rows, b=rhs, c=(1, 1, 1),
        name="vertex-cover-K3", family="vertex_cover",
        metadata={"known_optimum": 2, "lp_optimum": "3/2",
                  "known_feasible": True},
    )]


def simple_gap_bip(**kwargs):
    """min -x s.t. 2x <= 1: LP optimum -1/2, IP optimum 0."""
    return [IPInstance(
        n=1, A=((2,),), b=(1,), c=(-1,),
        name="simple-gap", family="gap",
        metadata={"known_optimum": 0, "lp_optimum": "-1/2",
                  "known_feasible": True},
    )]


def superincreasing_bip(n, seed=0, trials=1):
    """Super-increasing knapsack instances; greedy is provably exact."""
    rng = _rng(seed)
    out = []
    for t in range(trials):
        weights = []
        total = 0
        for _ in range(n):
            value = total + 1 + rng.randint(0, 2)
            weights.append(value)
            total += value
        cap = total // 2
        out.append(IPInstance(
            n=n, A=(tuple(weights),), b=(cap,),
            c=tuple(-v for v in weights),
            name=f"superinc-{n}-{seed}-{t}", family="superincreasing",
            metadata={"seed": seed, "trial": t, "super_increasing": True,
                      "capacity": cap},
        ))
    return out


def modular_twin_bip(M=12, trials=1):
    """Solvable and unsolvable subset-sum twins indistinguishable mod M.

    Twin 1 has coefficients (M, 3M) and target 4M and is solved by
    x = (1, 1). Twin 2 has coefficients (3M, 2M) and target 4M and
    has no binary solution. Both reduce to coefficients (0, 0) and
    target 0 modulo every divisor of M, demonstrating the modular
    occlusion obstruction for residue-based decision procedures.
    """
    out = []
    for t in range(trials):
        for solvable, weights in ((True, (M, 3 * M)),
                                  (False, (3 * M, 2 * M))):
            rows = (weights, tuple(-v for v in weights))
            rhs = (4 * M, -4 * M)
            out.append(IPInstance(
                n=2, A=rows, b=rhs, c=tuple(-v for v in weights),
                name=f"modtwin-{'sol' if solvable else 'unsol'}-{M}-{t}",
                family="modular_twin",
                metadata={"M": M, "known_solvable": solvable,
                          "trial": t},
            ))
    return out


def stable_set_cg_rank(n):
    """Return the CG rank of the fractional stable set polytope of K_n.

    Theorem 6 of docs/research/04-theorems-round-2.md proves the rank
    is ceil(log2(n - 1)) for n >= 3 and 0 for n <= 2.
    """
    if n <= 2:
        return 0
    return (n - 2).bit_length()


def stable_set_clique_bip(n, trials=1):
    """Max stable set of K_n; LP relaxation value -n/2, IP optimum 1."""
    rows = []
    rhs = []
    for i in range(n):
        for j in range(i + 1, n):
            row = [0] * n
            row[i] = 1
            row[j] = 1
            rows.append(tuple(row))
            rhs.append(1)
    return [IPInstance(
        n=n, A=tuple(rows), b=tuple(rhs), c=tuple([-1] * n),
        name=f"stable-k{n}", family="stable_set",
        metadata={"known_optimum": -1, "lp_optimum": f"-{n}/2",
                  "cg_rank": stable_set_cg_rank(n)},
    )] * trials


def subset_sum_equality_bip(n, seed=0, trials=1):
    """Equality subset-sum instances a x = t, half planted solvable."""
    rng = _rng(seed)
    out = []
    for t_idx in range(trials):
        a = [rng.randint(1, 20) for _ in range(n)]
        if t_idx % 2 == 0:
            mask = rng.getrandbits(n)
            t = sum(v for j, v in enumerate(a) if (mask >> j) & 1)
            planted = True
        else:
            t = rng.randint(0, sum(a))
            planted = False
        rows = (tuple(a), tuple(-v for v in a))
        out.append(IPInstance(
            n=n, A=rows, b=(t, -t), c=tuple(a),
            name=f"sseq-{n}-{seed}-{t_idx}", family="subset_sum_equality",
            metadata={"seed": seed, "trial": t_idx,
                      "known_solvable": planted},
        ))
    return out


def _graph_edges(model, n, rng, p):
    """Return the edge list of a deterministic graph model."""
    if model == "random":
        return [(u, v) for u in range(n) for v in range(u + 1, n)
                if rng.random() < p]
    if model == "wheel":
        rim = n - 1
        edges = [(0, i) for i in range(1, rim + 1)]
        edges += [(i, i + 1) for i in range(1, rim)]
        edges += [(rim, 1)]
        return edges
    if model == "windmill":
        petals = (n - 1) // 2
        edges = []
        for i in range(1, petals + 1):
            u, v = 2 * i - 1, 2 * i
            edges += [(0, u), (0, v), (u, v)]
        return edges
    if model == "book":
        pages = n - 2
        return [(0, 1)] + [(0, i) for i in range(2, pages + 2)] \
            + [(1, i) for i in range(2, pages + 2)]
    if model == "chain":
        return [(i, i + 1) for i in range(n - 1)] \
            + [(i, i + 2) for i in range(n - 2)]
    if model == "ring":
        return [(i, (i + 1) % n) for i in range(n)] \
            + [(i, (i + 2) % n) for i in range(n)]
    if model == "clique":
        size = min(n, 7)
        return [(u, v) for u in range(size)
                for v in range(u + 1, size)]
    if model == "disjoint_rings":
        edges = []
        offset = 0
        while n - offset >= 7:
            for i in range(7):
                edges.append((offset + i, offset + (i + 1) % 7))
                edges.append((offset + i, offset + (i + 2) % 7))
            offset += 7
        return edges
    if model == "tree":
        edges = [(0, 1), (1, 2), (0, 2)]
        vertex = 3
        while vertex + 1 < n:
            anchor = rng.randrange(vertex)
            edges += [(anchor, vertex), (anchor, vertex + 1),
                      (vertex, vertex + 1)]
            vertex += 2
        return edges
    if model == "union":
        split = n // 2
        left = _graph_edges("random", split, rng, p)
        right = [(u + split, v + split)
                 for u, v in _graph_edges("random", n - split, rng, p)]
        return left + right
    raise ValueError(f"unknown triangle model {model!r}")


def _tvd_brute(n, triangles, weights):
    """Return the exact TVD optimum by bitmask enumeration."""
    tri_masks = []
    for tri in triangles:
        mask = 0
        for v in tri:
            mask |= 1 << v
        tri_masks.append(mask)
    best = None
    for s in range(1 << n):
        if all(s & mask for mask in tri_masks):
            value = sum(weights[v] for v in range(n) if (s >> v) & 1)
            if best is None or value < best:
                best = value
    return best


def triangle_tvd_bip(n=8, seed=0, trials=1, model="random", p=0.5,
                     **kwargs):
    """Triangle vertex deletion instances from deterministic graphs.

    Rows are the 0/1 incidence vectors of the triangles of the graph
    with right-hand side 1, so a feasible point is a vertex set
    hitting every triangle. Metadata records the graph model and, for
    small instances, the exact structural statistics of the triangle
    matrix (maximum subdeterminant, special odd cycles, packing,
    transversal, clique number) and the exact brute force optimum.
    """
    from .subdet import graph_stats
    rng = _rng(seed)
    out = []
    for t in range(trials):
        edges = _graph_edges(model, n, rng, p)
        triangles = triangles_of(n, edges)
        rows = []
        for tri in triangles:
            row = [0] * n
            for v in tri:
                row[v] = -1
            rows.append(tuple(row))
        weights = [rng.randint(1, 9) for _ in range(n)]
        metadata = {
            "seed": seed, "trial": t, "model": model,
            "n_graph_edges": len(edges), "n_triangles": len(triangles),
        }
        if n <= 8 and 1 <= len(triangles) <= 12:
            stats = graph_stats(n, edges,
                                maxdet_limit=None if n <= 7 else 16)
            metadata.update({
                "max_subdeterminant": stats["maxdet"],
                "maxdet_exact": not stats["maxdet_over"],
                "special_cycles": stats["special_cycles"],
                "packing": stats["packing"],
                "transversal": stats["transversal"],
                "omega": stats["omega"],
                "totally_unimodular": stats["is_tu"],
            })
        if n <= 12:
            metadata["known_optimum"] = _tvd_brute(n, triangles, weights)
        out.append(IPInstance(
            n=n, A=tuple(rows), b=tuple([-1] * len(rows)), c=tuple(weights),
            name=f"tvd-{model}-{n}-{seed}-{t}", family="triangles",
            metadata=metadata,
        ))
    return out


FAMILIES = {
    "random": random_bip,
    "planted": planted_bip,
    "knapsack": knapsack_bip,
    "3sat": random_3sat_bip,
    "pigeonhole": pigeonhole_bip,
    "matching": bipartite_matching_bip,
    "odd_cycle": odd_cycle_matching_bip,
    "vertex_cover": vertex_cover_triangle_bip,
    "gap": simple_gap_bip,
    "superincreasing": superincreasing_bip,
    "modular_twin": modular_twin_bip,
    "stable_set": stable_set_clique_bip,
    "subset_sum_equality": subset_sum_equality_bip,
    "triangles": triangle_tvd_bip,
}


def generate(family, **params):
    """Generate instances for a named family with its factory params."""
    if family not in FAMILIES:
        raise KeyError(f"unknown family {family!r}")
    return FAMILIES[family](**params)
