"""Small-graph census for the round 4 triangle vertex deletion study.

Computes, for every graph up to a size bound, the maximum
subdeterminant of the triangle incidence matrix together with the
special odd cycles, their packing and transversal numbers, and the
clique number. The census tests the round 4 conjectures: the packing
theorem, the balanced-implies-TU observation, and the transversal
conjecture C8d (transversal <= maxdet). Results are saved under
data/census/ as JSON.

Exact determinants are expensive, so the filtered pipeline first
tries cheap witness shortcuts (a K_4 gives determinant 3, two
packing-disjoint special cycles give 4, a K_4 disjoint from a
special cycle gives 6) and only graphs the shortcuts cannot certify
pay for an early-exit exact scan.
"""

import json
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from .subdet import (clique_number, enumerate_graph_masks, graph_stats,
                     max_subdeterminant, packing_and_transversal,
                     special_odd_cycles, triangle_matrix, triangles_of)

DATA_DIR = Path("data/census")


def _k4_sets(n, edges):
    """Return the vertex masks of all K_4 subgraphs."""
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    found = []
    for quad in combinations(range(n), 4):
        mask = 0
        for v in quad:
            mask |= 1 << v
        if all(adj[u] & mask == mask ^ (1 << u) for u in quad):
            found.append(mask)
    return found


def _witness_bound(n, edges, cycles, packing, tau):
    """Return (value, reason) when a cheap det >= tau witness exists."""
    k4s = _k4_sets(n, edges)
    if k4s and tau <= 3:
        return 3, "k4"
    if packing >= 2 and tau <= 4:
        return 4, "two disjoint special cycles"
    if k4s:
        for vertices, triangles in cycles:
            full = 0
            for t in triangles:
                for v in t:
                    full |= 1 << v
            if any(not (k4 & full) for k4 in k4s) and tau <= 6:
                return 6, "k4 disjoint from a special cycle"
    return None, None


def run_census(n, out_dir=DATA_DIR, full_maxdet=True, sample=None,
               progress_every=100000):
    """Run the census for all graphs on n vertices."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    start = time.time()
    counts = Counter()
    tau_by_delta = defaultdict(int)
    interesting = []
    total = 0
    for edges in enumerate_graph_masks(n):
        total += 1
        if sample and total > sample:
            break
        if progress_every and total % progress_every == 0:
            print(f"{total} graphs, {time.time() - start:.0f}s",
                  flush=True)
        tris = triangles_of(n, edges)
        m = len(tris)
        if m == 0:
            counts["m0"] += 1
            continue
        cycles = special_odd_cycles(n, edges, tris=tris)
        packing, tau = packing_and_transversal(n, cycles)
        omega = clique_number(n, edges)
        if full_maxdet:
            stats = graph_stats(n, edges, matrix=triangle_matrix(n, edges),
                                cycles=cycles, omega=omega)
            exact = True
        elif tau >= 3:
            value, reason = _witness_bound(n, edges, cycles, packing, tau)
            if value is not None:
                stats = {
                    "n": n, "edges": len(edges), "m": m, "maxdet": value,
                    "maxdet_over": True, "omega": omega,
                    "special_cycles": len(cycles), "packing": packing,
                    "transversal": tau, "is_tu": False,
                    "witness": reason,
                }
                exact = False
            else:
                limit = tau - 1
                value, witness = max_subdeterminant(
                    triangle_matrix(n, edges), limit=limit)
                stats = {
                    "n": n, "edges": len(edges), "m": m, "maxdet": value,
                    "maxdet_over": value > limit, "omega": omega,
                    "special_cycles": len(cycles), "packing": packing,
                    "transversal": tau, "is_tu": value <= 1,
                    "witness": None,
                }
                exact = value > limit
        elif packing >= 2:
            value, reason = _witness_bound(n, edges, cycles, packing, 4)
            stats = {
                "n": n, "edges": len(edges), "m": m, "maxdet": value,
                "maxdet_over": True, "omega": omega,
                "special_cycles": len(cycles), "packing": packing,
                "transversal": tau, "is_tu": False,
                "witness": reason,
            }
            exact = False
        elif not cycles:
            stats = graph_stats(n, edges, matrix=triangle_matrix(n, edges),
                                cycles=cycles, omega=omega)
            exact = True
        else:
            stats = {
                "n": n, "edges": len(edges), "m": m, "maxdet": None,
                "maxdet_over": False, "omega": omega,
                "special_cycles": len(cycles), "packing": packing,
                "transversal": tau, "is_tu": None,
            }
            exact = False
        if exact or stats["maxdet_over"]:
            counts[f"maxdet{stats['maxdet']}"] += 1
        if stats["maxdet"] is not None and not stats["maxdet_over"]:
            tau_by_delta[stats["maxdet"]] = max(
                tau_by_delta[stats["maxdet"]], tau)
            if tau > stats["maxdet"]:
                interesting.append({
                    "edges": edges, "stats": stats,
                    "why": "transversal exceeds maxdet"})
        if exact and len(cycles) == 0 and stats["maxdet"] >= 2:
            interesting.append({
                "edges": edges, "stats": stats,
                "why": "balanced but not TU"})
        if not stats["maxdet_over"] and stats["maxdet"] is not None \
                and (1 << packing) > stats["maxdet"]:
            interesting.append({
                "edges": edges, "stats": stats,
                "why": "packing bound violated"})
        counts["graphs_with_triangles"] += 1
        counts[f"tau{tau}"] += 1
    elapsed = time.time() - start
    summary = {
        "n": n, "graphs": total, "elapsed_s": round(elapsed, 2),
        "counts": dict(counts),
        "worst_transversal_by_maxdet": {
            str(d): tau_by_delta[d] for d in sorted(tau_by_delta)},
        "interesting": len(interesting),
    }
    path = out_dir / f"n{n}.json"
    path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if interesting:
        ipath = out_dir / f"n{n}-interesting.json"
        ipath.write_text(json.dumps(interesting, indent=2), encoding="utf-8")
    return summary


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int, nargs="+")
    parser.add_argument("--no-full", action="store_true")
    parser.add_argument("--sample", type=int, default=None)
    parser.add_argument("--out", default=DATA_DIR)
    args = parser.parse_args()
    for n in args.n:
        summary = run_census(n, out_dir=args.out,
                             full_maxdet=not args.no_full,
                             sample=args.sample)
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
