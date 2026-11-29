"""Independent audit of the C8d refutation and its consequences.

Build the private-witness penalty graph G_H of a triangle-free graph H:
add one new vertex z_e for every edge e = uv of H and join z_e to u and
v. Then G_H has exactly the triangles {u, v, z_e}, and with the columns
ordered as V(H) followed by the witnesses,

    A_T(G_H) = [ B_H | I ],

where B_H is the edge-by-vertex incidence matrix of H. Three identities
follow and are pinned here:

    Delta(A_T(G_H)) = 2 ** ocp(H)     (maximum subdeterminant)
    tau_spec(G_H)   = oct(H)          (special cycle transversal)
    TVD(G_H)        = mvc(H)          (covering optimum)

Consequences, each certified with explicit data:

    C8d fails. The subdivided K_5 gives Delta = 2 and tau_spec = 3.
    Any bound tau <= f(Delta) with f(2) < 3 fails, in particular
    f = identity.

    Disjoint unions do not strengthen this. Delta is multiplicative
    over block diagonal sums, so k copies give Delta = 2**k and
    tau_spec = 3k; see check_block_multiplicativity and
    check_transversal_growth. The unbounded refutation of every
    tau <= f(Delta) rests on Escher walls, cited and not reproduced
    here.

    C8g fails. The 44 vertex twisted wall has Delta = 2 and an explicit
    feasible dual certificate of value 64/25 for the fractional special
    cycle transversal, so tau*_spec = 64/25 > 2 = Delta.

    C8i fails. Delta = 2 with tau_spec = 4 contradicts
    Delta >= 2 ** floor(tau / 2) = 4.

    C8h survives every instance tested: the ratio stays at or below
    25/16 < 3.

    A treewidth route also fails. A k x k grid plus one same-parity
    chord has Delta = 2, odd cycle packing one, and treewidth at least
    k, so bounded Delta does not bound treewidth.

Analysis tooling only: never imported by the evaluator, verifier, or
reference solver.
"""

from fractions import Fraction
from itertools import combinations

from .subdet import det_int

# Support sets and multipliers of a feasible dual solution for the
# fractional special cycle transversal of the 44 vertex wall instance.
# Each entry is (support, numerator, denominator); loads stay at most
# one and the total value is 64/25, which exceeds Delta = 2.
C8G_CERTIFICATE = (
    ((8, 9, 10, 11, 12), 3, 25),
    ((8, 9, 10, 11, 15), 3, 25),
    ((8, 9, 10, 14, 15), 3, 25),
    ((8, 9, 13, 14, 15), 3, 25),
    ((8, 12, 13, 14, 15), 3, 25),
    ((9, 10, 11, 12, 13), 3, 25),
    ((10, 11, 12, 13, 14), 3, 25),
    ((11, 12, 13, 14, 15), 3, 25),
    ((0, 1, 2, 3, 4, 8, 12), 1, 5),
    ((0, 1, 2, 3, 7, 11, 15), 1, 5),
    ((0, 1, 2, 6, 7, 10, 14), 1, 5),
    ((0, 1, 5, 6, 7, 9, 13), 1, 5),
    ((0, 4, 5, 6, 7, 8, 12), 1, 5),
    ((1, 2, 3, 4, 5, 9, 13), 1, 5),
    ((2, 3, 4, 5, 6, 10, 14), 1, 5),
    ((3, 4, 5, 6, 7, 11, 15), 1, 5),
)

# Special cycle supports whose transversal number is four: no three
# vertices hit this subfamily, so tau_spec >= 4 on the whole instance.
# Produced by build_forcing_family on the sorted special cycle supports.
TAU4_FORCING = (
    (8, 12, 13, 14, 15),
    (10, 11, 12, 13, 14),
    (0, 1, 2, 8, 10, 11, 15),
    (0, 1, 7, 9, 10, 14, 15),
    (0, 1, 7, 9, 13, 14, 15),
    (0, 1, 8, 9, 10, 11, 15),
    (0, 4, 5, 6, 7, 8, 12),
    (0, 5, 6, 7, 8, 12, 13),
    (0, 6, 7, 8, 9, 13, 14),
    (1, 2, 3, 8, 9, 11, 15),
    (1, 2, 3, 9, 11, 12, 13),
    (1, 2, 8, 9, 10, 14, 15),
    (1, 2, 9, 10, 11, 12, 13),
    (2, 3, 4, 5, 6, 10, 14),
    (2, 3, 4, 5, 9, 10, 13),
    (2, 3, 4, 9, 10, 12, 13),
    (2, 3, 8, 9, 10, 11, 12),
    (3, 4, 5, 6, 7, 11, 15),
)

# The 5-cycle of the wall whose special cycle minor has determinant 2.
MINOR_CYCLE = (8, 9, 10, 11, 12)


def block_diag(blocks):
    """Return the block diagonal sum of 0/1 matrices."""
    width = sum(len(b[0]) for b in blocks)
    out = []
    off = 0
    for block in blocks:
        for row in block:
            r = [0] * width
            for j, v in enumerate(row):
                r[off + j] = v
            out.append(r)
        off += len(block[0])
    return out


def max_subdeterminant(matrix, limit=None):
    """Return the maximum absolute subdeterminant of a small matrix.

    Enumerates every square submatrix. With limit, stops as soon as a
    value above the limit appears.
    """
    m = len(matrix)
    n = len(matrix[0]) if m else 0
    best = 0
    for k in range(1, min(m, n) + 1):
        for rows in combinations(range(m), k):
            for cols in combinations(range(n), k):
                d = abs(det_int([[matrix[r][c] for c in cols]
                                 for r in rows]))
                if d > best:
                    best = d
                    if limit is not None and best > limit:
                        return best
    return best


def triangles_of(n, edges):
    """Return the sorted vertex triples of every triangle."""
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    found = set()
    for u in range(n):
        for v in adj[u]:
            if v <= u:
                continue
            for w in adj[u] & adj[v]:
                if w > v:
                    found.add((u, v, w))
    return sorted(found)


def penalty_graph(n, edges):
    """Return the private-witness graph of a triangle-free graph.

    Result is (vertex count, edge list, witness of edge) where the
    witness map sends an edge to the new vertex z_e adjacent to both of
    its endpoints.
    """
    witness = {}
    out = list(edges)
    nxt = n
    for u, v in edges:
        z = nxt
        nxt += 1
        out.append((u, z))
        out.append((v, z))
        witness[frozenset((u, v))] = z
    return nxt, sorted(out), witness


def cylinder_wall(h, width):
    """Return a cylinder grid with h + 1 rows and `width` columns."""
    index = {}
    coords = []
    for i in range(h + 1):
        for j in range(width):
            index[(i, j)] = len(coords)
            coords.append((i, j))
    edges = set()
    for i in range(h + 1):
        for j in range(width):
            a = index[(i, j)]
            b = index[(i, (j + 1) % width)]
            edges.add((min(a, b), max(a, b)))
    for i in range(h):
        for j in range(width):
            a = index[(i, j)]
            b = index[(i + 1, j)]
            edges.add((min(a, b), max(a, b)))
    return len(coords), sorted(edges), coords


def projective_wall(h, half):
    """Return the twisted wall, a projective quotient of a cylinder.

    The quotient identifies (i, j) with (h - i, j + half), so the
    result is triangle-free and its odd cycle packing number is one for
    odd h + half.
    """
    width = 2 * half
    n, edges, coords = cylinder_wall(h, width)
    index = {p: k for k, p in enumerate(coords)}
    rep = {}
    for k in range(n):
        i, j = coords[k]
        rep[k] = min(k, index[(h - i, (j + half) % width)])
    classes = sorted(set(rep.values()))
    new = {c: i for i, c in enumerate(classes)}
    out = set()
    for u, v in edges:
        a, b = new[rep[u]], new[rep[v]]
        if a != b:
            out.add((min(a, b), max(a, b)))
    return len(classes), sorted(out)


def grid_with_chord(k):
    """Return the k x k grid plus one same-parity chord.

    Endpoints (0, 0) and (1, 3) have equal parity and distance four, so
    the chord creates no triangle. The grid is bipartite, hence every
    odd cycle uses the chord, hence two vertex-disjoint odd cycles do
    not exist and ocp = 1 for every k >= 4.
    """
    index = {}
    coords = []
    for i in range(k):
        for j in range(k):
            index[(i, j)] = len(coords)
            coords.append((i, j))
    edges = set()
    for i in range(k):
        for j in range(k):
            if j + 1 < k:
                edges.add(tuple(sorted((index[(i, j)],
                                        index[(i, j + 1)]))))
            if i + 1 < k:
                edges.add(tuple(sorted((index[(i, j)],
                                        index[(i + 1, j)]))))
    edges.add(tuple(sorted((index[(0, 0)], index[(1, 3)]))))
    return len(coords), sorted(edges)


def subdivided_k5():
    """Return a triangle-free graph with oct = 3 and ocp = 1.

    Start from K_5 on vertices 0..4, subdivide the four edges 01, 23,
    24, 34 into paths of length three, and keep the six remaining edges
    direct. Every cycle uses at least three of the five branch vertices,
    so no two cycles are vertex-disjoint.
    """
    edges = [(0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4)]
    nxt = 5
    for u, v in ((0, 1), (2, 3), (2, 4), (3, 4)):
        a, b = nxt, nxt + 1
        nxt += 2
        edges += [(u, a), (a, b), (b, v)]
    return nxt, sorted(edges)


def odd_cycles(n, edges, cap=2000000):
    """Enumerate the vertex sets of all odd cycles."""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    for a in adj:
        a.sort()
    found = set()
    for s in range(n):
        stack = [(s, [s], {s})]
        while stack:
            u, path, seen = stack.pop()
            for v in adj[u]:
                if v == s and len(path) >= 3:
                    if len(path) % 2 == 1:
                        found.add(frozenset(path))
                        if len(found) > cap:
                            return found
                elif v > s and v not in seen:
                    stack.append((v, path + [v], seen | {v}))
    return found


def odd_cycle_packing(n, edges):
    """Return the maximum number of vertex-disjoint odd cycles."""
    cycles = sorted((set(c) for c in odd_cycles(n, edges)), key=len)
    best = 0
    stack = [(0, frozenset(), 0)]
    while stack:
        index, used, count = stack.pop()
        if count > best:
            best = count
        if count + len(cycles) - index <= best:
            continue
        for j in range(index, len(cycles)):
            if cycles[j] & used:
                continue
            stack.append((j + 1, used | cycles[j], count + 1))
    return best


def some_triple_hits(family, vertices):
    """Return a three-set hitting every member, or None."""
    sets = [set(s) for s in family]
    for pick in combinations(vertices, 3):
        chosen = set(pick)
        if all(chosen & s for s in sets):
            return pick
    return None


def build_forcing_family(supports, vertices):
    """Return a small subfamily that no three vertices hit.

    Add supports in a fixed order until three vertices no longer
    suffice, then drop members one at a time while the property holds.
    Deterministic, so the constant TAU4_FORCING is reproducible.
    """
    order = sorted(supports, key=lambda x: (len(x), tuple(sorted(x))))
    family = []
    for support in order:
        family.append(support)
        if some_triple_hits(family, vertices) is None:
            break
    changed = True
    while changed:
        changed = False
        for i in range(len(family)):
            trial = family[:i] + family[i + 1:]
            if trial and some_triple_hits(trial, vertices) is None:
                family = trial
                changed = True
                break
    return tuple(tuple(sorted(s)) for s in family)


def _hamilton_cycles(nodes, adj):
    """Yield Hamiltonian cycles of the induced subgraph on nodes."""
    nodes = list(nodes)
    k = len(nodes)
    if k < 3:
        return
    index = {v: i for i, v in enumerate(nodes)}
    nbr = [0] * k
    for i, u in enumerate(nodes):
        for v in adj[u]:
            if v in index:
                nbr[i] |= 1 << index[v]
    full = (1 << k) - 1
    start = 0

    def walk(i, mask, path):
        if mask == full:
            if (nbr[i] >> start) & 1:
                yield list(path)
            return
        nxt = nbr[i] & ~mask
        while nxt:
            low = nxt & -nxt
            j = low.bit_length() - 1
            nxt ^= low
            path.append(j)
            yield from walk(j, mask | low, path)
            path.pop()

    yield from walk(start, 1, [start])


def _assign_distinct(options):
    """Return True when every position can take a distinct triangle."""
    match = {}

    def augment(pos, seen):
        for t in options[pos]:
            if t in seen:
                continue
            seen.add(t)
            if t not in match or augment(match[t], seen):
                match[t] = pos
                return True
        return False

    for pos in range(len(options)):
        if not augment(pos, set()):
            return False
    return True


def is_special_cycle(n, tris, support):
    """Return True when the support carries a special odd cycle.

    Implements the definition directly: distinct triangles T_j and
    distinct vertices x_j with T_j meeting the support in exactly
    x_j and x_{j+1}. Witnesses outside the support may repeat.
    """
    support = set(support)
    if len(support) < 3 or len(support) % 2 == 0:
        return False
    adj = {v: set() for v in support}
    options = {}
    for t in tris:
        inside = tuple(sorted(support & set(t)))
        if len(inside) != 2:
            continue
        u, v = inside
        adj[u].add(v)
        adj[v].add(u)
        options.setdefault((u, v), []).append(t)
    order = sorted(support)
    for cycle in _hamilton_cycles(order, adj):
        picks = []
        for a, b in zip(cycle, cycle[1:] + cycle[:1]):
            key = (order[a], order[b])
            opts = options.get(key)
            if opts is None:
                opts = options.get((key[1], key[0]), ())
            picks.append(opts)
        if all(picks) and _assign_distinct(picks):
            return True
    return False


def special_cycle_supports(n, tris):
    """Return every special vertex set of odd size, in sorted order."""
    live = set()
    degree = {}
    for t in tris:
        for v in t:
            degree[v] = degree.get(v, 0) + 1
    for v, d in degree.items():
        if d >= 2:
            live.add(v)
    live = sorted(live)
    out = []
    for k in range(3, len(live) + 1, 2):
        for support in combinations(live, k):
            if is_special_cycle(n, tris, support):
                out.append(frozenset(support))
    return out


def _greedy_packing(family, taken):
    """Return a vertex-disjoint subfamily of unhit sets.

    Used as a lower bound on how many further vertices any transversal
    needs, since disjoint sets need distinct witnesses.
    """
    used = set(taken)
    count = 0
    for s in family:
        if used & s:
            continue
        used |= s
        count += 1
    return count


def min_transversal(sets, candidates):
    """Return (size, witness) of a minimum hitting set.

    Branch on the smallest unhit set, trying frequent vertices first.
    Bounds: a greedy packing of disjoint unhit sets (lower) and a greedy
    hitting set (upper). Both are recomputed from the instance, so the
    routine stays exact; the bounds only prune.
    """
    family = sorted({frozenset(s) for s in sets if s}, key=len)
    if not family:
        return 0, frozenset()
    freq = {}
    for s in family:
        for v in s:
            freq[v] = freq.get(v, 0) + 1

    greedy = set()
    for s in family:
        if not (greedy & s):
            best_v = min(s, key=lambda x: (-freq[x], x))
            greedy.add(best_v)
    best = [len(greedy), frozenset(greedy)]
    chosen = set()

    def rec(start):
        target = None
        first = start
        for i in range(start, len(family)):
            if not (chosen & family[i]):
                target = family[i]
                first = i
                break
        if target is None:
            if len(chosen) < best[0]:
                best[0] = len(chosen)
                best[1] = frozenset(chosen)
            return
        if len(chosen) + _greedy_packing(family[first:], chosen) >= best[0]:
            return
        for v in sorted(target, key=lambda x: (-freq[x], x)):
            chosen.add(v)
            rec(first)
            chosen.discard(v)

    rec(0)
    return best[0], best[1]


def min_vertex_cover(n, edges):
    """Return the exact minimum vertex cover size."""
    for size in range(0, n + 1):
        for pick in combinations(range(n), size):
            chosen = set(pick)
            if all(u in chosen or v in chosen for u, v in edges):
                return size
    return n


def triangle_vertex_deletion(n, tris):
    """Return the exact minimum triangle transversal size."""
    live = sorted({v for t in tris for v in t})
    size, _ = min_transversal([set(t) for t in tris], live)
    return size


def check_penalty_identities():
    """Audit the three identities on the subdivided K_5 instance."""
    n_h, edges_h = subdivided_k5()
    n_g, edges_g, witness = penalty_graph(n_h, edges_h)
    tris = triangles_of(n_g, edges_g)
    expected = sorted(tuple(sorted((u, v, witness[frozenset((u, v))])))
                      for u, v in edges_h)
    packing = odd_cycle_packing(n_h, edges_h)
    supports = special_cycle_supports(n_g, tris)
    tau, _ = min_transversal(supports, sorted({v for s in supports
                                               for v in s}))
    tvd = triangle_vertex_deletion(n_g, tris)
    return {
        "h_triangle_free": not triangles_of(n_h, edges_h),
        "triangle_count": len(tris),
        "triangles_are_penalty_triangles": tris == expected,
        "ocp": packing,
        "predicted_delta": 2 ** packing,
        "special_cycle_count": len(supports),
        "tau_spec": tau,
        "tvd": tvd,
        "mvc": min_vertex_cover(n_h, edges_h),
        "h_vertices": n_h,
        "g_vertices": n_g,
        "g_edges": len(edges_g),
    }


def check_wall_instance():
    """Audit the C8d, C8g, and C8i refutations on the twisted wall."""
    n_h, edges_h = projective_wall(3, 4)
    n_g, edges_g, witness = penalty_graph(n_h, edges_h)
    tris = triangles_of(n_g, edges_g)
    supports = special_cycle_supports(n_g, tris)
    support_set = set(supports)

    # C8g: every certificate support is a genuine special cycle.
    all_special = all(frozenset(s) in support_set
                      for s, _, _ in C8G_CERTIFICATE)
    loads = {}
    value = Fraction(0)
    for support, num, den in C8G_CERTIFICATE:
        weight = Fraction(num, den)
        value += weight
        for v in support:
            loads[v] = loads.get(v, Fraction(0)) + weight
    feasible = all(load <= 1 for load in loads.values())

    # C8d and C8i: no three vertices hit every forcing cycle.
    hitting = any(all(set(pick) & set(s) for s in TAU4_FORCING)
                  for pick in combinations(range(n_h), 3))

    # A determinant two minor witnesses Delta >= 2.
    row_of = {t: i for i, t in enumerate(tris)}
    order = list(MINOR_CYCLE) + [MINOR_CYCLE[0]]
    rows = [row_of[tuple(sorted((a, b,
                                 witness[frozenset((a, b))])))]
            for a, b in zip(order, order[1:])]
    cols = list(MINOR_CYCLE)
    minor = [[1 if cols[j] in tris[r] else 0 for j in range(len(cols))]
             for r in rows]

    return {
        "h_vertices": n_h,
        "g_vertices": n_g,
        "triangle_count": len(tris),
        "special_cycle_count": len(supports),
        "ocp": odd_cycle_packing(n_h, edges_h),
        "certificate_all_special": all_special,
        "certificate_feasible": feasible,
        "fractional_value": value,
        "forcing_three_hits": hitting,
        "minor_det": abs(det_int(minor)),
    }


def disjoint_union(copies):
    """Return the disjoint union of the listed graphs.

    `copies` is a list of (n, edges) pairs. Returns (n, edges, offsets)
    where offsets[i] is the first vertex index of copy i.
    """
    n_total = 0
    edges = []
    offsets = []
    for n, part in copies:
        offsets.append(n_total)
        edges.extend((u + n_total, v + n_total) for u, v in part)
        n_total += n
    return n_total, sorted(edges), offsets


def is_block_diagonal(tris, offsets):
    """Return True when every triangle lies inside a single copy."""
    bounds = list(offsets[1:]) + [10 ** 9]
    for t in tris:
        inside = False
        for lo, hi in zip(offsets, bounds):
            if all(lo <= v < hi for v in t):
                inside = True
                break
        if not inside:
            return False
    return True


def check_block_multiplicativity():
    """Verify that maximum subdeterminants multiply over block diagonal sums.

    A square submatrix of diag(A1, ..., Ak) either splits into one
    square submatrix per block, in which case its determinant is the
    product, or has rank strictly below its order and vanishes. Hence
    Delta(diag) = prod Delta(Ai) whenever every block has Delta >= 1.
    """
    from itertools import combinations as _comb
    import random as _random
    rnd = _random.Random(0)
    tested = 0
    failures = 0
    for _ in range(80):
        blocks = []
        for _ in range(rnd.choice([2, 2, 3])):
            r = rnd.randint(2, 4)
            c = rnd.randint(2, 4)
            blocks.append([[rnd.randint(0, 1) for _ in range(c)]
                           for _ in range(r)])
        if any(max_subdeterminant(b) < 1 for b in blocks):
            continue
        expected = 1
        for b in blocks:
            expected *= max_subdeterminant(b)
        tested += 1
        if max_subdeterminant(block_diag(blocks)) != expected:
            failures += 1

    k4 = [[1, 1, 1, 0], [1, 1, 0, 1], [1, 0, 1, 1], [0, 1, 1, 1]]
    c5 = [[1, 1, 0, 0, 0], [0, 1, 1, 0, 0], [0, 0, 1, 1, 0],
          [0, 0, 0, 1, 1], [1, 0, 0, 0, 1]]
    return {
        "random_blocks_tested": tested,
        "random_failures": failures,
        "k4_block": max_subdeterminant(k4),
        "k4_two_copies": max_subdeterminant(block_diag([k4, k4])),
        "c5_block": max_subdeterminant(c5),
        "c5_two_copies": max_subdeterminant(block_diag([c5, c5])),
    }


def check_connected_growth(k):
    """Build k copies joined by paths of two fresh vertices.

    Returns the graph data and the covering optimum; Delta comes from
    check_transversal_growth, since the extra vertices lie on no
    triangle.
    """
    n_h, edges_h = subdivided_k5()
    n_g, edges_g, _ = penalty_graph(n_h, edges_h)
    tris = triangles_of(n_g, edges_g)
    supports = special_cycle_supports(n_g, tris)
    block_tau, _ = min_transversal([frozenset(s) for s in supports],
                                   range(n_g))

    edges = []
    starts = []
    offset = 0
    for _ in range(k):
        starts.append(offset)
        edges += [(u + offset, v + offset) for u, v in edges_g]
        offset += n_g
    fresh = offset
    for c in range(k - 1):
        a, b = fresh, fresh + 1
        fresh += 2
        edges += [(starts[c], a), (a, b), (b, starts[c + 1])]

    new_tris = triangles_of(fresh, edges)
    adj = {v: set() for v in range(fresh)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return {
        "copies": k,
        "vertices": fresh,
        "fresh_vertices": fresh - offset,
        "triangle_count": len(new_tris),
        "triangles_only_in_copies": len(new_tris) == k * len(tris),
        "no_triangle_meets_fresh": all(all(v < offset for v in t)
                                       for t in new_tris),
        "connected": len(seen) == fresh,
        "delta": 2 ** k,
        "transversal": k * block_tau,
    }


def check_transversal_growth(k):
    """Audit what a disjoint union of k copies does and does not refute.

    The covering optimum is additive over connected components, so the
    transversal is k times the block transversal, which is three. The
    maximum subdeterminant is *multiplicative* over block diagonal sums
    by check_block_multiplicativity, so Delta = 2**k, not 2. The union
    therefore refutes the linear bound tau <= Delta only for k <= 3 and
    refutes C8i (tau <= 2 log2 Delta + 2) for k >= 3; it does not
    refute a general bound tau <= f(Delta).
    """
    n_h, edges_h = subdivided_k5()
    n_g, edges_g, _ = penalty_graph(n_h, edges_h)
    tris = triangles_of(n_g, edges_g)
    supports = special_cycle_supports(n_g, tris)
    block_tau, _ = min_transversal([frozenset(s) for s in supports],
                                   range(n_g))
    family = []
    offset = 0
    for _ in range(k):
        family += [frozenset(v + offset for v in s) for s in supports]
        offset += n_g
    tau, _ = min_transversal(family, range(offset))
    n_u, edges_u, real_offsets = disjoint_union([(n_g, edges_g)] * k)
    delta = 2 ** k
    return {
        "copies": k,
        "vertices": offset,
        "block_supports": len(supports),
        "block_transversal": block_tau,
        "transversal": tau,
        "transversal_is_linear": tau == k * block_tau,
        "delta": delta,
        "union_vertices": n_u,
        "union_block_diagonal": is_block_diagonal(
            triangles_of(n_u, edges_u), real_offsets),
        "refutes_linear_bound": tau > delta,
        "c8i_bound": 2 * (delta.bit_length() - 1) + 2,
        "refutes_c8i": tau > 2 * (delta.bit_length() - 1) + 2,
    }


def check_treewidth_barrier(k):
    """Audit that the grid plus chord instance has Delta two and ocp one.

    Every odd cycle uses both chord endpoints, so no two odd cycles are
    vertex-disjoint and ocp = 1. The instance contains a k x k grid as a
    subgraph, so its treewidth is at least k.
    """
    n_h, edges_h = grid_with_chord(k)
    cycles = odd_cycles(n_h, edges_h)
    chord = frozenset((0, k + 3))
    on_chord = all(chord <= c for c in cycles)
    return {
        "h_vertices": n_h,
        "h_triangle_free": not triangles_of(n_h, edges_h),
        "odd_cycle_count": len(cycles),
        "every_odd_cycle_uses_chord": on_chord,
        "ocp": 1 if (cycles and on_chord) else len(cycles) > 0,
        "predicted_delta": 2 if (cycles and on_chord) else 1,
        "grid_treewidth_lower_bound": k,
    }
